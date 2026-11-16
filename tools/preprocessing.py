"""Tabular preprocessing. Every transformer is fitted on training rows only,
inside the saved pipeline, so prediction applies exactly the same steps."""

from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import FunctionTransformer, OneHotEncoder, OrdinalEncoder, StandardScaler

MAX_NATIVE_CATEGORIES = 250  # HistGradientBoosting limit is 255 bins


def split_columns(features: pd.DataFrame) -> tuple[list[str], list[str]]:
    numeric = [c for c in features.columns if pd.api.types.is_numeric_dtype(features[c])]
    categorical = [c for c in features.columns if c not in numeric]
    return numeric, categorical


def _as_strings(frame):
    """Categoricals become strings; missing values become an explicit 'missing' category."""
    frame = pd.DataFrame(frame)
    return frame.astype(object).where(frame.notna(), "__missing__").astype(str)


def _to_float(frame):
    return pd.DataFrame(frame).apply(pd.to_numeric, errors="coerce").replace([np.inf, -np.inf], np.nan)


def one_hot_preprocessor(features: pd.DataFrame, *, scale_numeric: bool) -> ColumnTransformer:
    """Numerics: median imputation (+ optional scaling). Categoricals: one-hot."""
    numeric, categorical = split_columns(features)
    numeric_steps = [FunctionTransformer(_to_float, feature_names_out="one-to-one"),
                     SimpleImputer(strategy="median", keep_empty_features=True)]
    if scale_numeric:
        numeric_steps.append(StandardScaler())
    return ColumnTransformer([
        ("numeric", make_pipeline(*numeric_steps), numeric),
        ("categorical", make_pipeline(FunctionTransformer(_as_strings, feature_names_out="one-to-one"),
                                      OneHotEncoder(handle_unknown="ignore", min_frequency=3)), categorical),
    ], sparse_threshold=0.3)


def ordinal_preprocessor(features: pd.DataFrame) -> tuple[ColumnTransformer, list[bool]]:
    """For gradient boosting: categoricals become integer codes and are flagged as
    categorical so the booster can split on them natively. Missing numerics stay NaN."""
    numeric, categorical = split_columns(features)
    low_cardinality = [c for c in categorical if features[c].nunique() <= MAX_NATIVE_CATEGORIES]
    high_cardinality = [c for c in categorical if c not in low_cardinality]
    transformer = ColumnTransformer([
        ("numeric", FunctionTransformer(_to_float, feature_names_out="one-to-one"), numeric),
        ("categorical", make_pipeline(
            FunctionTransformer(_as_strings, feature_names_out="one-to-one"),
            OrdinalEncoder(handle_unknown="use_encoded_value", unknown_value=np.nan,
                           encoded_missing_value=np.nan)), low_cardinality + high_cardinality),
    ], sparse_threshold=0)
    is_categorical = [False] * len(numeric) + [True] * len(low_cardinality) + [False] * len(high_cardinality)
    return transformer, is_categorical
