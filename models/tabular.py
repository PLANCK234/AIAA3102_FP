"""Tabular classifiers. Each builder returns an unfitted sklearn pipeline that
takes the raw feature DataFrame and supports predict_proba."""

from __future__ import annotations

import pandas as pd
from sklearn.ensemble import ExtraTreesClassifier, HistGradientBoostingClassifier, RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.neural_network import MLPClassifier
from sklearn.pipeline import Pipeline

from tools.preprocessing import one_hot_preprocessor, ordinal_preprocessor


def _class_weight(value: str):
    return None if value == "none" else value


def build_tabular_model(algorithm: str, params: dict, seed: int, features: pd.DataFrame) -> Pipeline:
    if algorithm == "logistic_regression":
        model = LogisticRegression(C=params["C"], class_weight=_class_weight(params["class_weight"]),
                                   max_iter=3000, random_state=seed)
        return Pipeline([("preprocess", one_hot_preprocessor(features, scale_numeric=True)), ("model", model)])

    if algorithm in ("random_forest", "extra_trees"):
        forest = RandomForestClassifier if algorithm == "random_forest" else ExtraTreesClassifier
        model = forest(n_estimators=params["n_estimators"], max_depth=params["max_depth"] or None,
                       min_samples_leaf=params["min_samples_leaf"], max_features=params["max_features"],
                       class_weight=_class_weight(params["class_weight"]), n_jobs=-1, random_state=seed)
        return Pipeline([("preprocess", one_hot_preprocessor(features, scale_numeric=False)), ("model", model)])

    if algorithm == "hist_gradient_boosting":
        preprocess, categorical_mask = ordinal_preprocessor(features)
        model = HistGradientBoostingClassifier(
            learning_rate=params["learning_rate"], max_iter=params["max_iter"],
            max_leaf_nodes=params["max_leaf_nodes"], min_samples_leaf=params["min_samples_leaf"],
            l2_regularization=params["l2_regularization"], early_stopping=params["early_stopping"],
            categorical_features=categorical_mask, class_weight=_class_weight(params["class_weight"]),
            random_state=seed)
        return Pipeline([("preprocess", preprocess), ("model", model)])

    if algorithm == "mlp":
        layers = (params["hidden_units"],) * params["hidden_layers"]
        model = MLPClassifier(hidden_layer_sizes=layers, alpha=params["alpha"],
                              learning_rate_init=params["learning_rate"], max_iter=params["max_epochs"],
                              early_stopping=True, n_iter_no_change=10, random_state=seed)
        return Pipeline([("preprocess", one_hot_preprocessor(features, scale_numeric=True)), ("model", model)])

    raise ValueError(f"Unknown tabular algorithm {algorithm!r}")
