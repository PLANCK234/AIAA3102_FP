# Run 20261120-061908-headlines-6de15a

- Mode: **formal**, planner: **llm**, elapsed: 153.0 min
- Task: text / binary, metric: `accuracy`
- Hardware: {"cpu_cores": 16, "gpu": true, "gpu_name": "NVIDIA GeForce RTX 5060", "gpu_memory_gb": 7.9}

## Experiments

| # | Algorithm | Validation accuracy | Runtime (s) | Status | Reason given by the planner |
|---:|---|---:|---:|---|---|
| 1 | `transformer_finetune` | 0.6883 | 78.2 | success | No experiments yet. The task is binary text-pair classification; transformer_finetune encodes the two headlines as a sentence pair and is usually the most accurate text model. I choose it first to establish the likely ceiling. I set max_length=320 because headline_A max 128 and headline_B max 195, s |
| 2 | `transformer_finetune` | 0.5117 | 203.6 | success | Experiment 1 underfits: train accuracy 0.6585 and validation still rising from 0.5117 to 0.5638 to 0.6883 at epoch 3, so more capacity/training is the highest-value move. roberta-base with 4 epochs and batch_size 16 should improve on the distilroberta baseline while fitting the 7.9GB GPU; lexical ba |
| 3 | `tfidf_pair_difference` | 0.7032 | 624.2 | success | Experiment 1 (distilroberta) reached 0.6883 but underfit, and experiment 2 (roberta-base) collapsed to majority class, so another transformer is risky. No lexical baseline exists, and the task has exactly two paired text columns, so tfidf_pair_difference is the strongest cheap untested model: it dir |
| 4 | `transformer_finetune` | 0.7394 | 115.8 | success | Exp3 (tfidf_pair_difference) is best at 0.70319 but overfits (train 0.9045 vs val 0.7032). Exp1 (distilroberta) underfits: validation rose from 0.5117 to 0.56383 to 0.6883 at epoch 3, while Exp2 (roberta-base) collapsed to 0.5117. Averaging Exp1+Exp3 gives only 0.7138, +0.0106 over best, below the 0 |
| 5 | `transformer_finetune` | 0.7734 | 309.4 | success | Exp4 (distilroberta + pair_swap) is best at 0.73936, significantly above exp3 (0.70319) and exp1 (0.6883). Exp2 roberta-base collapsed to 0.5117 at lr 2e-5 without swap, but exp4 proved pair_swap_augmentation is valid and gave +0.0362 over exp3 (>2.5 SE). The main remaining opportunity is larger cap |
| 6 | `transformer_finetune` | 0.7745 | 534.1 | success | Experiment 5 (roberta-base, pair_swap, lr 1e-5, 4 epochs) is best at 0.7734, and its per-epoch validation scores are still rising (0.66277, 0.7617, 0.76915, 0.7734), so more training may help. The train-vs-validation gap is 0.1361, so I avoid lowering the learning rate further and instead extend the |
| 7 | `transformer_finetune` | 0.7638 | 688.3 | success | Exp6 is best at 0.77447 but is only +0.00107 over exp5 (0.7734), below the validation SE of 0.0136, and it overfits more: train 0.9355 vs val 0.7745, gap 0.161. Averaging exp5+exp6 gives 0.7819, only +0.0074 over exp6, so an ensemble is not justified. The tfidf_linear_svm candidate is unlikely to be |

Parameters of each experiment:

- #1 `transformer_finetune` {"model_name": "distilroberta-base", "epochs": 3, "learning_rate": 2e-05, "batch_size": 32, "max_length": 320, "pair_swap_augmentation": false, "device": "auto", "encoder_lr_scale": 1.0, "freeze_encoder_epochs": 0} seed 42 — best epoch 3; validation score per epoch [0.5117, 0.56383, 0.6883]
  - fit: {"train_accuracy_on_sample": 0.6585, "validation_accuracy": 0.6883, "generalization_gap": -0.0298}
- #2 `transformer_finetune` {"model_name": "roberta-base", "epochs": 4, "learning_rate": 2e-05, "batch_size": 16, "max_length": 320, "pair_swap_augmentation": false, "device": "auto", "encoder_lr_scale": 1.0, "freeze_encoder_epochs": 0} seed 42 — best epoch 1; validation score per epoch [0.5117, 0.5117, 0.5117]; COLLAPSED: no better than always predicting the majority class (0.5117); stopped early
  - fit: {"train_accuracy_on_sample": 0.489, "validation_accuracy": 0.5117, "generalization_gap": -0.0227}
  - versus best: {"best_experiment_id": 1, "prediction_disagreement": 0.4213, "validation_accuracy_of_average": 0.6798}
- #3 `tfidf_pair_difference` {"analyzer": "word", "max_ngram": 2, "min_df": 2, "C": 0.5} seed 42 — searched 16 trials (8 pruned) in 616.0 s; chose {'analyzer': 'word+char', 'max_ngram': 3, 'min_df': 2, 'C': 0.2432465935949286}
  - search space: {"parameters": {"analyzer": {"choices": ["word", "char_wb", "word+char"]}, "max_ngram": {"low": 1, "high": 4, "log": false}, "min_df": {"low": 1, "high": 10, "log": false}, "C": {"low": 0.01, "high": 100.0, "log": true}}, "trials": 30, "folds": 3, "max_minutes": 10}
  - search (train-split CV): 16 trials, 8 pruned, 616.0 s; {"cv_accuracy_of_fixed_parameters": 0.67353, "best_cv_accuracy": 0.70064, "best_cv_fold_scores": [0.70582, 0.69787, 0.69823]}; chosen {"analyzer": "word+char", "max_ngram": 3, "min_df": 2, "C": 0.2432465935949286}
  - fit: {"train_accuracy_on_sample": 0.9045, "validation_accuracy": 0.7032, "generalization_gap": 0.2013}
  - versus best: {"best_experiment_id": 1, "prediction_disagreement": 0.2872, "validation_accuracy_of_average": 0.7138}
- #4 `transformer_finetune` {"model_name": "distilroberta-base", "epochs": 4, "learning_rate": 2e-05, "batch_size": 32, "max_length": 320, "pair_swap_augmentation": true, "device": "auto", "encoder_lr_scale": 1.0, "freeze_encoder_epochs": 0} seed 42 — best epoch 4; validation score per epoch [0.58404, 0.73511, 0.73617, 0.73936]
  - fit: {"train_accuracy_on_sample": 0.83, "validation_accuracy": 0.7394, "generalization_gap": 0.0906}
  - versus best: {"best_experiment_id": 3, "prediction_disagreement": 0.2319, "validation_accuracy_of_average": 0.7447}
- #5 `transformer_finetune` {"model_name": "roberta-base", "epochs": 4, "learning_rate": 1e-05, "batch_size": 16, "max_length": 320, "pair_swap_augmentation": true, "device": "auto", "encoder_lr_scale": 1.0, "freeze_encoder_epochs": 0} seed 42 — best epoch 4; validation score per epoch [0.66277, 0.7617, 0.76915, 0.7734]
  - fit: {"train_accuracy_on_sample": 0.9095, "validation_accuracy": 0.7734, "generalization_gap": 0.1361}
  - versus best: {"best_experiment_id": 4, "prediction_disagreement": 0.1723, "validation_accuracy_of_average": 0.7777}
- #6 `transformer_finetune` {"model_name": "roberta-base", "epochs": 6, "learning_rate": 1e-05, "batch_size": 16, "max_length": 320, "pair_swap_augmentation": true, "device": "auto", "encoder_lr_scale": 1.0, "freeze_encoder_epochs": 0} seed 42 — best epoch 6; validation score per epoch [0.61064, 0.74681, 0.76809, 0.75957, 0.76383, 0.77447]
  - fit: {"train_accuracy_on_sample": 0.9355, "validation_accuracy": 0.7745, "generalization_gap": 0.161}
  - versus best: {"best_experiment_id": 5, "prediction_disagreement": 0.1202, "validation_accuracy_of_average": 0.7819}
- #7 `transformer_finetune` {"model_name": "roberta-base", "epochs": 6, "learning_rate": 1e-05, "batch_size": 16, "max_length": 320, "pair_swap_augmentation": true, "device": "auto", "encoder_lr_scale": 0.25, "freeze_encoder_epochs": 0} seed 42 — best epoch 6; validation score per epoch [0.57979, 0.72553, 0.75319, 0.75745, 0.76277, 0.76383]
  - fit: {"train_accuracy_on_sample": 0.804, "validation_accuracy": 0.7638, "generalization_gap": 0.0402}
  - versus best: {"best_experiment_id": 6, "prediction_disagreement": 0.1319, "validation_accuracy_of_average": 0.7734}

## Agent research notes

### Before experiment 1

Review 1 — bottleneck: Unknown with no experiments; likely representation: separate TF-IDF vocabularies cannot model headline-pair interactions, and default transformer length truncates headline_B.

No experiments yet. The data is balanced (0:4126, 1:4175), so accuracy is a stable metric; with validation standard error 0.0141, only differences above about 1.4 points are meaningful. Headlines are similar in length, with about 10% non-ASCII and 8% duplicates. headline_B max 195 characters exceeds the transformer default max_length 128, so a transformer run should use max_length 256. The main uncertainty is whether the label depends on lexical cues or on semantic relation between the two headlines; a strong lexical search and a transformer cover both. A combined-column feature tests cross-headline n-grams for lexical models.

Review 2 — bottleneck: No baseline model exists yet; training choices cannot be diagnosed until a tuned lexical baseline is established.

No experiments exist yet, so there is no observed over/under-fitting, weak class, or seed variance to act on; pure training changes to an already-tried model are premature. The useful training-category first moves are hyperparameter searches that train a strong lexical model and tune its regularization/ngram representation in one step. Validation SE is 0.0141, so only differences above about 1.4 points should be treated as real. Classes are nearly balanced, so class_weight is unlikely to help. A transformer fine-tune is a reasonable later training candidate but is riskier before any lexical baseline exists.

Decision: No experiments yet. The task is binary text-pair classification; transformer_finetune encodes the two headlines as a sentence pair and is usually the most accurate text model. I choose it first to establish the likely ceiling. I set max_length=320 because headline_A max 128 and headline_B max 195, so a concatenated pair can reach ~326 characters; 256 would truncate some. I keep pair_swap_augmentation=false because we do not know that swapping reverses the label. I considered a TF-IDF lexical search (fast baseline) but it is less likely to be the final best model; we have 7 experiments and 240 minutes, so we can run lexical baselines next if needed.

### Before experiment 2

Review 1 — bottleneck: Representation: no lexical or cross-headline baseline exists; raw transformer sentence-pair encoding may not be the best representation for this pair task.

Only one experiment exists: transformer_finetune validation accuracy 0.6883 with SE 0.0151. It used max_length 320, so truncation is not the issue. No lexical baseline has been run, so the representation bottleneck is untested. The examples suggest stylistic differences between the two headlines (clickbait-style phrases, specific vs vague wording), which lexical and pair-difference features can capture cheaply. Data changes are therefore the right next step: combined text enables cross-headline n-grams, unique-token strings focus on differences, and tfidf_pair_difference directly models vec(A)-vec(B). These are low-risk and test whether the signal is lexical before spending more on transformer tuning.

Review 2 — bottleneck: Underfit transformer: training loss high and validation still improving at epoch 3; no lexical baseline yet.

Only one transformer run exists. It is underfit rather than overfit: validation accuracy 0.6883 and per-epoch scores still rising (0.5117 -> 0.56383 -> 0.6883), while training loss remains 0.6526 and train sample accuracy is only 0.6585. The main bottleneck is therefore model capacity/training length. A larger transformer and longer training are the most promising next moves. No lexical baseline exists yet, so a cheap TF-IDF run with a combined-headline feature is also useful to test cross-headline n-grams and provide an ensemble candidate later. Validation SE is 0.0151, so only gains above about 1.5 points should be treated as real.

Decision: Experiment 1 underfits: train accuracy 0.6585 and validation still rising from 0.5117 to 0.5638 to 0.6883 at epoch 3, so more capacity/training is the highest-value move. roberta-base with 4 epochs and batch_size 16 should improve on the distilroberta baseline while fitting the 7.9GB GPU; lexical baselines are lower priority and can be added later for ensemble diversity.

### Before experiment 3

Review 1 — bottleneck: Representation/model family: no lexical or pair-difference baseline exists, and transformer optimization is unstable (roberta collapsed).

Only transformer models have been tried. Experiment 1 (distilroberta) underfits: train accuracy 0.6585 and validation still rising to 0.6883 at epoch 3. Experiment 2 (roberta-base) collapsed to majority class (0.5117), so another larger transformer at the same learning rate is risky. No lexical or pair-difference baseline exists. The paired headlines show clear lexical/stylistic differences, so cheap TF-IDF models that exploit headline differences are the most informative next step. A pair-difference model directly tests whether the label is order-sensitive/antisymmetric; a combined-overlap feature tests cross-headline n-grams.

Review 2 — bottleneck: No non-transformer baseline; transformer optimization is unstable and underfit.

Only transformer_finetune has been tried. Experiment 1 (distilroberta-base) reached validation accuracy 0.6883 with train_accuracy_on_sample 0.6585 and validation still rising, so it underfits. Experiment 2 (roberta-base) collapsed to the majority class (0.5117, all class 1), so a larger transformer is not automatically better and optimization is unstable. No lexical model exists. The task has exactly two text columns and the examples show paired headlines with wording contrasts, so the strongest untested model hypothesis is a pair-difference lexical model. A separate-vocabulary linear SVM is a cheap diverse baseline. I would not spend another model slot on a large transformer until lexical evidence exists.

Decision: Experiment 1 (distilroberta) reached 0.6883 but underfit, and experiment 2 (roberta-base) collapsed to majority class, so another transformer is risky. No lexical baseline exists, and the task has exactly two paired text columns, so tfidf_pair_difference is the strongest cheap untested model: it directly models lexical differences between headline_A and headline_B. A search over analyzer, n-gram range, min_df, and C is low-cost and can establish whether the signal is lexical while providing ensemble diversity.

### Before experiment 4

Review 1 — bottleneck: Model optimization and generalization: the lexical model overfits, while transformer training is underfit or unstable.

The best model is lexical (exp3, 0.70319) but overfits: train accuracy 0.9045 vs validation 0.7032, gap 0.2013. The transformer evidence is mixed: exp1 underfits (train 0.6585, validation still rising to 0.6883 at epoch 3), while exp2 roberta-base collapsed to majority class at lr 2e-5. The exp1-exp3 difference is only about one standard error, so neither family is clearly superior. The main opportunity is to improve transformer training stability/fit and to add a diverse lexical model. Averaging exp1 and exp3 gives 0.7138, only 0.0106 above exp3, so an ensemble is not yet clearly worth running.

Review 2 — bottleneck: Transformer underfits and lexical pair-difference overfits; no single model clearly above noise.

Best is exp3 tfidf_pair_difference 0.7032, but only 0.0149 above exp1 transformer 0.6883, exactly one SE, so no clear winner. Exp3 overfits (train 0.9045, gap 0.2013); exp1 underfits (train sample 0.6585, val still rising to 0.6883 at epoch 3). Exp2 roberta collapsed. Ensemble exp1+exp3 gives 0.7138, only 0.0106 above best, below SE, so not yet worth running. Main bottleneck is fitting capacity/regularization: transformer needs longer training, lexical model needs less overfit. Data changes are lower priority because pair-difference already captures lexical differences and overfits; additional text features may worsen overfit. Propose three: train distilroberta longer; try linear SVM with combined column for diverse lexical model; normalize numbers in pair-difference to reduce overfit.

Decision: Exp3 (tfidf_pair_difference) is best at 0.70319 but overfits (train 0.9045 vs val 0.7032). Exp1 (distilroberta) underfits: validation rose from 0.5117 to 0.56383 to 0.6883 at epoch 3, while Exp2 (roberta-base) collapsed to 0.5117. Averaging Exp1+Exp3 gives only 0.7138, +0.0106 over best, below the 0.0149 SE, so an ensemble is not yet justified. The strong antisymmetric pair-difference result suggests the label reverses when the two headlines are swapped, so enabling pair_swap_augmentation should be valid and doubles training data. I therefore improve the stable distilroberta run with more effective training and swap augmentation, using 4 epochs because swap augmentation already doubles examples per epoch. This is safer than retrying roberta-base and more likely to raise the ceiling than another lexical model.

### Before experiment 5

Review 1 — bottleneck: Transformer has plateaued near 0.739; lexical model overfits and is not diverse enough to ensemble.

Exp4 (distilroberta + pair swap) is best at 0.73936, +0.0362 over exp3, more than 2.5 SE, so swap augmentation is validated. Its per-epoch validation plateau (0.73511, 0.73617, 0.73936) and train accuracy 0.83 with gap 0.0906 suggest diminishing returns from more epochs but no severe overfit. Exp2 roberta-base collapsed without swap, so larger capacity is only worth retrying with lower lr and swap. Exp3 lexical model overfits (train 0.9045 vs val 0.70319), and averaging exp3+exp4 gives only 0.7447 (+0.0053, below SE), so an ensemble is not yet justified. Main bottleneck is the transformer plateau and lack of a strong diverse second model.

Review 2 — bottleneck: Transformer capacity/optimization: distilroberta with pair-swap is best but mildly underfit; roberta-base collapsed at lr 2e-5.

Exp4 is best at 0.73936, significantly above exp3 0.70319 (about 2.5 SE). Exp4 still looks mildly underfit: train_accuracy_on_sample 0.83, generalization_gap 0.0906, and validation per epoch still rising to 0.73936 at epoch 4. Exp1 without swap and only 3 epochs underfit; exp2 roberta-base collapsed to majority class. Exp3 lexical model overfits. Averaging exp4 and exp3 gives 0.7447, only +0.0053 over exp4, below the 0.0143 SE, so an ensemble is not yet justified. The main bottleneck is transformer capacity/optimization: distilroberta with pair-swap works but may benefit from longer training, while roberta-base may work with lower learning rate and swap augmentation.

Decision: Exp4 (distilroberta + pair_swap) is best at 0.73936, significantly above exp3 (0.70319) and exp1 (0.6883). Exp2 roberta-base collapsed to 0.5117 at lr 2e-5 without swap, but exp4 proved pair_swap_augmentation is valid and gave +0.0362 over exp3 (>2.5 SE). The main remaining opportunity is larger capacity: retry roberta-base with pair_swap and a lower lr 1e-5 to reduce collapse risk. Longer distilroberta training is lower risk but its per-epoch scores plateaued (0.7351, 0.7362, 0.7394), so expected gain is small; ensemble exp4+exp3 gives only 0.7447 (+0.0053, below SE 0.0143) and is not yet justified.

### Before experiment 6

Review 1 — bottleneck: Best transformer overfits and lacks a strong diverse second model; data normalization has limited upside.

Exp5 (roberta-base + pair_swap) is best at 0.7734, significantly above exp4 0.73936. It overfits (train 0.9095, gap 0.1361) but validation per epoch is still rising, so training changes may help; this review focuses on model/data. Exp3 lexical model overfits more (train 0.9045, val 0.7032, gap 0.2013). Averaging exp5+exp4 gives 0.7777, only +0.0043 over exp5, below the 0.0137 SE, so an ensemble is not justified. Untested model families are tfidf_linear_svm and tfidf_logistic_regression; linear SVM is the strongest lexical baseline and could add diversity. Data feature engineering for the transformer is unlikely to beat raw pretrained text; the only clear data mechanism is normalization to reduce lexical overfit.

Review 2 — bottleneck: Overfitting/generalization, not raw representation: best transformer train 0.9095 vs val 0.7734; lexical model gap 0.2013.

Best model exp5 (0.7734) overfits: train 0.9095 vs val 0.7734, gap 0.1361. Data profile shows non_ascii_fraction 0.0975/0.1 and duplicate_fraction 0.0825/0.077, so cleaning may reduce spurious tokenizer variation, but expected gains are likely small relative to SE 0.0137. Pair-swap augmentation already validated as a data augmentation. Remaining data levers are normalization and explicit style markers; a lexical normalization candidate may also reduce exp3 overfit (gap 0.2013) and improve ensemble diversity. Data is secondary to model/training, but low-risk probes are justified.

Decision: Experiment 5 (roberta-base, pair_swap, lr 1e-5, 4 epochs) is best at 0.7734, and its per-epoch validation scores are still rising (0.66277, 0.7617, 0.76915, 0.7734), so more training may help. The train-vs-validation gap is 0.1361, so I avoid lowering the learning rate further and instead extend the same schedule to 6 epochs, which also avoids the zero-learning-rate final epoch seen in exp5. An ensemble of exp5+exp4 gives only 0.7777 (+0.0043, below the 0.0137 SE), so it is not yet justified. The lexical SVM/data candidates are unlikely to beat the transformer ceiling, so the single most valuable next step is a longer roberta-base run with the validated pair-swap augmentation.

### Before experiment 7

Review 1 — bottleneck: Overfitting/generalization: best transformer train 0.9355 vs val 0.77447; exp6 vs exp5 is noise.

Exp6 is best at 0.77447 but overfits: train 0.9355, gap 0.161. Exp5 is 0.7734 with gap 0.1361; the 0.00107 difference is below the 0.0136 SE, so longer training only increased train accuracy. The bottleneck is overfitting/generalization, not capacity. Data/model categories have limited direct upside: averaging exp5+exp6 gives 0.7819, only +0.0074 (below SE), so an ensemble is not justified. Untested tfidf_linear_svm could add a diverse lexical model but is unlikely to beat the transformer; data normalization may reduce spurious surface variation but pretrained tokenizers are already robust. Propose one model probe and one data probe.

Review 2 — bottleneck: Overfitting in roberta-base fine-tune: train 0.9355 vs val 0.7745, gap 0.161; longer training did not help.

Best exp6 (0.77447) is not a real improvement over exp5 (0.7734): +0.00107 < SE 0.0136. Extending 4->6 epochs increased overfit: train 0.9095->0.9355, gap 0.1361->0.161, with val per epoch fluctuating. Thus further epochs/longer training is refuted; training changes should target regularization. Ensemble exp6+exp5 gives 0.7819 (+0.00743 < SE), not justified. Main bottleneck is overfitting of roberta-base fine-tune. Candidate A lowers encoder LR to reduce encoder overfit while keeping head LR; candidate B uses larger batch and one frozen epoch; candidate C lowers global LR. With one experiment left, I would run A.

Decision: Exp6 is best at 0.77447 but is only +0.00107 over exp5 (0.7734), below the validation SE of 0.0136, and it overfits more: train 0.9355 vs val 0.7745, gap 0.161. Averaging exp5+exp6 gives 0.7819, only +0.0074 over exp6, so an ensemble is not justified. The tfidf_linear_svm candidate is unlikely to beat the transformer, and the data-normalization candidate risks losing semantic information for small gain. The most plausible remaining lever is regularization of the validated roberta-base + pair-swap setup: lower the encoder learning rate to 0.25x while keeping the head at 1e-5, with 6 epochs so the slower encoder still gets updates. This directly targets the observed overfitting without the underfitting risk of lowering the global learning rate to 5e-6.


## Selection and final model

- Stop: max_experiments_reached — Experiment limit reached
- Selected experiment #6 (`transformer_finetune`), validation accuracy = 0.7745
- Selection rule: highest validation accuracy (0.7745); one standard error on 940 validation rows = 0.0136
- Final model refit on train + validation: True
- Final model file: `final_model.joblib`
- **Test accuracy = 0.7525** (all: accuracy 0.7525, f1_macro 0.7525, balanced_accuracy 0.7526)

## LLM usage

- Model: `DeepSeek-V4-Pro`; calls: 23; calls with unknown usage (booked at their worst-case cost): 2
- Tokens: input 331500, output 243312
- Price (RMB per million tokens): input 8.869344, output 26.608032 (verified)
- Listed price: USD 1.32 / 3.96 per million tokens; source: https://api-docs.deepseek.com/quick_start/pricing/
- **Cost: 9.414241017984 RMB** of a 20 RMB budget
