"""Shared input schema and fitted tabular preprocessing."""

from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd
from pandas.api.types import is_numeric_dtype
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler


@dataclass(frozen=True)
class InputSchema:
    modality: str
    columns: tuple[str, ...]
    numeric: tuple[str, ...] = ()

    @classmethod
    def from_training_data(cls, features, modality, feature_column):
        if modality != "tabular":
            return cls(modality, (feature_column,))
        if not len(features.columns):
            raise ValueError("No feature columns remain after removing the target and dropped columns.")
        numeric = tuple(name for name in features if is_numeric_dtype(features[name]))
        return cls(modality, tuple(features.columns), numeric)

    def transform(self, frame, image_root=None):
        missing = set(self.columns).difference(frame.columns)
        if missing:
            raise ValueError(f"Required feature columns are missing: {sorted(missing)}.")
        if self.modality == "text":
            return frame[self.columns[0]].astype("string").fillna("").to_numpy(dtype=str)
        if self.modality == "image":
            root = Path(image_root) if image_root is not None else Path.cwd()
            paths = []
            for value in frame[self.columns[0]]:
                if not isinstance(value, (str, Path)) or not str(value).strip():
                    raise ValueError(f"Missing or invalid image path in {self.columns[0]!r}.")
                paths.append(root / value)
            return paths

        cleaned = {}
        for name in self.columns:
            series = frame[name]
            if name in self.numeric:
                cleaned[name] = pd.to_numeric(series, errors="coerce").astype(float).replace(
                    [np.inf, -np.inf], np.nan
                )
            else:
                strings = series.astype("string").astype(object)
                cleaned[name] = strings.where(strings.notna(), np.nan)
        return pd.DataFrame(cleaned, index=frame.index)


def tabular_preprocessor(schema, *, scale):
    numeric = SimpleImputer(strategy="median", keep_empty_features=True)
    if scale:
        numeric = make_pipeline(numeric, StandardScaler())
    categorical = make_pipeline(
        SimpleImputer(strategy="constant", fill_value="", keep_empty_features=True),
        OneHotEncoder(handle_unknown="ignore"),
    )
    return ColumnTransformer([
        ("numeric", numeric, list(schema.numeric)),
        ("categorical", categorical, [name for name in schema.columns if name not in schema.numeric]),
    ])
