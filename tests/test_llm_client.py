"""The chat client with a simulated provider: accounting, fail-closed behaviour, no secrets in logs."""

import io
import json
from decimal import Decimal

import pytest

from agent.llm_client import (
    MAX_UNRESOLVED_CALLS,
    ChatCompletionClient,
    LLMBudgetExhausted,
    LLMCallError,
    LLMTransientError,
    input_token_upper_bound,
)
from runtime.budget import BudgetManager
from runtime.logger import ExperimentLogger
from tests.conftest import fake_provider


@pytest.fixture
def make_client(tmp_path, price_file, monkeypatch):
    monkeypatch.setenv("SUPERAGENT_API_KEY", "test-secret")
    budget = BudgetManager(price_file, limit_rmb=Decimal("0.01"))
    logger = ExperimentLogger(tmp_path / "events.jsonl")

    def make(transport, **kwargs):
        return ChatCompletionClient("Qwen-fixture", budget, logger, base_url="https://example.invalid/v2",
                                    transport=transport, **kwargs)
    return make, budget, logger


def test_usage_is_booked_and_secrets_are_not_logged(make_client):
    make, budget, logger = make_client
    transport = fake_provider(["answer"])
    reply = make(transport).complete("system text", "private prompt", max_output_tokens=100)
    assert reply.text == "answer" and reply.input_tokens == 100
    assert budget.spent_rmb == Decimal("0.0002")
    assert transport.sent[0]["messages"][0] == {"role": "system", "content": "system text"}
    log = logger.path.read_text(encoding="utf-8")
    assert "llm_call_started" in log and "llm_call_usage" in log
    assert "test-secret" not in log and "private prompt" not in log


def test_endpoint_url(make_client):
    make, _, _ = make_client
    requests = []

    def transport(request, timeout):
        requests.append(request)
        return fake_provider(["ok"])(request, timeout)
    make(transport).complete("s", "p", max_output_tokens=10)
    assert requests[0].full_url == "https://example.invalid/v2/chat/completions"


def test_unknown_usage_is_booked_at_worst_case_then_blocks(make_client):
    make, budget, logger = make_client
    calls = []

    def transport(request, timeout):
        calls.append(1)
        return io.BytesIO(json.dumps({"choices": [{"message": {"content": "x"}}]}).encode())
    client = make(transport)
    for _ in range(MAX_UNRESOLVED_CALLS - 1):
        with pytest.raises(LLMTransientError):
            client.complete("s", "p", max_output_tokens=10)
    with pytest.raises(LLMCallError, match="blocked"):
        client.complete("s", "p", max_output_tokens=10)
    with pytest.raises(LLMCallError, match="blocked"):
        client.complete("s", "p", max_output_tokens=10)
    assert len(calls) == MAX_UNRESOLVED_CALLS
    bound = input_token_upper_bound("s", "p")
    assert [(r.input_tokens, r.output_tokens) for r in budget.records] == [(bound, 10)] * MAX_UNRESOLVED_CALLS
    log = logger.path.read_text(encoding="utf-8")
    assert "llm_call_unresolved" in log and "upper_bound_estimate" in log


def test_timeout_is_retryable_and_budget_refuses_before_sending(make_client):
    make, budget, _ = make_client
    replies = iter([TimeoutError("slow"), None])

    def flaky(request, timeout):
        error = next(replies)
        if error:
            raise error
        return fake_provider(["ok"])(request, timeout)
    client = make(flaky)
    with pytest.raises(LLMTransientError):
        client.complete("s", "p", max_output_tokens=10)
    assert client.complete("s", "p", max_output_tokens=10).text == "ok"
    assert len(budget.records) == 2
    sent = []
    big = make(lambda r, t: sent.append(1))
    with pytest.raises(LLMBudgetExhausted):
        big.complete("s", "x" * 20_000, max_output_tokens=10)  # worst case > 0.01 RMB
    assert not sent


def test_call_limit_and_empty_reply(make_client):
    make, budget, _ = make_client
    client = make(fake_provider([""]), max_calls=1)
    assert client.complete("s", "p", max_output_tokens=10).text == ""  # booked, planner will reject it
    assert len(budget.records) == 1
    with pytest.raises(LLMBudgetExhausted, match="limit"):
        client.complete("s", "p", max_output_tokens=10)


def test_input_bound_is_at_least_the_byte_count():
    assert input_token_upper_bound("abc", "数据") >= 3 + 6


def test_streamed_reply_is_assembled_with_usage():
    from agent.llm_client import assemble_stream

    def event(**chunk):
        return "data: " + json.dumps(chunk)
    lines = [event(model="DeepSeek-V4-Pro", choices=[{"delta": {"role": "assistant", "reasoning_content": "think"}}]),
             "", ": keep-alive",
             event(choices=[{"delta": {"content": "hel"}}]),
             event(choices=[{"delta": {"content": "lo"}, "finish_reason": "stop"}]),
             event(choices=[], usage={"prompt_tokens": 9, "completion_tokens": 4}),
             b"data: [DONE]"]
    payload = assemble_stream(lines)
    assert payload["model"] == "DeepSeek-V4-Pro" and payload["usage"]["completion_tokens"] == 4
    assert payload["choices"][0] == {"message": {"content": "hello", "reasoning_content": "think"},
                                     "finish_reason": "stop"}
    with pytest.raises(ValueError, match="DONE"):
        assemble_stream(lines[:-1])
    with pytest.raises(TimeoutError):
        assemble_stream(lines, deadline=0.0)


def test_requests_ask_for_a_stream_with_usage(make_client):
    make, budget, logger = make_client
    transport = fake_provider(["ok"])
    make(transport).complete("s", "p", max_output_tokens=10)
    assert transport.sent[0]["stream"] is True and transport.sent[0]["stream_options"] == {"include_usage": True}

