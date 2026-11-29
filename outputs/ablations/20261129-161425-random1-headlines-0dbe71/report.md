# Run 20261129-161425-random1-headlines-0dbe71

- Mode: **development**, planner: **rules**, elapsed: 40.4 min
- Task: text / binary, metric: `accuracy`
- Hardware: {"cpu_cores": 16, "gpu": true, "gpu_name": "NVIDIA GeForce RTX 5060", "gpu_memory_gb": 7.9}

## Experiments

| # | Algorithm | Validation accuracy | Runtime (s) | Status | Reason given by the planner |
|---:|---|---:|---:|---|---|
| 1 | `transformer_finetune` | 0.7681 | 215.0 | success | random search, seed 1 |
| 2 | `transformer_finetune` | 0.5266 | 66.1 | success | random search, seed 1 |
| 3 | `transformer_finetune` | 0.5287 | 85.7 | success | random search, seed 1 |
| 4 | `transformer_finetune` | 0.6085 | 219.3 | success | random search, seed 1 |
| 5 | `transformer_finetune` | 0.5521 | 109.4 | success | random search, seed 1 |
| 6 | `transformer_finetune` | 0.7096 | 333.2 | success | random search, seed 1 |
| 7 | `transformer_finetune` | 0.6340 | 139.1 | success | random search, seed 1 |
| 8 | `transformer_finetune` | 0.7670 | 281.9 | success | random search, seed 1 |
| 9 | `transformer_finetune` | 0.6277 | 235.0 | success | random search, seed 1 |
| 10 | `transformer_finetune` | 0.7138 | 312.9 | success | random search, seed 1 |
| 11 | `transformer_finetune` | 0.6649 | 188.7 | success | random search, seed 1 |
| 12 | `transformer_finetune` | 0.5404 | 136.8 | success | random search, seed 1 |

Parameters of each experiment:

- #1 `transformer_finetune` {"model_name": "roberta-base", "epochs": 6, "learning_rate": 6.084939315909748e-05, "batch_size": 57, "max_length": 437, "pair_swap_augmentation": true, "device": "auto", "encoder_lr_scale": 0.1092773013187091, "freeze_encoder_epochs": 2} seed 42 — best epoch 6; validation score per epoch [0.5766, 0.58191, 0.73617, 0.75426, 0.76064, 0.76809]
  - fit: {"train_accuracy_on_sample": 0.7895, "validation_accuracy": 0.7681, "generalization_gap": 0.0214}
- #2 `transformer_finetune` {"model_name": "distilroberta-base", "epochs": 4, "learning_rate": 3.0474723600393488e-05, "batch_size": 33, "max_length": 77, "pair_swap_augmentation": false, "device": "auto", "encoder_lr_scale": 0.021548374677980795, "freeze_encoder_epochs": 1} seed 42 — best epoch 1; validation score per epoch [0.5266, 0.50957, 0.51064]; COLLAPSED: no better than always predicting the majority class (0.5117); stopped early
  - fit: {"train_accuracy_on_sample": 0.4985, "validation_accuracy": 0.5266, "generalization_gap": -0.0281}
  - versus best: {"best_experiment_id": 1, "prediction_disagreement": 0.4798, "validation_accuracy_of_average": 0.7691}
- #3 `transformer_finetune` {"model_name": "roberta-base", "epochs": 3, "learning_rate": 3.836443628766534e-05, "batch_size": 56, "max_length": 507, "pair_swap_augmentation": false, "device": "auto", "encoder_lr_scale": 0.013280522115881216, "freeze_encoder_epochs": 1} seed 42 — best epoch 2; validation score per epoch [0.51489, 0.52872, 0.51383]; COLLAPSED: no better than always predicting the majority class (0.5117); stopped early
  - fit: {"train_accuracy_on_sample": 0.4935, "validation_accuracy": 0.5287, "generalization_gap": -0.0352}
  - versus best: {"best_experiment_id": 1, "prediction_disagreement": 0.4777, "validation_accuracy_of_average": 0.7702}
- #4 `transformer_finetune` {"model_name": "distilroberta-base", "epochs": 6, "learning_rate": 9.975692635993533e-05, "batch_size": 15, "max_length": 118, "pair_swap_augmentation": true, "device": "auto", "encoder_lr_scale": 0.019720673661582387, "freeze_encoder_epochs": 5} seed 42 — best epoch 6; validation score per epoch [0.57128, 0.54043, 0.54681, 0.57766, 0.59787, 0.60851]
  - fit: {"train_accuracy_on_sample": 0.5975, "validation_accuracy": 0.6085, "generalization_gap": -0.011}
  - versus best: {"best_experiment_id": 1, "prediction_disagreement": 0.3404, "validation_accuracy_of_average": 0.7681}
- #5 `transformer_finetune` {"model_name": "roberta-base", "epochs": 5, "learning_rate": 9.881105033031251e-05, "batch_size": 30, "max_length": 80, "pair_swap_augmentation": false, "device": "auto", "encoder_lr_scale": 0.12751540973358255, "freeze_encoder_epochs": 4} seed 42 — best epoch 5; validation score per epoch [0.52447, 0.5117, 0.54468, 0.54468, 0.55213]
  - fit: {"train_accuracy_on_sample": 0.5325, "validation_accuracy": 0.5521, "generalization_gap": -0.0196}
  - versus best: {"best_experiment_id": 1, "prediction_disagreement": 0.4713, "validation_accuracy_of_average": 0.7713}
- #6 `transformer_finetune` {"model_name": "bert-base-multilingual-cased", "epochs": 7, "learning_rate": 8.052544664513694e-05, "batch_size": 18, "max_length": 508, "pair_swap_augmentation": false, "device": "auto", "encoder_lr_scale": 0.1725138282872595, "freeze_encoder_epochs": 2} seed 42 — best epoch 5; validation score per epoch [0.48404, 0.50957, 0.59149, 0.68936, 0.70957, 0.70638, 0.68723]
  - fit: {"train_accuracy_on_sample": 0.842, "validation_accuracy": 0.7096, "generalization_gap": 0.1324}
  - versus best: {"best_experiment_id": 1, "prediction_disagreement": 0.2479, "validation_accuracy_of_average": 0.7585}
- #7 `transformer_finetune` {"model_name": "roberta-base", "epochs": 4, "learning_rate": 6.669423923019209e-05, "batch_size": 59, "max_length": 318, "pair_swap_augmentation": true, "device": "auto", "encoder_lr_scale": 0.21786388473521737, "freeze_encoder_epochs": 3} seed 42 — best epoch 4; validation score per epoch [0.55957, 0.5734, 0.59574, 0.63404]
  - fit: {"train_accuracy_on_sample": 0.6245, "validation_accuracy": 0.634, "generalization_gap": -0.0095}
  - versus best: {"best_experiment_id": 1, "prediction_disagreement": 0.2872, "validation_accuracy_of_average": 0.767}
- #8 `transformer_finetune` {"model_name": "roberta-base", "epochs": 6, "learning_rate": 8.016194965957332e-05, "batch_size": 41, "max_length": 284, "pair_swap_augmentation": true, "device": "auto", "encoder_lr_scale": 0.17882625939114805, "freeze_encoder_epochs": 1} seed 42 — best epoch 3; validation score per epoch [0.61383, 0.75745, 0.76702, 0.7617, 0.75957, 0.75532]; stopped early: no validation improvement for several epochs
  - fit: {"train_accuracy_on_sample": 0.8835, "validation_accuracy": 0.767, "generalization_gap": 0.1165}
  - versus best: {"best_experiment_id": 1, "prediction_disagreement": 0.0883, "validation_accuracy_of_average": 0.7755}
- #9 `transformer_finetune` {"model_name": "bert-base-multilingual-cased", "epochs": 8, "learning_rate": 7.312861677776976e-05, "batch_size": 29, "max_length": 27, "pair_swap_augmentation": false, "device": "auto", "encoder_lr_scale": 0.03221730957630323, "freeze_encoder_epochs": 2} seed 42 — best epoch 8; validation score per epoch [0.48191, 0.48511, 0.55426, 0.55532, 0.57766, 0.59681, 0.61915, 0.62766]
  - fit: {"train_accuracy_on_sample": 0.663, "validation_accuracy": 0.6277, "generalization_gap": 0.0353}
  - versus best: {"best_experiment_id": 1, "prediction_disagreement": 0.3745, "validation_accuracy_of_average": 0.7447}
- #10 `transformer_finetune` {"model_name": "distilroberta-base", "epochs": 6, "learning_rate": 8.213093042736147e-05, "batch_size": 18, "max_length": 402, "pair_swap_augmentation": true, "device": "auto", "encoder_lr_scale": 0.03307570365322314, "freeze_encoder_epochs": 0} seed 42 — best epoch 5; validation score per epoch [0.53191, 0.6, 0.6117, 0.68298, 0.71383, 0.7117]
  - fit: {"train_accuracy_on_sample": 0.689, "validation_accuracy": 0.7138, "generalization_gap": -0.0248}
  - versus best: {"best_experiment_id": 1, "prediction_disagreement": 0.1989, "validation_accuracy_of_average": 0.766}
- #11 `transformer_finetune` {"model_name": "bert-base-multilingual-cased", "epochs": 6, "learning_rate": 8.933332134324015e-05, "batch_size": 64, "max_length": 250, "pair_swap_augmentation": false, "device": "auto", "encoder_lr_scale": 0.09316493993754542, "freeze_encoder_epochs": 1} seed 42 — best epoch 6; validation score per epoch [0.49043, 0.57234, 0.62553, 0.65213, 0.6617, 0.66489]
  - fit: {"train_accuracy_on_sample": 0.7815, "validation_accuracy": 0.6649, "generalization_gap": 0.1166}
  - versus best: {"best_experiment_id": 1, "prediction_disagreement": 0.2777, "validation_accuracy_of_average": 0.7351}
- #12 `transformer_finetune` {"model_name": "bert-base-multilingual-cased", "epochs": 2, "learning_rate": 8.419597385851822e-05, "batch_size": 46, "max_length": 361, "pair_swap_augmentation": true, "device": "auto", "encoder_lr_scale": 0.012142301445413391, "freeze_encoder_epochs": 1} seed 42 — best epoch 2; validation score per epoch [0.50638, 0.54043]
  - fit: {"train_accuracy_on_sample": 0.5395, "validation_accuracy": 0.5404, "generalization_gap": -0.0009}
  - versus best: {"best_experiment_id": 1, "prediction_disagreement": 0.4681, "validation_accuracy_of_average": 0.7681}

## Selection and final model

- Stop: max_experiments_reached — Experiment limit reached
- Selected experiment #1 (`transformer_finetune`), validation accuracy = 0.7681
- Selection rule: highest validation accuracy (0.7681); one standard error on 940 validation rows = 0.0138
- Final model refit on train + validation: True
- Final model file: `final_model.joblib`
- **Test accuracy = 0.7512** (all: accuracy 0.7512, f1_macro 0.7512, balanced_accuracy 0.7513)

## LLM usage

- No LLM was used (rule-based planner).
