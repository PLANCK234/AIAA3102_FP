"""Per-task LLM budget: standard token prices, no cache discounts.

Cost of one call = (input_tokens * input_price + output_tokens * output_price) / 1e6,
with prices per million tokens from configs/model_prices.yaml. Prices may be given
in RMB or USD; USD prices are converted with the exchange rate in the same file,
and every cost in the logs is in RMB.
Before every call the client reserves the worst case (upper bound of input
tokens + max output tokens); after the call the actual usage is recorded.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from pathlib import Path

import yaml

from runtime.schemas import UsageRecord

RELEASE_CUTOFF = date(2026, 10, 21)  # the price table is verified for models released up to this date
MAX_BUDGET_RMB = Decimal("20")  # hard ceiling for any per-task budget


class BudgetError(RuntimeError):
    pass


@dataclass(frozen=True)
class ModelPrice:
    model: str
    input_rmb_per_million: Decimal
    output_rmb_per_million: Decimal
    release_date: date
    verified: bool  # False = estimated from secondary sources, see the price file notes
    source: str
    currency: str = "RMB"  # currency of the listed price (costs are always booked in RMB)
    listed_input_per_million: Decimal | None = None
    listed_output_per_million: Decimal | None = None


def load_price_table(path: Path) -> dict[str, ModelPrice]:
    """Read and validate every entry in the price file."""
    if not path.is_file():
        raise BudgetError(f"Price file not found: {path}")
    data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    rates = {"RMB": Decimal("1")}
    for currency, rate in (data.get("rmb_per_unit") or {}).items():
        rates[str(currency).upper()] = Decimal(str(rate))
    prices = {}
    for model, entry in (data.get("models") or {}).items():
        price = _parse_price(model, entry, rates)
        for name in [model, *(entry.get("aliases") or [])]:
            prices[str(name).casefold()] = price
    return prices


def _parse_price(model: str, entry: dict, rates: dict[str, Decimal]) -> ModelPrice:
    if not model.casefold().startswith(("qwen", "deepseek")):
        raise BudgetError(f"Only Qwen or DeepSeek models are permitted, got {model}")
    try:
        currency = str(entry.get("currency", "RMB")).upper()
        if currency not in rates:
            raise BudgetError(f"No exchange rate for {currency} (add it under rmb_per_unit)")
        listed_input = Decimal(str(entry.get("input_per_million_tokens", entry.get("input_rmb_per_million_tokens"))))
        listed_output = Decimal(str(entry.get("output_per_million_tokens", entry.get("output_rmb_per_million_tokens"))))
        price = ModelPrice(
            model=model,
            input_rmb_per_million=listed_input * rates[currency],
            output_rmb_per_million=listed_output * rates[currency],
            release_date=date.fromisoformat(str(entry["release_date"])),
            verified=bool(entry.get("verified", False)),
            source=str(entry.get("source", "")),
            currency=currency,
            listed_input_per_million=listed_input,
            listed_output_per_million=listed_output,
        )
    except BudgetError:
        raise
    except (KeyError, ValueError, TypeError, ArithmeticError) as exc:
        raise BudgetError(f"Incomplete price entry for {model}") from exc
    if price.release_date > RELEASE_CUTOFF:
        raise BudgetError(f"{model} was released after {RELEASE_CUTOFF} and is not permitted")
    if price.input_rmb_per_million < 0 or price.output_rmb_per_million < 0:
        raise BudgetError(f"Negative price for {model}")
    return price


class BudgetManager:
    """Tracks the spend of one task run. Never lets a call exceed the limit."""

    def __init__(self, price_file: Path, limit_rmb: Decimal = MAX_BUDGET_RMB):
        self.limit_rmb = Decimal(str(limit_rmb))
        if not Decimal("0") < self.limit_rmb <= MAX_BUDGET_RMB:
            raise BudgetError(f"Per-task budget must be within (0, {MAX_BUDGET_RMB}] RMB")
        self.prices = load_price_table(price_file)
        self.records: list[UsageRecord] = []
        self.largest_reservation_rmb = Decimal("0")  # worst-case cost of the most expensive call so far

    def price_for(self, model: str) -> ModelPrice:
        price = self.prices.get(model.casefold())
        if price is None:
            raise BudgetError(f"No price configured for model {model}")
        return price

    @property
    def spent_rmb(self) -> Decimal:
        return sum((r.cost_rmb for r in self.records), Decimal("0"))

    @property
    def remaining_rmb(self) -> Decimal:
        return self.limit_rmb - self.spent_rmb

    def cost(self, model: str, input_tokens: int, output_tokens: int) -> Decimal:
        price = self.price_for(model)
        return (price.input_rmb_per_million * input_tokens
                + price.output_rmb_per_million * output_tokens) / Decimal(1_000_000)

    def ensure_capacity(self, model: str, input_tokens: int, max_output_tokens: int) -> Decimal:
        """Raise unless the worst-case cost of the next call fits the remaining budget."""
        if input_tokens < 0 or max_output_tokens < 0:
            raise BudgetError("Token counts cannot be negative")
        worst_case = self.cost(model, input_tokens, max_output_tokens)
        self.largest_reservation_rmb = max(self.largest_reservation_rmb, worst_case)
        if worst_case > self.remaining_rmb:
            raise BudgetError(
                f"Next LLM call could cost up to {worst_case:.4f} RMB but only "
                f"{self.remaining_rmb:.4f} RMB remain"
            )
        return worst_case

    def wrap_up_headroom_rmb(self, soft_limit_rmb, model: str, max_output_tokens: int,
                             reserve_calls: int = 2) -> Decimal:
        """Money left before the planner must wrap up; zero or negative means wrap up now.

        Wrap-up starts at the soft limit, or earlier when the hard limit could no longer
        pay for `reserve_calls` worst-case calls (the wrap-up decision and one retry);
        otherwise the hard limit would cut the run off before the wrap-up decision."""
        typical = self.cost(model, 20_000, max_output_tokens)
        reserve = max(self.largest_reservation_rmb, typical) * reserve_calls
        return min(Decimal(str(soft_limit_rmb)) - self.spent_rmb, self.remaining_rmb - reserve)

    def record(self, model: str, input_tokens: int | None, output_tokens: int | None) -> UsageRecord:
        """Book the actual usage reported by the provider."""
        if input_tokens is None or output_tokens is None:
            raise BudgetError("Actual token usage is required; unknown usage is never booked as zero")
        if input_tokens < 0 or output_tokens < 0:
            raise BudgetError("Token counts cannot be negative")
        price = self.price_for(model)
        cost = self.cost(model, input_tokens, output_tokens)
        record = UsageRecord(model, input_tokens, output_tokens,
                             price.input_rmb_per_million, price.output_rmb_per_million, cost)
        # Book it even if it overshoots, so the audit log stays truthful; then fail.
        self.records.append(record)
        if self.spent_rmb > self.limit_rmb:
            raise BudgetError("LLM usage exceeded the task budget")
        return record
