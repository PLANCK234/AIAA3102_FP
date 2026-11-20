"""OpenAI-compatible chat client with budget checks and an audit trail.

Every call:
  1. reserves the worst-case cost (upper bound of input tokens + max output tokens)
     against the per-task budget and refuses to send if it does not fit;
  2. logs `llm_call_started` before sending;
  3. books the provider-reported token usage at the configured standard price.
If the request fails after sending (e.g. a timeout) or the provider reports no usage,
the true usage is unknown. The call is then booked at its reserved worst-case cost
(never as zero), logged as unresolved, and may be retried. After MAX_UNRESOLVED_CALLS
such calls the client blocks itself for the rest of the run.
"""

from __future__ import annotations

import json
import os
from dataclasses import dataclass
from io import BytesIO
from time import monotonic
from typing import Protocol
from urllib.parse import urlsplit
from urllib.request import Request
from uuid import uuid4

from runtime.budget import BudgetError, BudgetManager
from runtime.logger import ExperimentLogger

DEFAULT_BASE_URL = "https://aigc-api.hkust-gz.edu.cn/api/v2"
STREAM_IDLE_SECONDS = 180  # a streamed reply that sends nothing for this long counts as failed
CHAT_TEMPLATE_OVERHEAD_TOKENS = 64
MAX_UNRESOLVED_CALLS = 3


@dataclass(frozen=True)
class LLMResponse:
    text: str
    model: str
    input_tokens: int | None
    output_tokens: int | None
    finish_reason: str | None = None
    reasoning_present: bool = False


class LLMClient(Protocol):
    def complete(self, system: str, prompt: str, *, max_output_tokens: int) -> LLMResponse: ...


class LLMCallError(RuntimeError):
    """A call failed. Error messages never contain the key, prompt or response body."""


class LLMBudgetExhausted(LLMCallError):
    """Stopped locally before sending: call limit or remaining budget too small."""


class LLMTransientError(LLMCallError):
    """The call failed with unknown usage; it was booked at its worst-case cost and may be retried."""


def input_token_upper_bound(*texts: str) -> int:
    """Byte-level BPE tokenizers emit at most one token per UTF-8 byte, so the byte
    count plus a margin for the chat template bounds the billed input tokens."""
    return sum(len(text.encode("utf-8")) for text in texts) + CHAT_TEMPLATE_OVERHEAD_TOKENS * (len(texts) + 1)


class ChatCompletionClient:
    """Sequential client for one task run (never shared between runs)."""

    def __init__(self, model: str, budget: BudgetManager, logger: ExperimentLogger, *,
                 base_url: str = DEFAULT_BASE_URL, api_key_env: str = "SUPERAGENT_API_KEY",
                 timeout_seconds: int = 300, max_calls: int = 60, transport=None):
        parsed = urlsplit(base_url)
        if parsed.scheme != "https" or not parsed.netloc or parsed.query or parsed.fragment:
            raise ValueError("base_url must be an HTTPS URL without query or fragment")
        if not model.casefold().startswith(("qwen", "deepseek")):
            raise ValueError("Only Qwen or DeepSeek models are permitted")
        budget.price_for(model)  # fail early if the model has no configured price
        self.model = model
        self.url = base_url.rstrip("/") + "/chat/completions"
        self.budget = budget
        self.logger = logger
        self.api_key_env = api_key_env
        self.timeout_seconds = timeout_seconds
        self.max_calls = max_calls
        self.transport = transport or _direct_transport
        self.calls_started = 0
        self.unresolved_calls = 0
        self.calls_booked_at_upper_bound = 0
        self._blocked = False

    def complete(self, system: str, prompt: str, *, max_output_tokens: int) -> LLMResponse:
        if self._blocked:
            raise LLMCallError("Client blocked after a call with unknown or invalid usage")
        if self.calls_started >= self.max_calls:
            raise LLMBudgetExhausted(f"LLM call limit of {self.max_calls} reached")
        key = os.environ.get(self.api_key_env)
        if not key:
            raise LLMCallError(f"Environment variable {self.api_key_env} is not set")
        bound = input_token_upper_bound(system, prompt)
        try:
            reserved = self.budget.ensure_capacity(self.model, bound, max_output_tokens)
        except BudgetError as error:
            raise LLMBudgetExhausted(str(error)) from None

        call_id = uuid4().hex[:12]
        body = json.dumps({
            "model": self.model,
            "messages": [{"role": "system", "content": system}, {"role": "user", "content": prompt}],
            "max_tokens": max_output_tokens, "temperature": 0.3,
            # Streamed so a long reasoning reply keeps the connection alive; usage arrives in the last chunk.
            "stream": True, "stream_options": {"include_usage": True},
        }).encode("utf-8")
        request = Request(self.url, data=body, method="POST",
                          headers={"Authorization": "Bearer " + key, "Content-Type": "application/json"})
        # Log before sending: if logging fails, nothing billable happens.
        self.logger.log("llm_call_started", call_id=call_id, model=self.model, input_token_upper_bound=bound,
                        max_output_tokens=max_output_tokens, reserved_rmb=reserved,
                        remaining_rmb=self.budget.remaining_rmb)
        self.calls_started += 1
        self._blocked = True
        try:
            with self.transport(request, timeout=self.timeout_seconds) as response:
                payload = json.loads(response.read().decode("utf-8"))
        except Exception as error:
            self._unresolved(call_id, "request_failed", error_type=type(error).__name__)
            self._book_upper_bound(call_id, bound, max_output_tokens)

        usage = payload.get("usage") if isinstance(payload, dict) else None
        input_tokens = usage.get("prompt_tokens") if isinstance(usage, dict) else None
        output_tokens = usage.get("completion_tokens") if isinstance(usage, dict) else None
        if type(input_tokens) is not int or type(output_tokens) is not int or min(input_tokens, output_tokens) < 0:
            self._unresolved(call_id, "missing_usage")
            self._book_upper_bound(call_id, bound, max_output_tokens)
        try:
            record = self.budget.record(self.model, input_tokens, output_tokens)
        except BudgetError as error:
            self._unresolved(call_id, "budget_exceeded_after_call", detail=str(error))
            raise LLMBudgetExhausted(str(error)) from None
        returned_model = payload.get("model")
        self.logger.log("llm_call_usage", call_id=call_id, model=self.model, returned_model=returned_model,
                        input_tokens=input_tokens, output_tokens=output_tokens,
                        input_price_rmb_per_million=record.input_price_per_million_rmb,
                        output_price_rmb_per_million=record.output_price_per_million_rmb,
                        cost_rmb=record.cost_rmb, spent_rmb=self.budget.spent_rmb,
                        within_reserved_bound=input_tokens <= bound and output_tokens <= max_output_tokens)
        if isinstance(returned_model, str) and not returned_model.casefold().startswith(("qwen", "deepseek")):
            self._unresolved(call_id, "unexpected_model_family", returned_model=returned_model)
            raise LLMCallError("Provider answered with a model outside the permitted families")

        try:
            choice = payload["choices"][0]
            message = choice["message"]
            text = message.get("content")
            reasoning = message.get("reasoning_content") or message.get("reasoning")
            if not isinstance(text, str) or not text.strip():
                raise ValueError
        except (KeyError, IndexError, TypeError, ValueError):
            # Usage is booked, so the client may continue; the planner treats this as a bad reply.
            self._blocked = False
            self.logger.log("llm_call_empty", call_id=call_id, finish_reason=_finish(payload))
            return LLMResponse("", self.model, input_tokens, output_tokens, _finish(payload), False)
        self._blocked = False
        self.logger.log("llm_call_completed", call_id=call_id, finish_reason=choice.get("finish_reason"),
                        reasoning_present=bool(reasoning))
        return LLMResponse(text, self.model, input_tokens, output_tokens, choice.get("finish_reason"), bool(reasoning))

    def _book_upper_bound(self, call_id: str, input_bound: int, max_output_tokens: int):
        """Book an unknown-usage call at its worst case, then raise. Always raises."""
        try:
            record = self.budget.record(self.model, input_bound, max_output_tokens)
        except BudgetError as error:
            raise LLMBudgetExhausted(str(error)) from None
        self.calls_booked_at_upper_bound += 1
        self.logger.log("llm_call_usage", call_id=call_id, model=self.model, usage_basis="upper_bound_estimate",
                        input_tokens=input_bound, output_tokens=max_output_tokens,
                        input_price_rmb_per_million=record.input_price_per_million_rmb,
                        output_price_rmb_per_million=record.output_price_per_million_rmb,
                        cost_rmb=record.cost_rmb, spent_rmb=self.budget.spent_rmb)
        if self.unresolved_calls >= MAX_UNRESOLVED_CALLS:
            raise LLMCallError(f"{self.unresolved_calls} calls with unknown usage; client blocked for this run")
        self._blocked = False
        raise LLMTransientError("Call failed; booked at its worst-case cost, a retry is allowed")

    def _unresolved(self, call_id: str, reason: str, **fields) -> None:
        self.unresolved_calls += 1
        self.logger.log("llm_call_unresolved", call_id=call_id, model=self.model, reason=reason, **fields)


def _finish(payload) -> str | None:
    try:
        return payload["choices"][0].get("finish_reason")
    except (KeyError, IndexError, TypeError, AttributeError):
        return None


def assemble_stream(lines, deadline: float | None = None) -> dict:
    """Turn server-sent-event lines of a streamed chat completion into the payload of a
    non-streamed one (model, usage, choices[0].message and finish_reason).
    Raises TimeoutError past the deadline and ValueError if the stream ends without [DONE]."""
    content, reasoning, payload = [], [], {"choices": [{"message": {}, "finish_reason": None}]}
    choice = payload["choices"][0]
    for raw in lines:
        if deadline is not None and monotonic() > deadline:
            raise TimeoutError("Streamed reply exceeded the total time limit")
        line = raw.decode("utf-8") if isinstance(raw, bytes) else raw
        if not line.startswith("data:"):
            continue
        data = line[5:].strip()
        if data == "[DONE]":
            choice["message"]["content"] = "".join(content)
            if reasoning:
                choice["message"]["reasoning_content"] = "".join(reasoning)
            return payload
        chunk = json.loads(data)
        if chunk.get("model"):
            payload["model"] = chunk["model"]
        if chunk.get("usage"):
            payload["usage"] = chunk["usage"]
        for part in chunk.get("choices") or ():
            delta = part.get("delta") or {}
            content.append(delta.get("content") or "")
            reasoning.append(delta.get("reasoning_content") or delta.get("reasoning") or "")
            if part.get("finish_reason"):
                choice["finish_reason"] = part["finish_reason"]
    raise ValueError("Stream ended before [DONE]")


def _direct_transport(request: Request, timeout: int):
    """POST without inheriting proxy settings (the campus endpoint must be reached directly).
    The reply is streamed: STREAM_IDLE_SECONDS bounds the silence between chunks and
    `timeout` the whole reply."""
    import requests

    deadline = monotonic() + timeout
    with requests.Session() as session:
        session.trust_env = False
        response = session.post(request.full_url, data=request.data, headers=dict(request.header_items()),
                                timeout=(30, STREAM_IDLE_SECONDS), allow_redirects=False, stream=True)
        with response:
            response.raise_for_status()
            if response.status_code >= 300:
                raise requests.HTTPError("Unexpected redirect")
            payload = assemble_stream(response.iter_lines(), deadline)
        return BytesIO(json.dumps(payload).encode("utf-8"))
