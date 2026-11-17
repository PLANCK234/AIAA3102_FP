"""Check planner-written feature code on the development data before an experiment uses it.

The report tells the planner whether the code runs, which columns it produces and how
much information each new column carries about the label (mutual information on
training rows). This lets the planner judge and repair features without spending an
experiment. Only train/validation features are used; labels only from the train split.
"""

from __future__ import annotations

from time import perf_counter

import numpy as np
import pandas as pd
from sklearn.feature_selection import mutual_info_classif

from runtime.feature_code import FeatureCodeError, apply_feature_code, dry_run, validate_source
from tools.data_loading import DevelopmentData

DRY_RUN_ROWS = 2000
STATISTICS_ROWS = 5000


def transform_features(feature_code: str | None, features: pd.DataFrame, modality: str) -> pd.DataFrame:
    """Apply the code (or nothing) and enforce what the modality's models can consume."""
    if not feature_code:
        return features
    if modality == "image":
        raise FeatureCodeError("feature_code is not supported for image tasks")
    output = apply_feature_code(feature_code, features)
    if modality == "text":
        not_text = [c for c in output.columns if not pd.api.types.is_object_dtype(output[c])]
        if not_text:
            raise FeatureCodeError(f"Text tasks need string output columns; {not_text} are not strings")
        output = output.fillna("").astype(str)
    return output


def check_feature_code(feature_code: str, data: DevelopmentData, modality: str) -> dict:
    """Return a JSON-friendly report: {"ok": bool, "error"?: str, ...statistics}."""
    started = perf_counter()
    try:
        validate_source(feature_code)
        if modality == "image":
            raise FeatureCodeError("feature_code is not supported for image tasks")
        inputs = data.input_columns
        development = pd.concat([data.train.features[inputs], data.validation.features[inputs]], ignore_index=True)
        sample = development.sample(min(DRY_RUN_ROWS, len(development)), random_state=0)
        isolated = dry_run(feature_code, sample)
        if not isolated["ok"]:
            return {"ok": False, "error": isolated["error"]}
        train_out = transform_features(feature_code, data.train.features[inputs], modality)
        validation_out = transform_features(feature_code, data.validation.features[inputs], modality)
        if list(train_out.columns) != list(validation_out.columns):
            raise FeatureCodeError("transform returns different columns for train and validation rows")
    except FeatureCodeError as error:
        return {"ok": False, "error": str(error)}

    original = set(inputs)
    new_columns = [c for c in train_out.columns if c not in original]
    report = {
        "ok": True,
        "output_columns": len(train_out.columns),
        "removed_input_columns": sorted(original - set(train_out.columns)),
        "new_columns": _column_statistics(train_out, data.train.labels, new_columns, modality),
        "seconds": round(perf_counter() - started, 1),
    }
    if modality == "tabular":
        kept = [c for c in train_out.columns if c in original]
        strongest = _column_statistics(train_out, data.train.labels, kept, modality)
        report["strongest_original_columns"] = sorted(strongest, key=lambda r: -(r.get("mutual_information") or 0))[:5]
    return report


def _column_statistics(frame: pd.DataFrame, labels: np.ndarray, columns: list[str], modality: str) -> list[dict]:
    if not columns:
        return []
    rows = np.random.default_rng(0).permutation(len(frame))[:STATISTICS_ROWS]
    sample, target = frame.iloc[rows][columns], np.asarray(labels)[rows]
    encoded, discrete = [], []
    for name in columns:
        series = sample[name]
        if pd.api.types.is_numeric_dtype(series):
            values = series.astype(float)
            encoded.append(values.fillna(values.median() if values.notna().any() else 0).to_numpy())
            discrete.append(bool(series.nunique() <= 20))
        else:
            encoded.append(pd.factorize(series.astype(str))[0].astype(float))
            discrete.append(True)
    information = mutual_info_classif(np.column_stack(encoded), target, discrete_features=discrete, random_state=0)
    statistics = []
    for name, value in zip(columns, information, strict=True):
        series = frame[name]
        row = {"name": name, "dtype": "number" if pd.api.types.is_numeric_dtype(series) else "string",
               "unique_values": int(series.nunique(dropna=True)),
               "missing_fraction": round(float(series.isna().mean()), 4),
               "mutual_information": round(float(value), 5)}
        if modality == "text" or not pd.api.types.is_numeric_dtype(series):
            row["examples"] = [str(v)[:80] for v in series.dropna().astype(str).unique()[:3]]
        statistics.append(row)
    return statistics
