"""Read classification datasets and summarize training data."""

from pathlib import Path

import pandas as pd
from pandas.api.types import is_numeric_dtype

IMAGE_SUFFIXES = {".jpg", ".jpeg", ".png", ".bmp", ".webp", ".tif", ".tiff", ".gif"}
MODALITIES = {"tabular", "text", "image"}
_TARGET_NAMES = {"label", "labels", "target", "class", "category", "y", "标签", "类别"}
_TEXT_NAMES = {"text", "sentence", "review", "content", "document", "description", "文本", "正文"}


def read_data(data, image_root=None, *, labeled=False):
    """Return a frame, the base path for image references and any implied target."""
    root = Path(image_root) if image_root is not None else None
    implied_target = None
    if isinstance(data, pd.DataFrame):
        frame = data.copy()
    elif isinstance(data, (str, Path)):
        path = Path(data)
        if path.is_dir():
            if labeled:
                implied_target = "label"
                rows = [
                    (str(file.relative_to(path)), folder.name)
                    for folder in sorted(path.iterdir())
                    if folder.is_dir() and not folder.name.startswith(".")
                    for file in sorted(folder.iterdir())
                    if file.is_file() and file.suffix.lower() in IMAGE_SUFFIXES
                    and not file.name.startswith(".")
                ]
                frame = pd.DataFrame(rows, columns=["image", "label"])
            else:
                names = [
                    file.name for file in sorted(path.iterdir())
                    if file.is_file() and file.suffix.lower() in IMAGE_SUFFIXES
                    and not file.name.startswith(".")
                ]
                frame = pd.DataFrame({"image": names})
            root = path
        elif path.suffix.lower() in {".csv", ".tsv"}:
            frame = pd.read_csv(path, sep="\t" if path.suffix.lower() == ".tsv" else ",")
            if root is None:
                root = path.parent
        else:
            raise ValueError("Expected a DataFrame, CSV/TSV, or image directory.")
    else:
        raise TypeError("Expected a DataFrame, CSV/TSV, or image directory.")

    if frame.empty:
        raise ValueError("The dataset has no rows or columns.")
    frame.columns = frame.columns.map(str)
    if not frame.columns.is_unique:
        raise ValueError("Column names must be unique.")
    return frame, root, implied_target


def resolve_target(frame, target=None):
    """Use a named target or infer one from conventional label column names."""
    if target is not None:
        name = str(target)
        if name not in frame:
            raise ValueError(f"Target column {name!r} is missing.")
        return name
    candidates = [name for name in frame if name.strip().casefold() in _TARGET_NAMES]
    if len(candidates) != 1:
        raise ValueError(f"Pass target explicitly. Detected label candidates: {candidates}.")
    return candidates[0]


def infer_input(features, modality=None, feature_column=None):
    """Infer a modality and, for text and image, a single input column."""
    if modality is not None and modality not in MODALITIES:
        raise ValueError(f"Unknown modality {modality!r}. Expected {sorted(MODALITIES)}.")
    if feature_column is not None:
        feature_column = str(feature_column)
        if feature_column not in features:
            raise ValueError(f"Feature column {feature_column!r} is missing.")
        if modality == "tabular":
            raise ValueError("Use drop_columns to select tabular features.")
        features = features[[feature_column]]

    images = []
    texts = []
    if modality != "tabular":
        for name, series in features.items():
            if is_numeric_dtype(series.dtype):
                continue
            sample = series.dropna().head(128).astype(str).str.strip()
            sample = sample[sample.ne("")]
            if sample.empty:
                continue
            image_fraction = sample.map(lambda value: Path(value).suffix.lower() in IMAGE_SUFFIXES).mean()
            if image_fraction >= 0.9:
                images.append(name)
            elif name.strip().casefold() in _TEXT_NAMES or (
                sample.str.len().median() >= 25
                and sample.str.contains(r"\s|[\u3400-\u9fff]").mean() >= 0.5
            ):
                texts.append(name)

    if modality is None:
        modality = "image" if images else "text" if texts else "tabular"
    if modality == "tabular":
        if feature_column is not None:
            raise ValueError("Pass modality='text' or 'image' to use this feature column.")
        return modality, None
    if feature_column is not None:
        return modality, feature_column
    candidates = images if modality == "image" else texts
    if len(candidates) == 1:
        return modality, candidates[0]
    if not candidates and len(features.columns) == 1:
        return modality, features.columns[0]
    raise ValueError(f"Pass feature_column for {modality} data. Detected candidates: {candidates}.")


def feature_frame(frame, target, drop_columns):
    columns = [str(name) for name in drop_columns]
    missing = set(columns).difference(frame.columns)
    if missing:
        raise ValueError(f"Columns to drop are missing: {sorted(missing)}.")
    return frame.drop(columns=[target, *[name for name in columns if name != target]])


def analyze_data(data, *, target=None, modality=None, feature_column=None,
                 drop_columns=(), image_root=None):
    """Return a JSON-friendly summary. Call with training data only."""
    frame, _, implied_target = read_data(data, image_root, labeled=True)
    target = resolve_target(frame, implied_target if target is None else target)
    features = feature_frame(frame, target, drop_columns)
    kind, column = infer_input(features, modality, feature_column)
    counts = frame[target].value_counts(dropna=True)
    counts = counts[counts > 0]
    return {
        "modality": kind,
        "target": target,
        "feature_column": column,
        "n_samples": len(frame),
        "n_features": features.shape[1],
        "dtypes": {name: str(dtype) for name, dtype in frame.dtypes.items()},
        "missing_values": {name: int(count) for name, count in frame.isna().sum().items()},
        "class_distribution": [
            {"label": label.item() if hasattr(label, "item") else label, "count": int(count)}
            for label, count in counts.items()
        ],
    }
