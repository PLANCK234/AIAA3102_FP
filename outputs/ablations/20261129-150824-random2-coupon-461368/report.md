# Run 20261129-150824-random2-coupon-461368

- Mode: **development**, planner: **rules**, elapsed: 2.0 min
- Task: tabular / binary, metric: `accuracy`
- Hardware: {"cpu_cores": 16, "gpu": true, "gpu_name": "NVIDIA GeForce RTX 5060", "gpu_memory_gb": 7.9}

## Experiments

| # | Algorithm | Validation accuracy | Runtime (s) | Status | Reason given by the planner |
|---:|---|---:|---:|---|---|
| 1 | `extra_trees` | 0.7345 | 12.0 | success | random search, seed 2 |
| 2 | `extra_trees` | 0.7330 | 1.6 | success | random search, seed 2 |
| 3 | `hist_gradient_boosting` | 0.7493 | 8.2 | success | random search, seed 2 |
| 4 | `hist_gradient_boosting` | 0.7399 | 0.5 | success | random search, seed 2 |
| 5 | `extra_trees` | 0.7207 | 3.7 | success | random search, seed 2 |
| 6 | `hist_gradient_boosting` | 0.7404 | 4.7 | success | random search, seed 2 |
| 7 | `extra_trees` | 0.7094 | 0.5 | success | random search, seed 2 |
| 8 | `extra_trees` | 0.7069 | 1.9 | success | random search, seed 2 |
| 9 | `random_forest` | 0.7212 | 2.7 | success | random search, seed 2 |
| 10 | `extra_trees` | 0.7054 | 5.7 | success | random search, seed 2 |
| 11 | `extra_trees` | 0.7113 | 3.3 | success | random search, seed 2 |
| 12 | `extra_trees` | 0.7153 | 2.8 | success | random search, seed 2 |

Parameters of each experiment:

- #1 `extra_trees` {"n_estimators": 448, "max_depth": 62, "min_samples_leaf": 4, "max_features": 0.6422939806876656, "class_weight": "balanced"} seed 42
  - fit: {"train_accuracy_on_sample": 0.9595, "validation_accuracy": 0.7345, "generalization_gap": 0.225}
- #2 `extra_trees` {"n_estimators": 163, "max_depth": 32, "min_samples_leaf": 6, "max_features": 0.1547002965888798, "class_weight": "none"} seed 42
  - fit: {"train_accuracy_on_sample": 0.8805, "validation_accuracy": 0.733, "generalization_gap": 0.1475}
  - versus best: {"best_experiment_id": 1, "prediction_disagreement": 0.1108, "validation_accuracy_of_average": 0.7389}
- #3 `hist_gradient_boosting` {"learning_rate": 0.34160660823045497, "max_iter": 1706, "max_leaf_nodes": 122, "min_samples_leaf": 94, "l2_regularization": 10.57953440418261, "early_stopping": false, "class_weight": "none"} seed 42
  - fit: {"train_accuracy_on_sample": 0.9935, "validation_accuracy": 0.7493, "generalization_gap": 0.2442}
  - versus best: {"best_experiment_id": 1, "prediction_disagreement": 0.1724, "validation_accuracy_of_average": 0.7517}
- #4 `hist_gradient_boosting` {"learning_rate": 0.18034719743513866, "max_iter": 1435, "max_leaf_nodes": 73, "min_samples_leaf": 23, "l2_regularization": 19.550261594358854, "early_stopping": true, "class_weight": "balanced"} seed 42
  - fit: {"train_accuracy_on_sample": 0.8745, "validation_accuracy": 0.7399, "generalization_gap": 0.1346}
  - versus best: {"best_experiment_id": 3, "prediction_disagreement": 0.1719, "validation_accuracy_of_average": 0.7532}
- #5 `extra_trees` {"n_estimators": 479, "max_depth": 16, "min_samples_leaf": 24, "max_features": 0.3623259758954735, "class_weight": "balanced"} seed 42
  - fit: {"train_accuracy_on_sample": 0.7655, "validation_accuracy": 0.7207, "generalization_gap": 0.0448}
  - versus best: {"best_experiment_id": 3, "prediction_disagreement": 0.2305, "validation_accuracy_of_average": 0.7512}
- #6 `hist_gradient_boosting` {"learning_rate": 0.20649835061664598, "max_iter": 1508, "max_leaf_nodes": 40, "min_samples_leaf": 185, "l2_regularization": 2.3331552458079208, "early_stopping": false, "class_weight": "none"} seed 42
  - fit: {"train_accuracy_on_sample": 0.9925, "validation_accuracy": 0.7404, "generalization_gap": 0.2521}
  - versus best: {"best_experiment_id": 3, "prediction_disagreement": 0.0621, "validation_accuracy_of_average": 0.7478}
- #7 `extra_trees` {"n_estimators": 68, "max_depth": 44, "min_samples_leaf": 27, "max_features": 0.1286356294399811, "class_weight": "balanced"} seed 42
  - fit: {"train_accuracy_on_sample": 0.755, "validation_accuracy": 0.7094, "generalization_gap": 0.0456}
  - versus best: {"best_experiment_id": 3, "prediction_disagreement": 0.2458, "validation_accuracy_of_average": 0.7488}
- #8 `extra_trees` {"n_estimators": 557, "max_depth": 44, "min_samples_leaf": 38, "max_features": 0.10832806327985402, "class_weight": "balanced"} seed 42
  - fit: {"train_accuracy_on_sample": 0.742, "validation_accuracy": 0.7069, "generalization_gap": 0.0351}
  - versus best: {"best_experiment_id": 3, "prediction_disagreement": 0.2493, "validation_accuracy_of_average": 0.7493}
- #9 `random_forest` {"n_estimators": 505, "max_depth": 18, "min_samples_leaf": 26, "max_features": 0.41192662684160997, "class_weight": "none"} seed 42
  - fit: {"train_accuracy_on_sample": 0.7505, "validation_accuracy": 0.7212, "generalization_gap": 0.0293}
  - versus best: {"best_experiment_id": 3, "prediction_disagreement": 0.2448, "validation_accuracy_of_average": 0.7517}
- #10 `extra_trees` {"n_estimators": 366, "max_depth": 57, "min_samples_leaf": 21, "max_features": 0.9827393475033991, "class_weight": "balanced"} seed 42
  - fit: {"train_accuracy_on_sample": 0.7625, "validation_accuracy": 0.7054, "generalization_gap": 0.0571}
  - versus best: {"best_experiment_id": 3, "prediction_disagreement": 0.2517, "validation_accuracy_of_average": 0.7532}
- #11 `extra_trees` {"n_estimators": 256, "max_depth": 20, "min_samples_leaf": 26, "max_features": 0.9084391804022123, "class_weight": "balanced"} seed 42
  - fit: {"train_accuracy_on_sample": 0.7485, "validation_accuracy": 0.7113, "generalization_gap": 0.0372}
  - versus best: {"best_experiment_id": 3, "prediction_disagreement": 0.2547, "validation_accuracy_of_average": 0.7517}
- #12 `extra_trees` {"n_estimators": 617, "max_depth": 52, "min_samples_leaf": 37, "max_features": 0.3044615526614422, "class_weight": "balanced"} seed 42
  - fit: {"train_accuracy_on_sample": 0.7445, "validation_accuracy": 0.7153, "generalization_gap": 0.0292}
  - versus best: {"best_experiment_id": 3, "prediction_disagreement": 0.2389, "validation_accuracy_of_average": 0.7512}

## Selection and final model

- Stop: max_experiments_reached — Experiment limit reached
- Selected experiment #3 (`hist_gradient_boosting`), validation accuracy = 0.7493
- Selection rule: highest validation accuracy (0.7493); one standard error on 2030 validation rows = 0.0096
- Final model refit on train + validation: True
- Final model file: `final_model.joblib`
- **Test accuracy = 0.7737** (all: accuracy 0.7737, f1_macro 0.7701, balanced_accuracy 0.7710)

## LLM usage

- No LLM was used (rule-based planner).
