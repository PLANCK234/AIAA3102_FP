"""Read task splits into a common in-memory form.

Supported layouts (nothing here depends on dataset names):
  * CSV / TSV with the target column inside the file
  * paired NPY arrays: features ``X.npy`` + labels ``y.npy`` (same row order)
  * image folders: ``root/<class name>/<image>`` (labeled) or ``root/<image>`` (unlabeled)
  * CSV / TSV listing image paths (relative paths resolve against the file's folder)

The test split has its own loader, ``load_test_split``, which only the
runner's final evaluation step calls.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split

from runtime.schemas import TaskSpec

IMAGE_SUFFIXES = {".jpg", ".jpeg", ".png", ".bmp", ".webp", ".tif", ".tiff", ".gif"}
IMAGE_COLUMN = "image_path"


@dataclass
class Split:
    """Input features (one row per example) and, when known, the labels."""

    features: pd.DataFrame
    labels: np.ndarray | None

    def __len__(self) -> int:
        return len(self.features)


@dataclass
class DevelopmentData:
    """Train and validation splits plus the resolved input columns."""

    train: Split
    validation: Split
    input_columns: list[str]


# --------------------------------------------------------------------------- #
# Generic readers
# --------------------------------------------------------------------------- #
def read_features(path: Path, feature_names: tuple[str, ...] | None = None,
                  target_column: str | None = None) -> tuple[pd.DataFrame, np.ndarray | None]:
    """Return (features, labels-from-file-or-None). Labels come from the target
    column of a table or from class sub-folders of an image directory."""
    path = Path(path)
    if path.is_dir():
        return _read_image_folder(path)
    suffix = path.suffix.lower()
    if suffix in (".csv", ".tsv"):
        frame = pd.read_csv(path, sep="\t" if suffix == ".tsv" else ",")
        frame.columns = frame.columns.map(str)
        _resolve_image_paths(frame, path.parent)
        labels = None
        if target_column is not None and target_column in frame.columns:
            labels = frame.pop(target_column).to_numpy()
        return frame, labels
    if suffix == ".npy":
        # Object arrays need pickle support; only load trusted local task files.
        array = np.load(path, allow_pickle=True)
        if array.ndim == 1:
            array = array.reshape(-1, 1)
        if array.ndim != 2:
            raise ValueError(f"Expected a 2-D feature array in {path.name}, got shape {array.shape}")
        if feature_names is not None and len(feature_names) != array.shape[1]:
            raise ValueError("feature_names length does not match the NPY columns")
        names = list(feature_names) if feature_names else [f"feature_{i}" for i in range(array.shape[1])]
        frame = pd.DataFrame(array, columns=names)
        return _convert_numeric_columns(frame), None
    raise ValueError(f"Unsupported data file {path.name}; use CSV, TSV, NPY or an image folder")


def read_labels(path: Path) -> np.ndarray:
    labels = np.load(path, allow_pickle=False)
    if labels.ndim == 2 and labels.shape[1] == 1:
        labels = labels.ravel()
    if labels.ndim != 1:
        raise ValueError("Label arrays must be one-dimensional")
    return labels


def _read_image_folder(root: Path) -> tuple[pd.DataFrame, np.ndarray | None]:
    class_dirs = sorted(d for d in root.iterdir() if d.is_dir() and not d.name.startswith("."))
    if class_dirs:
        rows = [(str(f.resolve()), d.name) for d in class_dirs for f in sorted(d.iterdir()) if _is_image(f)]
        if not rows:
            raise ValueError(f"No images found under {root}")
        paths, labels = zip(*rows, strict=True)
        return pd.DataFrame({IMAGE_COLUMN: list(paths)}), np.asarray(labels)
    files = [str(f.resolve()) for f in sorted(root.iterdir()) if _is_image(f)]
    if not files:
        raise ValueError(f"No images found in {root}")
    return pd.DataFrame({IMAGE_COLUMN: files}), None


def _is_image(path: Path) -> bool:
    return path.is_file() and path.suffix.lower() in IMAGE_SUFFIXES and not path.name.startswith(".")


def _resolve_image_paths(frame: pd.DataFrame, base: Path) -> None:
    """Turn relative image paths listed in a table into absolute paths."""
    for column in frame.columns:
        if frame[column].dtype != object:
            continue
        sample = frame[column].dropna().astype(str).head(64)
        if len(sample) and sample.map(lambda v: Path(v).suffix.lower() in IMAGE_SUFFIXES).mean() >= 0.9:
            frame[column] = frame[column].map(
                lambda v: v if pd.isna(v) or Path(str(v)).is_absolute() else str((base / str(v)).resolve()))


def _convert_numeric_columns(frame: pd.DataFrame) -> pd.DataFrame:
    """Object columns that hold only numbers become numeric columns."""
    for name in frame.columns:
        converted = pd.to_numeric(frame[name], errors="coerce")
        if converted.notna().sum() == frame[name].notna().sum():
            frame[name] = converted
        else:
            frame[name] = frame[name].astype(object)
    return frame


# --------------------------------------------------------------------------- #
# Task-level loaders
# --------------------------------------------------------------------------- #
def _load_labeled(task: TaskSpec, features_path: Path, labels_path: Path | None) -> Split:
    features, labels = read_features(features_path, task.feature_names, task.target_column)
    if labels_path is not None:
        labels = read_labels(labels_path)
    if labels is None:
        raise ValueError(f"No labels for {features_path.name}: target column "
                         f"{task.target_column!r} missing and no labels file given")
    if len(labels) != len(features):
        raise ValueError(f"{features_path.name}: {len(features)} rows but {len(labels)} labels")
    if pd.isna(pd.Series(labels)).any():
        raise ValueError(f"{features_path.name} has missing labels")
    return Split(features.reset_index(drop=True), labels)


def resolve_input_columns(task: TaskSpec, features: pd.DataFrame) -> list[str]:
    if task.input_columns:
        missing = set(task.input_columns) - set(features.columns)
        if missing:
            raise ValueError(f"input_columns not found in the data: {sorted(missing)}")
        return list(task.input_columns)
    columns = list(features.columns)
    if task.modality == "image":
        image_columns = [c for c in columns if c == IMAGE_COLUMN or _looks_like_image_column(features[c])]
        if len(image_columns) != 1:
            raise ValueError(f"Image task needs exactly one image path column; found {image_columns}. "
                             "Set input_columns in the task file.")
        return image_columns
    if task.modality == "text":
        text_columns = [c for c in columns if not pd.api.types.is_numeric_dtype(features[c])]
        if not text_columns:
            raise ValueError("Text task has no string columns")
        return text_columns
    return columns


def _looks_like_image_column(series: pd.Series) -> bool:
    sample = series.dropna().astype(str).head(64)
    return bool(len(sample)) and sample.map(lambda v: Path(v).suffix.lower() in IMAGE_SUFFIXES).mean() >= 0.9


def load_development_data(task: TaskSpec) -> DevelopmentData:
    """Train + validation only. Uses the given validation file or a stratified split."""
    train = _load_labeled(task, task.train_path, task.train_labels_path)
    if task.validation_path is not None:
        validation = _load_labeled(task, task.validation_path, task.validation_labels_path)
    else:
        indices = np.arange(len(train))
        train_idx, val_idx = train_test_split(indices, test_size=task.validation_fraction,
                                              random_state=task.validation_seed, stratify=train.labels)
        validation = Split(train.features.iloc[val_idx].reset_index(drop=True), train.labels[val_idx])
        train = Split(train.features.iloc[train_idx].reset_index(drop=True), train.labels[train_idx])
    columns = resolve_input_columns(task, train.features)
    missing = set(columns) - set(validation.features.columns)
    if missing:
        raise ValueError(f"Validation data lacks input columns {sorted(missing)}")
    _check_classes(task, train.labels, validation.labels)
    return DevelopmentData(train, validation, columns)


def _check_classes(task: TaskSpec, train_labels: np.ndarray, validation_labels: np.ndarray) -> None:
    classes = set(pd.unique(train_labels))
    if len(classes) < 2:
        raise ValueError("Training data needs at least two classes")
    if task.task_type == "binary" and len(classes) != 2:
        raise ValueError(f"Binary task but training data has {len(classes)} classes")
    unseen = set(pd.unique(validation_labels)) - classes
    if unseen:
        raise ValueError(f"Validation has classes missing from training: {sorted(map(str, unseen))[:5]}")


def load_test_split(task: TaskSpec) -> Split:
    """Final evaluation only. Labels are optional (an unlabeled test set gives predictions only)."""
    if task.test_path is None:
        raise ValueError("The task has no test_path")
    features, labels = read_features(task.test_path, task.feature_names, task.target_column)
    if task.test_labels_path is not None:
        labels = read_labels(task.test_labels_path)
    if labels is not None and len(labels) != len(features):
        raise ValueError("Test features and labels have different lengths")
    return Split(features.reset_index(drop=True), labels)


def load_prediction_input(path: Path, feature_names: tuple[str, ...] | None,
                          target_column: str | None) -> Split:
    """For the CLI predict command: any supported file, labels used only if present."""
    features, labels = read_features(path, feature_names, target_column)
    return Split(features.reset_index(drop=True), labels)
