"""Tabular classification baselines."""

from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline

from tools.preprocessing import tabular_preprocessor

ALGORITHMS = ("logistic_regression", "random_forest")


def build_model(algorithm, schema, seed, params):
    if algorithm == "logistic_regression":
        estimator = LogisticRegression(**{"max_iter": 1000, **params, "random_state": seed})
    elif algorithm == "random_forest":
        estimator = RandomForestClassifier(
            **{"n_estimators": 150, "n_jobs": 1, **params, "random_state": seed}
        )
    else:
        raise ValueError(f"Unknown tabular algorithm {algorithm!r}. Expected {ALGORITHMS}.")
    return make_pipeline(
        tabular_preprocessor(schema, scale=algorithm == "logistic_regression"), estimator
    )
