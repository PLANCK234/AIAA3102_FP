"""Planner-written feature code: static rules, isolated dry run, statistics, training and prediction."""

import pandas as pd
import pytest

from runtime.feature_code import FeatureCodeError, apply_feature_code, dry_run, validate_source
from runtime.schemas import ExperimentConfig
from tools.data_loading import load_development_data, load_test_split
from tools.feature_engineering import check_feature_code
from tools.training import load_classifier, predict_split, refit_on_development_data, run_experiment

GOOD = """
def transform(df):
    df = df.copy()
    df["x_positive"] = (df["x"] > 0).astype(int)
    df["sign_and_color"] = df["x_positive"].astype(str) + "_" + df["color"].astype(str)
    return df
"""
ROW_DEPENDENT = """
def transform(df):
    df = df.copy()
    df["centered"] = df["x"] - df["x"].mean()
    return df
"""


@pytest.mark.parametrize("source", [
    "import os\ndef transform(df):\n    return df",
    "def transform(df):\n    return df.__class__",
    "def transform(df):\n    open('x')\n    return df",
    "def transform(df):\n    df.to_csv('x.csv')\n    return df",
    "def transform(df):\n    return pd.read_csv('x.csv')",
    "def transform(df):\n    return df.query('x > 0')",
    "def transform(df):\n    return '{0.__class__}'.format(df)",
    "def helper(df):\n    return df",
    "print('hi')\ndef transform(df):\n    return df",
])
def test_static_rules_reject_unsafe_or_malformed_code(source):
    with pytest.raises(FeatureCodeError):
        validate_source(source)


def test_good_code_runs_and_keeps_rows():
    frame = pd.DataFrame({"x": [-1.0, 2.0, 3.0], "color": ["red", None, "blue"]})
    output = apply_feature_code(GOOD, frame)
    assert list(output["x_positive"]) == [0, 1, 1] and len(output) == 3


def test_dry_run_rejects_row_dependent_code_and_timeouts():
    frame = pd.DataFrame({"x": range(40), "color": ["a"] * 40})
    assert dry_run(GOOD, frame)["ok"]
    assert "row-independent" in dry_run(ROW_DEPENDENT, frame)["error"]
    slow = "def transform(df):\n    while True:\n        pass\n"
    assert "did not finish" in dry_run(slow, frame, timeout_seconds=5)["error"]


def test_check_reports_statistics_and_training_uses_the_code(tabular_task, tmp_path):
    data = load_development_data(tabular_task)
    report = check_feature_code(GOOD, data, "tabular")
    assert report["ok"], report
    new = {c["name"]: c for c in report["new_columns"]}
    assert new["sign_and_color"]["mutual_information"] > 0.3  # the label is exactly this interaction
    assert not check_feature_code(ROW_DEPENDENT, data, "tabular")["ok"]

    config = ExperimentConfig("logistic_regression", feature_code=GOOD)
    result = run_experiment(tabular_task, config, data, tmp_path / "lr", 1)
    assert result.validation_metrics["accuracy"] >= 0.9  # a linear model can now solve the XOR
    assert (tmp_path / "lr" / "feature_code.py").exists()
    diagnostics = result.diagnostics
    expected = {"fit", "recall_per_class", "confusion_matrix", "permutation_importance", "weakest_slices"}
    assert expected <= set(diagnostics)

    refit = refit_on_development_data(tabular_task, config, result, data, {1: (config, result)})
    assert refit.feature_code == GOOD
    _, metrics = predict_split(refit, load_test_split(tabular_task))  # raw test rows go through the same code
    assert metrics["accuracy"] >= 0.9
    assert load_classifier(result.model_path).feature_code == GOOD


def test_text_feature_code_must_return_strings(text_pair_task, tmp_path):
    data = load_development_data(text_pair_task)
    numeric = "def transform(df):\n    df = df.copy()\n    df['n'] = df['first'].str.len()\n    return df\n"
    assert "string" in check_feature_code(numeric, data, "text")["error"]
    lower = "def transform(df):\n    return df.apply(lambda column: column.str.lower())\n"
    assert check_feature_code(lower, data, "text")["ok"]
    result = run_experiment(text_pair_task, ExperimentConfig("tfidf_logistic_regression", {"min_df": 1},
                                                             feature_code=lower), data, tmp_path / "t", 1)
    assert "confident_mistakes" in result.diagnostics


def test_unique_string_ids_do_not_look_predictive():
    import numpy as np

    from tools.feature_engineering import _column_statistics

    rng = np.random.default_rng(42)
    frame = pd.DataFrame({"id": [f"row_{i}" for i in range(200)],
                          "signal": ["a", "b"] * 100})
    report = _column_statistics(frame, rng.integers(0, 2, 200), list(frame), "tabular")
    rows = {row["name"]: row for row in report}
    assert rows["id"]["mutual_information"] is None
    assert rows["id"]["sample_singleton_fraction"] == 1.0
    assert "random labels" in rows["id"]["mutual_information_note"]
    assert rows["signal"]["mutual_information"] is not None


def test_raw_text_mutual_information_is_not_reported():
    import numpy as np

    from tools.feature_engineering import _column_statistics

    frame = pd.DataFrame({"text": ["short text", "another text"] * 20})
    report = _column_statistics(frame, np.array([0, 1] * 20), ["text"], "text")
    assert report[0]["mutual_information"] is None
