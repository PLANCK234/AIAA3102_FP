# Run 20261116-231839-headlines-cfea3a

- Mode: **formal**, planner: **llm**, elapsed: 106.6 min
- Task: text / binary, metric: `accuracy`
- Hardware: {"cpu_cores": 16, "gpu": true, "gpu_name": "NVIDIA GeForce RTX 5060", "gpu_memory_gb": 7.9}

## Experiments

| # | Algorithm | Validation accuracy | Runtime (s) | Status | Reason given by the planner |
|---:|---|---:|---:|---|---|
| 1 | `tfidf_pair_difference` | 0.6968 | 158.2 | success | No experiments yet. The task has exactly two text columns and a balanced binary label, so the antisymmetric tfidf_pair_difference model is the strongest fast lexical baseline and directly encodes headline_A - headline_B. A small Optuna search over analyzer, n-gram range, min_df, and C should establi |
| 2 | `transformer_finetune` | 0.7489 | 90.4 | success | The only model so far is a lexical tfidf_pair_difference baseline at 0.6968 validation accuracy, and its confident mistakes are semantic paraphrase/negation cases that n-gram overlap cannot resolve. A sentence-pair transformer is the highest expected gain candidate and should clearly beat the lexica |
| 3 | `transformer_finetune` | 0.7734 | 303.3 | success | Best is transformer_finetune at 0.7489 vs lexical 0.6968, a gap clearly above the 1.4% validation SE. The transformer's validation rose each epoch (0.641, 0.734, 0.749) and its generalization gap is only 2.1%, suggesting underfitting rather than overfitting; confident mistakes are semantic paraphras |
| 4 | `transformer_finetune` | 0.7745 | 451.2 | success | Best model is roberta-base at 0.7734 (exp3), and its validation score rose every epoch (0.6628, 0.7617, 0.7692, 0.7734), suggesting it is still slightly undertrained. The exp2+exp3 probability average only improved to 0.7766 (+0.0032), which is noise relative to the 0.0137 validation SE, so an ensem |
| 5 | `transformer_finetune` | 0.7713 | 421.9 | success | Exp4 (roberta-base, 6 epochs, lr 1e-5) is best at 0.7745 but only +0.0011 over exp3, and its train-val gap widened to 0.161, suggesting overfitting. The exp3+exp4 average gain is +0.0074, below the 0.0136 validation SE, so an ensemble is not yet justified. A lower learning rate with longer training  |
| 6 | `transformer_finetune` | 0.7606 | 794.9 | success | Best single model is exp4 (roberta-base, 6 epochs, lr 1e-5, batch 16) at 0.7745. Exp3 and exp5 are within the 0.0136 validation SE, and the predicted ensemble gain from averaging exp3/4/5 is only about +0.0074, below one SE, so a soft-voting ensemble is not yet justified. Exp5 showed that lowering l |
| 7 | `transformer_finetune` | 0.7745 | 432.4 | success | Best single model is exp4 (roberta-base, 6 epochs, lr 1e-5, batch 16, max_length 256) at 0.7745. The exp3+exp4 average is only +0.0074 over best, below the 0.0136 validation SE, so a soft-voting ensemble is not justified. The remaining untested lever with real evidence is truncation: headline_A max  |

Parameters of each experiment:

- #1 `tfidf_pair_difference` {"analyzer": "word", "max_ngram": 2, "min_df": 2, "C": 0.5} seed 42 — searched 14 trials (6 pruned) in 152.4 s; chose {'analyzer': 'word+char', 'max_ngram': 3, 'min_df': 2, 'C': 0.14000434415427385}
  - search space: {"parameters": {"analyzer": {"choices": ["word", "char_wb", "word+char"]}, "max_ngram": {"low": 1, "high": 4, "log": false}, "min_df": {"low": 1, "high": 5, "log": false}, "C": {"low": 0.01, "high": 100.0, "log": true}}, "trials": 20, "folds": 3, "max_minutes": 10}
  - search (train-split CV): 14 trials, 6 pruned, 152.4 s; {"cv_accuracy_of_fixed_parameters": 0.67353, "best_cv_accuracy": 0.70016, "best_cv_fold_scores": [0.70293, 0.69714, 0.7004]}; chosen {"analyzer": "word+char", "max_ngram": 3, "min_df": 2, "C": 0.14000434415427385}
  - fit: {"train_accuracy_on_sample": 0.878, "validation_accuracy": 0.6968, "generalization_gap": 0.1812}
- #2 `transformer_finetune` {"model_name": "distilroberta-base", "epochs": 3, "learning_rate": 2e-05, "batch_size": 32, "max_length": 256, "pair_swap_augmentation": true} seed 42 — best epoch 3; validation score per epoch [0.64149, 0.73404, 0.74894]
  - fit: {"train_accuracy_on_sample": 0.77, "validation_accuracy": 0.7489, "generalization_gap": 0.0211}
  - versus best: {"best_experiment_id": 1, "prediction_disagreement": 0.233, "validation_accuracy_of_average": 0.733}
- #3 `transformer_finetune` {"model_name": "roberta-base", "epochs": 4, "learning_rate": 1e-05, "batch_size": 16, "max_length": 256, "pair_swap_augmentation": true} seed 42 — best epoch 4; validation score per epoch [0.66277, 0.7617, 0.76915, 0.7734]
  - fit: {"train_accuracy_on_sample": 0.9095, "validation_accuracy": 0.7734, "generalization_gap": 0.1361}
  - versus best: {"best_experiment_id": 2, "prediction_disagreement": 0.1691, "validation_accuracy_of_average": 0.7766}
- #4 `transformer_finetune` {"model_name": "roberta-base", "epochs": 6, "learning_rate": 1e-05, "batch_size": 16, "max_length": 256, "pair_swap_augmentation": true} seed 42 — best epoch 6; validation score per epoch [0.61064, 0.74681, 0.76809, 0.75957, 0.76383, 0.77447]
  - fit: {"train_accuracy_on_sample": 0.9355, "validation_accuracy": 0.7745, "generalization_gap": 0.161}
  - versus best: {"best_experiment_id": 3, "prediction_disagreement": 0.1202, "validation_accuracy_of_average": 0.7819}
- #5 `transformer_finetune` {"model_name": "roberta-base", "epochs": 8, "learning_rate": 5e-06, "batch_size": 16, "max_length": 256, "pair_swap_augmentation": true} seed 42 — best epoch 3; validation score per epoch [0.59894, 0.75638, 0.77128, 0.75106, 0.75851, 0.7617]; stopped early: no validation improvement for several epochs
  - fit: {"train_accuracy_on_sample": 0.8315, "validation_accuracy": 0.7713, "generalization_gap": 0.0602}
  - versus best: {"best_experiment_id": 4, "prediction_disagreement": 0.133, "validation_accuracy_of_average": 0.7819}
- #6 `transformer_finetune` {"model_name": "roberta-base", "epochs": 6, "learning_rate": 1e-05, "batch_size": 8, "max_length": 256, "pair_swap_augmentation": true} seed 42 — best epoch 6; validation score per epoch [0.55957, 0.59362, 0.6734, 0.72447, 0.75319, 0.76064]
  - fit: {"train_accuracy_on_sample": 0.8075, "validation_accuracy": 0.7606, "generalization_gap": 0.0469}
  - versus best: {"best_experiment_id": 4, "prediction_disagreement": 0.1606, "validation_accuracy_of_average": 0.7702}
- #7 `transformer_finetune` {"model_name": "roberta-base", "epochs": 6, "learning_rate": 1e-05, "batch_size": 16, "max_length": 384, "pair_swap_augmentation": true} seed 42 — best epoch 6; validation score per epoch [0.61064, 0.74681, 0.76809, 0.75957, 0.76383, 0.77447]
  - fit: {"train_accuracy_on_sample": 0.9355, "validation_accuracy": 0.7745, "generalization_gap": 0.161}
  - versus best: {"best_experiment_id": 4, "prediction_disagreement": 0.0, "validation_accuracy_of_average": 0.7745}

## Agent research notes

### Before experiment 1

Review 1 — bottleneck: Likely semantic/paraphrase understanding beyond lexical n-gram overlap, plus transformer seed variance on only 8.3k training rows.

No experiments yet. Balanced binary text-pair task with two headline columns; validation SE is 0.0141, so only differences above about 1.4% are meaningful. The paired-column structure and examples suggest a comparison/paraphrase problem, so antisymmetric lexical modeling and sentence-pair transformers are the right first model forms. Start with a fast tfidf_pair_difference search to establish a lexical floor, then a distilroberta sentence-pair fine-tune to capture semantics. A third diverse linear SVM on separate column vocabularies may later help an ensemble if it disagrees with the first two.

Review 2 — bottleneck: Likely semantic/paraphrase understanding beyond lexical n-gram overlap, plus transformer seed variance on only 8.3k training rows.

No experiments yet. Balanced binary text-pair task with two headline columns; validation SE is 0.0141, so only differences above about 1.4% are meaningful. The paired-column structure and examples suggest a comparison/paraphrase problem, so antisymmetric lexical modeling and sentence-pair transformers are the right first model forms. Start with a fast tfidf_pair_difference search to establish a lexical floor, then a distilroberta sentence-pair fine-tune to capture semantics. A third diverse linear SVM on separate column vocabularies may later help an ensemble if it disagrees with the first two.

Decision: No experiments yet. The task has exactly two text columns and a balanced binary label, so the antisymmetric tfidf_pair_difference model is the strongest fast lexical baseline and directly encodes headline_A - headline_B. A small Optuna search over analyzer, n-gram range, min_df, and C should establish a robust lexical floor quickly before spending GPU time on a transformer.

### Before experiment 2

Review 1 — bottleneck: Semantic/paraphrase understanding beyond lexical n-gram overlap; transformer seed variance on 8.3k rows.

Only a lexical antisymmetric TF-IDF model has been run: val 0.697 (SE 0.015), train 0.878, so it overfits but is a usable floor. Confident mistakes are semantic paraphrases/negations, indicating lexical n-gram overlap is insufficient. The main next step is a sentence-pair transformer. A diverse separate-vocabulary linear SVM is also worth building for a later ensemble, since it should disagree with the pair-difference model. A larger transformer is a capacity probe.

Review 2 — bottleneck: Semantic/paraphrase understanding beyond lexical n-gram overlap; transformer seed variance on 8.3k rows.

Only a lexical antisymmetric TF-IDF model has been run: val 0.697 (SE 0.015), train 0.878, so it overfits but is a usable floor. Confident mistakes are semantic paraphrases/negations, indicating lexical n-gram overlap is insufficient. The main next step is a sentence-pair transformer. A diverse separate-vocabulary linear SVM is also worth building for a later ensemble, since it should disagree with the pair-difference model. A larger transformer is a capacity probe.

Decision: The only model so far is a lexical tfidf_pair_difference baseline at 0.6968 validation accuracy, and its confident mistakes are semantic paraphrase/negation cases that n-gram overlap cannot resolve. A sentence-pair transformer is the highest expected gain candidate and should clearly beat the lexical floor if the label is semantic. I use distilroberta-base with pair-swap augmentation and max_length 256 to cover the observed headline lengths (max 195 characters) without truncating many pairs.

### Before experiment 3

Review 1 — bottleneck: Semantic paraphrase understanding and transformer capacity/seed variance; lexical models are too weak to help an ensemble.

Best is transformer 0.7489 vs lexical 0.6968, a 5.2% gap clearly above the 1.4% SE. Transformer generalization gap is only 2.1% and validation improved each epoch (0.641, 0.734, 0.749), suggesting underfitting rather than severe overfitting. Confident mistakes are semantic paraphrase/negation cases, so representation capacity is the likely limit. Averaging the transformer with the lexical model hurt (0.733), so weak lexical ensembling is not promising. Next experiments should improve the transformer itself: larger pretrained model, longer/lower-lr training, and seed variance for a possible two-seed ensemble.

Review 2 — bottleneck: Semantic paraphrase understanding and transformer capacity/seed variance; lexical models are too weak to help an ensemble.

Best is transformer 0.7489 vs lexical 0.6968, a 5.2% gap clearly above the 1.4% SE. Transformer generalization gap is only 2.1% and validation improved each epoch (0.641, 0.734, 0.749), suggesting underfitting rather than severe overfitting. Confident mistakes are semantic paraphrase/negation cases, so representation capacity is the likely limit. Averaging the transformer with the lexical model hurt (0.733), so weak lexical ensembling is not promising. Next experiments should improve the transformer itself: larger pretrained model, longer/lower-lr training, and seed variance for a possible two-seed ensemble.

Decision: Best is transformer_finetune at 0.7489 vs lexical 0.6968, a gap clearly above the 1.4% validation SE. The transformer's validation rose each epoch (0.641, 0.734, 0.749) and its generalization gap is only 2.1%, suggesting underfitting rather than overfitting; confident mistakes are semantic paraphrase/negation cases, so capacity is the likely bottleneck. Averaging with the lexical model hurt (0.733), so weak lexical ensembling is not promising. Among candidates, roberta-base has the highest expected gain (+1-2%) versus longer distilroberta training (+0.5-1.5%) or a seed rerun that only helps after a second ensemble experiment. I use max_length 256 to avoid truncation, batch_size 16 to fit GPU memory, lr 1e-5, and 4 epochs to avoid undertraining at the lower learning rate.

### Before experiment 4

Review 1 — bottleneck: Transformer capacity and seed variance on semantic paraphrase/negation cases; lexical models are too weak to add ensemble value.

Best is roberta-base at 0.7734 (SE 0.0137). Exp3 validation improved each epoch (0.6628, 0.7617, 0.7692, 0.7734), so it is still slightly undertrained; the 0.136 train-val gap is acceptable with best-epoch selection. Exp2+Exp3 probability averaging gave 0.7766, only +0.0032 over best, so that pair alone is not a significant ensemble. Confident mistakes remain semantic paraphrase/negation cases, indicating model capacity/seed variance is the main limit; lexical models are too weak to help.

Review 2 — bottleneck: Transformer capacity and seed variance on semantic paraphrase/negation cases; lexical models are too weak to add ensemble value.

Best is roberta-base at 0.7734 (SE 0.0137). Exp3 validation improved each epoch (0.6628, 0.7617, 0.7692, 0.7734), so it is still slightly undertrained; the 0.136 train-val gap is acceptable with best-epoch selection. Exp2+Exp3 probability averaging gave 0.7766, only +0.0032 over best, so that pair alone is not a significant ensemble. Confident mistakes remain semantic paraphrase/negation cases, indicating model capacity/seed variance is the main limit; lexical models are too weak to help.

Decision: Best model is roberta-base at 0.7734 (exp3), and its validation score rose every epoch (0.6628, 0.7617, 0.7692, 0.7734), suggesting it is still slightly undertrained. The exp2+exp3 probability average only improved to 0.7766 (+0.0032), which is noise relative to the 0.0137 validation SE, so an ensemble is not yet justified. The highest-value next step is to extend the same roberta-base configuration to 6 epochs at lr 1e-5 to capture the remaining training signal; if this improves the single model, a later second seed can be added for a stronger ensemble.

### Before experiment 5

Review 1 — bottleneck: Overfitting of roberta-base and seed variance on hard semantic paraphrase/negation pairs; current ensemble gain is below noise.

Exp4 (roberta-base, 6 epochs, lr 1e-5) is best at 0.7745, but only +0.0011 over exp3 (noise). Exp3+exp4 probability average is 0.7819, +0.0074 over exp4, below the 0.0136 SE, so an ensemble is not yet justified. Exp4 train accuracy 0.935 vs val 0.774 shows overfitting, though validation still improved to epoch 6. Confident mistakes remain semantic paraphrase/negation cases with very high confidence. Next steps should improve the single roberta-base model via lower/longer training and gather seed variance for a later ensemble.

Review 2 — bottleneck: Overfitting of roberta-base and seed variance on hard semantic paraphrase/negation pairs; current ensemble gain is below noise.

Exp4 (roberta-base, 6 epochs, lr 1e-5) is best at 0.7745, but only +0.0011 over exp3 (noise). Exp3+exp4 probability average is 0.7819, +0.0074 over exp4, below the 0.0136 SE, so an ensemble is not yet justified. Exp4 train accuracy 0.935 vs val 0.774 shows overfitting, though validation still improved to epoch 6. Confident mistakes remain semantic paraphrase/negation cases with very high confidence. Next steps should improve the single roberta-base model via lower/longer training and gather seed variance for a later ensemble.

Decision: Exp4 (roberta-base, 6 epochs, lr 1e-5) is best at 0.7745 but only +0.0011 over exp3, and its train-val gap widened to 0.161, suggesting overfitting. The exp3+exp4 average gain is +0.0074, below the 0.0136 validation SE, so an ensemble is not yet justified. A lower learning rate with longer training directly targets the overfitting and may improve the single best model more than extending the same lr, which already gave little from 4 to 6 epochs.

### Before experiment 6

Review 1 — bottleneck: RoBERTa-base overfitting and seed variance on hard semantic paraphrase/negation pairs; single-model gains are near noise.

Best single model is exp4 (roberta-base, 6 epochs, lr 1e-5) at 0.7745. Exp3+exp4 probability averaging gives 0.7819, only +0.0074 over best, below the 0.0136 validation SE, so an ensemble is not yet justified. Exp4 has a large train-val gap (0.935 vs 0.774), indicating overfitting; exp5 with lr 5e-6 reduced the gap but scored slightly lower (0.7713). Confident mistakes remain semantic paraphrase/negation pairs. The main limitation is now overfitting and seed variance, not lexical features or model capacity.

Review 2 — bottleneck: Hard semantic paraphrase/negation pairs and limited model/seed diversity; single-model accuracy has plateaued near 0.774.

Best is exp4 at 0.7745; exp3 and exp5 are within the 0.0136 validation SE, so the recent changes are noise. Exp5 lowered the train-val gap to 0.060 but did not improve validation, so overfitting is not the main lever. Pairwise averages exp3+4 and exp4+5 both reach 0.7819, only +0.0074 over best, below one SE, so an ensemble is not yet justified. Confident mistakes remain semantic paraphrase/negation cases with high confidence, and roberta seed variance so far is small (~0.003). Remaining experiments should test whether a different seed, intermediate regularization, or model diversity can produce a gain above noise.

Decision: Best single model is exp4 (roberta-base, 6 epochs, lr 1e-5, batch 16) at 0.7745. Exp3 and exp5 are within the 0.0136 validation SE, and the predicted ensemble gain from averaging exp3/4/5 is only about +0.0074, below one SE, so a soft-voting ensemble is not yet justified. Exp5 showed that lowering lr to 5e-6 reduced overfitting but did not improve validation, making an intermediate-lr run less promising. A smaller batch size is a different lever that may find a flatter minimum and improve generalization, with expected gain around +0.005 to +0.015; runtime is acceptable. Seed reruns would only help if a later ensemble gain were clearly above noise, which current versus_best does not support. Therefore I run roberta-base with batch_size 8, keeping the best-performing lr/epochs/max_length from exp4.

### Before experiment 7

Review 1 — bottleneck: Hard semantic paraphrase/negation pairs and possible truncation of long headline pairs; single-model accuracy has plateaued near 0.774.

Best single model is exp4 (roberta-base, 6 epochs, lr 1e-5, batch 16, max_length 256) at 0.7745. Exp3/5 are within the 0.0136 validation SE, and exp6 (batch 8) was worse. The exp3+exp4 probability average is 0.7819, only +0.0074 over best, below one SE, so a soft-voting ensemble is not deliverable. The main untested lever is truncation: headline_A max 128 chars and headline_B max 195 chars can exceed max_length 256 as a sentence pair, so some examples are truncated. A max_length 512 run directly tests this. Seed variance so far is small, and lower/higher lr changes have not improved the single model.

Review 2 — bottleneck: Hard semantic paraphrase/negation pairs and possible truncation of long headline pairs; single-model accuracy has plateaued near 0.774.

Best single model is exp4 (roberta-base, 6 epochs, lr 1e-5, batch 16, max_length 256) at 0.7745. Exp3/5 are within the 0.0136 validation SE, and exp6 (batch 8) was worse. The exp3+exp4 probability average is 0.7819, only +0.0074 over best, below one SE, so a soft-voting ensemble is not deliverable. The main untested lever is truncation: headline_A max 128 chars and headline_B max 195 chars can exceed max_length 256 as a sentence pair, so some examples are truncated. A max_length 512 run directly tests this. Seed variance so far is small, and lower/higher lr changes have not improved the single model.

Decision: Best single model is exp4 (roberta-base, 6 epochs, lr 1e-5, batch 16, max_length 256) at 0.7745. The exp3+exp4 average is only +0.0074 over best, below the 0.0136 validation SE, so a soft-voting ensemble is not justified. The remaining untested lever with real evidence is truncation: headline_A max 128 chars and headline_B max 195 chars can exceed max_length 256 as a sentence pair. I choose max_length 384 rather than 512 because 384 already covers the observed max pair length plus special tokens while reducing padding and OOM risk on the 7.9GB GPU; higher-lr and batch-8 variants are less promising given exp5/exp6 results.


## Selection and final model

- Stop: max_experiments_reached — Experiment limit reached
- Selected experiment #4 (`transformer_finetune`), validation accuracy = 0.7745
- Selection rule: highest validation accuracy (0.7745); one standard error on 940 validation rows = 0.0136
- Final model refit on train + validation: True
- Final model file: `final_model.joblib`
- **Test accuracy = 0.7525** (all: accuracy 0.7525, f1_macro 0.7525, balanced_accuracy 0.7526)

## LLM usage

- Model: `DeepSeek-V4-Pro`; calls: 25; calls with unknown usage (booked at their worst-case cost): 1
- Tokens: input 230454, output 259382
- Price (RMB per million tokens): input 8.869344, output 26.608032 (verified)
- Listed price: USD 1.32 / 3.96 per million tokens; source: https://api-docs.deepseek.com/quick_start/pricing/
- **Cost: 8.945620358400 RMB** of a 20 RMB budget
