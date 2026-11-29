# Run 20261118-171005-headlines-f55398

- Mode: **formal**, planner: **llm**, elapsed: 69.8 min
- Task: text / binary, metric: `accuracy`
- Hardware: {"cpu_cores": 16, "gpu": true, "gpu_name": "NVIDIA GeForce RTX 5060", "gpu_memory_gb": 7.9}

## Experiments

| # | Algorithm | Validation accuracy | Runtime (s) | Status | Reason given by the planner |
|---:|---|---:|---:|---|---|
| 1 | `transformer_finetune` | 0.6883 | 83.1 | success | No experiments yet. A pretrained transformer fine-tuned on the headline pair is likely the strongest single model for this binary text task, and we have enough time/experiments to still run lexical baselines later. I set max_length=256 because the combined headline lengths exceed the 128 default; pa |
| 2 | `transformer_finetune` |  | 52.4 | failed: RuntimeError: The total norm of order 2.0 for gradients from `parameters` is non | The only model, distilroberta-base at 3 epochs, is clearly underfit: training loss is still 0.653, train sample accuracy is 0.659, and validation rose each epoch (0.512 -> 0.564 -> 0.688). Extending fine-tuning to 6 epochs directly addresses the main bottleneck with low risk and is more evidence-sup |
| 3 | `transformer_finetune` |  | 35.9 | failed: RuntimeError: The total norm of order 2.0 for gradients from `parameters` is non | The only successful model, distilroberta-base 3 epochs, is underfit: training loss 0.653, train sample accuracy 0.659, and validation rose each epoch to 0.6883. The 6-epoch rerun at learning_rate 2e-05 failed with non-finite gradients, so longer training needs a lower learning rate. A 5-epoch run at |
| 4 | `transformer_finetune` |  | 45.9 | failed: RuntimeError: The total norm of order 2.0 for gradients from `parameters` is non | The only successful model, distilroberta-base 3 epochs at lr 2e-05, is underfit (train loss 0.653, train sample accuracy 0.659, validation rose each epoch to 0.6883). Two longer runs failed with non-finite gradients because longer schedules kept the epoch-2 learning rate too high. Lowering the initi |
| 5 | `tfidf_pair_difference` | 0.7032 | 238.0 | success | Best is distilroberta-base 3 epochs at 0.6883 (SE 0.0151). Longer transformer runs failed with non-finite gradients even at lower learning rates, so another transformer attempt is risky. No lexical baseline exists, and the task has exactly two headline columns, making the antisymmetric TF-IDF pair-d |
| 6 | `transformer_finetune` | 0.6340 | 72.7 | success | Best is pair-difference at 0.7032; transformer at 0.6883 is within 1 SE. Pair-difference's antisymmetric design and success imply the label likely reverses when headline order swaps, so giving the transformer the same inductive bias via pair_swap_augmentation is the highest-value untested hypothesis |
| 7 | `transformer_finetune` | 0.5202 | 176.1 | success | Best is tfidf_pair_difference at 0.7032 (SE 0.0149). Transformer exp1 was underfit at 0.6883, exp6 with pair_swap collapsed to 0.634, and longer transformer runs failed with non-finite gradients. With only one experiment left, the highest-value option is a stabilized transformer: it is the only cand |

Parameters of each experiment:

- #1 `transformer_finetune` {"model_name": "distilroberta-base", "epochs": 3, "learning_rate": 2e-05, "batch_size": 32, "max_length": 256, "pair_swap_augmentation": false, "device": "cuda", "encoder_lr_scale": 1.0, "freeze_encoder_epochs": 0} seed 42 — best epoch 3; validation score per epoch [0.5117, 0.56383, 0.6883]
  - fit: {"train_accuracy_on_sample": 0.6585, "validation_accuracy": 0.6883, "generalization_gap": -0.0298}
- #2 `transformer_finetune` {"model_name": "distilroberta-base", "epochs": 6, "learning_rate": 2e-05, "batch_size": 32, "max_length": 256, "pair_swap_augmentation": false, "device": "cuda", "encoder_lr_scale": 1.0, "freeze_encoder_epochs": 0} seed 42
- #3 `transformer_finetune` {"model_name": "distilroberta-base", "epochs": 5, "learning_rate": 1.5e-05, "batch_size": 32, "max_length": 256, "pair_swap_augmentation": false, "device": "cuda", "encoder_lr_scale": 1.0, "freeze_encoder_epochs": 0} seed 42
- #4 `transformer_finetune` {"model_name": "distilroberta-base", "epochs": 6, "learning_rate": 1e-05, "batch_size": 32, "max_length": 256, "pair_swap_augmentation": false, "device": "cuda", "encoder_lr_scale": 1.0, "freeze_encoder_epochs": 0} seed 42
- #5 `tfidf_pair_difference` {"analyzer": "word", "max_ngram": 2, "min_df": 2, "C": 0.5} seed 42 — searched 17 trials (13 pruned) in 232.1 s; chose {'analyzer': 'word+char', 'max_ngram': 3, 'min_df': 2, 'C': 0.2432465935949286}
  - search space: {"parameters": {"analyzer": {"choices": ["word", "char_wb", "word+char"]}, "max_ngram": {"low": 1, "high": 4, "log": false}, "min_df": {"low": 1, "high": 10, "log": false}, "C": {"low": 0.01, "high": 100.0, "log": true}}, "trials": 30, "folds": 3, "max_minutes": 15}
  - search (train-split CV): 17 trials, 13 pruned, 232.1 s; {"cv_accuracy_of_fixed_parameters": 0.67353, "best_cv_accuracy": 0.70064, "best_cv_fold_scores": [0.70582, 0.69787, 0.69823]}; chosen {"analyzer": "word+char", "max_ngram": 3, "min_df": 2, "C": 0.2432465935949286}
  - fit: {"train_accuracy_on_sample": 0.9045, "validation_accuracy": 0.7032, "generalization_gap": 0.2013}
  - versus best: {"best_experiment_id": 1, "prediction_disagreement": 0.2872, "validation_accuracy_of_average": 0.7138}
- #6 `transformer_finetune` {"model_name": "distilroberta-base", "epochs": 3, "learning_rate": 2e-05, "batch_size": 64, "max_length": 128, "pair_swap_augmentation": true, "device": "cuda", "encoder_lr_scale": 1.0, "freeze_encoder_epochs": 0} seed 42 — best epoch 3; validation score per epoch [0.5234, 0.62766, 0.63404]
  - fit: {"train_accuracy_on_sample": 0.611, "validation_accuracy": 0.634, "generalization_gap": -0.023}
  - versus best: {"best_experiment_id": 5, "prediction_disagreement": 0.3585, "validation_accuracy_of_average": 0.7053}
- #7 `transformer_finetune` {"model_name": "distilroberta-base", "epochs": 4, "learning_rate": 1e-05, "batch_size": 64, "max_length": 128, "pair_swap_augmentation": false, "device": "cuda", "encoder_lr_scale": 0.5, "freeze_encoder_epochs": 1} seed 42 — best epoch 1; validation score per epoch [0.52021, 0.5117, 0.50532]; COLLAPSED: no better than always predicting the majority class (0.5117); stopped early
  - fit: {"train_accuracy_on_sample": 0.493, "validation_accuracy": 0.5202, "generalization_gap": -0.0272}
  - versus best: {"best_experiment_id": 5, "prediction_disagreement": 0.4681, "validation_accuracy_of_average": 0.7}

## Agent research notes

### Before experiment 1

Review 1 — bottleneck: No evidence yet; the main initial bottleneck is whether the signal is lexical/surface or semantic/pairwise, while avoiding overfitting to small validation differences.

No experiments yet. The data is balanced (50.3% majority), so accuracy is meaningful and chance is ~50%; validation SE is 1.41%, so only differences above ~1.4% are meaningful. The two headline columns have similar length, ~8% duplicates, and some non-ASCII text. Start with a fast lexical baseline to establish whether n-gram surface features separate classes, then a pretrained transformer for sentence-pair semantics. Do not assume pair-swap antisymmetry for the transformer; test it separately with the pair-difference model only if needed.

Review 2 — bottleneck: No evidence yet; the main initial bottleneck is whether the signal is lexical/surface or semantic/pairwise, while avoiding overfitting to small validation differences.

No experiments yet. The data is balanced (50.3% majority), so accuracy is meaningful and chance is ~50%; validation SE is 1.41%, so only differences above ~1.4% are meaningful. The two headline columns have similar length, ~8% duplicates, and some non-ASCII text. Start with a fast lexical baseline to establish whether n-gram surface features separate classes, then a pretrained transformer for sentence-pair semantics. Do not assume pair-swap antisymmetry for the transformer; test it separately with the pair-difference model only if needed.

Decision: No experiments yet. A pretrained transformer fine-tuned on the headline pair is likely the strongest single model for this binary text task, and we have enough time/experiments to still run lexical baselines later. I set max_length=256 because the combined headline lengths exceed the 128 default; pair_swap_augmentation is false because we do not know that swapping the two headlines reverses the label.

### Before experiment 2

Review 1 — bottleneck: Underfitting of the transformer and absence of a fast lexical baseline/diversity model.

Only one experiment: distilroberta-base 3 epochs reached 0.6883 accuracy. Training loss is still 0.653, train sample accuracy 0.659, and validation improved each epoch (0.512, 0.564, 0.688), so the model is underfit rather than overfit. Validation SE is 0.0151, so only differences above ~1.5 points are meaningful. No lexical baseline exists yet, which limits both diagnosis and ensemble diversity.

Review 2 — bottleneck: Underfitting of the transformer and absence of a fast lexical baseline/diversity model.

Only one experiment: distilroberta-base 3 epochs reached 0.6883 accuracy. Training loss is still 0.653, train sample accuracy 0.659, and validation improved each epoch (0.512, 0.564, 0.688), so the model is underfit rather than overfit. Validation SE is 0.0151, so only differences above ~1.5 points are meaningful. No lexical baseline exists yet, which limits both diagnosis and ensemble diversity.

Decision: The only model, distilroberta-base at 3 epochs, is clearly underfit: training loss is still 0.653, train sample accuracy is 0.659, and validation rose each epoch (0.512 -> 0.564 -> 0.688). Extending fine-tuning to 6 epochs directly addresses the main bottleneck with low risk and is more evidence-supported than switching to roberta-base before exhausting the current model. Validation SE is 0.0151, so a real gain needs to exceed ~1.5 points; longer training is the most plausible way to get that now.

### Before experiment 3

Review 1 — bottleneck: Underfit transformer with unstable gradients at the current learning rate; missing lexical baseline/diversity.

Only one successful model: distilroberta-base 3 epochs at 0.6883. It is underfit (train loss 0.653, train sample acc 0.659, validation improved each epoch). The 6-epoch rerun failed with non-finite gradients, so longer training needs a lower learning rate. Class 0 recall is 0.612 vs class 1 0.761, so the model is biased toward class 1. No lexical baseline exists, so we lack a fast/diverse model and evidence about surface n-gram signal. Validation SE is 1.51%, so only differences above ~1.5 points are meaningful.

Review 2 — bottleneck: Underfit transformer with unstable gradients at the current learning rate; missing lexical baseline/diversity.

Only one successful model: distilroberta-base 3 epochs at 0.6883. It is underfit (train loss 0.653, train sample acc 0.659, validation improved each epoch). The 6-epoch rerun failed with non-finite gradients, so longer training needs a lower learning rate. Class 0 recall is 0.612 vs class 1 0.761, so the model is biased toward class 1. No lexical baseline exists, so we lack a fast/diverse model and evidence about surface n-gram signal. Validation SE is 1.51%, so only differences above ~1.5 points are meaningful.

Decision: The only successful model, distilroberta-base 3 epochs, is underfit: training loss 0.653, train sample accuracy 0.659, and validation rose each epoch to 0.6883. The 6-epoch rerun at learning_rate 2e-05 failed with non-finite gradients, so longer training needs a lower learning rate. A 5-epoch run at 1.5e-05 gives more total update than the successful 3-epoch run but less than the failed 6-epoch run, directly addressing underfitting while reducing instability. TF-IDF baselines are lower priority for the best validation score, though they may be useful later for ensemble diversity; pair-difference is riskier because antisymmetry is unproven.

### Before experiment 4

Review 1 — bottleneck: Underfit transformer with exploding gradients on longer schedules; no diverse lexical model for ensemble.

Only one successful model: distilroberta-base 3 epochs at 0.6883. It was underfit (train loss 0.653, train sample acc 0.659, validation rose each epoch). Two longer runs failed with non-finite gradients, so longer training needs a lower/stabilized learning rate. Validation SE is 1.5%, so a real gain must exceed about 0.703. Class 0 recall is 0.612 vs class 1 0.761, so balanced weighting may help later. No lexical baseline exists, limiting ensemble diversity.

Review 2 — bottleneck: Underfit transformer with exploding gradients on longer schedules; no diverse lexical model for ensemble.

Only one successful model: distilroberta-base 3 epochs at 0.6883. It was underfit (train loss 0.653, train sample acc 0.659, validation rose each epoch). Two longer runs failed with non-finite gradients, so longer training needs a lower/stabilized learning rate. Validation SE is 1.5%, so a real gain must exceed about 0.703. Class 0 recall is 0.612 vs class 1 0.761, so balanced weighting may help later. No lexical baseline exists, limiting ensemble diversity.

Decision: The only successful model, distilroberta-base 3 epochs at lr 2e-05, is underfit (train loss 0.653, train sample accuracy 0.659, validation rose each epoch to 0.6883). Two longer runs failed with non-finite gradients because longer schedules kept the epoch-2 learning rate too high. Lowering the initial learning rate to 1e-05 with 6 epochs keeps per-step updates below the successful run's epoch-2 level while increasing total updates, directly addressing underfitting and avoiding the gradient explosion. A lexical baseline is lower expected value now, and roberta-base is riskier/slower before exhausting the current model.

### Before experiment 5

Review 1 — bottleneck: Unstable transformer fine-tuning and absence of lexical/diversity models; need stable longer training plus a strong lexical model.

Best is distilroberta-base 3 epochs at 0.6883 (SE 0.0151). It was underfit: train loss 0.653, train sample accuracy 0.659, and validation rose each epoch. Three longer runs failed with non-finite gradients even at lower learning rates, so longer transformer training needs stronger stabilization. No lexical baseline exists, and the two-text-column setup makes the antisymmetric pair-difference model a high-value test. Class 0 recall is 0.612 vs class 1 0.761, but the main issue is overall underfit and instability.

Review 2 — bottleneck: Unstable transformer fine-tuning and absence of lexical/diversity models; need stable longer training plus a strong lexical model.

Best is distilroberta-base 3 epochs at 0.6883 (SE 0.0151). It was underfit: train loss 0.653, train sample accuracy 0.659, and validation rose each epoch. Three longer runs failed with non-finite gradients even at lower learning rates, so longer transformer training needs stronger stabilization. No lexical baseline exists, and the two-text-column setup makes the antisymmetric pair-difference model a high-value test. Class 0 recall is 0.612 vs class 1 0.761, but the main issue is overall underfit and instability.

Decision: Best is distilroberta-base 3 epochs at 0.6883 (SE 0.0151). Longer transformer runs failed with non-finite gradients even at lower learning rates, so another transformer attempt is risky. No lexical baseline exists, and the task has exactly two headline columns, making the antisymmetric TF-IDF pair-difference model a high-value test: if the label reverses when headlines swap, it should be strong and diverse. The search is fast and safe, and a weak result would still inform the remaining two experiments.

### Before experiment 6

Review 1 — bottleneck: Underfit/unstable transformer and lack of a third diverse model; antisymmetry signal is not yet exploited by the transformer.

Best is pair-difference at 0.7032; transformer at 0.6883 is within 1 SE (0.0149), so not a real difference. Pair-difference's success and antisymmetric design imply the label likely reverses when headline order swaps. Its train acc 0.9045 vs val 0.7032 shows overfit, but CV best 0.7006 matches val, so the score is credible. Transformer exp1 was underfit and class-1 biased; longer runs exploded. The average of exp1+exp5 is 0.7138, only +0.0106 over best (<1 SE), so an ensemble of just these two is not yet justified. Highest-value untested hypothesis is to give the transformer the same antisymmetric inductive bias via pair_swap_augmentation. A safe diverse fallback is a standard TF-IDF linear SVM search.

Review 2 — bottleneck: Underfit/unstable transformer and lack of a third diverse model; antisymmetry signal is not yet exploited by the transformer.

Best is pair-difference at 0.7032; transformer at 0.6883 is within 1 SE (0.0149), so not a real difference. Pair-difference's success and antisymmetric design imply the label likely reverses when headline order swaps. Its train acc 0.9045 vs val 0.7032 shows overfit, but CV best 0.7006 matches val, so the score is credible. Transformer exp1 was underfit and class-1 biased; longer runs exploded. The average of exp1+exp5 is 0.7138, only +0.0106 over best (<1 SE), so an ensemble of just these two is not yet justified. Highest-value untested hypothesis is to give the transformer the same antisymmetric inductive bias via pair_swap_augmentation. A safe diverse fallback is a standard TF-IDF linear SVM search.

Decision: Best is pair-difference at 0.7032; transformer at 0.6883 is within 1 SE. Pair-difference's antisymmetric design and success imply the label likely reverses when headline order swaps, so giving the transformer the same inductive bias via pair_swap_augmentation is the highest-value untested hypothesis. The review candidate uses batch_size 32/max_length 256, which doubles optimizer steps and risks the non-finite gradients that killed longer runs; I use batch_size 64/max_length 128 to keep tokens per batch and total steps similar to the successful 3-epoch run while still training on both orders. A standard TF-IDF SVM search is safer but unlikely to beat 0.7032 or make a final ensemble clearly above one SE.

### Before experiment 7

Review 1 — bottleneck: Transformer fine-tuning is unstable/underfit; lexical pair-difference is best but overfits. Need a stable model that can beat 0.703 or a diverse model for final single.

Best is tfidf_pair_difference at 0.7032 (SE 0.0149). Transformer exp1 is underfit (train acc 0.659, val 0.688) and exp6 with pair_swap collapsed to 0.634, so swap augmentation is refuted. Longer transformer runs failed with non-finite gradients. Pair-difference overfits (train 0.904) but CV 0.7006 matches val, so credible. The exp1+exp5 average is 0.7138, only +0.0106 (<1 SE), so an ensemble is not justified and would be delivered as exp5 anyway. Remaining one experiment should either safely add a diverse lexical model or attempt a stabilized transformer; no single model is clearly above 0.703.

Review 2 — bottleneck: Transformer fine-tuning is unstable/underfit; lexical pair-difference is best but overfits. Need a stable model that can beat 0.703 or a diverse model for final single.

Best is tfidf_pair_difference at 0.7032 (SE 0.0149). Transformer exp1 is underfit (train acc 0.659, val 0.688) and exp6 with pair_swap collapsed to 0.634, so swap augmentation is refuted. Longer transformer runs failed with non-finite gradients. Pair-difference overfits (train 0.904) but CV 0.7006 matches val, so credible. The exp1+exp5 average is 0.7138, only +0.0106 (<1 SE), so an ensemble is not justified and would be delivered as exp5 anyway. Remaining one experiment should either safely add a diverse lexical model or attempt a stabilized transformer; no single model is clearly above 0.703.

Decision: Best is tfidf_pair_difference at 0.7032 (SE 0.0149). Transformer exp1 was underfit at 0.6883, exp6 with pair_swap collapsed to 0.634, and longer transformer runs failed with non-finite gradients. With only one experiment left, the highest-value option is a stabilized transformer: it is the only candidate with plausible gain above 0.703, while a TF-IDF linear SVM search is safe but likely within one SE of the current best and cannot be ensembled afterward. I use the stable geometry from exp6 (batch_size 64, max_length 128) but disable pair_swap, lower the learning rate to 1e-05, freeze the encoder for the first epoch, and scale the encoder LR to 0.5 to avoid the non-finite gradients that killed longer runs.


## Selection and final model

- Stop: max_experiments_reached — Experiment limit reached
- Selected experiment #5 (`tfidf_pair_difference`), validation accuracy = 0.7032
- Selection rule: highest validation accuracy (0.7032); one standard error on 940 validation rows = 0.0149
- Final model refit on train + validation: True
- Final model file: `final_model.joblib`
- **Test accuracy = 0.6999** (all: accuracy 0.6999, f1_macro 0.6999, balanced_accuracy 0.7001)

## LLM usage

- Model: `DeepSeek-V4-Pro`; calls: 21; calls with unknown usage (booked at their worst-case cost): 0
- Tokens: input 147423, output 208892
- Price (RMB per million tokens): input 8.869344, output 26.608032 (verified)
- Listed price: USD 1.32 / 3.96 per million tokens; source: https://api-docs.deepseek.com/quick_start/pricing/
- **Cost: 6.865750321056 RMB** of a 20 RMB budget
