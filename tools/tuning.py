"""Hyperparameter search inside one experiment.

The planner proposes a search space (runtime.schemas.validate_search); Optuna's TPE
sampler explores it with stratified k-fold cross-validation on the TRAIN split only.
The validation split stays untouched, so it remains a fair judge between experiments.
The experiment's fixed parameters are evaluated first, so the search can only report
an improvement over them, never hide a regression.
"""

from __future__ import annotations

import math
from time import perf_counter

import numpy as np
import optuna
import pandas as pd
from sklearn.model_selection import StratifiedKFold

from tools.evaluation import metric_scorer

optuna.logging.set_verbosity(optuna.logging.WARNING)


def search_parameters(build, features: pd.DataFrame, labels: np.ndarray, fixed: dict, search: dict,
                      metric: str, seed: int, max_seconds: float) -> tuple[dict, dict]:
    """Return (best parameters, search report).

    build(params) -> unfitted estimator; features are already transformed by the feature code.
    Trials are pruned after a fold when they are clearly below the median of earlier trials."""
    space = search["parameters"]
    labels = np.asarray(labels)
    folds = _folds(labels, search["folds"], seed)
    score = metric_scorer(metric)
    deadline = perf_counter() + min(search["max_minutes"] * 60, max_seconds)

    def objective(trial: optuna.Trial) -> float:
        params = dict(fixed)
        for name, item in space.items():
            params[name] = _suggest(trial, name, item)
        fold_scores = []
        for step, (fit_rows, score_rows) in enumerate(folds):
            estimator = build(params)
            estimator.fit(features.iloc[fit_rows], labels[fit_rows])
            probabilities = estimator.predict_proba(features.iloc[score_rows])
            fold_scores.append(score(labels[score_rows], probabilities, estimator.classes_))
            trial.report(float(np.mean(fold_scores)), step)
            if trial.should_prune():
                raise optuna.TrialPruned()
        trial.set_user_attr("fold_scores", [round(s, 5) for s in fold_scores])
        return float(np.mean(fold_scores))

    study = optuna.create_study(direction="maximize", sampler=optuna.samplers.TPESampler(seed=seed),
                                pruner=optuna.pruners.MedianPruner(n_startup_trials=5, n_warmup_steps=0))
    study.enqueue_trial({name: _clip(fixed[name], item) for name, item in space.items()})
    started = perf_counter()
    study.optimize(objective, n_trials=search["trials"], timeout=max(1.0, deadline - perf_counter()),
                   catch=(ValueError, ArithmeticError))

    completed = [t for t in study.trials if t.state == optuna.trial.TrialState.COMPLETE]
    if not completed:
        raise RuntimeError("The hyperparameter search finished no trial; widen max_minutes or narrow the space")
    best = study.best_trial
    best_params = {**fixed, **best.params}
    first = study.trials[0]
    report = {
        "folds": search["folds"],
        "trials_requested": search["trials"],
        "trials_completed": len(completed),
        "trials_pruned": sum(t.state == optuna.trial.TrialState.PRUNED for t in study.trials),
        "trials_failed": sum(t.state == optuna.trial.TrialState.FAIL for t in study.trials),
        "search_seconds": round(perf_counter() - started, 1),
        f"cv_{metric}_of_fixed_parameters": _value(first),
        f"best_cv_{metric}": round(best.value, 5),
        "best_cv_fold_scores": best.user_attrs.get("fold_scores"),
        "best_parameters": {name: best.params[name] for name in space},
        "top_trials": [{"cv": round(t.value, 5), "parameters": t.params}
                       for t in sorted(completed, key=lambda t: -t.value)[:5]],
        "parameter_importance": _importance(study, len(completed)),
    }
    return best_params, report


def _folds(labels: np.ndarray, folds: int, seed: int) -> list[tuple[np.ndarray, np.ndarray]]:
    smallest_class = int(pd.Series(labels).value_counts().min())
    if smallest_class < 2:
        raise ValueError("Cross-validation needs at least two training rows per class")
    splitter = StratifiedKFold(n_splits=min(folds, smallest_class), shuffle=True, random_state=seed)
    return list(splitter.split(np.zeros(len(labels)), labels))


def _suggest(trial: optuna.Trial, name: str, item: dict):
    if "choices" in item:
        return trial.suggest_categorical(name, item["choices"])
    if isinstance(item["low"], int) and isinstance(item["high"], int):
        return trial.suggest_int(name, item["low"], item["high"], log=item["log"])
    return trial.suggest_float(name, float(item["low"]), float(item["high"]), log=item["log"])


def _clip(value, item: dict):
    """The fixed value as the first trial; moved into the searched range if it lies outside."""
    if "choices" in item:
        return value if value in item["choices"] else item["choices"][0]
    return min(max(value, item["low"]), item["high"])


def _value(trial: optuna.trial.FrozenTrial) -> float | None:
    return round(trial.value, 5) if trial.value is not None and math.isfinite(trial.value) else None


def _importance(study: optuna.Study, completed: int) -> dict | None:
    if completed < 4 or len(study.best_trial.params) < 2:
        return None
    try:
        values = optuna.importance.get_param_importances(study)
    except (RuntimeError, ValueError):
        return None
    return {name: round(value, 3) for name, value in values.items()}
