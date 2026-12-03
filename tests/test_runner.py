"""End-to-end runs: rule-based and (simulated) LLM planner, test isolation, audit log."""

import json
from dataclasses import replace

import pytest

import runtime.runner as runner
from agent.llm_client import ChatCompletionClient
from agent.planner import LLMPlanner
from runtime.config import RunSettings, load_settings, load_task
from tests.conftest import fake_provider


def events(run_dir):
    return [json.loads(line) for line in (run_dir / "events.jsonl").read_text(encoding="utf-8").splitlines()]


def test_rule_based_run_writes_all_artifacts(tabular_task, settings):
    outcome = runner.run_task(tabular_task, replace(settings, evaluate_test=True))
    names = [e["event"] for e in events(outcome.run_dir)]
    assert names[0] == "run_started" and names[-1] == "run_completed"
    assert names.count("experiment_result") == 3
    assert names.index("model_selected") < names.index("test_evaluation")
    for file in ("final_model.joblib", "test_predictions.csv", "summary.json", "report.md"):
        assert (outcome.run_dir / file).exists(), file
    assert outcome.test_metrics["accuracy"] > 0.6
    assert "Test accuracy" in (outcome.run_dir / "report.md").read_text(encoding="utf-8")


def test_development_run_never_reads_the_test_split(tabular_task, settings, monkeypatch):
    def forbidden(task):
        raise AssertionError("test split was read")
    monkeypatch.setattr(runner, "load_test_split", forbidden)
    tabular_task.test_path.unlink()  # a missing test file must not matter either
    outcome = runner.run_task(tabular_task, settings)
    assert outcome.test_metrics is None


def test_llm_run_with_simulated_provider(tabular_task, settings, monkeypatch):
    monkeypatch.setenv("SUPERAGENT_API_KEY", "test-secret")
    replies = [
        json.dumps({"action": "experiment", "reason": "fast baseline",
                    "experiment": {"algorithm": "hist_gradient_boosting", "parameters": {"l2_regularization": 1.0}}}),
        "I think boosting is next",  # invalid: no JSON -> rejected and retried
        json.dumps({"action": "experiment", "reason": "trees capture the interaction",
                    "experiment": {"algorithm": "hist_gradient_boosting", "parameters": {"early_stopping": False}}}),
        json.dumps({"action": "stop", "reason": "boosting is clearly best", "stop_condition": "plateau"}),
    ]
    transport = fake_provider(replies)
    settings = replace(settings, planner="llm", llm=replace(settings.llm, model="Qwen-fixture"), evaluate_test=True)

    def factory(budget, logger):
        client = ChatCompletionClient("Qwen-fixture", budget, logger, base_url="https://example.invalid/v2",
                                      transport=transport)
        return LLMPlanner(client, log=logger.log, review_samples=0)

    outcome = runner.run_task(tabular_task, settings, planner_factory=factory)
    log = events(outcome.run_dir)
    usage = [e for e in log if e["event"] == "llm_call_usage"]
    assert len(usage) == 4 and outcome.summary["llm_usage"]["cost_rmb"] == "0.0008"
    assert outcome.summary["selected"]["algorithm"] == "hist_gradient_boosting"
    assert any(e["event"] == "planner_reply_rejected" for e in log)
    second_prompt = transport.sent[1]["messages"][1]["content"]
    assert "validation_metrics" in second_prompt and "test.csv" not in second_prompt
    assert "test-secret" not in (outcome.run_dir / "events.jsonl").read_text(encoding="utf-8")


def test_deliberative_llm_run_reviews_checks_and_repairs_feature_code(tabular_task, settings, monkeypatch):
    from tests.test_feature_code import GOOD, ROW_DEPENDENT

    monkeypatch.setenv("SUPERAGENT_API_KEY", "test-secret")
    hgb = {"algorithm": "hist_gradient_boosting", "parameters": {"early_stopping": False}}
    review = json.dumps({"analysis": "No experiments yet; the label may depend on an interaction.",
                         "bottleneck": "representation",
                         "fact_check": [{"claim": "nothing has run", "evidence": "data profile"}],
                         "candidates": [{"idea": "centered x", "experiment": {**hgb, "feature_code": ROW_DEPENDENT}},
                                        {"idea": "sign x color", "experiment": {**hgb, "feature_code": GOOD}}]})
    replies = [
        review,
        json.dumps({"action": "experiment", "reason": "candidate 1",
                    "experiment": {**hgb, "feature_code": ROW_DEPENDENT}}),  # failed the check -> repaired
        json.dumps({"action": "experiment", "reason": "candidate 2 passed the check",
                    "experiment": {"algorithm": "hist_gradient_boosting", "feature_code": GOOD}}),
        json.dumps({"analysis": "Feature code solved it.", "bottleneck": "none",
                    "fact_check": [{"claim": "it worked", "evidence": "experiment 1"}],
                    "candidates": [{"idea": "stop"}]}),
        json.dumps({"action": "stop", "reason": "validation accuracy is near perfect", "stop_condition": "solved"}),
    ]
    transport = fake_provider(replies)
    settings = replace(settings, planner="llm", llm=replace(settings.llm, model="Qwen-fixture"), evaluate_test=True)

    def factory(budget, logger):
        client = ChatCompletionClient("Qwen-fixture", budget, logger, base_url="https://example.invalid/v2",
                                      transport=transport)
        return LLMPlanner(client, log=logger.log, review_samples=1)

    outcome = runner.run_task(tabular_task, settings, planner_factory=factory)
    names = [e["event"] for e in events(outcome.run_dir)]
    assert names.count("feature_code_checked") == 2 and "planner_reply_rejected" in names
    assert names.count("research_review") == 2 and names.count("research_note") == 2
    assert outcome.summary["experiments"][0]["feature_code"] == GOOD
    assert outcome.test_metrics["accuracy"] >= 0.9
    decision_prompt = transport.sent[1]["messages"][1]["content"]
    assert "Research reviews for this decision" in decision_prompt and "row-independent" in decision_prompt
    second_review = transport.sent[3]["messages"][1]["content"]
    assert "permutation_importance" in second_review and "earlier_research_notes" in second_review
    report = (outcome.run_dir / "report.md").read_text(encoding="utf-8")
    assert "Agent research notes" in report and "x_positive" in report


def test_failed_experiment_is_feedback_not_a_crash(tabular_task, settings, monkeypatch):
    real = runner.run_experiment
    calls = []

    def flaky(*args, **kwargs):
        calls.append(1)
        if len(calls) == 1:
            raise ValueError("synthetic failure")
        return real(*args, **kwargs)
    monkeypatch.setattr(runner, "run_experiment", flaky)
    outcome = runner.run_task(tabular_task, settings)
    statuses = [e["status"] for e in outcome.summary["experiments"]]
    assert statuses[0] == "failed" and "success" in statuses


def test_formal_mode_requires_the_llm_planner():
    with pytest.raises(ValueError, match="Formal"):
        RunSettings(mode="formal", planner="rules")


def test_project_configs_load():
    from pathlib import Path

    root = Path(__file__).resolve().parents[1]
    settings = load_settings(root / "configs" / "settings.yaml")
    assert settings.budget_rmb <= 20 and settings.price_file.is_file()
    for name in ("coupon", "headlines"):
        task = load_task(root / "examples" / name / "task.yaml")
        assert task.test_path is not None and task.train_path.exists()
    flowers = load_task(root / "examples" / "flowers102" / "task.yaml")  # data is downloaded on demand
    assert flowers.modality == "image" and flowers.test_path is not None
