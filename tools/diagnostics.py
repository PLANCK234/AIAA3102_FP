"""Error analysis of one experiment, fed back to the planner.

Validation accuracy alone does not tell the planner *why* a model is where it is.
These diagnostics answer the usual questions of a data scientist:
  * over- or under-fitting?           train vs. validation score on a sample
  * which classes suffer?             per-class recall, confusion matrix
  * which inputs matter?              permutation importance (tabular)
  * where does the model fail?        weakest slices of categorical columns (tabular),
                                      the most confident mistakes (text)
  * would combining models help?      score of averaging with the current best model
All numbers come from train/validation data only.
"""

from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.metrics import confusion_matrix, recall_score

from tools.data_loading import DevelopmentData
from tools.evaluation import classification_metrics, predicted_labels

SAMPLE_ROWS = 2000
MAX_IMPORTANCE_COLUMNS = 60
MAX_SLICE_UNIQUE = 50
TEXT_EXAMPLE_CHARACTERS = 160


def diagnose(classifier, data: DevelopmentData, validation_probabilities: np.ndarray, metric: str) -> dict:
    classes = classifier.classes_
    labels = data.validation.labels
    predictions = predicted_labels(validation_probabilities, classes)
    validation_score = classification_metrics(labels, validation_probabilities, classes)[metric]
    report: dict = {}
    summary = classifier.training_summary
    if summary.get("epoch_diagnostics"):
        report["optimization"] = {
            key: summary[key] for key in (
                "device", "epoch_diagnostics", "encoder_lr_scale", "freeze_encoder_epochs",
                "pair_swap_augmentation", "collapsed", "stopped_without_improvement",
            ) if key in summary
        }

    train_rows = _sample_rows(len(data.train), SAMPLE_ROWS)
    train_features = data.train.features.iloc[train_rows]
    train_probabilities = classifier.predict_proba(train_features)
    train_score = classification_metrics(data.train.labels[train_rows], train_probabilities, classes)[metric]
    report["fit"] = {f"train_{metric}_on_sample": round(train_score, 4),
                     f"validation_{metric}": round(validation_score, 4),
                     "generalization_gap": round(train_score - validation_score, 4)}

    recalls = recall_score(labels, predictions, labels=classes, average=None, zero_division=0)
    report["recall_per_class"] = {str(c): round(float(r), 4) for c, r in zip(classes, recalls, strict=True)}
    if len(classes) <= 10:
        matrix = confusion_matrix(labels, predictions, labels=classes)
        report["confusion_matrix"] = {"rows_true_columns_predicted": [str(c) for c in classes],
                                      "counts": matrix.tolist()}
    confidence = validation_probabilities.max(axis=1)
    correct = predictions == labels
    report["confidence"] = {"mean_when_correct": _mean(confidence[correct]),
                            "mean_when_wrong": _mean(confidence[~correct])}

    if classifier.modality == "tabular":
        report["permutation_importance"] = _permutation_importance(classifier, data, metric)
        report["weakest_slices"] = _weakest_slices(data.validation.features[data.input_columns], correct)
    elif classifier.modality == "text":
        report["confident_mistakes"] = _confident_mistakes(data, predictions, confidence, correct)
    return report


def ensemble_check(probabilities_a: np.ndarray, probabilities_b: np.ndarray, labels: np.ndarray,
                   classes: np.ndarray, metric: str) -> dict:
    """How different two models are, and the validation score of their average."""
    a = predicted_labels(probabilities_a, classes)
    b = predicted_labels(probabilities_b, classes)
    averaged = classification_metrics(labels, (probabilities_a + probabilities_b) / 2, classes)[metric]
    return {"prediction_disagreement": round(float((a != b).mean()), 4),
            f"validation_{metric}_of_average": round(averaged, 4)}


# --------------------------------------------------------------------------- #
def _sample_rows(total: int, size: int) -> np.ndarray:
    return np.sort(np.random.default_rng(0).permutation(total)[:size])


def _mean(values: np.ndarray) -> float | None:
    return round(float(values.mean()), 4) if len(values) else None


def _permutation_importance(classifier, data: DevelopmentData, metric: str, repeats: int = 2) -> list[dict]:
    """Drop in validation score when one model input column is shuffled (after feature code)."""
    rows = _sample_rows(len(data.validation), SAMPLE_ROWS)
    features = classifier.model_inputs(data.validation.features.iloc[rows]).reset_index(drop=True)
    labels = data.validation.labels[rows]
    classes = classifier.classes_
    estimator = classifier.estimator
    base = classification_metrics(labels, estimator.predict_proba(features), classes)[metric]
    rng = np.random.default_rng(0)
    drops = []
    for column in list(features.columns)[:MAX_IMPORTANCE_COLUMNS]:
        losses = []
        for _ in range(repeats):
            shuffled = features.copy()
            shuffled[column] = shuffled[column].to_numpy()[rng.permutation(len(shuffled))]
            losses.append(base - classification_metrics(labels, estimator.predict_proba(shuffled), classes)[metric])
        drops.append((column, float(np.mean(losses))))
    drops.sort(key=lambda item: -item[1])
    top = [{"column": c, "score_drop": round(d, 4)} for c, d in drops[:12]]
    useless = [c for c, d in drops if d <= 0]
    if useless:
        top.append({"columns_with_no_measurable_effect": useless[:20]})
    return top


def _weakest_slices(features: pd.DataFrame, correct: np.ndarray, top: int = 6) -> list[dict]:
    """Category values whose validation accuracy is furthest below the overall accuracy."""
    overall = float(correct.mean())
    minimum = max(30, int(0.02 * len(features)))
    slices = []
    for column in features.columns:
        series = features[column]
        if series.nunique(dropna=True) > MAX_SLICE_UNIQUE:
            continue
        values = series.astype(object).where(series.notna(), "<missing>").astype(str).to_numpy()
        for value in pd.unique(values):
            mask = values == value
            if mask.sum() >= minimum:
                accuracy = float(correct[mask].mean())
                slices.append({"column": str(column), "value": value[:60], "rows": int(mask.sum()),
                               "accuracy": round(accuracy, 4), "gap_to_overall": round(accuracy - overall, 4)})
    slices.sort(key=lambda s: s["gap_to_overall"])
    return slices[:top]


def _confident_mistakes(data: DevelopmentData, predictions, confidence, correct, top: int = 6) -> list[dict]:
    wrong = np.flatnonzero(~correct)
    chosen = wrong[np.argsort(-confidence[wrong])][:top]
    features = data.validation.features[data.input_columns]
    examples = []
    for row in chosen:
        texts = {c: str(features.iloc[row][c])[:TEXT_EXAMPLE_CHARACTERS] for c in data.input_columns}
        examples.append({**texts, "true": str(data.validation.labels[row]), "predicted": str(predictions[row]),
                         "confidence": round(float(confidence[row]), 3)})
    return examples
