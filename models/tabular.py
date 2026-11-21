"""Tabular classifiers. Each builder returns an unfitted sklearn pipeline that
takes the raw feature DataFrame and supports predict_proba."""

from __future__ import annotations

import pandas as pd
from sklearn.ensemble import ExtraTreesClassifier, HistGradientBoostingClassifier, RandomForestClassifier
from sklearn.pipeline import Pipeline

from tools.preprocessing import one_hot_preprocessor, ordinal_preprocessor


def _class_weight(value: str):
    return None if value == "none" else value


def build_tabular_model(algorithm: str, params: dict, seed: int, features: pd.DataFrame) -> Pipeline:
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

    raise ValueError(f"Unknown tabular algorithm {algorithm!r}")
