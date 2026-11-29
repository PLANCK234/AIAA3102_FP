# Run 20261121-073934-headlines-b6a171

- Mode: **formal**, planner: **llm**, elapsed: 88.9 min
- Task: text / binary, metric: `accuracy`
- Hardware: {"cpu_cores": 16, "gpu": true, "gpu_name": "NVIDIA GeForce RTX 5060", "gpu_memory_gb": 7.9}

## Experiments

| # | Algorithm | Validation accuracy | Runtime (s) | Status | Reason given by the planner |
|---:|---|---:|---:|---|---|
| 1 | `transformer_finetune` | 0.7277 | 209.8 | success | No experiments yet. The two headline columns and examples (A is a vague/clickbait-style headline, B a specific version of the same story) suggest the label compares the two inputs and reverses when they are swapped, so pair-swap augmentation should help; the prior says omitting it on such pairs cost |
| 2 | `transformer_finetune` | 0.7638 | 512.0 | success | Current best is distilroberta-base at 0.7277 (validation SE 0.0145). The examples show headline_A as vague/clickbait and headline_B as specific, so the label likely compares the two inputs and reverses when swapped; pair-swap augmentation is appropriate, making the no-swap candidate lower expected v |
| 3 | `tfidf_pair_difference` | 0.6819 | 284.5 | success | Best is experiment 2 (roberta-base, validation accuracy 0.76383, SE 0.0139). Averaging experiments 1 and 2 is already below the best single model (0.7553), so a soft-voting ensemble of the current transformers is not useful now. The no-swap roberta candidate is lower expected value because the examp |
| 4 | `tfidf_linear_svm` | 0.6926 | 191.6 | success | Best is experiment 2 (roberta-base, validation accuracy 0.76383, SE 0.0139). Experiment 3's lexical pair-difference model is much weaker (0.68191), and averaging experiments 2 and 3 gives only 0.766, a 0.00217 gain below one standard error, so an ensemble is not yet justified. Training tweaks of the |
| 5 | `transformer_finetune` | 0.6649 | 210.3 | success | Best is experiment 2 (roberta-base, validation accuracy 0.76383, SE 0.0139). The last three experiments are all model changes and none improved the best by more than one SE, so the next move must be data or training. The strongest evidence is in experiment 2's confident mistakes: true-1/predicted-0  |

Parameters of each experiment:

- #1 `transformer_finetune` {"model_name": "distilroberta-base", "epochs": 3, "learning_rate": 1e-05, "batch_size": 16, "max_length": 330, "pair_swap_augmentation": true, "device": "auto", "encoder_lr_scale": 1.0, "freeze_encoder_epochs": 0} seed 42 — best epoch 3; validation score per epoch [0.64681, 0.72234, 0.72766]
  - fit: {"train_accuracy_on_sample": 0.745, "validation_accuracy": 0.7277, "generalization_gap": 0.0173}
- #2 `transformer_finetune` {"model_name": "roberta-base", "epochs": 3, "learning_rate": 1e-05, "batch_size": 8, "max_length": 330, "pair_swap_augmentation": true, "device": "auto", "encoder_lr_scale": 1.0, "freeze_encoder_epochs": 0} seed 42 — best epoch 3; validation score per epoch [0.74468, 0.75532, 0.76383]
  - fit: {"train_accuracy_on_sample": 0.9255, "validation_accuracy": 0.7638, "generalization_gap": 0.1617}
  - versus best: {"best_experiment_id": 1, "prediction_disagreement": 0.2085, "validation_accuracy_of_average": 0.7553}
- #3 `tfidf_pair_difference` {"analyzer": "word", "max_ngram": 2, "min_df": 2, "C": 0.5} seed 42 — searched 22 trials (8 pruned) in 278.3 s; chose {'analyzer': 'word+char', 'max_ngram': 4, 'C': 1.4291426958917561}
  - search space: {"parameters": {"analyzer": {"choices": ["word", "char_wb", "word+char"]}, "max_ngram": {"low": 1, "high": 4, "log": false}, "C": {"low": 0.01, "high": 100.0, "log": true}}, "trials": 30, "folds": 3, "max_minutes": 10}
  - search (train-split CV): 22 trials, 8 pruned, 278.3 s; {"cv_accuracy_of_fixed_parameters": 0.67353, "best_cv_accuracy": 0.70582, "best_cv_fold_scores": [0.70799, 0.70582, 0.70365]}; chosen {"analyzer": "word+char", "max_ngram": 4, "C": 1.4291426958917561}
  - fit: {"train_accuracy_on_sample": 0.989, "validation_accuracy": 0.6819, "generalization_gap": 0.3071}
  - versus best: {"best_experiment_id": 2, "prediction_disagreement": 0.2713, "validation_accuracy_of_average": 0.766}
- #4 `tfidf_linear_svm` {"analyzer": "word+char", "max_ngram": 2, "min_df": 2, "max_features": 200000, "C": 0.5, "class_weight": "none"} seed 42 — searched 20 trials (10 pruned) in 186.8 s; chose {'analyzer': 'word+char', 'max_ngram': 3, 'C': 0.059399235826896185, 'class_weight': 'balanced'}
  - search space: {"parameters": {"analyzer": {"choices": ["word", "char_wb", "word+char"]}, "max_ngram": {"low": 1, "high": 5, "log": false}, "C": {"low": 0.01, "high": 10.0, "log": true}, "class_weight": {"choices": ["none", "balanced"]}}, "trials": 30, "folds": 3, "max_minutes": 10}
  - search (train-split CV): 20 trials, 10 pruned, 186.8 s; {"cv_accuracy_of_fixed_parameters": 0.63595, "best_cv_accuracy": 0.64281, "best_cv_fold_scores": [0.6498, 0.63065, 0.64799]}; chosen {"analyzer": "word+char", "max_ngram": 3, "C": 0.059399235826896185, "class_weight": "balanced"}
  - fit: {"train_accuracy_on_sample": 0.9115, "validation_accuracy": 0.6926, "generalization_gap": 0.2189}
  - versus best: {"best_experiment_id": 2, "prediction_disagreement": 0.2755, "validation_accuracy_of_average": 0.7596}
- #5 `transformer_finetune` {"model_name": "roberta-base", "epochs": 3, "learning_rate": 1e-05, "batch_size": 8, "max_length": 330, "pair_swap_augmentation": false, "device": "auto", "encoder_lr_scale": 1.0, "freeze_encoder_epochs": 0} seed 42 — best epoch 3; validation score per epoch [0.5117, 0.5117, 0.66489]
  - fit: {"train_accuracy_on_sample": 0.677, "validation_accuracy": 0.6649, "generalization_gap": 0.0121}
  - versus best: {"best_experiment_id": 2, "prediction_disagreement": 0.3032, "validation_accuracy_of_average": 0.7628}

## Agent research notes

### Before experiment 1

Review 1 — bottleneck: No baseline yet; main uncertainty is whether the label is lexical/antisymmetric and whether a pretrained transformer is needed.

No experiments yet; validation SE is 0.0141, so only differences above about one SE are meaningful. Data is balanced (majority 0.503) and headlines are short (mean ~15 words), but headline_B max 195 chars means a concatenated pair can exceed the default max_length 128; use 330 for transformers. Examples show paired headlines likely compare the two inputs, so pair-swap augmentation and pair-difference features are appropriate. Start with a fast lexical pair-difference search to test whether the signal is lexical and antisymmetric. Then run a transformer with careful lr 1e-5 and pair-swap. Data feature engineering is premature, but a combined-column representation is a cheap cross-column lexical test.

Review 2 — bottleneck: No baseline yet; main limitation unknown. Need establish a strong model with safe optimisation before further training tweaks.

No experiments yet, so training-only tweaks are premature; the first training decision is to establish a strong baseline with safe optimisation. The data are balanced (majority 0.503) and validation SE is 0.0141, so only differences above about 1.4 points are meaningful. Catalog note: pair_swap_augmentation applies only when exchanging texts reverses the label; two text columns alone do not imply this, and the example pairs look like same-story headlines, so I would not enable swap without evidence. Prior says base-size transformer fine-tuning at 2e-5 often collapses; start at 1e-5. A fast regularised lexical baseline is also useful and can be tuned with a small search over C/class_weight.

Decision: No experiments yet. The two headline columns and examples (A is a vague/clickbait-style headline, B a specific version of the same story) suggest the label compares the two inputs and reverses when they are swapped, so pair-swap augmentation should help; the prior says omitting it on such pairs costs several points. A pretrained transformer is the strongest text model in the catalog. Use distilroberta-base at the safe learning rate 1e-5 to avoid the known 2e-5 collapse, max_length 330 to cover the longest pair, and batch 16 for the 7.9GB GPU. This has higher expected gain than a fast lexical baseline, and a no-swap transformer risks being near chance if the label is order-sensitive.

### Before experiment 2

Review 1 — bottleneck: Uncertainty about the correct pair representation/augmentation: pair-swap may be inappropriate for symmetric same-story pairs, and no lexical comparison baseline exists.

Only one experiment exists: a transformer with pair_swap_augmentation true, validation accuracy 0.72766. The gap is small (0.0173), but the listed confident mistakes are all true 1 predicted 0, suggesting a systematic representation/augmentation issue rather than pure noise. The main data uncertainty is whether the label is symmetric or antisymmetric. The examples look like same-story headline pairs, so swapping with flipped labels may be the wrong augmentation; testing no-swap is the highest-value data experiment. A fast lexical pair-difference representation is also untested and would provide a diverse baseline/ensemble member if it approaches the transformer.

Review 2 — bottleneck: Model capacity/representation, not regularisation or variance; no lexical baseline exists yet.

Exp1 distilroberta-base with pair-swap and lr 1e-5 reached 0.7277 (SE 0.0145) without collapse. Train-val gap is only 0.0173, so overfitting is not the main issue. The epoch 2 to 3 gain is 0.0053, below one SE, so more epochs or learning-rate tweaks are unlikely to help; I do not propose a training-only candidate. Class recalls are balanced (0.7081/0.7464), though listed confident mistakes are all true 1 predicted 0. The main opportunity is stronger representation/model: a larger pretrained transformer, plus a lexical pair-difference baseline that can test the antisymmetric lexical signal and serve as a diverse ensemble member.

Decision: Current best is distilroberta-base at 0.7277 (validation SE 0.0145). The examples show headline_A as vague/clickbait and headline_B as specific, so the label likely compares the two inputs and reverses when swapped; pair-swap augmentation is appropriate, making the no-swap candidate lower expected value. A lexical tfidf_pair_difference baseline is likely below the transformer and not a finalist. The strongest expected gain is a model change to a larger pretrained transformer: roberta-base with the safe learning rate 1e-5, max_length 330, pair-swap true, and batch_size 8 to fit the 7.9GB GPU.

### Before experiment 3

Review 1 — bottleneck: Representation/augmentation uncertainty and lack of a diverse non-transformer baseline; roberta-base overfits but is best.

Experiment 2 (roberta-base) improved over experiment 1 by 0.03617, about 2.6 validation standard errors, so the larger model helped. However experiment 2 has a train-validation gap of 0.1617, indicating overfitting, and averaging experiments 1 and 2 gives 0.7553, below the best single model, so another similar transformer is not promising. The main open questions are whether a lexical pair-difference model is diverse/strong enough to ensemble, and whether pair-swap augmentation is correct: both runs used it, so there is no no-swap control. I would not try multilingual BERT next: the data is mostly English and it is unlikely to beat roberta-base.

Review 2 — bottleneck: Model capacity helped but RoBERTa now overfits; the remaining model opportunity is diverse lexical representation, not another pretrained transformer.

The model change from distilroberta-base to roberta-base was the largest gain so far (0.72766 to 0.76383, about 2.6 validation standard errors). RoBERTa now overfits (train-validation gap 0.1617), but the catalog offers no larger English pretrained model; bert-base-multilingual-cased is the only untried transformer and the 0.1 non-ASCII fraction is likely punctuation, so expected gain is small. Averaging the two current transformers is already worse than the best single model (0.7553 vs 0.76383), so a soft-voting ensemble of them is refuted. The remaining model-family hypothesis worth testing is a lexical pair-difference model: it is tailored to two-text comparison, supports search, is cheap, and if it reaches about 0.70+ with disagreement it could become a diverse ensemble member later. No other model candidate has strong support.

Decision: Best is experiment 2 (roberta-base, validation accuracy 0.76383, SE 0.0139). Averaging experiments 1 and 2 is already below the best single model (0.7553), so a soft-voting ensemble of the current transformers is not useful now. The no-swap roberta candidate is lower expected value because the examples and prior support an antisymmetric label where pair-swap augmentation is appropriate. The untested tfidf_pair_difference model is tailored to this two-text comparison, supports a cheap hyperparameter search, and is a diverse non-transformer baseline that could become an ensemble member if it reaches a competitive score; it is the most informative next experiment.

### Before experiment 4

Review 1 — bottleneck: RoBERTa overfits; no diverse non-antisymmetric lexical model exists yet.

Best is roberta-base at 0.76383 (SE 0.0139), but it overfits: train sample 0.9255 vs validation 0.76383, gap 0.1617. Training tweaks are usually low-yield, but this gap is the clearest remaining issue, so a lower-learning-rate roberta run is a reasonable training candidate. On the model side, only transformer and antisymmetric tfidf_pair_difference have been tried; a standard tfidf_linear_svm with separate vocabularies is untried, not antisymmetric, and could be a diverse ensemble member. Averaging experiments 2 and 3 gives 0.766, only 0.00217 above best and below one SE, so an ensemble is not yet justified. Avoid seed reruns and multilingual BERT.

Review 2 — bottleneck: Best transformer overfits (gap 0.1617) and no strong diverse second model exists; current ensemble gain is below one standard error.

Best is experiment 2 (roberta-base, validation accuracy 0.76383, SE 0.0139). Experiment 2 overfits: train-validation gap 0.1617. Experiment 3 (tfidf_pair_difference) reaches only 0.68191, and averaging experiments 2 and 3 gives 0.766, just 0.00217 above best, below one SE, so the current ensemble is not useful. Both transformer runs used pair-swap augmentation, and the antisymmetric lexical model beats chance, so the label is likely order-sensitive; a no-swap data candidate has low expected value. The main bottleneck is overfitting of the best transformer and lack of a strong diverse second model. Propose a model search on tfidf_linear_svm as a diverse lexical candidate that could ensemble with experiment 2, and a training regularization of roberta-base to reduce overfitting.

Decision: Best is experiment 2 (roberta-base, validation accuracy 0.76383, SE 0.0139). Experiment 3's lexical pair-difference model is much weaker (0.68191), and averaging experiments 2 and 3 gives only 0.766, a 0.00217 gain below one standard error, so an ensemble is not yet justified. Training tweaks of the already-working transformer are low expected value per the strong prior (0 of 34 training tweaks beat the best by more than one SE). The highest-value remaining move is a model/representation change: an untried non-antisymmetric tfidf_linear_svm with separate vocabularies, searched over analyzer, n-gram range, C, and class_weight. It is diverse from both the transformer and the pair-difference model and could become a useful final ensemble member.

### Before experiment 5

Review 1 — bottleneck: Best transformer overfits (gap 0.1617), but with one experiment left only a low-value training regularization remains; no diverse strong second model exists.

Best is experiment 2 (roberta-base, validation accuracy 0.76383, SE 0.0139). It overfits: train sample 0.9255 vs validation 0.76383, gap 0.1617, though validation was still increasing at epoch 3. The last three experiments all have change_type model and none improved the best by more than one SE, so the next experiment must be training or data. Model candidates are not justified: averaging experiments 2 and 3 gives 0.766, only 0.00217 above best and below one SE; experiment 4 averages worse. A no-swap data candidate is likely wrong because the examples and prior support an order-sensitive label, and both transformer runs used pair-swap. The only remaining plausible non-model move is a training regularization of the best transformer: freeze the encoder for the first epoch and train one extra epoch to reduce overfitting. Expected gain is small and likely below one SE; stopping and delivering experiment 2 is also defensible.

Review 2 — bottleneck: Best transformer overfits (gap 0.1617); no diverse model strong enough to ensemble; remaining model options are weak.

Best is experiment 2 (roberta-base) at validation accuracy 0.76383, but it overfits: train sample 0.9255 vs validation 0.76383, gap 0.1617. Epoch 2 to 3 gain is 0.00851, below one standard error, so more epochs are unlikely to help. Current ensembles are not justified: exp2+exp3 average is 0.766, only 0.00217 above best and below one SE; exp2+exp4 average is 0.7596, below best. The model category has only untried bert-base-multilingual-cased, but the data is mostly English (non_ascii fraction about 0.1), so expected gain is small. The training category has the clearest bottleneck (overfitting), though the prior says training tweaks rarely beat best by more than one SE. With one experiment left, the highest-value test is a roberta-base regularization run freezing the encoder for the first epoch; a multilingual BERT model change is the fallback.

Decision: Best is experiment 2 (roberta-base, validation accuracy 0.76383, SE 0.0139). The last three experiments are all model changes and none improved the best by more than one SE, so the next move must be data or training. The strongest evidence is in experiment 2's confident mistakes: true-1/predicted-0 pairs look like the same story, while true-0/predicted-1 pairs look like different stories. That suggests the label is symmetric same-story matching, so pair_swap_augmentation (which flips labels when swapping) may be actively hurting both transformer runs. A no-swap roberta-base run is the highest-value data experiment and could plausibly improve more than a training tweak. Ensembling is not justified: exp2+exp3 average is only 0.766, 0.00217 above best and below one SE.


## Selection and final model

- Stop: max_experiments_reached — Experiment limit reached
- Selected experiment #2 (`transformer_finetune`), validation accuracy = 0.7638
- Selection rule: highest validation accuracy (0.7638); one standard error on 940 validation rows = 0.0139
- Final model refit on train + validation: True
- Final model file: `final_model.joblib`
- **Test accuracy = 0.7556** (all: accuracy 0.7556, f1_macro 0.7555, balanced_accuracy 0.7556)

## LLM usage

- Model: `DeepSeek-V4-Pro`; calls: 15; calls with unknown usage (booked at their worst-case cost): 0
- Tokens: input 140788, output 126530
- Price (RMB per million tokens): input 8.869344, output 26.608032 (verified)
- Listed price: USD 1.32 / 3.96 per million tokens; source: https://api-docs.deepseek.com/quick_start/pricing/
- **Cost: 4.615411492032 RMB** of a 20 RMB budget
