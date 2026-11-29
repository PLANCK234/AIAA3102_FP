# Run 20261129-151227-random4-coupon-c23cf2

- Mode: **development**, planner: **rules**, elapsed: 4.2 min
- Task: tabular / binary, metric: `accuracy`
- Hardware: {"cpu_cores": 16, "gpu": true, "gpu_name": "NVIDIA GeForce RTX 5060", "gpu_memory_gb": 7.9}

## Experiments

| # | Algorithm | Validation accuracy | Runtime (s) | Status | Reason given by the planner |
|---:|---|---:|---:|---|---|
| 1 | `extra_trees` | 0.7325 | 3.9 | success | random search, seed 4 |
| 2 | `extra_trees` | 0.7335 | 30.5 | success | random search, seed 4 |
| 3 | `extra_trees` | 0.7163 | 7.1 | success | random search, seed 4 |
| 4 | `extra_trees` | 0.7365 | 10.0 | success | random search, seed 4 |
| 5 | `random_forest` | 0.7084 | 0.6 | success | random search, seed 4 |
| 6 | `extra_trees` | 0.7335 | 14.5 | success | random search, seed 4 |
| 7 | `hist_gradient_boosting` | 0.7291 | 1.0 | success | random search, seed 4 |
| 8 | `extra_trees` | 0.7222 | 42.3 | success | random search, seed 4 |
| 9 | `extra_trees` | 0.6227 | 2.7 | success | random search, seed 4 |
| 10 | `hist_gradient_boosting` | 0.7552 | 2.0 | success | random search, seed 4 |
| 11 | `hist_gradient_boosting` | 0.7463 | 4.5 | success | random search, seed 4 |
| 12 | `extra_trees` | 0.7113 | 7.3 | success | random search, seed 4 |

Parameters of each experiment:

- #1 `extra_trees` {"n_estimators": 150, "max_depth": 22, "min_samples_leaf": 6, "max_features": 0.6769175087976973, "class_weight": "none"} seed 42
  - fit: {"train_accuracy_on_sample": 0.911, "validation_accuracy": 0.7325, "generalization_gap": 0.1785}
- #2 `extra_trees` {"n_estimators": 983, "max_depth": 19, "min_samples_leaf": 3, "max_features": 0.7255568003834207, "class_weight": "none"} seed 42
  - fit: {"train_accuracy_on_sample": 0.9695, "validation_accuracy": 0.7335, "generalization_gap": 0.236}
  - versus best: {"best_experiment_id": 1, "prediction_disagreement": 0.0778, "validation_accuracy_of_average": 0.735}
- #3 `extra_trees` {"n_estimators": 886, "max_depth": 8, "min_samples_leaf": 12, "max_features": 0.7001172616277137, "class_weight": "balanced"} seed 42
  - fit: {"train_accuracy_on_sample": 0.7405, "validation_accuracy": 0.7163, "generalization_gap": 0.0242}
  - versus best: {"best_experiment_id": 2, "prediction_disagreement": 0.1926, "validation_accuracy_of_average": 0.7369}
- #4 `extra_trees` {"n_estimators": 734, "max_depth": 35, "min_samples_leaf": 19, "max_features": 0.530474064471199, "class_weight": "none"} seed 42
  - fit: {"train_accuracy_on_sample": 0.787, "validation_accuracy": 0.7365, "generalization_gap": 0.0505}
  - versus best: {"best_experiment_id": 2, "prediction_disagreement": 0.1448, "validation_accuracy_of_average": 0.7374}
- #5 `random_forest` {"n_estimators": 113, "max_depth": 26, "min_samples_leaf": 37, "max_features": 0.4025725676145859, "class_weight": "none"} seed 42
  - fit: {"train_accuracy_on_sample": 0.7375, "validation_accuracy": 0.7084, "generalization_gap": 0.0291}
  - versus best: {"best_experiment_id": 4, "prediction_disagreement": 0.0744, "validation_accuracy_of_average": 0.7325}
- #6 `extra_trees` {"n_estimators": 887, "max_depth": 16, "min_samples_leaf": 11, "max_features": 0.2454702377182746, "class_weight": "balanced"} seed 42
  - fit: {"train_accuracy_on_sample": 0.827, "validation_accuracy": 0.7335, "generalization_gap": 0.0935}
  - versus best: {"best_experiment_id": 4, "prediction_disagreement": 0.064, "validation_accuracy_of_average": 0.7369}
- #7 `hist_gradient_boosting` {"learning_rate": 0.4835621611109919, "max_iter": 816, "max_leaf_nodes": 10, "min_samples_leaf": 154, "l2_regularization": 16.775576739602947, "early_stopping": true, "class_weight": "none"} seed 42
  - fit: {"train_accuracy_on_sample": 0.823, "validation_accuracy": 0.7291, "generalization_gap": 0.0939}
  - versus best: {"best_experiment_id": 4, "prediction_disagreement": 0.1611, "validation_accuracy_of_average": 0.7384}
- #8 `extra_trees` {"n_estimators": 739, "max_depth": 12, "min_samples_leaf": 8, "max_features": 0.7577904836456629, "class_weight": "balanced"} seed 42
  - fit: {"train_accuracy_on_sample": 0.847, "validation_accuracy": 0.7222, "generalization_gap": 0.1248}
  - versus best: {"best_experiment_id": 4, "prediction_disagreement": 0.1049, "validation_accuracy_of_average": 0.733}
- #9 `extra_trees` {"n_estimators": 711, "max_depth": 1, "min_samples_leaf": 34, "max_features": 0.46712047005219903, "class_weight": "balanced"} seed 42
  - fit: {"train_accuracy_on_sample": 0.613, "validation_accuracy": 0.6227, "generalization_gap": -0.0097}
  - versus best: {"best_experiment_id": 4, "prediction_disagreement": 0.3365, "validation_accuracy_of_average": 0.733}
- #10 `hist_gradient_boosting` {"learning_rate": 0.2408997751570293, "max_iter": 993, "max_leaf_nodes": 84, "min_samples_leaf": 10, "l2_regularization": 8.586871802282163, "early_stopping": true, "class_weight": "none"} seed 42
  - fit: {"train_accuracy_on_sample": 0.903, "validation_accuracy": 0.7552, "generalization_gap": 0.1478}
  - versus best: {"best_experiment_id": 4, "prediction_disagreement": 0.1557, "validation_accuracy_of_average": 0.7493}
- #11 `hist_gradient_boosting` {"learning_rate": 0.3720840235009305, "max_iter": 327, "max_leaf_nodes": 38, "min_samples_leaf": 121, "l2_regularization": 7.437779364982626, "early_stopping": false, "class_weight": "none"} seed 42
  - fit: {"train_accuracy_on_sample": 0.99, "validation_accuracy": 0.7463, "generalization_gap": 0.2437}
  - versus best: {"best_experiment_id": 10, "prediction_disagreement": 0.1498, "validation_accuracy_of_average": 0.7527}
- #12 `extra_trees` {"n_estimators": 929, "max_depth": 9, "min_samples_leaf": 22, "max_features": 0.14584227781425285, "class_weight": "balanced"} seed 42
  - fit: {"train_accuracy_on_sample": 0.747, "validation_accuracy": 0.7113, "generalization_gap": 0.0357}
  - versus best: {"best_experiment_id": 10, "prediction_disagreement": 0.1887, "validation_accuracy_of_average": 0.7498}

## Selection and final model

- Stop: max_experiments_reached — Experiment limit reached
- Selected experiment #10 (`hist_gradient_boosting`), validation accuracy = 0.7552
- Selection rule: highest validation accuracy (0.7552); one standard error on 2030 validation rows = 0.0095
- Final model refit on train + validation: True
- Final model file: `final_model.joblib`
- **Test accuracy = 0.7694** (all: accuracy 0.7694, f1_macro 0.7640, balanced_accuracy 0.7630)

## LLM usage

- No LLM was used (rule-based planner).
