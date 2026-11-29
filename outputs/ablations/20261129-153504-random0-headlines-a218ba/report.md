# Run 20261129-153504-random0-headlines-a218ba

- Mode: **development**, planner: **rules**, elapsed: 39.3 min
- Task: text / binary, metric: `accuracy`
- Hardware: {"cpu_cores": 16, "gpu": true, "gpu_name": "NVIDIA GeForce RTX 5060", "gpu_memory_gb": 7.9}

## Experiments

| # | Algorithm | Validation accuracy | Runtime (s) | Status | Reason given by the planner |
|---:|---|---:|---:|---|---|
| 1 | `transformer_finetune` | 0.5138 | 75.1 | success | random search, seed 0 |
| 2 | `transformer_finetune` | 0.7468 | 301.6 | success | random search, seed 0 |
| 3 | `transformer_finetune` | 0.5372 | 77.2 | success | random search, seed 0 |
| 4 | `transformer_finetune` | 0.6809 | 413.1 | success | random search, seed 0 |
| 5 | `transformer_finetune` | 0.5213 | 104.7 | success | random search, seed 0 |
| 6 | `transformer_finetune` | 0.7553 | 113.2 | success | random search, seed 0 |
| 7 | `transformer_finetune` | 0.7191 | 283.3 | success | random search, seed 0 |
| 8 | `transformer_finetune` | 0.5989 | 173.6 | success | random search, seed 0 |
| 9 | `transformer_finetune` | 0.6979 | 342.6 | success | random search, seed 0 |
| 10 | `transformer_finetune` | 0.5223 | 53.3 | success | random search, seed 0 |
| 11 | `transformer_finetune` | 0.5383 | 150.2 | success | random search, seed 0 |
| 12 | `transformer_finetune` | 0.5117 | 150.9 | success | random search, seed 0 |

Parameters of each experiment:

- #1 `transformer_finetune` {"model_name": "distilroberta-base", "epochs": 2, "learning_rate": 5.768741059346075e-05, "batch_size": 34, "max_length": 248, "pair_swap_augmentation": false, "device": "auto", "encoder_lr_scale": 0.03904518144543981, "freeze_encoder_epochs": 0} seed 42 — best epoch 2; validation score per epoch [0.5117, 0.51383]
  - fit: {"train_accuracy_on_sample": 0.5095, "validation_accuracy": 0.5138, "generalization_gap": -0.0043}
- #2 `transformer_finetune` {"model_name": "distilroberta-base", "epochs": 8, "learning_rate": 7.090850015212836e-05, "batch_size": 25, "max_length": 493, "pair_swap_augmentation": true, "device": "auto", "encoder_lr_scale": 0.16579811725947338, "freeze_encoder_epochs": 3} seed 42 — best epoch 7; validation score per epoch [0.54362, 0.53936, 0.52979, 0.68298, 0.72553, 0.73511, 0.74681, 0.74681]
  - fit: {"train_accuracy_on_sample": 0.8005, "validation_accuracy": 0.7468, "generalization_gap": 0.0537}
  - versus best: {"best_experiment_id": 1, "prediction_disagreement": 0.4947, "validation_accuracy_of_average": 0.7479}
- #3 `transformer_finetune` {"model_name": "distilroberta-base", "epochs": 3, "learning_rate": 1.411459974322314e-05, "batch_size": 62, "max_length": 144, "pair_swap_augmentation": true, "device": "auto", "encoder_lr_scale": 0.03325858503788961, "freeze_encoder_epochs": 1} seed 42 — best epoch 2; validation score per epoch [0.53298, 0.53723, 0.53617]
  - fit: {"train_accuracy_on_sample": 0.496, "validation_accuracy": 0.5372, "generalization_gap": -0.0412}
  - versus best: {"best_experiment_id": 2, "prediction_disagreement": 0.4628, "validation_accuracy_of_average": 0.7468}
- #4 `transformer_finetune` {"model_name": "bert-base-multilingual-cased", "epochs": 7, "learning_rate": 5.59796496071724e-05, "batch_size": 18, "max_length": 190, "pair_swap_augmentation": false, "device": "auto", "encoder_lr_scale": 0.059649985780306114, "freeze_encoder_epochs": 1} seed 42 — best epoch 5; validation score per epoch [0.48191, 0.56489, 0.66277, 0.67979, 0.68085, 0.67872, 0.6734]
  - fit: {"train_accuracy_on_sample": 0.787, "validation_accuracy": 0.6809, "generalization_gap": 0.1061}
  - versus best: {"best_experiment_id": 2, "prediction_disagreement": 0.2362, "validation_accuracy_of_average": 0.7351}
- #5 `transformer_finetune` {"model_name": "roberta-base", "epochs": 8, "learning_rate": 5.520777155747774e-05, "batch_size": 16, "max_length": 307, "pair_swap_augmentation": false, "device": "auto", "encoder_lr_scale": 0.12086125222371946, "freeze_encoder_epochs": 5} seed 42 — best epoch 1; validation score per epoch [0.52128, 0.5117, 0.51915]; COLLAPSED: no better than always predicting the majority class (0.5117); stopped early
  - fit: {"train_accuracy_on_sample": 0.492, "validation_accuracy": 0.5213, "generalization_gap": -0.0293}
  - versus best: {"best_experiment_id": 2, "prediction_disagreement": 0.4787, "validation_accuracy_of_average": 0.7436}
- #6 `transformer_finetune` {"model_name": "roberta-base", "epochs": 2, "learning_rate": 1.33868008248269e-05, "batch_size": 57, "max_length": 507, "pair_swap_augmentation": true, "device": "auto", "encoder_lr_scale": 0.8124029038530991, "freeze_encoder_epochs": 0} seed 42 — best epoch 2; validation score per epoch [0.6383, 0.75532]
  - fit: {"train_accuracy_on_sample": 0.706, "validation_accuracy": 0.7553, "generalization_gap": -0.0493}
  - versus best: {"best_experiment_id": 2, "prediction_disagreement": 0.1915, "validation_accuracy_of_average": 0.7585}
- #7 `transformer_finetune` {"model_name": "distilroberta-base", "epochs": 7, "learning_rate": 2.771815637031422e-05, "batch_size": 19, "max_length": 116, "pair_swap_augmentation": true, "device": "auto", "encoder_lr_scale": 0.3828215130273376, "freeze_encoder_epochs": 4} seed 42 — best epoch 6; validation score per epoch [0.54149, 0.55213, 0.57234, 0.58085, 0.66489, 0.71915, 0.71809]
  - fit: {"train_accuracy_on_sample": 0.6865, "validation_accuracy": 0.7191, "generalization_gap": -0.0326}
  - versus best: {"best_experiment_id": 6, "prediction_disagreement": 0.1702, "validation_accuracy_of_average": 0.7383}
- #8 `transformer_finetune` {"model_name": "distilroberta-base", "epochs": 6, "learning_rate": 4.579765866933418e-05, "batch_size": 26, "max_length": 345, "pair_swap_augmentation": true, "device": "auto", "encoder_lr_scale": 0.013106528790159477, "freeze_encoder_epochs": 4} seed 42 — best epoch 6; validation score per epoch [0.53617, 0.54149, 0.54468, 0.57553, 0.59787, 0.59894]
  - fit: {"train_accuracy_on_sample": 0.584, "validation_accuracy": 0.5989, "generalization_gap": -0.0149}
  - versus best: {"best_experiment_id": 6, "prediction_disagreement": 0.3457, "validation_accuracy_of_average": 0.7553}
- #9 `transformer_finetune` {"model_name": "bert-base-multilingual-cased", "epochs": 8, "learning_rate": 9.274197528424529e-05, "batch_size": 56, "max_length": 510, "pair_swap_augmentation": true, "device": "auto", "encoder_lr_scale": 0.47094660378709585, "freeze_encoder_epochs": 2} seed 42 — best epoch 6; validation score per epoch [0.49043, 0.5117, 0.69468, 0.69255, 0.69043, 0.69787, 0.69574, 0.69681]
  - fit: {"train_accuracy_on_sample": 0.9845, "validation_accuracy": 0.6979, "generalization_gap": 0.2866}
  - versus best: {"best_experiment_id": 6, "prediction_disagreement": 0.2787, "validation_accuracy_of_average": 0.7053}
- #10 `transformer_finetune` {"model_name": "distilroberta-base", "epochs": 3, "learning_rate": 9.567955647928304e-06, "batch_size": 32, "max_length": 371, "pair_swap_augmentation": false, "device": "auto", "encoder_lr_scale": 0.266220739066378, "freeze_encoder_epochs": 2} seed 42 — best epoch 2; validation score per epoch [0.5117, 0.52234, 0.50638]; COLLAPSED: no better than always predicting the majority class (0.5117); stopped early
  - fit: {"train_accuracy_on_sample": 0.49, "validation_accuracy": 0.5223, "generalization_gap": -0.0323}
  - versus best: {"best_experiment_id": 6, "prediction_disagreement": 0.4968, "validation_accuracy_of_average": 0.7457}
- #11 `transformer_finetune` {"model_name": "roberta-base", "epochs": 5, "learning_rate": 3.861378234820422e-05, "batch_size": 27, "max_length": 45, "pair_swap_augmentation": false, "device": "auto", "encoder_lr_scale": 0.01337002107657011, "freeze_encoder_epochs": 3} seed 42 — best epoch 3; validation score per epoch [0.49894, 0.53191, 0.5383, 0.53511, 0.50532]
  - fit: {"train_accuracy_on_sample": 0.5135, "validation_accuracy": 0.5383, "generalization_gap": -0.0248}
  - versus best: {"best_experiment_id": 6, "prediction_disagreement": 0.4809, "validation_accuracy_of_average": 0.7447}
- #12 `transformer_finetune` {"model_name": "bert-base-multilingual-cased", "epochs": 7, "learning_rate": 7.193992749290758e-05, "batch_size": 31, "max_length": 320, "pair_swap_augmentation": false, "device": "auto", "encoder_lr_scale": 0.808275484134338, "freeze_encoder_epochs": 0} seed 42 — best epoch 1; validation score per epoch [0.5117, 0.5117, 0.5117]; COLLAPSED: no better than always predicting the majority class (0.5117); stopped early
  - fit: {"train_accuracy_on_sample": 0.489, "validation_accuracy": 0.5117, "generalization_gap": -0.0227}
  - versus best: {"best_experiment_id": 6, "prediction_disagreement": 0.4968, "validation_accuracy_of_average": 0.7394}

## Selection and final model

- Stop: max_experiments_reached — Experiment limit reached
- Selected experiment #6 (`transformer_finetune`), validation accuracy = 0.7553
- Selection rule: highest validation accuracy (0.7553); one standard error on 940 validation rows = 0.0140
- Final model refit on train + validation: True
- Final model file: `final_model.joblib`
- **Test accuracy = 0.7098** (all: accuracy 0.7098, f1_macro 0.7098, balanced_accuracy 0.7099)

## LLM usage

- No LLM was used (rule-based planner).
