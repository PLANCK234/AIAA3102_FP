"""Turn the raw experiment history into short, factual observations.

These observations go into every planning prompt so the LLM can see at a
glance what worked, what failed and whether results are still improving.
"""

from __future__ import annotations

from runtime.schemas import ExperimentConfig, ExperimentResult

History = tuple[tuple[ExperimentConfig, ExperimentResult], ...]


def summarize_history(history: History, metric: str) -> dict:
    if not history:
        return {"experiments_run": 0, "note": "No experiments yet. Start with strong, fast baselines."}
    scored = [(result.experiment_id, config, result.score(metric)) for config, result in history]
    successes = [(i, c, s) for i, c, s in scored if s is not None]
    failures = [(result.experiment_id, config.algorithm, (result.error or "")[:200])
                for config, result in history if result.status == "failed"]

    best_by_algorithm: dict[str, dict] = {}
    for experiment_id, config, score in successes:
        current = best_by_algorithm.get(config.algorithm)
        if current is None or score > current["score"]:
            best_by_algorithm[config.algorithm] = {"score": round(score, 5), "experiment_id": experiment_id}

    summary = {"experiments_run": len(history), "successful": len(successes), "failed": len(failures)}
    if successes:
        best_id, best_config, best_score = max(successes, key=lambda item: (item[2], -item[0]))
        summary["best"] = {"experiment_id": best_id, "algorithm": best_config.algorithm,
                           f"validation_{metric}": round(best_score, 5)}
        summary["best_per_algorithm"] = best_by_algorithm
        running_best, improvements = float("-inf"), []
        for experiment_id, _, score in successes:
            if score > running_best:
                improvements.append(experiment_id)
                running_best = score
        last_improvement = improvements[-1]
        summary["last_improvement_at_experiment"] = last_improvement
        summary["experiments_since_last_improvement"] = sum(1 for i, _, _ in scored if i > last_improvement)
        ranked = sorted(successes, key=lambda item: -item[2])[:5]
        summary["top_experiments"] = [{"experiment_id": i, "algorithm": c.algorithm, "score": round(s, 5)}
                                      for i, c, s in ranked]
        if len(ranked) >= 2:
            summary["spread_of_top_scores"] = round(ranked[0][2] - ranked[-1][2], 5)
    if failures:
        summary["failures"] = [{"experiment_id": i, "algorithm": a, "error": e} for i, a, e in failures]
    return summary
