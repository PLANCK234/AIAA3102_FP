"""Common training, validation, prediction, and persistence API."""

import os
from dataclasses import dataclass
from functools import partial
from pathlib import Path
from tempfile import NamedTemporaryFile

import joblib
import numpy as np
from sklearn import metrics as sk_metrics
from sklearn.model_selection import train_test_split
from sklearn.utils.multiclass import type_of_target

from models import tabular, text
from tools.data_analyzer import feature_frame, infer_input, read_data, resolve_target
from tools.preprocessing import InputSchema

DEFAULT_ALGORITHMS = {
    "tabular": "logistic_regression",
    "text": "tfidf_svm",
    "image": "cnn_batchnorm",
}

_LABEL_METRICS = {
    "accuracy": sk_metrics.accuracy_score,
    "balanced_accuracy": sk_metrics.balanced_accuracy_score,
    "mcc": sk_metrics.matthews_corrcoef,
}
for _name, _function in (
    ("f1", sk_metrics.f1_score),
    ("precision", sk_metrics.precision_score),
    ("recall", sk_metrics.recall_score),
):
    for _average in ("macro", "micro", "weighted"):
        _LABEL_METRICS[f"{_name}_{_average}"] = partial(
            _function, average=_average, zero_division=0
        )


@dataclass
class ClassificationModel:
    schema: InputSchema
    target: str
    algorithm: str
    estimator: object

    @property
    def classes(self):
        """Class order used by the estimator for score columns."""
        return self.estimator.classes_


@dataclass
class TrainingResult:
    model: ClassificationModel
    validation_metrics: dict[str, float]
    n_train: int
    n_validation: int


def _labels(frame, target):
    series = frame[target]
    if series.isna().any():
        raise ValueError(f"Target column {target!r} contains missing labels.")
    labels = series.to_numpy()
    if type_of_target(labels) not in {"binary", "multiclass"}:
        raise ValueError(f"Target column {target!r} must contain discrete class labels.")
    return labels


def _build_estimator(kind, algorithm, schema, seed, params):
    if kind == "tabular":
        return tabular.build_model(algorithm, schema, seed, params)
    if kind == "text":
        return text.build_model(algorithm, seed, params)
    from models import image

    return image.build_model(algorithm, seed, params)


def train(data, *, target=None, modality=None, feature_column=None, drop_columns=(),
          image_root=None, validation_data=None, validation_image_root=None,
          validation_size=0.2, algorithm=None, params=None, seed=42,
          metrics=("accuracy", "f1_macro")):
    """Fit one candidate using an explicit or stratified validation split.

    Set validation_size=None with no validation_data to fit on all supplied rows.
    Training and validation inputs must exclude the designated test set.
    """
    frame, root, implied_target = read_data(data, image_root, labeled=True)
    target = resolve_target(frame, implied_target if target is None else target)
    labels = _labels(frame, target)
    classes = set(labels)
    if len(classes) < 2:
        raise ValueError("Training requires at least two classes.")

    train_frame = frame
    val_frame = None
    val_root = root
    if validation_data is not None:
        supplied_root = image_root if validation_image_root is None else validation_image_root
        val_frame, val_root, _ = read_data(validation_data, supplied_root, labeled=True)
    elif validation_size is not None:
        try:
            train_frame, val_frame = train_test_split(
                frame, test_size=validation_size, stratify=labels, random_state=seed
            )
        except ValueError as error:
            raise ValueError(f"Cannot make a stratified validation split: {error}") from error

    train_labels = _labels(train_frame, target)
    if set(train_labels) != classes:
        raise ValueError("The split leaves a class out of training. Supply a different split.")
    if val_frame is not None:
        val_target = resolve_target(val_frame, target)
        val_labels = _labels(val_frame, val_target)
        if not set(val_labels).issubset(classes):
            raise ValueError("Validation contains classes absent from training.")

    features = feature_frame(train_frame, target, drop_columns)
    kind, column = infer_input(features, modality, feature_column)
    schema = InputSchema.from_training_data(features, kind, column)
    algorithm = DEFAULT_ALGORITHMS[kind] if algorithm is None else algorithm
    estimator = _build_estimator(kind, algorithm, schema, seed, dict(params or {}))
    train_inputs = schema.transform(train_frame, root)
    val_inputs = schema.transform(val_frame, val_root) if val_frame is not None else None
    estimator.fit(train_inputs, train_labels)
    model = ClassificationModel(schema, target, algorithm, estimator)
    scores = _evaluate(model, val_inputs, val_labels, metrics) if val_frame is not None else {}
    return TrainingResult(model, scores, len(train_frame), 0 if val_frame is None else len(val_frame))


def predict(model, data, *, image_root=None, output="labels"):
    """Return labels, probabilities, or decision scores in input row order."""
    frame, root, _ = read_data(data, image_root)
    inputs = model.schema.transform(frame, root)
    methods = {
        "labels": "predict",
        "probabilities": "predict_proba",
        "decision": "decision_function",
    }
    if output not in methods:
        raise ValueError(f"Unknown prediction output {output!r}. Expected {list(methods)}.")
    method = getattr(model.estimator, methods[output], None)
    if method is None:
        raise ValueError(f"{output} output is unavailable for {model.algorithm}.")
    return method(inputs)


def validate(model, data, *, metrics=("accuracy", "f1_macro"), target=None, image_root=None):
    """Score a fitted model without updating it. Use the test split only after selection."""
    frame, root, _ = read_data(data, image_root, labeled=True)
    target = resolve_target(frame, model.target if target is None else target)
    return _evaluate(model, model.schema.transform(frame, root), _labels(frame, target), metrics)


def _evaluate(model, inputs, labels, requested):
    names = (requested,) if isinstance(requested, str) else tuple(requested)
    unknown = set(names).difference(_LABEL_METRICS, {"roc_auc", "log_loss"})
    if unknown:
        raise ValueError(f"Unsupported metrics: {sorted(unknown)}.")
    if not set(labels).issubset(model.classes):
        raise ValueError("Evaluation contains classes absent from training.")

    estimator = model.estimator
    predicted = estimator.predict(inputs) if set(names).intersection(_LABEL_METRICS) else None
    proba = None
    result = {}
    for name in names:
        if name in _LABEL_METRICS:
            value = _LABEL_METRICS[name](labels, predicted)
        else:
            if name == "roc_auc" and set(labels) != set(model.classes):
                raise ValueError("ROC AUC requires all trained classes in the evaluation split.")
            if hasattr(estimator, "predict_proba"):
                if proba is None:
                    proba = estimator.predict_proba(inputs)
                if name == "log_loss":
                    value = sk_metrics.log_loss(labels, proba, labels=model.classes)
                elif len(model.classes) == 2:
                    value = sk_metrics.roc_auc_score(labels, proba[:, 1])
                else:
                    value = sk_metrics.roc_auc_score(
                        labels, proba, labels=model.classes, multi_class="ovr", average="macro"
                    )
            elif name == "roc_auc" and len(model.classes) == 2:
                value = sk_metrics.roc_auc_score(labels, estimator.decision_function(inputs))
            else:
                raise ValueError(f"{name} requires probabilities unavailable for {model.algorithm}.")
        result[name] = float(value)
    return result


def save_model(model, path):
    """Atomically save the fitted classifier and preprocessing in one joblib file."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(dir=path.parent, delete=False) as file:
        temporary_path = Path(file.name)
    try:
        joblib.dump(model, temporary_path, compress=3)
        os.replace(temporary_path, path)
    finally:
        temporary_path.unlink(missing_ok=True)
    return path


def load_model(path):
    """Load a trusted artifact using the same project code and dependencies."""
    model = joblib.load(path)
    if not isinstance(model, ClassificationModel):
        raise ValueError("The file does not contain a ClassificationModel.")
    return model
