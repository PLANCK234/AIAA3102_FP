# Run 20261129-150721-random1-coupon-317117

- Mode: **development**, planner: **rules**, elapsed: 1.0 min
- Task: tabular / binary, metric: `accuracy`
- Hardware: {"cpu_cores": 16, "gpu": true, "gpu_name": "NVIDIA GeForce RTX 5060", "gpu_memory_gb": 7.9}

## Experiments

| # | Algorithm | Validation accuracy | Runtime (s) | Status | Reason given by the planner |
|---:|---|---:|---:|---|---|
| 1 | `hist_gradient_boosting` | 0.7478 | 2.8 | success | random search, seed 1 |
| 2 | `hist_gradient_boosting` | 0.7433 | 0.8 | success | random search, seed 1 |
| 3 | `random_forest` | 0.7325 | 2.9 | success | random search, seed 1 |
| 4 | `random_forest` | 0.7271 | 1.9 | success | random search, seed 1 |
| 5 | `hist_gradient_boosting` | 0.7384 | 0.4 | success | random search, seed 1 |
| 6 | `random_forest` | 0.7296 | 0.7 | success | random search, seed 1 |
| 7 | `hist_gradient_boosting` | 0.7483 | 3.8 | success | random search, seed 1 |
| 8 | `extra_trees` | 0.7187 | 3.6 | success | random search, seed 1 |
| 9 | `hist_gradient_boosting` | 0.7355 | 0.3 | success | random search, seed 1 |
| 10 | `extra_trees` | 0.7153 | 0.5 | success | random search, seed 1 |
| 11 | `hist_gradient_boosting` | 0.7389 | 0.4 | success | random search, seed 1 |
| 12 | `random_forest` | 0.7113 | 0.8 | success | random search, seed 1 |

Parameters of each experiment:

- #1 `hist_gradient_boosting` {"learning_rate": 0.41392361190681115, "max_iter": 601, "max_leaf_nodes": 51, "min_samples_leaf": 152, "l2_regularization": 10.52480157760275, "early_stopping": false, "class_weight": "none"} seed 42
  - fit: {"train_accuracy_on_sample": 0.9915, "validation_accuracy": 0.7478, "generalization_gap": 0.2437}
- #2 `hist_gradient_boosting` {"learning_rate": 0.235715051455802, "max_iter": 642, "max_leaf_nodes": 4, "min_samples_leaf": 144, "l2_regularization": 12.673346941605747, "early_stopping": false, "class_weight": "none"} seed 42
  - fit: {"train_accuracy_on_sample": 0.825, "validation_accuracy": 0.7433, "generalization_gap": 0.0817}
  - versus best: {"best_experiment_id": 1, "prediction_disagreement": 0.1837, "validation_accuracy_of_average": 0.7567}
- #3 `random_forest` {"n_estimators": 415, "max_depth": 20, "min_samples_leaf": 23, "max_features": 0.495311974504592, "class_weight": "none"} seed 42
  - fit: {"train_accuracy_on_sample": 0.756, "validation_accuracy": 0.7325, "generalization_gap": 0.0235}
  - versus best: {"best_experiment_id": 1, "prediction_disagreement": 0.2389, "validation_accuracy_of_average": 0.7576}
- #4 `random_forest` {"n_estimators": 291, "max_depth": 42, "min_samples_leaf": 9, "max_features": 0.16801127933279947, "class_weight": "balanced"} seed 42
  - fit: {"train_accuracy_on_sample": 0.8045, "validation_accuracy": 0.7271, "generalization_gap": 0.0774}
  - versus best: {"best_experiment_id": 1, "prediction_disagreement": 0.2197, "validation_accuracy_of_average": 0.7532}
- #5 `hist_gradient_boosting` {"learning_rate": 0.17919774094146868, "max_iter": 685, "max_leaf_nodes": 39, "min_samples_leaf": 93, "l2_regularization": 2.5026908099088008, "early_stopping": true, "class_weight": "balanced"} seed 42
  - fit: {"train_accuracy_on_sample": 0.8715, "validation_accuracy": 0.7384, "generalization_gap": 0.1331}
  - versus best: {"best_experiment_id": 1, "prediction_disagreement": 0.165, "validation_accuracy_of_average": 0.7537}
- #6 `random_forest` {"n_estimators": 67, "max_depth": 20, "min_samples_leaf": 11, "max_features": 0.224508208803744, "class_weight": "none"} seed 42
  - fit: {"train_accuracy_on_sample": 0.787, "validation_accuracy": 0.7296, "generalization_gap": 0.0574}
  - versus best: {"best_experiment_id": 1, "prediction_disagreement": 0.2271, "validation_accuracy_of_average": 0.7581}
- #7 `hist_gradient_boosting` {"learning_rate": 0.3923951384559434, "max_iter": 715, "max_leaf_nodes": 48, "min_samples_leaf": 57, "l2_regularization": 12.988260890566753, "early_stopping": false, "class_weight": "none"} seed 42
  - fit: {"train_accuracy_on_sample": 0.9925, "validation_accuracy": 0.7483, "generalization_gap": 0.2442}
  - versus best: {"best_experiment_id": 1, "prediction_disagreement": 0.0655, "validation_accuracy_of_average": 0.7507}
- #8 `extra_trees` {"n_estimators": 597, "max_depth": 17, "min_samples_leaf": 23, "max_features": 0.2788602179808616, "class_weight": "balanced"} seed 42
  - fit: {"train_accuracy_on_sample": 0.7685, "validation_accuracy": 0.7187, "generalization_gap": 0.0498}
  - versus best: {"best_experiment_id": 7, "prediction_disagreement": 0.2296, "validation_accuracy_of_average": 0.7571}
- #9 `hist_gradient_boosting` {"learning_rate": 0.19028332348107885, "max_iter": 1796, "max_leaf_nodes": 119, "min_samples_leaf": 166, "l2_regularization": 9.913848298362392, "early_stopping": true, "class_weight": "none"} seed 42
  - fit: {"train_accuracy_on_sample": 0.848, "validation_accuracy": 0.7355, "generalization_gap": 0.1125}
  - versus best: {"best_experiment_id": 7, "prediction_disagreement": 0.1734, "validation_accuracy_of_average": 0.7596}
- #10 `extra_trees` {"n_estimators": 73, "max_depth": 45, "min_samples_leaf": 31, "max_features": 0.20917742935079436, "class_weight": "balanced"} seed 42
  - fit: {"train_accuracy_on_sample": 0.751, "validation_accuracy": 0.7153, "generalization_gap": 0.0357}
  - versus best: {"best_experiment_id": 7, "prediction_disagreement": 0.2438, "validation_accuracy_of_average": 0.7586}
- #11 `hist_gradient_boosting` {"learning_rate": 0.21518962034021347, "max_iter": 488, "max_leaf_nodes": 126, "min_samples_leaf": 143, "l2_regularization": 2.7925284573947673, "early_stopping": true, "class_weight": "balanced"} seed 42
  - fit: {"train_accuracy_on_sample": 0.8765, "validation_accuracy": 0.7389, "generalization_gap": 0.1376}
  - versus best: {"best_experiment_id": 7, "prediction_disagreement": 0.165, "validation_accuracy_of_average": 0.7512}
- #12 `random_forest` {"n_estimators": 160, "max_depth": 0, "min_samples_leaf": 35, "max_features": 0.28262863131185273, "class_weight": "balanced"} seed 42
  - fit: {"train_accuracy_on_sample": 0.726, "validation_accuracy": 0.7113, "generalization_gap": 0.0147}
  - versus best: {"best_experiment_id": 7, "prediction_disagreement": 0.2498, "validation_accuracy_of_average": 0.7586}

## Selection and final model

- Stop: max_experiments_reached — Experiment limit reached
- Selected experiment #7 (`hist_gradient_boosting`), validation accuracy = 0.7483
- Selection rule: highest validation accuracy (0.7483); one standard error on 2030 validation rows = 0.0096
- Final model refit on train + validation: True
- Final model file: `final_model.joblib`
- **Test accuracy = 0.7765** (all: accuracy 0.7765, f1_macro 0.7725, balanced_accuracy 0.7729)

## LLM usage

- No LLM was used (rule-based planner).
