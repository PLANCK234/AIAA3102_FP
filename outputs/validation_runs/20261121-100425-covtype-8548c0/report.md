# Run 20261121-100425-covtype-8548c0

- Mode: **development**, planner: **rules**, elapsed: 1.5 min
- Task: tabular / multiclass, metric: `f1_macro`
- Hardware: {"cpu_cores": 16, "gpu": true, "gpu_name": "NVIDIA GeForce RTX 5060", "gpu_memory_gb": 7.9}

## Experiments

| # | Algorithm | Validation f1_macro | Runtime (s) | Status | Reason given by the planner |
|---:|---|---:|---:|---|---|
| 1 | `hist_gradient_boosting` | 0.6717 | 1.4 | success | Rule-based portfolio: hist_gradient_boosting |
| 2 | `random_forest` | 0.6359 | 1.5 | success | Rule-based portfolio: random_forest |
| 3 | `extra_trees` | 0.6426 | 2.0 | success | Rule-based portfolio: extra_trees |
| 4 | `hist_gradient_boosting` | 0.6360 | 6.4 | success | Rule-based portfolio: hist_gradient_boosting |
| 5 | `soft_voting_ensemble` | 0.6836 | 3.1 | success | Rule-based portfolio: average the top three models |

Parameters of each experiment:

- #1 `hist_gradient_boosting` {"learning_rate": 0.06, "max_iter": 400, "max_leaf_nodes": 31, "min_samples_leaf": 20, "l2_regularization": 0.0, "early_stopping": true, "class_weight": "none"} seed 42
  - fit: {"train_f1_macro_on_sample": 0.9604, "validation_f1_macro": 0.6717, "generalization_gap": 0.2887}
- #2 `random_forest` {"n_estimators": 400, "max_depth": 0, "min_samples_leaf": 1, "max_features": 0.3, "class_weight": "none"} seed 42
  - fit: {"train_f1_macro_on_sample": 1.0, "validation_f1_macro": 0.6359, "generalization_gap": 0.3641}
  - versus best: {"best_experiment_id": 1, "prediction_disagreement": 0.1035, "validation_f1_macro_of_average": 0.68}
- #3 `extra_trees` {"n_estimators": 400, "max_depth": 0, "min_samples_leaf": 1, "max_features": 0.3, "class_weight": "none"} seed 42
  - fit: {"train_f1_macro_on_sample": 1.0, "validation_f1_macro": 0.6426, "generalization_gap": 0.3574}
  - versus best: {"best_experiment_id": 1, "prediction_disagreement": 0.1435, "validation_f1_macro_of_average": 0.6966}
- #4 `hist_gradient_boosting` {"learning_rate": 0.03, "max_iter": 800, "max_leaf_nodes": 15, "min_samples_leaf": 20, "l2_regularization": 1.0, "early_stopping": false, "class_weight": "none"} seed 42
  - fit: {"train_f1_macro_on_sample": 0.9938, "validation_f1_macro": 0.636, "generalization_gap": 0.3578}
  - versus best: {"best_experiment_id": 1, "prediction_disagreement": 0.0835, "validation_f1_macro_of_average": 0.6807}
- #5 `soft_voting_ensemble` {"members": [1, 3, 4]} seed 42 — average of experiments [1, 3, 4]
  - fit: {"train_f1_macro_on_sample": 0.9995, "validation_f1_macro": 0.6836, "generalization_gap": 0.3159}
  - versus best: {"best_experiment_id": 1, "prediction_disagreement": 0.0555, "validation_f1_macro_of_average": 0.6848}

## Selection and final model

- Stop: max_experiments_reached — Experiment limit reached
- Selected experiment #5 (`soft_voting_ensemble`), validation f1_macro = 0.6836
- Selection rule: highest validation f1_macro (0.6836); one standard error on 2000 validation rows = 0.0104; no single model within one standard error, ensemble kept
- Final model refit on train + validation: True
- Final model file: `final_model.joblib`
- **Test f1_macro = 0.6684** (all: accuracy 0.7983, f1_macro 0.6684, balanced_accuracy 0.6344)

## LLM usage

- No LLM was used (rule-based planner).
