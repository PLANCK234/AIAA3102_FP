"""Classification metrics computed from predicted probabilities."""

from __future__ import annotations

import numpy as np
from sklearn.metrics import accuracy_score, balanced_accuracy_score, f1_score


def predicted_labels(probabilities: np.ndarray, classes: np.ndarray) -> np.ndarray:
    return np.asarray(classes)[np.asarray(probabilities).argmax(axis=1)]


def classification_metrics(labels, probabilities: np.ndarray, classes: np.ndarray) -> dict[str, float]:
    predictions = predicted_labels(probabilities, classes)
    return {
        "accuracy": float(accuracy_score(labels, predictions)),
        "f1_macro": float(f1_score(labels, predictions, average="macro", zero_division=0)),
        "balanced_accuracy": float(balanced_accuracy_score(labels, predictions)),
    }


def metric_scorer(metric: str):
    """Return f(labels, probabilities, classes) -> score for one metric (higher is better)."""
    return lambda labels, probabilities, classes: classification_metrics(labels, probabilities, classes)[metric]
