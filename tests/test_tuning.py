"""In-experiment hyperparameter search (Optuna, cross-validation on the train split only)."""

import json
from pathlib import Path

import pytest

from agent.planner import DecisionError, parse_decision
from runtime.schemas import ExperimentConfig, ExperimentResult, PlanningContext, TaskSpec, validate_search
from tools.algorithm_catalog import catalog_for_task, parameter_specs, supports_search
from tools.data_loading import load_development_data
from tools.training import load_classifier, refit_on_development_data, run_experiment

SEARCH = {"parameters": {"learning_rate": {"low": 0.02, "high": 0.3, "log": True},
                         "max_leaf_nodes": {"low": 4, "high": 32},
                         "class_weight": {"choices": ["none", "balanced"]}},
          "trials": 6, "folds": 3, "max_minutes": 2}


@pytest.mark.parametrize("search, message", [
    ({"parameters": {}}, "at least one"),
    ({"parameters": {"depth": {"low": 1, "high": 2}}}, "unknown parameter"),
    ({"parameters": {"learning_rate": {"low": 0.001, "high": 0.3}}}, "within"),
    ({"parameters": {"learning_rate": {"low": 0.3, "high": 0.1}}}, "below high"),
    ({"parameters": {"l2_regularization": {"low": 0.0, "high": 1.0, "log": True}}}, "low > 0"),
    ({"parameters": {"class_weight": {"choices": ["none"]}}}, "at least two"),
    ({"parameters": {"max_leaf_nodes": {"low": 4.5, "high": 9}}}, "integer"),
    ({"parameters": {"max_leaf_nodes": {"low": 4, "high": 9}}, "trials": 500}, "trials"),
    ({"parameters": {"max_leaf_nodes": {"low": 4, "high": 9}}, "budget": 3}, "Unexpected"),
])
def test_search_spaces_are_validated_against_the_catalog(search, message):
    with pytest.raises(ValueError, match=message):
        validate_search(parameter_specs("hist_gradient_boosting"), search)


def test_defaults_are_filled_in():
    space = {"parameters": {"l2_regularization": {"low": 0.01, "high": 10}}}
    cleaned = validate_search(parameter_specs("hist_gradient_boosting"), space)
    assert cleaned["trials"] == 30 and cleaned["folds"] == 3 and cleaned["max_minutes"] == 10
    assert cleaned["parameters"]["l2_regularization"] == {"low": 0.01, "high": 10.0, "log": False}


def test_only_classic_models_support_search():
    assert supports_search("hist_gradient_boosting") and supports_search("random_forest")
    assert not supports_search("transformer_finetune") and not supports_search("soft_voting_ensemble")
    assert not supports_search("pretrained_resnet")


def _context(catalog):
    task = TaskSpec("tabular", "binary", "accuracy", "label", Path("a.csv"), Path("b.csv"))
    return PlanningContext(task, {}, catalog, (), 5, 600.0, None, {"gpu": False})


def test_planner_accepts_a_search_and_rejects_it_where_unsupported():
    context = _context(catalog_for_task("tabular", "binary", {}, False))
    reply = {"action": "experiment", "reason": "tune",
             "experiment": {"algorithm": "hist_gradient_boosting", "parameters": {}, "search": SEARCH}}
    decision = parse_decision(json.dumps(reply), context)
    assert decision.experiment.search["trials"] == 6
    ran = (decision.experiment, ExperimentResult("success", {"accuracy": 0.5}, Path("m.joblib"), 1.0, experiment_id=1))
    later = PlanningContext(context.task, {}, context.algorithm_catalog, (ran,), 4, 600.0, None, {"gpu": False})
    with pytest.raises(DecisionError, match="Identical"):
        parse_decision(json.dumps(reply), later)
    del reply["experiment"]["search"]  # the same model without a search is a different experiment
    assert parse_decision(json.dumps(reply), later).experiment.search is None

    text_context = PlanningContext(TaskSpec("text", "binary", "accuracy", "label", Path("a.csv"), Path("b.csv")),
                                   {}, catalog_for_task("text", "binary", {}, True), (), 5, 600.0, None, {})
    reply = {"action": "experiment", "reason": "tune",
             "experiment": {"algorithm": "transformer_finetune", "parameters": {},
                            "search": {"parameters": {"epochs": {"low": 1, "high": 3}}}}}
    with pytest.raises(DecisionError, match="does not support search"):
        parse_decision(json.dumps(reply), text_context)


def test_search_runs_on_train_only_and_the_refit_keeps_the_best_parameters(tabular_task, tmp_path):
    data = load_development_data(tabular_task)
    config = ExperimentConfig("hist_gradient_boosting", {"max_iter": 60, "early_stopping": False}, search=SEARCH)
    result = run_experiment(tabular_task, config, data, tmp_path / "e1", 1)
    assert result.status == "success"
    report = result.diagnostics["search"]
    assert 1 <= report["trials_completed"] <= 6 and report["folds"] == 3
    assert report["best_cv_accuracy"] >= report["cv_accuracy_of_fixed_parameters"]
    assert set(report["best_parameters"]) == {"learning_rate", "max_leaf_nodes", "class_weight"}
    classifier = load_classifier(result.model_path)
    for name, value in report["best_parameters"].items():
        assert classifier.parameters[name] == value
    assert classifier.parameters["max_iter"] == 60  # fixed parameters stay fixed
    assert "searched" in result.notes

    refit = refit_on_development_data(tabular_task, config, result, data, {1: (config, result)})
    assert refit.parameters == classifier.parameters and refit.training_summary["refit"]


def test_search_never_reads_the_validation_split(tabular_task, tmp_path, monkeypatch):
    data = load_development_data(tabular_task)
    seen = []
    import tools.tuning as tuning
    original = tuning.search_parameters

    def spy(build, features, labels, *args, **kwargs):
        seen.append(len(features))
        return original(build, features, labels, *args, **kwargs)

    monkeypatch.setattr(tuning, "search_parameters", spy)
    space = {"parameters": {"l2_regularization": {"low": 0.01, "high": 10.0, "log": True}}, "trials": 4}
    config = ExperimentConfig("hist_gradient_boosting", {"max_iter": 50}, search=space)
    run_experiment(tabular_task, config, data, tmp_path / "e2", 2)
    assert seen == [len(data.train)]
