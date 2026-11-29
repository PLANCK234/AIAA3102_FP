# Run 20261129-150333-random0-coupon-3c308b

- Mode: **development**, planner: **rules**, elapsed: 3.8 min
- Task: tabular / binary, metric: `accuracy`
- Hardware: {"cpu_cores": 16, "gpu": true, "gpu_name": "NVIDIA GeForce RTX 5060", "gpu_memory_gb": 7.9}

## Experiments

| # | Algorithm | Validation accuracy | Runtime (s) | Status | Reason given by the planner |
|---:|---|---:|---:|---|---|
| 1 | `hist_gradient_boosting` | 0.7443 | 38.4 | success | random search, seed 0 |
| 2 | `random_forest` | 0.7256 | 5.2 | success | random search, seed 0 |
| 3 | `extra_trees` | 0.7094 | 3.3 | success | random search, seed 0 |
| 4 | `extra_trees` | 0.7163 | 9.7 | success | random search, seed 0 |
| 5 | `hist_gradient_boosting` | 0.7547 | 24.8 | success | random search, seed 0 |
| 6 | `extra_trees` | 0.7266 | 30.9 | success | random search, seed 0 |
| 7 | `extra_trees` | 0.7389 | 1.4 | success | random search, seed 0 |
| 8 | `extra_trees` | 0.7148 | 0.7 | success | random search, seed 0 |
| 9 | `hist_gradient_boosting` | 0.7404 | 0.7 | success | random search, seed 0 |
| 10 | `extra_trees` | 0.7222 | 5.8 | success | random search, seed 0 |
| 11 | `extra_trees` | 0.7192 | 1.6 | success | random search, seed 0 |
| 12 | `hist_gradient_boosting` | 0.7478 | 1.7 | success | random search, seed 0 |

Parameters of each experiment:

- #1 `hist_gradient_boosting` {"learning_rate": 0.34086252511148607, "max_iter": 1853, "max_leaf_nodes": 78, "min_samples_leaf": 26, "l2_regularization": 5.145428445493034, "early_stopping": false, "class_weight": "balanced"} seed 42
  - fit: {"train_accuracy_on_sample": 0.9925, "validation_accuracy": 0.7443, "generalization_gap": 0.2482}
- #2 `random_forest` {"n_estimators": 268, "max_depth": 14, "min_samples_leaf": 28, "max_features": 0.5341345310595444, "class_weight": "none"} seed 42
  - fit: {"train_accuracy_on_sample": 0.751, "validation_accuracy": 0.7256, "generalization_gap": 0.0254}
  - versus best: {"best_experiment_id": 1, "prediction_disagreement": 0.2384, "validation_accuracy_of_average": 0.7507}
- #3 `extra_trees` {"n_estimators": 417, "max_depth": 0, "min_samples_leaf": 49, "max_features": 0.17525454098416032, "class_weight": "none"} seed 42
  - fit: {"train_accuracy_on_sample": 0.739, "validation_accuracy": 0.7094, "generalization_gap": 0.0296}
  - versus best: {"best_experiment_id": 1, "prediction_disagreement": 0.2527, "validation_accuracy_of_average": 0.7507}
- #4 `extra_trees` {"n_estimators": 710, "max_depth": 52, "min_samples_leaf": 35, "max_features": 0.295107724593123, "class_weight": "balanced"} seed 42
  - fit: {"train_accuracy_on_sample": 0.745, "validation_accuracy": 0.7163, "generalization_gap": 0.0287}
  - versus best: {"best_experiment_id": 1, "prediction_disagreement": 0.2409, "validation_accuracy_of_average": 0.7493}
- #5 `hist_gradient_boosting` {"learning_rate": 0.19223576311519486, "max_iter": 776, "max_leaf_nodes": 98, "min_samples_leaf": 61, "l2_regularization": 10.479307512325022, "early_stopping": false, "class_weight": "none"} seed 42
  - fit: {"train_accuracy_on_sample": 0.993, "validation_accuracy": 0.7547, "generalization_gap": 0.2383}
  - versus best: {"best_experiment_id": 1, "prediction_disagreement": 0.0468, "validation_accuracy_of_average": 0.7498}
- #6 `extra_trees` {"n_estimators": 524, "max_depth": 12, "min_samples_leaf": 6, "max_features": 0.768967936051983, "class_weight": "none"} seed 42
  - fit: {"train_accuracy_on_sample": 0.856, "validation_accuracy": 0.7266, "generalization_gap": 0.1294}
  - versus best: {"best_experiment_id": 5, "prediction_disagreement": 0.1995, "validation_accuracy_of_average": 0.7557}
- #7 `extra_trees` {"n_estimators": 114, "max_depth": 55, "min_samples_leaf": 16, "max_features": 0.5737230220712358, "class_weight": "none"} seed 42
  - fit: {"train_accuracy_on_sample": 0.8035, "validation_accuracy": 0.7389, "generalization_gap": 0.0646}
  - versus best: {"best_experiment_id": 5, "prediction_disagreement": 0.197, "validation_accuracy_of_average": 0.7586}
- #8 `extra_trees` {"n_estimators": 99, "max_depth": 47, "min_samples_leaf": 28, "max_features": 0.2931753749251689, "class_weight": "balanced"} seed 42
  - fit: {"train_accuracy_on_sample": 0.758, "validation_accuracy": 0.7148, "generalization_gap": 0.0432}
  - versus best: {"best_experiment_id": 5, "prediction_disagreement": 0.235, "validation_accuracy_of_average": 0.7576}
- #9 `hist_gradient_boosting` {"learning_rate": 0.0770236481755596, "max_iter": 1046, "max_leaf_nodes": 122, "min_samples_leaf": 171, "l2_regularization": 15.303462291726063, "early_stopping": true, "class_weight": "none"} seed 42
  - fit: {"train_accuracy_on_sample": 0.8525, "validation_accuracy": 0.7404, "generalization_gap": 0.1121}
  - versus best: {"best_experiment_id": 5, "prediction_disagreement": 0.1631, "validation_accuracy_of_average": 0.7537}
- #10 `extra_trees` {"n_estimators": 214, "max_depth": 17, "min_samples_leaf": 4, "max_features": 0.8366970514442258, "class_weight": "balanced"} seed 42
  - fit: {"train_accuracy_on_sample": 0.9325, "validation_accuracy": 0.7222, "generalization_gap": 0.2103}
  - versus best: {"best_experiment_id": 5, "prediction_disagreement": 0.197, "validation_accuracy_of_average": 0.7502}
- #11 `extra_trees` {"n_estimators": 381, "max_depth": 34, "min_samples_leaf": 23, "max_features": 0.16262476254344543, "class_weight": "none"} seed 42
  - fit: {"train_accuracy_on_sample": 0.767, "validation_accuracy": 0.7192, "generalization_gap": 0.0478}
  - versus best: {"best_experiment_id": 5, "prediction_disagreement": 0.2256, "validation_accuracy_of_average": 0.7591}
- #12 `hist_gradient_boosting` {"learning_rate": 0.3707483944672005, "max_iter": 343, "max_leaf_nodes": 96, "min_samples_leaf": 112, "l2_regularization": 14.092616314296333, "early_stopping": false, "class_weight": "none"} seed 42
  - fit: {"train_accuracy_on_sample": 0.9915, "validation_accuracy": 0.7478, "generalization_gap": 0.2437}
  - versus best: {"best_experiment_id": 5, "prediction_disagreement": 0.065, "validation_accuracy_of_average": 0.7532}

## Selection and final model

- Stop: max_experiments_reached — Experiment limit reached
- Selected experiment #5 (`hist_gradient_boosting`), validation accuracy = 0.7547
- Selection rule: highest validation accuracy (0.7547); one standard error on 2030 validation rows = 0.0095
- Final model refit on train + validation: True
- Final model file: `final_model.joblib`
- **Test accuracy = 0.7714** (all: accuracy 0.7714, f1_macro 0.7677, balanced_accuracy 0.7686)

## LLM usage

- No LLM was used (rule-based planner).
