# Run 20261129-150155-rules-headlines-e9df77

- Mode: **development**, planner: **rules**, elapsed: 9.6 min
- Task: text / binary, metric: `accuracy`
- Hardware: {"cpu_cores": 16, "gpu": true, "gpu_name": "NVIDIA GeForce RTX 5060", "gpu_memory_gb": 7.9}

## Experiments

| # | Algorithm | Validation accuracy | Runtime (s) | Status | Reason given by the planner |
|---:|---|---:|---:|---|---|
| 1 | `transformer_finetune` | 0.5223 | 118.2 | success | Rule-based portfolio: transformer_finetune |
| 2 | `transformer_finetune` | 0.7372 | 171.0 | success | Rule-based portfolio: transformer_finetune |
| 3 | `transformer_finetune` | 0.7585 | 140.0 | success | Rule-based portfolio: transformer_finetune |
| 4 | `soft_voting_ensemble` | 0.7500 | 85.3 | success | Rule-based portfolio: average the top three models |

Parameters of each experiment:

- #1 `transformer_finetune` {"model_name": "distilroberta-base", "epochs": 3, "learning_rate": 1e-05, "batch_size": 32, "max_length": 128, "pair_swap_augmentation": false, "device": "auto", "encoder_lr_scale": 1.0, "freeze_encoder_epochs": 0} seed 42 — best epoch 2; validation score per epoch [0.52128, 0.52234, 0.50638]; COLLAPSED: no better than always predicting the majority class (0.5117); stopped early
  - fit: {"train_accuracy_on_sample": 0.5275, "validation_accuracy": 0.5223, "generalization_gap": 0.0052}
- #2 `transformer_finetune` {"model_name": "roberta-base", "epochs": 3, "learning_rate": 1e-05, "batch_size": 32, "max_length": 128, "pair_swap_augmentation": false, "device": "auto", "encoder_lr_scale": 1.0, "freeze_encoder_epochs": 0} seed 42 — best epoch 3; validation score per epoch [0.54468, 0.65106, 0.73723]
  - fit: {"train_accuracy_on_sample": 0.7365, "validation_accuracy": 0.7372, "generalization_gap": -0.0007}
  - versus best: {"best_experiment_id": 1, "prediction_disagreement": 0.4957, "validation_accuracy_of_average": 0.7383}
- #3 `transformer_finetune` {"model_name": "roberta-base", "epochs": 4, "learning_rate": 1e-05, "batch_size": 32, "max_length": 256, "pair_swap_augmentation": false, "device": "auto", "encoder_lr_scale": 1.0, "freeze_encoder_epochs": 0} seed 42 — best epoch 4; validation score per epoch [0.55426, 0.65319, 0.74149, 0.75851]
  - fit: {"train_accuracy_on_sample": 0.8005, "validation_accuracy": 0.7585, "generalization_gap": 0.042}
  - versus best: {"best_experiment_id": 2, "prediction_disagreement": 0.1085, "validation_accuracy_of_average": 0.7511}
- #4 `soft_voting_ensemble` {"members": [1, 2, 3]} seed 42 — average of experiments [1, 2, 3]
  - fit: {"train_accuracy_on_sample": 0.78, "validation_accuracy": 0.75, "generalization_gap": 0.03}
  - versus best: {"best_experiment_id": 3, "prediction_disagreement": 0.0426, "validation_accuracy_of_average": 0.7585}

## Selection and final model

- Stop: portfolio_complete — Rule-based portfolio finished
- Selected experiment #3 (`transformer_finetune`), validation accuracy = 0.7585
- Selection rule: highest validation accuracy (0.7585); one standard error on 940 validation rows = 0.0140
- Final model refit on train + validation: True
- Final model file: `final_model.joblib`
- **Test accuracy = 0.7293** (all: accuracy 0.7293, f1_macro 0.7292, balanced_accuracy 0.7293)

## LLM usage

- No LLM was used (rule-based planner).
