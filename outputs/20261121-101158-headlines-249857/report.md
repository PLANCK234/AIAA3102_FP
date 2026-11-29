# Run 20261121-101158-headlines-249857

- Mode: **formal**, planner: **llm**, elapsed: 64.8 min
- Task: text / binary, metric: `accuracy`
- Hardware: {"cpu_cores": 16, "gpu": true, "gpu_name": "NVIDIA GeForce RTX 5060", "gpu_memory_gb": 7.9}

## Experiments

| # | Algorithm | Validation accuracy | Runtime (s) | Status | Reason given by the planner |
|---:|---|---:|---:|---|---|
| 1 | `transformer_finetune` | 0.5223 | 54.0 | success | No experiments have been run yet, so the first priority is a strong pretrained transformer baseline. The data is balanced (majority fraction 0.503) and validation SE is 0.0141, so I need a reference score before any representation or training tweaks. Prior evidence says base-size transformers often  |
| 2 | `transformer_finetune` | 0.6979 | 112.6 | success | Experiment 1 collapsed to chance (0.5223 vs validation majority 0.5117, SE 0.0163) with training loss barely moving. The paired headlines are near-paraphrases and the examples strongly suggest the label compares the two headlines, so the missing pair-swap augmentation is the prime suspect; prior evi |
| 3 | `transformer_finetune` | 0.7521 | 190.2 | success | Experiment 1 without pair-swap collapsed to 0.5223; experiment 2 with pair-swap and distilroberta-base reached 0.6979. The remaining bottleneck is model capacity: distilroberta-base is the smallest encoder and its confident mistakes are subtle paraphrase comparisons. A larger pretrained model (rober |
| 4 | `transformer_finetune` | 0.7521 | 186.9 | success | Experiment 3 (roberta-base, pair-swap, lr 1e-5, max_length 128) is best at 0.75213, but headline_B reaches 195 characters while max_length is 128, so some inputs are truncated. The exp2+exp3 ensemble average is only 0.7543, within the 0.0141 validation SE, so an ensemble is not useful yet. The untri |
| 5 | `transformer_finetune` | 0.7809 | 358.8 | success | Best is exp3/4 at 0.75213. Exp4 showed max_length 196 does not change the score, and the exp2+exp3 ensemble average 0.7543 is within the 0.0141 validation SE, so an ensemble is not useful. Exp3 overfits (train 0.8585 vs val 0.7521) and its best epoch was 4 with loss still decreasing, so the only pla |

Parameters of each experiment:

- #1 `transformer_finetune` {"model_name": "distilroberta-base", "epochs": 3, "learning_rate": 1e-05, "batch_size": 32, "max_length": 128, "pair_swap_augmentation": false, "device": "auto", "encoder_lr_scale": 1.0, "freeze_encoder_epochs": 0} seed 42 — best epoch 2; validation score per epoch [0.52128, 0.52234, 0.50638]; COLLAPSED: no better than always predicting the majority class (0.5117); stopped early
  - fit: {"train_accuracy_on_sample": 0.5275, "validation_accuracy": 0.5223, "generalization_gap": 0.0052}
- #2 `transformer_finetune` {"model_name": "distilroberta-base", "epochs": 4, "learning_rate": 5e-06, "batch_size": 32, "max_length": 128, "pair_swap_augmentation": true, "device": "auto", "encoder_lr_scale": 1.0, "freeze_encoder_epochs": 0} seed 42 — best epoch 4; validation score per epoch [0.61702, 0.62766, 0.6883, 0.69787]
  - fit: {"train_accuracy_on_sample": 0.671, "validation_accuracy": 0.6979, "generalization_gap": -0.0269}
  - versus best: {"best_experiment_id": 1, "prediction_disagreement": 0.4734, "validation_accuracy_of_average": 0.6989}
- #3 `transformer_finetune` {"model_name": "roberta-base", "epochs": 4, "learning_rate": 1e-05, "batch_size": 32, "max_length": 128, "pair_swap_augmentation": true, "device": "auto", "encoder_lr_scale": 1.0, "freeze_encoder_epochs": 0} seed 42 — best epoch 4; validation score per epoch [0.57447, 0.74043, 0.74681, 0.75213]
  - fit: {"train_accuracy_on_sample": 0.8585, "validation_accuracy": 0.7521, "generalization_gap": 0.1064}
  - versus best: {"best_experiment_id": 2, "prediction_disagreement": 0.2223, "validation_accuracy_of_average": 0.7543}
- #4 `transformer_finetune` {"model_name": "roberta-base", "epochs": 4, "learning_rate": 1e-05, "batch_size": 32, "max_length": 196, "pair_swap_augmentation": true, "device": "auto", "encoder_lr_scale": 1.0, "freeze_encoder_epochs": 0} seed 42 — best epoch 4; validation score per epoch [0.57447, 0.74043, 0.74681, 0.75213]
  - fit: {"train_accuracy_on_sample": 0.8585, "validation_accuracy": 0.7521, "generalization_gap": 0.1064}
  - versus best: {"best_experiment_id": 3, "prediction_disagreement": 0.0, "validation_accuracy_of_average": 0.7521}
- #5 `transformer_finetune` {"model_name": "roberta-base", "epochs": 8, "learning_rate": 5e-06, "batch_size": 32, "max_length": 196, "pair_swap_augmentation": true, "device": "auto", "encoder_lr_scale": 1.0, "freeze_encoder_epochs": 0} seed 42 — best epoch 7; validation score per epoch [0.6, 0.75, 0.76277, 0.77447, 0.77766, 0.7766, 0.78085, 0.77979]
  - fit: {"train_accuracy_on_sample": 0.9095, "validation_accuracy": 0.7809, "generalization_gap": 0.1286}
  - versus best: {"best_experiment_id": 3, "prediction_disagreement": 0.0947, "validation_accuracy_of_average": 0.7702}

## Agent research notes

### Before experiment 1

Review 1 — bottleneck: No baseline yet; need to establish model performance before diagnosing representation, capacity or regularisation.

No experiments have been run, so the first priority is a strong pretrained transformer baseline. The data is balanced (majority fraction 0.503), so accuracy is meaningful and chance is about 0.503. Validation SE is 0.0141, so only differences above about 0.014 should be treated as progress. I would start with distilroberta-base at lr 1e-5 (prior: base-size models often collapse at 2e-5), 3 epochs, batch 32, max_length 128, no pair-swap because the task does not state that exchanging headlines reverses the label. A second candidate lowers lr to 5e-6 with 4 epochs to test stability/regularisation. I do not propose a data candidate now: text feature_code is limited to string normalization, no error analysis exists to target features, and pair-swap augmentation is not justified by the task statement.

Decision: No experiments have been run yet, so the first priority is a strong pretrained transformer baseline. The data is balanced (majority fraction 0.503) and validation SE is 0.0141, so I need a reference score before any representation or training tweaks. Prior evidence says base-size transformers often collapse at 2e-5, so start distilroberta-base at learning_rate 1e-5. Pair-swap augmentation is not enabled because the task statement does not say exchanging the two headlines reverses the label.

### Before experiment 2

Review 1 — bottleneck: Missing order-sensitive pair representation/augmentation; the model is not learning the comparison.

Experiment 1 collapsed to chance: validation accuracy 0.5223 is within noise of the majority fraction 0.5117, and training loss barely moved from 0.6959 to 0.6931. The model is not learning, so the bottleneck is not overfitting or seed variance. The paired headlines are near-paraphrases and the label likely compares the two inputs, so missing pair-swap augmentation is the prime suspect; prior says such tasks stay near chance without it. A larger model may help after the representation is fixed. Training-only tweaks are low priority because loss barely moved and priors say they rarely fix a collapsed model.

Decision: Experiment 1 collapsed to chance (0.5223 vs validation majority 0.5117, SE 0.0163) with training loss barely moving. The paired headlines are near-paraphrases and the examples strongly suggest the label compares the two headlines, so the missing pair-swap augmentation is the prime suspect; prior evidence says such pair tasks stay near chance without it. I choose the lower-risk data fix on the same model rather than simultaneously switching to roberta-base, so the representation change is isolated. Lowering lr to 5e-6 after the collapse and using 4 epochs follows the collapse guidance.

### Before experiment 3

Review 1 — bottleneck: Model capacity/representation: distilroberta-base with max_length 128 limits subtle pair comparison, and some headline_B inputs exceed 128 characters.

Experiment 1 collapsed at 0.52234; experiment 2 with pair-swap augmentation and lr 5e-06 reached 0.69787, confirming the label is order-sensitive and pair-swap is necessary. The current model is still far from ceiling and its confident mistakes are subtle paraphrase comparisons. Experiment 2's best epoch was 4 and training loss was still 0.6528, so some underfitting is possible, but training tweaks have a weak prior. Larger pretrained capacity and longer max_length are more promising. Ensemble with experiment 1 is not useful: averaging only gives 0.6989, within noise of experiment 2.

Decision: Experiment 1 without pair-swap collapsed to 0.5223; experiment 2 with pair-swap and distilroberta-base reached 0.6979. The remaining bottleneck is model capacity: distilroberta-base is the smallest encoder and its confident mistakes are subtle paraphrase comparisons. A larger pretrained model (roberta-base) is the most promising next change, expected to gain more than extending max_length (headline_B max 195 but mean 81, so truncation affects few rows) or more epochs (training tweaks rarely beat the best by more than one standard error). Keeping max_length 128 isolates the model change and avoids GPU memory risk; lr 1e-5 is safe for base-size models.

### Before experiment 4

Review 1 — bottleneck: roberta-base overfits and truncates long headline_B; the task needs full pair input and better regularisation for subtle headline comparison.

Experiment 3 (roberta-base, pair-swap, lr 1e-5) is best at 0.75213 but overfits: train sample 0.8585 vs validation 0.7521, gap 0.1064. Pair-swap was necessary (exp2 0.69787 vs exp1 0.52234). The exp2+exp3 average is only 0.7543, within noise of exp3, so an ensemble is not yet useful. Two likely remaining gains are data truncation and regularisation: headline_B max is 195 while max_length is 128, and the overfitting suggests a lower learning rate may help. A further model change is weak: the only untried catalog model is multilingual and the examples are English, so I do not propose a model candidate.

Decision: Experiment 3 (roberta-base, pair-swap, lr 1e-5, max_length 128) is best at 0.75213, but headline_B reaches 195 characters while max_length is 128, so some inputs are truncated. The exp2+exp3 ensemble average is only 0.7543, within the 0.0141 validation SE, so an ensemble is not useful yet. The untried multilingual model is unlikely to beat roberta-base on English text, and training-only tweaks have a weak prior. The most promising low-risk change is a data/representation fix: raise max_length to 196 to cover the observed maximum while keeping the successful roberta-base configuration otherwise unchanged.

### Before experiment 5

Review 1 — bottleneck: roberta-base overfits the training set; max_length and ensemble diversity are not the current bottleneck.

Experiment 3 is best at 0.75213 but overfits: train sample 0.8585 vs validation 0.7521, gap 0.1064. Experiment 4 raised max_length to 196 and reproduced 0.75213 exactly, so truncation was not a bottleneck. Pair-swap remains necessary (exp2 0.69787 vs exp1 0.52234). The exp2+exp3 average is 0.7543, only +0.0022 over best and within the 0.0141 validation SE, so an ensemble is not useful. With one experiment left, the most plausible remaining lever is regularisation via lower learning rate, though priors say training tweaks rarely beat the best by more than one SE. Data changes look unpromising after max_length had no effect, and the only untried model is multilingual, unlikely to help on English text.

Decision: Best is exp3/4 at 0.75213. Exp4 showed max_length 196 does not change the score, and the exp2+exp3 ensemble average 0.7543 is within the 0.0141 validation SE, so an ensemble is not useful. Exp3 overfits (train 0.8585 vs val 0.7521) and its best epoch was 4 with loss still decreasing, so the only plausible remaining lever is a training change: lower lr to 5e-6 and allow more epochs (8) to reduce overfitting while still fitting; the runner selects the best epoch. This is a training change, allowed after data/model/data, and not identical to prior runs.


## Selection and final model

- Stop: max_experiments_reached — Experiment limit reached
- Selected experiment #5 (`transformer_finetune`), validation accuracy = 0.7809
- Selection rule: highest validation accuracy (0.7809); one standard error on 940 validation rows = 0.0135
- Final model refit on train + validation: True
- Final model file: `final_model.joblib`
- **Test accuracy = 0.7540** (all: accuracy 0.7540, f1_macro 0.7540, balanced_accuracy 0.7540)

## LLM usage

- Model: `DeepSeek-V4-Pro`; calls: 11; calls with unknown usage (booked at their worst-case cost): 0
- Tokens: input 89656, output 89495
- Price (RMB per million tokens): input 8.869344, output 26.608032 (verified)
- Listed price: USD 1.32 / 3.96 per million tokens; source: https://api-docs.deepseek.com/quick_start/pricing/
- **Cost: 3.176475729504 RMB** of a 20 RMB budget
