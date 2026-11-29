# Run 20261129-150155-rules-coupon-814780

- Mode: **development**, planner: **rules**, elapsed: 1.6 min
- Task: tabular / binary, metric: `accuracy`
- Hardware: {"cpu_cores": 16, "gpu": true, "gpu_name": "NVIDIA GeForce RTX 5060", "gpu_memory_gb": 7.9}

## Experiments

| # | Algorithm | Validation accuracy | Runtime (s) | Status | Reason given by the planner |
|---:|---|---:|---:|---|---|
| 1 | `hist_gradient_boosting` | 0.7443 | 0.9 | success | Rule-based portfolio: hist_gradient_boosting |
| 2 | `random_forest` | 0.7512 | 6.7 | success | Rule-based portfolio: random_forest |
| 3 | `extra_trees` | 0.7522 | 22.1 | success | Rule-based portfolio: extra_trees |
| 4 | `hist_gradient_boosting` | 0.7522 | 1.8 | success | Rule-based portfolio: hist_gradient_boosting |
| 5 | `soft_voting_ensemble` | 0.7576 | 4.1 | success | Rule-based portfolio: average the top three models |

Parameters of each experiment:

- #1 `hist_gradient_boosting` {"learning_rate": 0.06, "max_iter": 400, "max_leaf_nodes": 31, "min_samples_leaf": 20, "l2_regularization": 0.0, "early_stopping": true, "class_weight": "none"} seed 42
  - fit: {"train_accuracy_on_sample": 0.8425, "validation_accuracy": 0.7443, "generalization_gap": 0.0982}
- #2 `random_forest` {"n_estimators": 400, "max_depth": 0, "min_samples_leaf": 1, "max_features": 0.3, "class_weight": "none"} seed 42
  - fit: {"train_accuracy_on_sample": 0.992, "validation_accuracy": 0.7512, "generalization_gap": 0.2408}
  - versus best: {"best_experiment_id": 1, "prediction_disagreement": 0.131, "validation_accuracy_of_average": 0.7522}
- #3 `extra_trees` {"n_estimators": 400, "max_depth": 0, "min_samples_leaf": 1, "max_features": 0.3, "class_weight": "none"} seed 42
  - fit: {"train_accuracy_on_sample": 0.9925, "validation_accuracy": 0.7522, "generalization_gap": 0.2403}
  - versus best: {"best_experiment_id": 2, "prediction_disagreement": 0.0512, "validation_accuracy_of_average": 0.7542}
- #4 `hist_gradient_boosting` {"learning_rate": 0.03, "max_iter": 800, "max_leaf_nodes": 15, "min_samples_leaf": 20, "l2_regularization": 1.0, "early_stopping": false, "class_weight": "none"} seed 42
  - fit: {"train_accuracy_on_sample": 0.8575, "validation_accuracy": 0.7522, "generalization_gap": 0.1053}
  - versus best: {"best_experiment_id": 3, "prediction_disagreement": 0.1498, "validation_accuracy_of_average": 0.7562}
- #5 `soft_voting_ensemble` {"members": [2, 3, 4]} seed 42 — average of experiments [2, 3, 4]
  - fit: {"train_accuracy_on_sample": 0.993, "validation_accuracy": 0.7576, "generalization_gap": 0.2354}
  - versus best: {"best_experiment_id": 3, "prediction_disagreement": 0.0557, "validation_accuracy_of_average": 0.7547}

## Selection and final model

- Stop: portfolio_complete — Rule-based portfolio finished
- Selected experiment #3 (`extra_trees`), validation accuracy = 0.7522
- Selection rule: highest validation accuracy (0.7576); one standard error on 2030 validation rows = 0.0095; single model #3 (0.7522) is within one standard error of ensemble #5, so the simpler single model is delivered
- Final model refit on train + validation: True
- Final model file: `final_model.joblib`
- **Test accuracy = 0.7726** (all: accuracy 0.7726, f1_macro 0.7677, balanced_accuracy 0.7672)

## LLM usage

- No LLM was used (rule-based planner).
