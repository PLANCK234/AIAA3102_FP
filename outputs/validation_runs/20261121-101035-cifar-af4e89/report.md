# Run 20261121-101035-cifar-af4e89

- Mode: **development**, planner: **rules**, elapsed: 0.6 min
- Task: image / multiclass, metric: `accuracy`
- Hardware: {"cpu_cores": 16, "gpu": true, "gpu_name": "NVIDIA GeForce RTX 5060", "gpu_memory_gb": 7.9}

## Experiments

| # | Algorithm | Validation accuracy | Runtime (s) | Status | Reason given by the planner |
|---:|---|---:|---:|---|---|
| 1 | `pretrained_resnet` | 0.8940 | 16.9 | success | Rule-based portfolio: pretrained_resnet |
| 2 | `pretrained_resnet` | 0.6840 | 6.9 | success | Rule-based portfolio: pretrained_resnet |
| 3 | `soft_voting_ensemble` | 0.8940 | 3.6 | success | Rule-based portfolio: average the top three models |

Parameters of each experiment:

- #1 `pretrained_resnet` {"depth": 18, "epochs": 6, "learning_rate": 0.0003, "batch_size": 32, "image_size": 160, "freeze_backbone": false, "augmentation": "crop_flip"} seed 42 — best epoch 6; validation score per epoch [0.808, 0.758, 0.794, 0.866, 0.882, 0.894]
  - fit: {"train_accuracy_on_sample": 0.994, "validation_accuracy": 0.894, "generalization_gap": 0.1}
- #2 `pretrained_resnet` {"depth": 18, "epochs": 4, "learning_rate": 0.0003, "batch_size": 32, "image_size": 160, "freeze_backbone": true, "augmentation": "crop_flip"} seed 42 — best epoch 4; validation score per epoch [0.28, 0.605, 0.672, 0.684]
  - fit: {"train_accuracy_on_sample": 0.7105, "validation_accuracy": 0.684, "generalization_gap": 0.0265}
  - versus best: {"best_experiment_id": 1, "prediction_disagreement": 0.322, "validation_accuracy_of_average": 0.894}
- #3 `soft_voting_ensemble` {"members": [1, 2]} seed 42 — average of experiments [1, 2]
  - fit: {"train_accuracy_on_sample": 0.995, "validation_accuracy": 0.894, "generalization_gap": 0.101}
  - versus best: {"best_experiment_id": 1, "prediction_disagreement": 0.008, "validation_accuracy_of_average": 0.895}

## Selection and final model

- Stop: portfolio_complete — Rule-based portfolio finished
- Selected experiment #1 (`pretrained_resnet`), validation accuracy = 0.8940
- Selection rule: highest validation accuracy (0.8940); one standard error on 1000 validation rows = 0.0097
- Final model refit on train + validation: True
- Final model file: `final_model.joblib`
- **Test accuracy = 0.8775** (all: accuracy 0.8775, f1_macro 0.8779, balanced_accuracy 0.8784)

## LLM usage

- No LLM was used (rule-based planner).
