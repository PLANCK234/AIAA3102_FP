# Run 20261121-100558-news-fd8506

- Mode: **development**, planner: **rules**, elapsed: 4.6 min
- Task: text / multiclass, metric: `f1_macro`
- Hardware: {"cpu_cores": 16, "gpu": true, "gpu_name": "NVIDIA GeForce RTX 5060", "gpu_memory_gb": 7.9}

## Experiments

| # | Algorithm | Validation f1_macro | Runtime (s) | Status | Reason given by the planner |
|---:|---|---:|---:|---|---|
| 1 | `transformer_finetune` | 0.8709 | 32.5 | success | Rule-based portfolio: transformer_finetune |
| 2 | `transformer_finetune` | 0.8971 | 47.7 | success | Rule-based portfolio: transformer_finetune |
| 3 | `transformer_finetune` | 0.9027 | 86.0 | success | Rule-based portfolio: transformer_finetune |
| 4 | `soft_voting_ensemble` | 0.9007 | 55.6 | success | Rule-based portfolio: average the top three models |

Parameters of each experiment:

- #1 `transformer_finetune` {"model_name": "distilroberta-base", "epochs": 3, "learning_rate": 1e-05, "batch_size": 32, "max_length": 128, "pair_swap_augmentation": false, "device": "auto", "encoder_lr_scale": 1.0, "freeze_encoder_epochs": 0} seed 42 — best epoch 3; validation score per epoch [0.8521, 0.86849, 0.87094]
  - fit: {"train_f1_macro_on_sample": 0.8992, "validation_f1_macro": 0.8709, "generalization_gap": 0.0283}
- #2 `transformer_finetune` {"model_name": "roberta-base", "epochs": 3, "learning_rate": 1e-05, "batch_size": 32, "max_length": 128, "pair_swap_augmentation": false, "device": "auto", "encoder_lr_scale": 1.0, "freeze_encoder_epochs": 0} seed 42 — best epoch 3; validation score per epoch [0.86699, 0.88864, 0.89714]
  - fit: {"train_f1_macro_on_sample": 0.9246, "validation_f1_macro": 0.8971, "generalization_gap": 0.0275}
  - versus best: {"best_experiment_id": 1, "prediction_disagreement": 0.0683, "validation_f1_macro_of_average": 0.8904}
- #3 `transformer_finetune` {"model_name": "roberta-base", "epochs": 4, "learning_rate": 1e-05, "batch_size": 32, "max_length": 256, "pair_swap_augmentation": false, "device": "auto", "encoder_lr_scale": 1.0, "freeze_encoder_epochs": 0} seed 42 — best epoch 2; validation score per epoch [0.87931, 0.90272, 0.90037, 0.90215]
  - fit: {"train_f1_macro_on_sample": 0.9272, "validation_f1_macro": 0.9027, "generalization_gap": 0.0245}
  - versus best: {"best_experiment_id": 2, "prediction_disagreement": 0.0367, "validation_f1_macro_of_average": 0.9009}
- #4 `soft_voting_ensemble` {"members": [1, 2, 3]} seed 42 — average of experiments [1, 2, 3]
  - fit: {"train_f1_macro_on_sample": 0.9229, "validation_f1_macro": 0.9007, "generalization_gap": 0.0223}
  - versus best: {"best_experiment_id": 3, "prediction_disagreement": 0.025, "validation_f1_macro_of_average": 0.9046}

## Selection and final model

- Stop: portfolio_complete — Rule-based portfolio finished
- Selected experiment #3 (`transformer_finetune`), validation f1_macro = 0.9027
- Selection rule: highest validation f1_macro (0.9027); one standard error on 600 validation rows = 0.0121
- Final model refit on train + validation: True
- Final model file: `final_model.joblib`
- **Test f1_macro = 0.8915** (all: accuracy 0.8908, f1_macro 0.8915, balanced_accuracy 0.8936)

## LLM usage

- No LLM was used (rule-based planner).
