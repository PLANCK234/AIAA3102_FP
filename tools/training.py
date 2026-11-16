"""Train, validate, save, reload and predict.

The runner calls these functions; they never read the test split.
Each experiment writes into its own folder:
    model.joblib                   the fitted classifier incl. preprocessing and feature code
    validation_probabilities.npy   used later to score ensembles without retraining
"""

from __future__ import annotations

import os
from dataclasses import dataclass, field, replace
from pathlib import Path
from tempfile import NamedTemporaryFile
from time import perf_counter
from typing import Any

import joblib
import numpy as np
import pandas as pd

from models.ensemble import SoftVotingEnsemble, average_probabilities
from runtime.schemas import (
    ENSEMBLE_ALGORITHM,
    ExperimentConfig,
    ExperimentResult,
    TaskSpec,
    validate_parameters,
    validate_search,
)
from tools.algorithm_catalog import ALGORITHMS, parameter_specs, supports_search
from tools.data_loading import DevelopmentData, Split
from tools.diagnostics import diagnose
from tools.evaluation import classification_metrics, metric_scorer
from tools.feature_engineering import transform_features

MODEL_FILE = "model.joblib"
VALIDATION_PROBABILITIES_FILE = "validation_probabilities.npy"


@dataclass
class TrainedClassifier:
    """The saved artifact: estimator + everything needed to rebuild its inputs."""

    algorithm: str
    parameters: dict[str, Any]
    modality: str
    input_columns: list[str]
    feature_names: tuple[str, ...] | None
    target_column: str
    estimator: Any
    training_summary: dict = field(default_factory=dict)
    feature_code: str | None = None  # planner-written transform(df), applied before the estimator

    @property
    def classes_(self) -> np.ndarray:
        return np.asarray(self.estimator.classes_)

    def model_inputs(self, features: pd.DataFrame) -> pd.DataFrame:
        """Raw input columns -> (feature code) -> what the estimator was trained on."""
        missing = set(self.input_columns) - set(features.columns)
        if missing:
            raise ValueError(f"Input data is missing columns {sorted(missing)}")
        return transform_features(self.feature_code, features[self.input_columns], self.modality)

    def predict_proba(self, features: pd.DataFrame) -> np.ndarray:
        return np.asarray(self.estimator.predict_proba(self.model_inputs(features)))

    def predict(self, features: pd.DataFrame) -> np.ndarray:
        return self.classes_[self.predict_proba(features).argmax(axis=1)]


# --------------------------------------------------------------------------- #
# Building estimators
# --------------------------------------------------------------------------- #
def build_estimator(algorithm: str, params: dict, seed: int, train_features: pd.DataFrame,
                    max_seconds: float | None):
    family = ALGORITHMS[algorithm]["modality"]
    if family == "tabular":
        from models.tabular import build_tabular_model
        return build_tabular_model(algorithm, params, seed, train_features)
    if algorithm in ("tfidf_logistic_regression", "tfidf_linear_svm"):
        from models.text import build_tfidf_model
        return build_tfidf_model(algorithm, params, seed, list(train_features.columns))
    if algorithm == "tfidf_pair_difference":
        from models.text import build_pair_difference_model
        return build_pair_difference_model(params, seed)
    if algorithm == "transformer_finetune":
        from models.transformer import build_transformer_model
        return build_transformer_model(params, seed, max_seconds)
    if family == "image":
        from models.image import build_image_model
        return build_image_model(algorithm, params, seed, max_seconds)
    raise ValueError(f"No builder for algorithm {algorithm!r}")


def _supports_validation_during_fit(estimator) -> bool:
    return type(estimator).__name__ in ("TransformerClassifier", "ImageClassifier")


def _check_modality(task: TaskSpec, algorithm: str) -> None:
    if algorithm not in ALGORITHMS:
        raise ValueError(f"Unknown algorithm {algorithm!r}")
    family = ALGORITHMS[algorithm]["modality"]
    if family not in (task.modality, "any"):
        raise ValueError(f"{algorithm} is a {family} algorithm but the task is {task.modality}")


def fit_classifier(task: TaskSpec, config: ExperimentConfig, train: Split, input_columns: list[str],
                   validation: Split | None = None) -> TrainedClassifier:
    """Fit one catalog algorithm (after the experiment's feature code, if any).
    Validation data (if given) is used only by deep models to keep the weights of their best epoch."""
    _check_modality(task, config.algorithm)
    params = validate_parameters(parameter_specs(config.algorithm), config.parameters)
    train_features = transform_features(config.feature_code, train.features[input_columns], task.modality)
    estimator = build_estimator(config.algorithm, params, config.random_seed, train_features, config.max_seconds)
    if _supports_validation_during_fit(estimator):
        held_out = None
        if validation is not None:
            held_out = (transform_features(config.feature_code, validation.features[input_columns], task.modality),
                        validation.labels)
        estimator.fit(train_features, train.labels, validation=held_out, scorer=metric_scorer(task.metric))
    else:
        estimator.fit(train_features, train.labels)
    summary = dict(getattr(estimator, "training_summary_", {}))
    return TrainedClassifier(config.algorithm, params, task.modality, list(input_columns), task.feature_names,
                             task.target_column, estimator, summary, config.feature_code)


# --------------------------------------------------------------------------- #
# Experiments (train on train split, score on validation split)
# --------------------------------------------------------------------------- #
def run_experiment(task: TaskSpec, config: ExperimentConfig, data: DevelopmentData,
                   artifact_dir: Path, experiment_id: int) -> ExperimentResult:
    started = perf_counter()
    search_report = None
    if config.search:
        config, search_report = tune_on_train(task, config, data)
    classifier = fit_classifier(task, config, data.train, data.input_columns, data.validation)
    if search_report:
        classifier.training_summary["search"] = search_report
    probabilities = classifier.predict_proba(data.validation.features)
    metrics = classification_metrics(data.validation.labels, probabilities, classifier.classes_)
    model_path = save_classifier(classifier, artifact_dir / MODEL_FILE)
    np.save(artifact_dir / VALIDATION_PROBABILITIES_FILE, probabilities)
    runtime = perf_counter() - started  # training + validation only; diagnostics are extra
    if config.feature_code:
        (artifact_dir / "feature_code.py").write_text(config.feature_code, encoding="utf-8")
    try:
        diagnostics = diagnose(classifier, data, probabilities, task.metric)
    except Exception as error:  # diagnostics are advisory; never fail a trained experiment
        diagnostics = {"unavailable": f"{type(error).__name__}: {str(error)[:200]}"}
    if search_report:
        diagnostics = {"search": search_report, **diagnostics}
    return ExperimentResult("success", metrics, model_path, runtime, experiment_id=experiment_id,
                            notes=_describe_summary(classifier.training_summary), diagnostics=diagnostics)


def tune_on_train(task: TaskSpec, config: ExperimentConfig, data: DevelopmentData
                  ) -> tuple[ExperimentConfig, dict]:
    """Optuna search with cross-validation on the train split; returns the config with the best
    parameters (what is then trained, validated, saved and refitted) and the search report."""
    from tools.tuning import search_parameters

    _check_modality(task, config.algorithm)
    if not supports_search(config.algorithm):
        raise ValueError(f"{config.algorithm} does not support a hyperparameter search")
    specs = parameter_specs(config.algorithm)
    fixed = validate_parameters(specs, config.parameters)
    search = validate_search(specs, config.search)
    features = transform_features(config.feature_code, data.train.features[data.input_columns], task.modality)

    def build(params):
        return build_estimator(config.algorithm, validate_parameters(specs, params), config.random_seed,
                               features, config.max_seconds)

    best, report = search_parameters(build, features, data.train.labels, fixed, search, task.metric,
                                     config.random_seed, config.max_seconds)
    return replace(config, parameters=best), report


def run_ensemble(task: TaskSpec, config: ExperimentConfig, data: DevelopmentData,
                 earlier: dict[int, ExperimentResult], artifact_dir: Path, experiment_id: int) -> ExperimentResult:
    """Average stored validation probabilities of earlier experiments; no retraining."""
    started = perf_counter()
    params = validate_parameters(parameter_specs(ENSEMBLE_ALGORITHM), config.parameters)
    members = []
    for member_id in params["members"]:
        result = earlier.get(member_id)
        if result is None or result.score(task.metric) is None:
            raise ValueError(f"Experiment {member_id} is not a successful experiment and cannot be a member")
        members.append(result)
    probabilities = [np.load(Path(r.model_path).parent / VALIDATION_PROBABILITIES_FILE) for r in members]
    classifiers = [load_classifier(r.model_path) for r in members]
    ensemble = SoftVotingEnsemble(classifiers)
    averaged = average_probabilities(probabilities)
    metrics = classification_metrics(data.validation.labels, averaged, ensemble.classes_)
    bundle = TrainedClassifier(ENSEMBLE_ALGORITHM, params, task.modality, list(data.input_columns),
                               task.feature_names, task.target_column, ensemble,
                               {"members": params["members"]})
    model_path = save_classifier(bundle, artifact_dir / MODEL_FILE)
    np.save(artifact_dir / VALIDATION_PROBABILITIES_FILE, averaged)
    runtime = perf_counter() - started
    try:
        diagnostics = diagnose(bundle, data, averaged, task.metric)
    except Exception as error:
        diagnostics = {"unavailable": f"{type(error).__name__}: {str(error)[:200]}"}
    return ExperimentResult("success", metrics, model_path, runtime, experiment_id=experiment_id,
                            notes=f"average of experiments {params['members']}", diagnostics=diagnostics)


def compare_with_best(result: ExperimentResult, best: ExperimentResult, data: DevelopmentData,
                      metric: str) -> dict:
    """Disagreement with the current best model and the score of averaging the two."""
    from tools.diagnostics import ensemble_check

    a = np.load(Path(result.model_path).parent / VALIDATION_PROBABILITIES_FILE)
    b = np.load(Path(best.model_path).parent / VALIDATION_PROBABILITIES_FILE)
    classes = load_classifier(best.model_path).classes_
    return {"best_experiment_id": best.experiment_id, **ensemble_check(a, b, data.validation.labels, classes, metric)}


def _describe_summary(summary: dict) -> str | None:
    if not summary:
        return None
    parts = [f"best epoch {summary['best_epoch']}"] if summary.get("best_epoch") else []
    if summary.get("epoch_validation_scores"):
        parts.append(f"validation score per epoch {summary['epoch_validation_scores']}")
    if summary.get("search"):
        search = summary["search"]
        parts.append(f"searched {search['trials_completed']} trials ({search['trials_pruned']} pruned) in "
                     f"{search['search_seconds']} s; chose {search['best_parameters']}")
    if summary.get("collapsed"):
        parts.append(f"COLLAPSED: no better than always predicting the majority class "
                     f"({summary.get('chance_score')}); stopped early")
    if summary.get("stopped_without_improvement"):
        parts.append("stopped early: no validation improvement for several epochs")
    if summary.get("stopped_at_time_limit"):
        parts.append("stopped early at the time limit")
    return "; ".join(parts) or None


# --------------------------------------------------------------------------- #
# Final refit on train + validation
# --------------------------------------------------------------------------- #
def refit_on_development_data(task: TaskSpec, config: ExperimentConfig, selected: ExperimentResult,
                              data: DevelopmentData, history: dict[int, tuple[ExperimentConfig, ExperimentResult]]
                              ) -> TrainedClassifier:
    """Retrain the selected solution on train + validation with the same settings.

    Deep models (fine-tuned transformers, CNNs) are NOT retrained: their training is
    seed-sensitive and a refit without validation data could silently collapse, so the
    validated weights are kept. Ensemble members follow the same rule individually."""
    combined = Split(pd.concat([data.train.features, data.validation.features], ignore_index=True),
                     np.concatenate([data.train.labels, data.validation.labels]))
    if config.algorithm == ENSEMBLE_ALGORITHM:
        members = [refit_on_development_data(task, *history[i], data, history) for i in config.parameters["members"]]
        return TrainedClassifier(ENSEMBLE_ALGORITHM, dict(config.parameters), task.modality, list(data.input_columns),
                                 task.feature_names, task.target_column, SoftVotingEnsemble(members),
                                 {"members": config.parameters["members"], "refit": True})
    previous = load_classifier(selected.model_path)
    if not ALGORITHMS[config.algorithm].get("refit", True):
        previous.training_summary["refit"] = False
        previous.training_summary["refit_note"] = "deep model: validated weights kept"
        return previous
    parameters = dict(previous.parameters)
    best_epoch = previous.training_summary.get("best_epoch")
    if best_epoch and "epochs" in parameters:
        parameters["epochs"] = int(best_epoch)
    refit_config = ExperimentConfig(config.algorithm, parameters, config.random_seed, config.max_seconds,
                                    previous.feature_code)
    classifier = fit_classifier(task, refit_config, combined, data.input_columns, validation=None)
    classifier.training_summary["refit"] = True
    return classifier


# --------------------------------------------------------------------------- #
# Persistence and prediction
# --------------------------------------------------------------------------- #
def save_classifier(classifier: TrainedClassifier, path: Path) -> Path:
    """Atomic write so a crash never leaves a half-written model."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(dir=path.parent, delete=False, suffix=".tmp") as handle:
        temporary = Path(handle.name)
    try:
        joblib.dump(classifier, temporary, compress=3)
        os.replace(temporary, path)
    finally:
        temporary.unlink(missing_ok=True)
    return path


def load_classifier(path: Path) -> TrainedClassifier:
    """joblib uses pickle: only load model files produced by this project."""
    classifier = joblib.load(path)
    if not isinstance(classifier, TrainedClassifier):
        raise ValueError(f"{path} does not contain a TrainedClassifier")
    return classifier


def predict_split(classifier: TrainedClassifier, split: Split) -> tuple[pd.DataFrame, dict[str, float] | None]:
    """Predictions (with class probabilities) in input row order, plus metrics if labels exist."""
    probabilities = classifier.predict_proba(split.features)
    classes = classifier.classes_
    frame = pd.DataFrame({"row": np.arange(len(split)), "prediction": classes[probabilities.argmax(axis=1)]})
    for index, label in enumerate(classes):
        frame[f"probability_{label}"] = probabilities[:, index]
    metrics = None
    if split.labels is not None:
        metrics = classification_metrics(split.labels, probabilities, classes)
    return frame, metrics
