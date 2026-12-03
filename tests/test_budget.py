from decimal import Decimal
from pathlib import Path

import pytest

from runtime.budget import BudgetError, BudgetManager


def test_reservation_and_actual_usage(price_file):
    budget = BudgetManager(price_file, limit_rmb=Decimal("0.01"))
    assert budget.ensure_capacity("Qwen-fixture", 1000, 1000) == Decimal("0.003")
    record = budget.record("Qwen-fixture", 1000, 500)
    assert record.cost_rmb == Decimal("0.002")
    assert budget.remaining_rmb == Decimal("0.008")
    with pytest.raises(BudgetError, match="usage"):
        budget.record("Qwen-fixture", None, 10)
    with pytest.raises(BudgetError, match="could cost"):
        budget.ensure_capacity("Qwen-fixture", 9000, 0)
    with pytest.raises(BudgetError, match="No price"):
        budget.ensure_capacity("DeepSeek-unknown", 1, 1)


def _price_file(tmp_path, model, release):
    path = tmp_path / f"{model}.yaml"
    path.write_text(f'models:\n  {model}:\n    release_date: "{release}"\n'
                    "    input_rmb_per_million_tokens: 1\n    output_rmb_per_million_tokens: 1\n", encoding="utf-8")
    return path


def test_budget_limit_and_permitted_models(tmp_path, price_file):
    with pytest.raises(BudgetError):
        BudgetManager(price_file, limit_rmb=Decimal("21"))
    with pytest.raises(BudgetError, match="Qwen or DeepSeek"):
        BudgetManager(_price_file(tmp_path, "GPT-x", "2026-01-01"))
    with pytest.raises(BudgetError, match="released after"):
        BudgetManager(_price_file(tmp_path, "Qwen-late", "2026-11-01"))


def test_overshoot_is_recorded_then_rejected(price_file):
    budget = BudgetManager(price_file, limit_rmb=Decimal("0.001"))
    with pytest.raises(BudgetError, match="exceeded"):
        budget.record("Qwen-fixture", 2000, 0)
    assert len(budget.records) == 1  # the audit trail keeps the real usage


def test_usd_prices_are_converted_to_rmb(tmp_path):
    path = tmp_path / "usd.yaml"
    entry = ('  DeepSeek-x:\n    release_date: "2026-01-01"\n    currency: {currency}\n'
             "    input_per_million_tokens: 1\n    output_per_million_tokens: 2\n")
    path.write_text("rmb_per_unit:\n  USD: 7\nmodels:\n" + entry.format(currency="USD"), encoding="utf-8")
    budget = BudgetManager(path)
    assert budget.record("DeepSeek-x", 1_000_000, 500_000).cost_rmb == Decimal("14")
    missing_rate = tmp_path / "eur.yaml"
    missing_rate.write_text("models:\n" + entry.format(currency="EUR"), encoding="utf-8")
    with pytest.raises(BudgetError, match="exchange rate"):
        BudgetManager(missing_rate)


def test_project_price_file_is_valid():
    budget = BudgetManager(Path(__file__).resolve().parents[1] / "configs" / "model_prices.yaml")
    assert budget.price_for("DSP").model == "DeepSeek-V4-Pro"
    assert budget.price_for("qwen3.8-27b").model == "Qwen3.8-27B"
    assert budget.price_for("DSP").input_rmb_per_million == Decimal("1.32") * Decimal("6.7192")
    assert all(price.verified for price in budget.prices.values())
