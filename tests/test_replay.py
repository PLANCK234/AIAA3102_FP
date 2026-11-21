"""Offline replay: decision states rebuilt from a run's events, flags for known mistakes."""

import json
from dataclasses import replace
from decimal import Decimal
from pathlib import Path

import runtime.runner as runner
from agent.llm_client import ChatCompletionClient
from agent.planner import LLMPlanner
from agent.prompts import LESSONS, SYSTEM_PROMPT, decision_flags
from runtime.replay import flagged_only, load_decision_states, run_replay
from runtime.schemas import ExperimentConfig, ExperimentResult, PlanningContext, TaskSpec
from tests.conftest import fake_provider

LR = {"algorithm": "hist_gradient_boosting", "parameters": {"l2_regularization": 1.0}}


def decision(experiment, reason="r"):
    return json.dumps({"action": "experiment", "reason": reason, "experiment": experiment})


def recorded_run(tabular_task, settings, monkeypatch):
    """A simulated LLM run whose second decision re-runs the first experiment with a new seed."""
    monkeypatch.setenv("SUPERAGENT_API_KEY", "test-secret")
    replies = [decision(LR), decision({**LR, "random_seed": 7}, "lucky seed?"),
               json.dumps({"action": "stop", "reason": "done", "stop_condition": "plateau"})]
    settings = replace(settings, planner="llm", llm=replace(settings.llm, model="Qwen-fixture"))

    def factory(budget, logger):
        client = ChatCompletionClient("Qwen-fixture", budget, logger, base_url="https://example.invalid/v2",
                                      transport=fake_provider(replies))
        return LLMPlanner(client, log=logger.log, review_samples=0)

    return runner.run_task(tabular_task, settings, planner_factory=factory).run_dir, settings


def test_states_are_rebuilt_from_the_event_log(tabular_task, settings, monkeypatch):
    run_dir, _ = recorded_run(tabular_task, settings, monkeypatch)
    states = load_decision_states(run_dir, max_experiments=5)
    assert [s.step for s in states] == [1, 2, 3]
    assert [len(s.context.history) for s in states] == [0, 1, 2]
    assert states[1].context.remaining_experiments == 4 and states[1].recorded_result["status"] == "success"
    assert states[1].context.history[0][0].parameters["l2_regularization"] == 1.0
    assert [s.step for s in flagged_only(states)] == [2]  # the seed re-run

    # Runs from before research notes existed: the decision events mark the steps.
    events = (run_dir / "events.jsonl").read_text(encoding="utf-8").splitlines()
    (run_dir / "events.jsonl").write_text("\n".join(e for e in events if '"research_note"' not in e),
                                          encoding="utf-8")
    assert [s.step for s in load_decision_states(run_dir)] == [1, 2, 3]


def test_replay_asks_only_the_decision_and_records_the_cost(tabular_task, settings, monkeypatch, price_file):
    run_dir, run_settings = recorded_run(tabular_task, settings, monkeypatch)
    transport = fake_provider([decision({"algorithm": "random_forest"}, "change the model instead")])
    out, rows = run_replay([run_dir], replace(run_settings, price_file=price_file), budget_rmb=Decimal("1"),
                           flagged=True, transport=transport)
    assert len(transport.sent) == 1 and "Lessons from earlier runs" in transport.sent[0]["messages"][0]["content"]
    assert rows[0]["recorded"]["flags"] == ["seed_rerun"]
    assert rows[0]["replayed"]["algorithm"] == "random_forest" and rows[0]["replayed"]["flags"] == []
    summary = json.loads((out / "replay.json").read_text(encoding="utf-8"))
    assert summary["recorded_flagged"] == 1 and summary["replayed_flagged"] == 0 and summary["cost_rmb"] != "0"


def text_context(history):
    task = TaskSpec("text", "binary", "accuracy", "label", Path("t.csv"), Path("v.csv"))
    profile = {"validation_rows": 900, "text_columns": [{"name": "a", "max_characters": 120},
                                                        {"name": "b", "max_characters": 180}]}
    results = [(c, ExperimentResult("success", {"accuracy": s}, Path(f"m{i}"), 1.0, experiment_id=i))
               for i, (c, s) in enumerate(history, 1)]
    return PlanningContext(task, profile, {}, tuple(results), 3, 600.0, None, {})


def test_flags_catch_category_streaks_and_useless_max_length():
    def tf(**p):
        return ExperimentConfig("transformer_finetune", {"model_name": "m", "learning_rate": 2e-5, **p})
    streak = [(tf(), 0.70), (tf(learning_rate=1e-5), 0.70), (tf(learning_rate=5e-6), 0.701),
              (tf(learning_rate=3e-6), 0.702)]
    context = text_context(streak)
    assert decision_flags(tf(learning_rate=4e-6), context) == ["fourth_same_category_without_gain"]
    assert decision_flags(ExperimentConfig("soft_voting_ensemble", {"members": [1, 2]}), context) == []

    lengths = text_context([(tf(max_length=256), 0.7)])
    assert decision_flags(tf(max_length=384), lengths) == ["max_length_beyond_inputs"]  # 256 tokens already fit
    assert decision_flags(tf(max_length=384), text_context([(tf(max_length=64), 0.7)])) == []


def test_lessons_are_general():
    assert "Lessons from earlier runs" in SYSTEM_PROMPT
    for name in ("coupon", "headline", "ctr"):
        assert name not in LESSONS.lower()


def test_omitted_parameters_count_as_their_defaults():
    from agent.prompts import change_type

    catalog = {"m": {"parameters": {"lr": {"type": "float", "default": 0.1}, "device": {"default": "auto"}}}}
    old = ExperimentConfig("m", {"lr": 0.2})  # logged before "device" existed
    assert change_type(ExperimentConfig("m", {"lr": 0.2, "device": "auto"}, random_seed=7), [old], catalog) == "seed"
    assert change_type(ExperimentConfig("m", {"lr": 0.2, "device": "auto"}, random_seed=7), [old]) == "training"



def test_retry_of_a_collapsed_model_is_compared_with_that_model():
    from agent.prompts import change_type

    def tf(name, lr):
        return ExperimentConfig("transformer_finetune", {"model_name": name, "learning_rate": lr})
    earlier = [tf("big", 2e-5), tf("small", 2e-5), tf("small", 1e-5)]  # "big" collapsed, then "small" ran
    assert change_type(tf("big", 1e-5), earlier) == "training"
    assert change_type(tf("other", 1e-5), earlier) == "model"
