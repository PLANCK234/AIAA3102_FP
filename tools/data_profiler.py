"""Summarize the training split so the planner can reason about the data.

The profile is computed from training rows only. Besides statistics it contains a
few example rows (feature values only, no labels) so the planner can see value
formats when it writes feature code. It never contains validation or test rows.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from tools.data_loading import DevelopmentData

MAX_DETAILED_COLUMNS = 40
EXAMPLE_ROWS = 4
EXAMPLE_CHARACTERS = 200


def profile_data(data: DevelopmentData, modality: str) -> dict:
    train = data.train
    labels = pd.Series(train.labels)
    counts = labels.value_counts()
    profile = {
        "modality": modality,
        "train_rows": len(train),
        "validation_rows": len(data.validation),
        "input_columns": len(data.input_columns),
        "class_count": int(counts.size),
        "class_distribution": {str(k): int(v) for k, v in counts.head(50).items()},
        "majority_class_fraction": round(float(counts.iloc[0] / counts.sum()), 4),
        "imbalance_ratio": round(float(counts.iloc[0] / counts.iloc[-1]), 2),
    }
    features = train.features[data.input_columns]
    if modality == "tabular":
        profile["columns"] = _tabular_columns(features)
        numeric = sum(pd.api.types.is_numeric_dtype(features[c]) for c in features)
        profile["numeric_columns"] = int(numeric)
        profile["categorical_columns"] = int(len(features.columns) - numeric)
        profile["missing_cell_fraction"] = round(float(features.isna().mean().mean()), 4)
        profile["example_rows"] = _examples(features)
    elif modality == "text":
        profile["text_columns"] = [_text_column(name, features[name]) for name in features]
        profile["example_rows"] = _examples(features)
    else:
        profile["images"] = _image_summary(features[data.input_columns[0]])
    return profile


def _tabular_columns(features: pd.DataFrame) -> list[dict]:
    rows = []
    for name in list(features.columns)[:MAX_DETAILED_COLUMNS]:
        series = features[name]
        row = {"name": str(name), "missing_fraction": round(float(series.isna().mean()), 4),
               "unique_values": int(series.nunique(dropna=True))}
        if pd.api.types.is_numeric_dtype(series):
            row["kind"] = "numeric"
            row["mean"] = _round(series.mean())
            row["std"] = _round(series.std())
            row["min"] = _round(series.min())
            row["max"] = _round(series.max())
        else:
            row["kind"] = "categorical"
            row["top_values"] = [str(v) for v in series.value_counts().head(3).index]
            if series.nunique(dropna=True) <= 30:
                row["all_values"] = sorted(str(v) for v in series.dropna().unique())
        rows.append(row)
    if len(features.columns) > MAX_DETAILED_COLUMNS:
        rows.append({"note": f"{len(features.columns) - MAX_DETAILED_COLUMNS} more columns not shown"})
    return rows


def _examples(features: pd.DataFrame) -> list[dict]:
    sample = features.sample(min(EXAMPLE_ROWS, len(features)), random_state=0)
    return [{str(k): (None if pd.isna(v) else (str(v)[:EXAMPLE_CHARACTERS] if isinstance(v, str) else _plain(v)))
             for k, v in row.items()} for _, row in sample.iterrows()]


def _plain(value):
    return value.item() if hasattr(value, "item") else value


def _text_column(name: str, series: pd.Series) -> dict:
    text = series.fillna("").astype(str)
    words = text.str.split().str.len()
    return {
        "name": str(name),
        "mean_characters": _round(text.str.len().mean()),
        "max_characters": int(text.str.len().max()),
        "mean_words": _round(words.mean()),
        "non_ascii_fraction": _round(text.map(lambda s: any(ord(c) > 127 for c in s)).mean()),
        "duplicate_fraction": _round(text.duplicated().mean()),
    }


def _image_summary(paths: pd.Series, sample_size: int = 32) -> dict:
    from PIL import Image

    sizes, modes = [], {}
    for path in paths.head(sample_size):
        try:
            with Image.open(Path(path)) as image:
                sizes.append(image.size)
                modes[image.mode] = modes.get(image.mode, 0) + 1
        except OSError:
            modes["unreadable"] = modes.get("unreadable", 0) + 1
    widths = [w for w, _ in sizes] or [0]
    heights = [h for _, h in sizes] or [0]
    return {"sampled": len(sizes), "median_width": int(np.median(widths)),
            "median_height": int(np.median(heights)), "color_modes": modes}


def _round(value) -> float | None:
    return None if value is None or pd.isna(value) else round(float(value), 4)
