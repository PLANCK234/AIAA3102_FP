# Run 20261129-151025-random3-coupon-bf6025

- Mode: **development**, planner: **rules**, elapsed: 2.0 min
- Task: tabular / binary, metric: `accuracy`
- Hardware: {"cpu_cores": 16, "gpu": true, "gpu_name": "NVIDIA GeForce RTX 5060", "gpu_memory_gb": 7.9}

## Experiments

| # | Algorithm | Validation accuracy | Runtime (s) | Status | Reason given by the planner |
|---:|---|---:|---:|---|---|
| 1 | `hist_gradient_boosting` | 0.7512 | 0.5 | success | random search, seed 3 |
| 2 | `extra_trees` | 0.7281 | 5.4 | success | random search, seed 3 |
| 3 | `extra_trees` | 0.7128 | 3.3 | success | random search, seed 3 |
| 4 | `hist_gradient_boosting` | 0.7537 | 1.8 | success | random search, seed 3 |
| 5 | `extra_trees` | 0.7123 | 3.6 | success | random search, seed 3 |
| 6 | `extra_trees` | 0.7217 | 5.2 | success | random search, seed 3 |
| 7 | `random_forest` | 0.7261 | 1.0 | success | random search, seed 3 |
| 8 | `hist_gradient_boosting` | 0.7325 | 1.2 | success | random search, seed 3 |
| 9 | `hist_gradient_boosting` | 0.7498 | 17.5 | success | random search, seed 3 |
| 10 | `hist_gradient_boosting` | 0.7507 | 8.8 | success | random search, seed 3 |
| 11 | `extra_trees` | 0.7123 | 8.8 | success | random search, seed 3 |
| 12 | `extra_trees` | 0.7099 | 2.6 | success | random search, seed 3 |

Parameters of each experiment:

- #1 `hist_gradient_boosting` {"learning_rate": 0.27904994695723406, "max_iter": 283, "max_leaf_nodes": 51, "min_samples_leaf": 32, "l2_regularization": 5.147437159263135, "early_stopping": true, "class_weight": "balanced"} seed 42
  - fit: {"train_accuracy_on_sample": 0.89, "validation_accuracy": 0.7512, "generalization_gap": 0.1388}
- #2 `extra_trees` {"n_estimators": 336, "max_depth": 20, "min_samples_leaf": 15, "max_features": 0.6683800269535283, "class_weight": "none"} seed 42
  - fit: {"train_accuracy_on_sample": 0.8065, "validation_accuracy": 0.7281, "generalization_gap": 0.0784}
  - versus best: {"best_experiment_id": 1, "prediction_disagreement": 0.1729, "validation_accuracy_of_average": 0.7517}
- #3 `extra_trees` {"n_estimators": 328, "max_depth": 56, "min_samples_leaf": 38, "max_features": 0.8488130052314027, "class_weight": "balanced"} seed 42
  - fit: {"train_accuracy_on_sample": 0.7345, "validation_accuracy": 0.7128, "generalization_gap": 0.0217}
  - versus best: {"best_experiment_id": 1, "prediction_disagreement": 0.1961, "validation_accuracy_of_average": 0.7433}
- #4 `hist_gradient_boosting` {"learning_rate": 0.2773631488980001, "max_iter": 447, "max_leaf_nodes": 48, "min_samples_leaf": 151, "l2_regularization": 14.3186309411218, "early_stopping": false, "class_weight": "none"} seed 42
  - fit: {"train_accuracy_on_sample": 0.9885, "validation_accuracy": 0.7537, "generalization_gap": 0.2348}
  - versus best: {"best_experiment_id": 1, "prediction_disagreement": 0.1433, "validation_accuracy_of_average": 0.7645}
- #5 `extra_trees` {"n_estimators": 487, "max_depth": 64, "min_samples_leaf": 37, "max_features": 0.6045207254888594, "class_weight": "balanced"} seed 42
  - fit: {"train_accuracy_on_sample": 0.746, "validation_accuracy": 0.7123, "generalization_gap": 0.0337}
  - versus best: {"best_experiment_id": 4, "prediction_disagreement": 0.2345, "validation_accuracy_of_average": 0.7631}
- #6 `extra_trees` {"n_estimators": 836, "max_depth": 29, "min_samples_leaf": 16, "max_features": 0.19301136187386214, "class_weight": "balanced"} seed 42
  - fit: {"train_accuracy_on_sample": 0.7915, "validation_accuracy": 0.7217, "generalization_gap": 0.0698}
  - versus best: {"best_experiment_id": 4, "prediction_disagreement": 0.2113, "validation_accuracy_of_average": 0.7591}
- #7 `random_forest` {"n_estimators": 136, "max_depth": 37, "min_samples_leaf": 30, "max_features": 0.6167607150788353, "class_weight": "none"} seed 42
  - fit: {"train_accuracy_on_sample": 0.749, "validation_accuracy": 0.7261, "generalization_gap": 0.0229}
  - versus best: {"best_experiment_id": 4, "prediction_disagreement": 0.2217, "validation_accuracy_of_average": 0.7621}
- #8 `hist_gradient_boosting` {"learning_rate": 0.03176080336833113, "max_iter": 403, "max_leaf_nodes": 25, "min_samples_leaf": 81, "l2_regularization": 12.67651430375356, "early_stopping": false, "class_weight": "balanced"} seed 42
  - fit: {"train_accuracy_on_sample": 0.8445, "validation_accuracy": 0.7325, "generalization_gap": 0.112}
  - versus best: {"best_experiment_id": 4, "prediction_disagreement": 0.1621, "validation_accuracy_of_average": 0.7606}
- #9 `hist_gradient_boosting` {"learning_rate": 0.4534571038758299, "max_iter": 1996, "max_leaf_nodes": 94, "min_samples_leaf": 37, "l2_regularization": 11.888842763877756, "early_stopping": false, "class_weight": "balanced"} seed 42
  - fit: {"train_accuracy_on_sample": 0.9925, "validation_accuracy": 0.7498, "generalization_gap": 0.2427}
  - versus best: {"best_experiment_id": 4, "prediction_disagreement": 0.0739, "validation_accuracy_of_average": 0.7537}
- #10 `hist_gradient_boosting` {"learning_rate": 0.22388532555889007, "max_iter": 1804, "max_leaf_nodes": 49, "min_samples_leaf": 37, "l2_regularization": 5.71208720870136, "early_stopping": false, "class_weight": "none"} seed 42
  - fit: {"train_accuracy_on_sample": 0.9925, "validation_accuracy": 0.7507, "generalization_gap": 0.2418}
  - versus best: {"best_experiment_id": 4, "prediction_disagreement": 0.068, "validation_accuracy_of_average": 0.7547}
- #11 `extra_trees` {"n_estimators": 439, "max_depth": 28, "min_samples_leaf": 14, "max_features": 0.9141434430099272, "class_weight": "none"} seed 42
  - fit: {"train_accuracy_on_sample": 0.7975, "validation_accuracy": 0.7123, "generalization_gap": 0.0852}
  - versus best: {"best_experiment_id": 4, "prediction_disagreement": 0.2236, "validation_accuracy_of_average": 0.7567}
- #12 `extra_trees` {"n_estimators": 337, "max_depth": 63, "min_samples_leaf": 41, "max_features": 0.6697440432535955, "class_weight": "balanced"} seed 42
  - fit: {"train_accuracy_on_sample": 0.741, "validation_accuracy": 0.7099, "generalization_gap": 0.0311}
  - versus best: {"best_experiment_id": 4, "prediction_disagreement": 0.2369, "validation_accuracy_of_average": 0.7631}

## Selection and final model

- Stop: max_experiments_reached — Experiment limit reached
- Selected experiment #4 (`hist_gradient_boosting`), validation accuracy = 0.7537
- Selection rule: highest validation accuracy (0.7537); one standard error on 2030 validation rows = 0.0096
- Final model refit on train + validation: True
- Final model file: `final_model.joblib`
- **Test accuracy = 0.7745** (all: accuracy 0.7745, f1_macro 0.7709, balanced_accuracy 0.7717)

## LLM usage

- No LLM was used (rule-based planner).
