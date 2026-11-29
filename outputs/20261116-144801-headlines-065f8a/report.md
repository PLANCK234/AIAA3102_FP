# Run 20261116-144801-headlines-065f8a

- Mode: **formal**, planner: **llm**, elapsed: 221.3 min
- Task: text / binary, metric: `accuracy`
- Hardware: {"cpu_cores": 16, "gpu": true, "gpu_name": "NVIDIA GeForce RTX 5060", "gpu_memory_gb": 7.9}

## Experiments

| # | Algorithm | Validation accuracy | Runtime (s) | Status | Reason given by the planner |
|---:|---|---:|---:|---|---|
| 1 | `tfidf_pair_difference` | 0.6968 | 151.8 | success | No experiments yet. The task has exactly two text headline columns, so the label likely depends on the relation between headline_A and headline_B. tfidf_pair_difference directly models this with shared TF-IDF difference vectors and antisymmetric training, making it the highest-value first test: it i |
| 2 | `transformer_finetune` | 0.7489 | 99.6 | success | The only model is a lexical TF-IDF pair-difference with validation accuracy 0.697 and a large train-validation gap (train sample 0.954), and its confident mistakes are semantically similar headline pairs, indicating lexical overlap is insufficient. A transformer sentence-pair model should capture th |
| 3 | `transformer_finetune` | 0.7628 | 695.6 | success | Exp2 (distilroberta-base) is underfit: validation improved every epoch (0.641 -> 0.734 -> 0.749) and the train-validation gap is only 0.021, while train accuracy is just 0.77. The lexical pair-difference model is much weaker and averaging it with Exp2 lowers validation to 0.7255, so the next gain sh |
| 4 | `transformer_finetune` | 0.5096 | 1831.0 | success | Exp3 roberta-base is best at 0.7628 and its validation per epoch was still rising at epoch 5 (0.749, 0.743, 0.763) with train accuracy 0.8955, so it is underfit rather than overfit. Increasing epochs to 8 with the same seed is the highest expected gain (+0.005 to +0.015) and low risk because the run |
| 5 | `transformer_finetune` | 0.5181 | 350.9 | success | Exp3 (roberta-base, 5 epochs, lr 2e-5, batch 16, seed 42) is the best single model at 0.7628, and Exp2+Exp3 averaging already gives 0.7649, showing ensemble diversity helps. Exp4 with the same seed but 8 epochs collapsed anomalously, so longer training is risky. The highest-value next step is a seco |
| 6 | `transformer_finetune` | 0.7383 | 132.3 | success | Exp2 (distilroberta-base, 3 epochs) was stable and underfit: validation improved every epoch (0.641->0.734->0.749) with a small train-val gap (0.77 vs 0.749). Exp3 roberta-base is the best single model at 0.7628, but roberta-base has collapsed in two later runs (Exp4 and Exp5), so further roberta tr |
| 7 | `transformer_finetune` | 0.7638 | 540.3 | success | Exp3 roberta-base is the best single model at 0.7628 and was still improving at epoch 5, but the 8-epoch run at lr 2e-5 collapsed and the seed-123 run also collapsed. Halving the learning rate to 1e-5 while extending to 8 epochs is the most promising way to stabilize continued RoBERTa training and b |
| 8 | `transformer_finetune` | 0.7777 | 538.3 | success | Exp7 (roberta-base, lr 1e-5, 8 epochs, seed 42) is best at 0.76383 and stable, while Exp3+Exp7 soft vote is 0.766. A new seed with the same stable lower-lr config is the highest-value next step: it should add a diverse transformer member to push the ensemble above 0.766, and costs only ~9 minutes. S |
| 9 | `transformer_finetune` | 0.7628 | 534.3 | success | Best model exp8 (roberta-base, lr 1e-5, seed 7) reaches 0.7777 but overfits: train accuracy 0.9315 vs validation 0.7777 and best epoch is 3. Halving the learning rate to 5e-6 is the most direct way to reduce overfitting and may improve the best validation epoch. The max_length=256 candidate is less  |
| 10 | `soft_voting_ensemble` | 0.7809 | 44.0 | success | Exp9 diagnostics show that averaging exp8 and exp9 gives validation accuracy 0.7809, which beats the best single model exp8 at 0.77766. This is a no-training, low-risk way to lock in the best known score, and versus_best explicitly indicates the average beats the best single model. |
| 11 | `transformer_finetune` | 0.7766 | 533.7 | success | Best is soft vote exp8+exp9 at 0.78085. Single RoBERTa models vary with seed/lr, and the bottleneck is ensemble diversity. A fresh seed at the proven stable lr=1e-5 (roberta-base, 8 epochs, batch 16) is the highest-value next step: it should produce a new member around 0.76-0.78, and if its errors a |
| 12 | `soft_voting_ensemble` | 0.7872 | 65.0 | success | Exp11's diagnostics show that averaging it with the current best (exp10) reaches 0.783, but exp10 is itself an ensemble and cannot be used as a member. The closest valid no-training ensemble is to average exp10's base models, experiments 8 and 9, together with exp11. This should capture most of the  |
| 13 | `transformer_finetune` | 0.7628 | 531.4 | success | Current best is the soft-voting ensemble of RoBERTa seeds 8/9/11 at 0.7872. Single-model best is 0.7777 with roberta-base, lr=1e-5, batch 16, max_length 128. lr=1e-5 has been stable across seeds 7/42/2024, while lr=2e-5 collapses and lr=5e-6 is lower. Adding a new diverse seed at this proven stable  |
| 14 | `transformer_finetune` | 0.7691 | 533.4 | success | Current best is soft-vote exp12 (experiments 8,9,11) at 0.78723. Single RoBERTa lr=1e-5 runs are the only strong, stable models: seed7 0.77766, seed2024 0.7766, seed42 0.76383, seed1234 0.76277. Adding seed1234 to the ensemble lowered the average to 0.7745, so a new member must be both accurate and  |

Parameters of each experiment:

- #1 `tfidf_pair_difference` {"analyzer": "word", "max_ngram": 2, "min_df": 2, "C": 0.5} seed 42 — searched 12 trials (8 pruned) in 146.1 s; chose {'analyzer': 'word+char', 'max_ngram': 3, 'C': 0.5470114710542611}
  - search space: {"parameters": {"analyzer": {"choices": ["word", "char_wb", "word+char"]}, "max_ngram": {"low": 1, "high": 3, "log": false}, "C": {"low": 0.01, "high": 100.0, "log": true}}, "trials": 20, "folds": 3, "max_minutes": 12}
  - search (train-split CV): 12 trials, 8 pruned, 146.1 s; {"cv_accuracy_of_fixed_parameters": 0.67353, "best_cv_accuracy": 0.70208, "best_cv_fold_scores": [0.70654, 0.70076, 0.69895]}; chosen {"analyzer": "word+char", "max_ngram": 3, "C": 0.5470114710542611}
  - fit: {"train_accuracy_on_sample": 0.9535, "validation_accuracy": 0.6968, "generalization_gap": 0.2567}
- #2 `transformer_finetune` {"model_name": "distilroberta-base", "epochs": 3, "learning_rate": 2e-05, "batch_size": 32, "max_length": 128, "pair_swap_augmentation": true} seed 42 — best epoch 3; validation score per epoch [0.64149, 0.73404, 0.74894]
  - fit: {"train_accuracy_on_sample": 0.77, "validation_accuracy": 0.7489, "generalization_gap": 0.0211}
  - versus best: {"best_experiment_id": 1, "prediction_disagreement": 0.2351, "validation_accuracy_of_average": 0.7255}
- #3 `transformer_finetune` {"model_name": "roberta-base", "epochs": 5, "learning_rate": 2e-05, "batch_size": 16, "max_length": 128, "pair_swap_augmentation": true} seed 42 — best epoch 5; validation score per epoch [0.55106, 0.65851, 0.74894, 0.74255, 0.76277]
  - fit: {"train_accuracy_on_sample": 0.8955, "validation_accuracy": 0.7628, "generalization_gap": 0.1327}
  - versus best: {"best_experiment_id": 2, "prediction_disagreement": 0.1691, "validation_accuracy_of_average": 0.7649}
- #4 `transformer_finetune` {"model_name": "roberta-base", "epochs": 8, "learning_rate": 2e-05, "batch_size": 16, "max_length": 128, "pair_swap_augmentation": true} seed 42 — best epoch 1; validation score per epoch [0.50957, 0.49681, 0.50851, 0.47979, 0.49574, 0.50319, 0.4734, 0.48936]
  - fit: {"train_accuracy_on_sample": 0.516, "validation_accuracy": 0.5096, "generalization_gap": 0.0064}
  - versus best: {"best_experiment_id": 3, "prediction_disagreement": 0.4936, "validation_accuracy_of_average": 0.7628}
- #5 `transformer_finetune` {"model_name": "roberta-base", "epochs": 5, "learning_rate": 2e-05, "batch_size": 16, "max_length": 128, "pair_swap_augmentation": true} seed 123 — best epoch 3; validation score per epoch [0.49043, 0.50851, 0.51809, 0.50319, 0.5]
  - fit: {"train_accuracy_on_sample": 0.519, "validation_accuracy": 0.5181, "generalization_gap": 0.0009}
  - versus best: {"best_experiment_id": 3, "prediction_disagreement": 0.4872, "validation_accuracy_of_average": 0.7628}
- #6 `transformer_finetune` {"model_name": "distilroberta-base", "epochs": 5, "learning_rate": 2e-05, "batch_size": 32, "max_length": 128, "pair_swap_augmentation": true} seed 42 — best epoch 4; validation score per epoch [0.51596, 0.71277, 0.73511, 0.7383, 0.7383]
  - fit: {"train_accuracy_on_sample": 0.86, "validation_accuracy": 0.7383, "generalization_gap": 0.1217}
  - versus best: {"best_experiment_id": 3, "prediction_disagreement": 0.1628, "validation_accuracy_of_average": 0.7606}
- #7 `transformer_finetune` {"model_name": "roberta-base", "epochs": 8, "learning_rate": 1e-05, "batch_size": 16, "max_length": 128, "pair_swap_augmentation": true} seed 42 — best epoch 2; validation score per epoch [0.68298, 0.76383, 0.75426, 0.76064, 0.7617, 0.75532, 0.75, 0.75851]
  - fit: {"train_accuracy_on_sample": 0.838, "validation_accuracy": 0.7638, "generalization_gap": 0.0742}
  - versus best: {"best_experiment_id": 3, "prediction_disagreement": 0.133, "validation_accuracy_of_average": 0.766}
- #8 `transformer_finetune` {"model_name": "roberta-base", "epochs": 8, "learning_rate": 1e-05, "batch_size": 16, "max_length": 128, "pair_swap_augmentation": true} seed 7 — best epoch 3; validation score per epoch [0.74681, 0.76809, 0.77766, 0.75638, 0.77021, 0.76809, 0.75213, 0.75745]
  - fit: {"train_accuracy_on_sample": 0.9315, "validation_accuracy": 0.7777, "generalization_gap": 0.1538}
  - versus best: {"best_experiment_id": 7, "prediction_disagreement": 0.1287, "validation_accuracy_of_average": 0.7755}
- #9 `transformer_finetune` {"model_name": "roberta-base", "epochs": 8, "learning_rate": 5e-06, "batch_size": 16, "max_length": 128, "pair_swap_augmentation": true} seed 7 — best epoch 2; validation score per epoch [0.72447, 0.76277, 0.76064, 0.76277, 0.7617, 0.75638, 0.75851, 0.75638]
  - fit: {"train_accuracy_on_sample": 0.803, "validation_accuracy": 0.7628, "generalization_gap": 0.0402}
  - versus best: {"best_experiment_id": 8, "prediction_disagreement": 0.1064, "validation_accuracy_of_average": 0.7809}
- #10 `soft_voting_ensemble` {"members": [8, 9]} seed 42 — average of experiments [8, 9]
  - fit: {"train_accuracy_on_sample": 0.9125, "validation_accuracy": 0.7809, "generalization_gap": 0.1316}
  - versus best: {"best_experiment_id": 8, "prediction_disagreement": 0.0351, "validation_accuracy_of_average": 0.7766}
- #11 `transformer_finetune` {"model_name": "roberta-base", "epochs": 8, "learning_rate": 1e-05, "batch_size": 16, "max_length": 128, "pair_swap_augmentation": true} seed 2024 — best epoch 8; validation score per epoch [0.55106, 0.50106, 0.74043, 0.75851, 0.7734, 0.7734, 0.77128, 0.7766]
  - fit: {"train_accuracy_on_sample": 0.973, "validation_accuracy": 0.7766, "generalization_gap": 0.1964}
  - versus best: {"best_experiment_id": 10, "prediction_disagreement": 0.1213, "validation_accuracy_of_average": 0.783}
- #12 `soft_voting_ensemble` {"members": [8, 9, 11]} seed 42 — average of experiments [8, 9, 11]
  - fit: {"train_accuracy_on_sample": 0.9575, "validation_accuracy": 0.7872, "generalization_gap": 0.1703}
  - versus best: {"best_experiment_id": 10, "prediction_disagreement": 0.0596, "validation_accuracy_of_average": 0.7766}
- #13 `transformer_finetune` {"model_name": "roberta-base", "epochs": 8, "learning_rate": 1e-05, "batch_size": 16, "max_length": 128, "pair_swap_augmentation": true} seed 1234 — best epoch 3; validation score per epoch [0.75319, 0.75638, 0.76277, 0.75957, 0.76064, 0.75213, 0.75957, 0.75532]
  - fit: {"train_accuracy_on_sample": 0.954, "validation_accuracy": 0.7628, "generalization_gap": 0.1912}
  - versus best: {"best_experiment_id": 12, "prediction_disagreement": 0.0947, "validation_accuracy_of_average": 0.7745}
- #14 `transformer_finetune` {"model_name": "roberta-base", "epochs": 8, "learning_rate": 1e-05, "batch_size": 16, "max_length": 128, "pair_swap_augmentation": true} seed 777 — best epoch 6; validation score per epoch [0.74362, 0.76489, 0.75957, 0.75851, 0.75426, 0.76915, 0.76277, 0.76064]
  - fit: {"train_accuracy_on_sample": 0.984, "validation_accuracy": 0.7691, "generalization_gap": 0.2149}
  - versus best: {"best_experiment_id": 12, "prediction_disagreement": 0.1074, "validation_accuracy_of_average": 0.7777}

## Agent research notes

### Before experiment 1

Review 1 — bottleneck: No evidence yet; likely bottleneck is whether the model captures the paired/comparative relation between the two headlines rather than treating them as independent texts.

No experiments yet. Balanced binary text task with two headline columns, so the label may depend on the relation between headline_A and headline_B rather than each text independently. Fast lexical baselines should be run first to get diagnostics and a strong reference. The tfidf_pair_difference model is specifically designed for two-text comparison and is a high-value early test. A transformer fine-tune is the likely accuracy ceiling but costs more and has seed variance. Main uncertainty is whether the signal is lexical/comparative or semantic.

Review 2 — bottleneck: No evidence yet; likely bottleneck is whether the model captures the paired/comparative relation between the two headlines rather than treating them as independent texts.

No experiments yet. Balanced binary text task with two headline columns, so the label may depend on the relation between headline_A and headline_B rather than each text independently. Fast lexical baselines should be run first to get diagnostics and a strong reference. The tfidf_pair_difference model is specifically designed for two-text comparison and is a high-value early test. A transformer fine-tune is the likely accuracy ceiling but costs more and has seed variance. Main uncertainty is whether the signal is lexical/comparative or semantic.

Decision: No experiments yet. The task has exactly two text headline columns, so the label likely depends on the relation between headline_A and headline_B. tfidf_pair_difference directly models this with shared TF-IDF difference vectors and antisymmetric training, making it the highest-value first test: it is fast, exploits the two-text structure, and its search over analyzer, n-gram range, and C should reveal whether lexical comparison signal exists. A plain concatenated logistic regression would miss this paired/comparative structure, and a transformer is slower and seed-sensitive before we have any baseline diagnostics.

### Before experiment 2

Review 1 — bottleneck: Representation: TF-IDF pair-difference captures lexical comparison but misses semantic/paraphrase relations and overfits heavily.

Only one lexical pair-difference model exists: validation accuracy 0.697, train-sample accuracy 0.954, gap 0.257. The model overfits and its confident mistakes are semantically similar headline pairs, so lexical overlap alone is insufficient. The task likely depends on semantic/paraphrase relation between the two headlines. A transformer sentence-pair model is the highest-value next step and should substantially raise accuracy. Seed variance is also likely, so a second transformer run or seed repeat is useful for later ensembling. A diverse linear SVM can add a cheap independent lexical signal for soft voting, but its ceiling is probably limited.

Review 2 — bottleneck: Representation: TF-IDF pair-difference captures lexical comparison but misses semantic/paraphrase relations and overfits heavily.

Only one lexical pair-difference model exists: validation accuracy 0.697, train-sample accuracy 0.954, gap 0.257. The model overfits and its confident mistakes are semantically similar headline pairs, so lexical overlap alone is insufficient. The task likely depends on semantic/paraphrase relation between the two headlines. A transformer sentence-pair model is the highest-value next step and should substantially raise accuracy. Seed variance is also likely, so a second transformer run or seed repeat is useful for later ensembling. A diverse linear SVM can add a cheap independent lexical signal for soft voting, but its ceiling is probably limited.

Decision: The only model is a lexical TF-IDF pair-difference with validation accuracy 0.697 and a large train-validation gap (train sample 0.954), and its confident mistakes are semantically similar headline pairs, indicating lexical overlap is insufficient. A transformer sentence-pair model should capture the semantic relation between headline_A and headline_B and is the highest expected gain. Use distilroberta-base first: it fits the GPU, is faster than roberta-base, and pair-swap augmentation exploits the two-text structure.

### Before experiment 3

Review 1 — bottleneck: Transformer underfitting/model capacity: train accuracy is only 0.77 and validation was still rising at epoch 3, while lexical models are too weak to help.

Exp1 (TF-IDF pair difference) is overfit: train sample 0.954 vs validation 0.697, and its confident mistakes are semantically similar pairs, so lexical overlap is insufficient. Exp2 (distilroberta-base) reaches 0.749 validation with a small gap (train 0.77) and validation improved every epoch, indicating underfitting rather than overfitting. Averaging exp2 with exp1 lowers validation to 0.7255, so the weak lexical model should not be ensembled now. The main opportunity is stronger transformer training: longer training, larger pretrained model, and seed variance for ensembling.

Review 2 — bottleneck: Transformer underfitting/model capacity: train accuracy is only 0.77 and validation was still rising at epoch 3, while lexical models are too weak to help.

Exp1 (TF-IDF pair difference) is overfit: train sample 0.954 vs validation 0.697, and its confident mistakes are semantically similar pairs, so lexical overlap is insufficient. Exp2 (distilroberta-base) reaches 0.749 validation with a small gap (train 0.77) and validation improved every epoch, indicating underfitting rather than overfitting. Averaging exp2 with exp1 lowers validation to 0.7255, so the weak lexical model should not be ensembled now. The main opportunity is stronger transformer training: longer training, larger pretrained model, and seed variance for ensembling.

Decision: Exp2 (distilroberta-base) is underfit: validation improved every epoch (0.641 -> 0.734 -> 0.749) and the train-validation gap is only 0.021, while train accuracy is just 0.77. The lexical pair-difference model is much weaker and averaging it with Exp2 lowers validation to 0.7255, so the next gain should come from a stronger transformer. RoBERTa-base has higher capacity than distilroberta and is the best candidate to capture the semantic relation between headline pairs that the current model still misclassifies. Longer training of distilroberta is lower risk but likely a smaller gain; a seed repeat alone would not improve the single model. Use 5 epochs because the model is underfitting, and batch_size 16 to fit the 7.9GB GPU safely.

### Before experiment 4

Review 1 — bottleneck: RoBERTa is still undertrained/underfit: validation improved through epoch 5, and seed/ensemble diversity adds gains; lexical models are too weak.

Exp1 lexical pair-difference overfits heavily (train 0.954 vs val 0.697) and is too weak. Exp2 distilroberta underfits (train 0.77 vs val 0.749, improving every epoch). Exp3 roberta-base is best at 0.7628, with train 0.8955 and validation still rising at epoch 5, so longer training may help. Exp2+Exp3 average is 0.7649 with disagreement 0.169, so ensembling diverse transformer runs adds a small but real gain. Lexical models are not competitive; the remaining bottleneck is transformer training length, seed variance, and the hard semantic relation between headline pairs.

Review 2 — bottleneck: RoBERTa is still undertrained/underfit: validation improved through epoch 5, and seed/ensemble diversity adds gains; lexical models are too weak.

Exp1 lexical pair-difference overfits heavily (train 0.954 vs val 0.697) and is too weak. Exp2 distilroberta underfits (train 0.77 vs val 0.749, improving every epoch). Exp3 roberta-base is best at 0.7628, with train 0.8955 and validation still rising at epoch 5, so longer training may help. Exp2+Exp3 average is 0.7649 with disagreement 0.169, so ensembling diverse transformer runs adds a small but real gain. Lexical models are not competitive; the remaining bottleneck is transformer training length, seed variance, and the hard semantic relation between headline pairs.

Decision: Exp3 roberta-base is best at 0.7628 and its validation per epoch was still rising at epoch 5 (0.749, 0.743, 0.763) with train accuracy 0.8955, so it is underfit rather than overfit. Increasing epochs to 8 with the same seed is the highest expected gain (+0.005 to +0.015) and low risk because the runner selects the best epoch. The soft-voting exp2+exp3 gain is only +0.002 and can be locked later; a seed-diversity run is valuable but does not improve the single model immediately.

### Before experiment 5

Review 1 — bottleneck: Transformer training instability and seed variance; roberta-base was still improving at 5 epochs but an 8-epoch run collapsed anomalously.

Exp3 roberta-base 5 epochs is best at 0.7628, with validation still rising at epoch 5 and train accuracy 0.8955, so it is not overfit. Exp4 with 8 epochs and the same seed collapsed to 0.5096 with all confidences near 0.5 and train accuracy 0.516; this is inconsistent with Exp3's epoch-1 score and is likely a failed/unstable run rather than evidence that longer training hurts. Exp2+Exp3 average is 0.7649 with disagreement 0.169, so seed/model diversity adds a small but real ensemble gain. The lexical model is too weak to help. The main opportunity is robust transformer training and seed diversity for ensembling.

Review 2 — bottleneck: Transformer training instability and seed variance; roberta-base was still improving at 5 epochs but an 8-epoch run collapsed anomalously.

Exp3 roberta-base 5 epochs is best at 0.7628, with validation still rising at epoch 5 and train accuracy 0.8955, so it is not overfit. Exp4 with 8 epochs and the same seed collapsed to 0.5096 with all confidences near 0.5 and train accuracy 0.516; this is inconsistent with Exp3's epoch-1 score and is likely a failed/unstable run rather than evidence that longer training hurts. Exp2+Exp3 average is 0.7649 with disagreement 0.169, so seed/model diversity adds a small but real ensemble gain. The lexical model is too weak to help. The main opportunity is robust transformer training and seed diversity for ensembling.

Decision: Exp3 (roberta-base, 5 epochs, lr 2e-5, batch 16, seed 42) is the best single model at 0.7628, and Exp2+Exp3 averaging already gives 0.7649, showing ensemble diversity helps. Exp4 with the same seed but 8 epochs collapsed anomalously, so longer training is risky. The highest-value next step is a second roberta-base run with the same strong configuration but a different seed: it tests seed stability, gives a strong diverse ensemble member, and costs only about 12 minutes. The lower-lr 6-epoch candidate may underfit and lacks seed diversity; distilroberta has a lower ceiling.

### Before experiment 6

Review 1 — bottleneck: Transformer training instability/seed variance combined with underfitting; roberta-base can improve but collapses unpredictably.

Exp3 (roberta-base, 5 epochs, lr 2e-5, seed 42) is best at 0.7628 with train 0.8955 and validation still rising at epoch 5, suggesting underfitting. However roberta-base is unstable: exp4 (8 epochs, same seed) and exp5 (same config, seed 123) both collapsed to near 0.5. Exp2 (distilroberta-base) is stable but weaker at 0.7489. Averaging exp2+exp3 gives 0.7649 with disagreement 0.169, so ensemble diversity helps. Lexical exp1 is overfit and too weak. The main need is stable transformer training and a diverse ensemble member.

Review 2 — bottleneck: Transformer training instability/seed variance combined with underfitting; roberta-base can improve but collapses unpredictably.

Exp3 (roberta-base, 5 epochs, lr 2e-5, seed 42) is best at 0.7628 with train 0.8955 and validation still rising at epoch 5, suggesting underfitting. However roberta-base is unstable: exp4 (8 epochs, same seed) and exp5 (same config, seed 123) both collapsed to near 0.5. Exp2 (distilroberta-base) is stable but weaker at 0.7489. Averaging exp2+exp3 gives 0.7649 with disagreement 0.169, so ensemble diversity helps. Lexical exp1 is overfit and too weak. The main need is stable transformer training and a diverse ensemble member.

Decision: Exp2 (distilroberta-base, 3 epochs) was stable and underfit: validation improved every epoch (0.641->0.734->0.749) with a small train-val gap (0.77 vs 0.749). Exp3 roberta-base is the best single model at 0.7628, but roberta-base has collapsed in two later runs (Exp4 and Exp5), so further roberta training is risky. Soft voting Exp2+Exp3 already gives 0.7649 and can be locked later; a stronger distilroberta member should improve the ensemble. Longer distilroberta training is low-risk, cheap, and likely to improve over Exp2.

### Before experiment 7

Review 1 — bottleneck: RoBERTa-base underfits but longer or seed-varied training collapses; need stable training and ensemble diversity.

Best is exp3 roberta-base 0.7628, train 0.8955 and validation still rising at epoch 5, so it is underfit. However RoBERTa is unstable: 8-epoch and seed-123 runs collapsed to near 0.51 with 0.5 confidence. DistilRoBERTa is stable but lower (0.738-0.749). Exp2+exp3 averaging gives 0.7649 with 0.169 disagreement, so ensemble diversity helps. Lexical model is too weak. The main limitation is RoBERTa training instability/seed variance preventing longer training.

Review 2 — bottleneck: RoBERTa-base underfits but longer or seed-varied training collapses; need stable training and ensemble diversity.

Best is exp3 roberta-base 0.7628, train 0.8955 and validation still rising at epoch 5, so it is underfit. However RoBERTa is unstable: 8-epoch and seed-123 runs collapsed to near 0.51 with 0.5 confidence. DistilRoBERTa is stable but lower (0.738-0.749). Exp2+exp3 averaging gives 0.7649 with 0.169 disagreement, so ensemble diversity helps. Lexical model is too weak. The main limitation is RoBERTa training instability/seed variance preventing longer training.

Decision: Exp3 roberta-base is the best single model at 0.7628 and was still improving at epoch 5, but the 8-epoch run at lr 2e-5 collapsed and the seed-123 run also collapsed. Halving the learning rate to 1e-5 while extending to 8 epochs is the most promising way to stabilize continued RoBERTa training and beat 0.7628. Soft voting exp2+exp3 only adds about +0.002 and can be locked later if this fails.

### Before experiment 8

Review 1 — bottleneck: RoBERTa-base seed/training instability; single-model gains are small, but diverse stable models ensemble well.

Exp7 (roberta-base, lr 1e-5, 8 epochs, seed 42) is best at 0.76383, with train 0.838 and best epoch 2; Exp3 (lr 2e-5, 5 epochs) is 0.76277. Their soft vote is 0.766 with disagreement 0.133, so ensemble diversity helps. Exp4/5 collapsed to 0.51, showing RoBERTa instability at higher lr/other seed; lower lr stabilized. Lexical model is too weak (0.697). Main opportunity is locking the ensemble and adding stable diverse RoBERTa seeds.

Review 2 — bottleneck: RoBERTa-base seed/training instability; single-model gains are small, but diverse stable models ensemble well.

Exp7 (roberta-base, lr 1e-5, 8 epochs, seed 42) is best at 0.76383, with train 0.838 and best epoch 2; Exp3 (lr 2e-5, 5 epochs) is 0.76277. Their soft vote is 0.766 with disagreement 0.133, so ensemble diversity helps. Exp4/5 collapsed to 0.51, showing RoBERTa instability at higher lr/other seed; lower lr stabilized. Lexical model is too weak (0.697). Main opportunity is locking the ensemble and adding stable diverse RoBERTa seeds.

Decision: Exp7 (roberta-base, lr 1e-5, 8 epochs, seed 42) is best at 0.76383 and stable, while Exp3+Exp7 soft vote is 0.766. A new seed with the same stable lower-lr config is the highest-value next step: it should add a diverse transformer member to push the ensemble above 0.766, and costs only ~9 minutes. Soft voting [3,7] can be locked later; seed 7 is preferred over seed 123 because seed 123 previously collapsed at lr 2e-5, so a fresh seed is lower risk.

### Before experiment 9

Review 1 — bottleneck: RoBERTa-base overfitting and possible truncation loss; single-model gains are small and seed/lr sensitive.

Best is exp8: roberta-base, lr 1e-5, seed 7, val 0.7777. It is stable but overfits (train 0.9315 vs val 0.7777, gap 0.154) and best epoch is 3, so further regularisation may help. Exp7 same config seed 42 is 0.7638; their average is 0.7755, so adding exp7 to exp8 dilutes. Exp3 (lr 2e-5, seed 42) is 0.7628 and more diverse; soft voting exp3+exp8 is cheap and may beat 0.7777. Headlines max length 195 but max_length=128 truncates some inputs, a likely representation loss. Lower lr 5e-6 may reduce overfitting and improve stability.

Review 2 — bottleneck: RoBERTa-base overfitting and possible truncation loss; single-model gains are small and seed/lr sensitive.

Best is exp8: roberta-base, lr 1e-5, seed 7, val 0.7777. It is stable but overfits (train 0.9315 vs val 0.7777, gap 0.154) and best epoch is 3, so further regularisation may help. Exp7 same config seed 42 is 0.7638; their average is 0.7755, so adding exp7 to exp8 dilutes. Exp3 (lr 2e-5, seed 42) is 0.7628 and more diverse; soft voting exp3+exp8 is cheap and may beat 0.7777. Headlines max length 195 but max_length=128 truncates some inputs, a likely representation loss. Lower lr 5e-6 may reduce overfitting and improve stability.

Decision: Best model exp8 (roberta-base, lr 1e-5, seed 7) reaches 0.7777 but overfits: train accuracy 0.9315 vs validation 0.7777 and best epoch is 3. Halving the learning rate to 5e-6 is the most direct way to reduce overfitting and may improve the best validation epoch. The max_length=256 candidate is less promising because 128 is token length, not characters, and headlines are short; soft-voting exp3+exp8 likely dilutes exp8 since exp7+exp8 already averaged only 0.7755.

### Before experiment 10

Review 1 — bottleneck: RoBERTa seed/lr variance and overfitting; single-model gains are small, but diverse stable models ensemble well.

Best single model is exp8 (roberta-base, lr 1e-5, seed 7) at 0.7777, but it overfits (train 0.9315 vs val 0.7777). Exp9 (lr 5e-6, seed 7) is lower at 0.7628, yet soft voting exp8+exp9 reaches 0.7809, the best known score. This shows variance reduction across stable RoBERTa runs is more reliable than further single-model tuning. lr 2e-5 collapsed in exp4/5; lr 1e-5 was stable for seeds 42 and 7. Lexical model is too weak (0.6968). Main opportunity is locking/expanding the ensemble with diverse stable RoBERTa members.

Review 2 — bottleneck: RoBERTa seed/lr variance and overfitting; single-model gains are small, but diverse stable models ensemble well.

Best single model is exp8 (roberta-base, lr 1e-5, seed 7) at 0.7777, but it overfits (train 0.9315 vs val 0.7777). Exp9 (lr 5e-6, seed 7) is lower at 0.7628, yet soft voting exp8+exp9 reaches 0.7809, the best known score. This shows variance reduction across stable RoBERTa runs is more reliable than further single-model tuning. lr 2e-5 collapsed in exp4/5; lr 1e-5 was stable for seeds 42 and 7. Lexical model is too weak (0.6968). Main opportunity is locking/expanding the ensemble with diverse stable RoBERTa members.

Decision: Exp9 diagnostics show that averaging exp8 and exp9 gives validation accuracy 0.7809, which beats the best single model exp8 at 0.77766. This is a no-training, low-risk way to lock in the best known score, and versus_best explicitly indicates the average beats the best single model.

### Before experiment 11

Review 1 — bottleneck: RoBERTa fine-tuning variance/overfitting; single-model gains are small, but diverse stable models ensemble well.

Best is soft vote exp8+exp9 at 0.7809. Single RoBERTa models vary strongly with seed/lr: lr1e-5 seed7 reaches 0.7777, seed42 0.7638; lr5e-6 seed7 0.7628; lr2e-5 can collapse. Exp8 overfits (train 0.9315 vs val 0.7777) but still best; lowering lr reduces gap but not score. Lexical model is far behind. Repeated confident mistakes suggest some label noise/ambiguity. Main opportunity is variance reduction through diverse stable RoBERTa members, not further single-model tuning.

Review 2 — bottleneck: RoBERTa fine-tuning variance/overfitting; single-model gains are small, but diverse stable models ensemble well.

Best is soft vote exp8+exp9 at 0.7809. Single RoBERTa models vary strongly with seed/lr: lr1e-5 seed7 reaches 0.7777, seed42 0.7638; lr5e-6 seed7 0.7628; lr2e-5 can collapse. Exp8 overfits (train 0.9315 vs val 0.7777) but still best; lowering lr reduces gap but not score. Lexical model is far behind. Repeated confident mistakes suggest some label noise/ambiguity. Main opportunity is variance reduction through diverse stable RoBERTa members, not further single-model tuning.

Decision: Best is soft vote exp8+exp9 at 0.78085. Single RoBERTa models vary with seed/lr, and the bottleneck is ensemble diversity. A fresh seed at the proven stable lr=1e-5 (roberta-base, 8 epochs, batch 16) is the highest-value next step: it should produce a new member around 0.76-0.78, and if its errors are not perfectly correlated with exp8/exp9, a 3-model soft vote can beat 0.78085. The cheap [8,9,3] ensemble risks dilution with an existing weaker model and can be tested later; intermediate lr 7.5e-6 is less proven. Runtime ~9 minutes, within budget.

### Before experiment 12

Review 1 — bottleneck: RoBERTa fine-tuning variance/overfitting; single-model gains are small, but diverse stable RoBERTa models ensemble well.

Best is soft vote exp8+exp9 at 0.7809. Exp11 (roberta lr1e-5 seed2024) reaches 0.7766 and its average with exp10 is 0.783, so an ensemble including exp11 is an immediate gain. RoBERTa lr1e-5 is stable across seeds 7/42/2024 (0.764-0.778); lr2e-5 collapses and lr5e-6 is lower. Lexical and distilroberta models are weaker. Repeated high-confidence mistakes across models suggest label noise/ambiguity, limiting single-model ceiling. Main opportunity is variance reduction by adding diverse stable RoBERTa members.

Review 2 — bottleneck: RoBERTa fine-tuning variance/overfitting; single-model gains are small, but diverse stable RoBERTa models ensemble well.

Best is soft vote exp8+exp9 at 0.7809. Exp11 (roberta lr1e-5 seed2024) reaches 0.7766 and its average with exp10 is 0.783, so an ensemble including exp11 is an immediate gain. RoBERTa lr1e-5 is stable across seeds 7/42/2024 (0.764-0.778); lr2e-5 collapses and lr5e-6 is lower. Lexical and distilroberta models are weaker. Repeated high-confidence mistakes across models suggest label noise/ambiguity, limiting single-model ceiling. Main opportunity is variance reduction by adding diverse stable RoBERTa members.

Decision: Exp11's diagnostics show that averaging it with the current best (exp10) reaches 0.783, but exp10 is itself an ensemble and cannot be used as a member. The closest valid no-training ensemble is to average exp10's base models, experiments 8 and 9, together with exp11. This should capture most of the known gain at near-zero cost and is the safest immediate improvement.

### Before experiment 13

Review 1 — bottleneck: RoBERTa fine-tuning variance/overfitting and label noise; single-model gains are small, but diverse stable RoBERTa models ensemble well.

Best is exp12 soft vote of RoBERTa seeds 8/9/11 at 0.7872. Single-model best is 0.7777. lr=1e-5 is stable across seeds 7/42/2024 (0.764-0.778); lr=2e-5 collapses, lr=5e-6 is lower but adds diversity. Repeated high-confidence mistakes across models suggest label noise/ambiguity, limiting single-model ceiling. Ensembling diverse stable RoBERTa runs is the proven lever: adding exp11 to exp8+exp9 gained +0.0064. More diverse stable seeds should reduce variance further.

Review 2 — bottleneck: RoBERTa fine-tuning variance/overfitting and label noise; single-model gains are small, but diverse stable RoBERTa models ensemble well.

Best is exp12 soft vote of RoBERTa seeds 8/9/11 at 0.7872. Single-model best is 0.7777. lr=1e-5 is stable across seeds 7/42/2024 (0.764-0.778); lr=2e-5 collapses, lr=5e-6 is lower but adds diversity. Repeated high-confidence mistakes across models suggest label noise/ambiguity, limiting single-model ceiling. Ensembling diverse stable RoBERTa runs is the proven lever: adding exp11 to exp8+exp9 gained +0.0064. More diverse stable seeds should reduce variance further.

Decision: Current best is the soft-voting ensemble of RoBERTa seeds 8/9/11 at 0.7872. Single-model best is 0.7777 with roberta-base, lr=1e-5, batch 16, max_length 128. lr=1e-5 has been stable across seeds 7/42/2024, while lr=2e-5 collapses and lr=5e-6 is lower. Adding a new diverse seed at this proven stable configuration is the highest-value next step for a later ensemble; runtime ~9 minutes fits within the remaining 77 minutes.

### Before experiment 14

Review 1 — bottleneck: RoBERTa fine-tuning variance and ensemble diversity; single-model gains are small, but diverse stable RoBERTa models ensemble well.

Best is exp12 soft-vote of RoBERTa seeds 8/9/11 at 0.7872. Single RoBERTa lr=1e-5 is stable but seed-dependent: seed7 0.7777, seed2024 0.7766, seed42 0.7638, seed1234 0.7628. Adding seed1234 to the ensemble lowered the average to 0.7745, so a new member must be both accurate and diverse. lr=2e-5 collapses; lr=5e-6 is lower but adds diversity. Repeated high-confidence mistakes across models suggest label noise/ambiguity, limiting single-model ceiling. Remaining budget allows one more RoBERTa run plus one ensemble.

Review 2 — bottleneck: RoBERTa fine-tuning variance and ensemble diversity; single-model gains are small, but diverse stable RoBERTa models ensemble well.

Best is exp12 soft-vote of RoBERTa seeds 8/9/11 at 0.7872. Single RoBERTa lr=1e-5 is stable but seed-dependent: seed7 0.7777, seed2024 0.7766, seed42 0.7638, seed1234 0.7628. Adding seed1234 to the ensemble lowered the average to 0.7745, so a new member must be both accurate and diverse. lr=2e-5 collapses; lr=5e-6 is lower but adds diversity. Repeated high-confidence mistakes across models suggest label noise/ambiguity, limiting single-model ceiling. Remaining budget allows one more RoBERTa run plus one ensemble.

Decision: Current best is soft-vote exp12 (experiments 8,9,11) at 0.78723. Single RoBERTa lr=1e-5 runs are the only strong, stable models: seed7 0.77766, seed2024 0.7766, seed42 0.76383, seed1234 0.76277. Adding seed1234 to the ensemble lowered the average to 0.7745, so a new member must be both accurate and diverse. A fresh seed at the proven stable configuration (roberta-base, lr=1e-5, batch 16, max_length 128, 8 epochs) is the highest-value next step: expected validation around 0.76-0.78, and if its errors are not too correlated with exp8/9/11, a later 4-model soft vote can improve on 0.78723. Runtime is about 9 minutes, leaving time for one final ensemble.

### Before experiment 15

Review 1 — bottleneck: Label noise/ambiguity and RoBERTa seed variance; the 3-model RoBERTa ensemble is already the best variance-reduction lever.

Best is exp12, soft-vote of RoBERTa seeds 8/9/11, at 0.78723. Single RoBERTa lr=1e-5 runs are stable but seed-dependent: 0.7777, 0.7766, 0.7638, 0.7692. lr=2e-5 collapses and lr=5e-6 is lower. Existing models do not improve the ensemble: exp14 vs exp12 average is 0.7777, and exp13 vs exp12 average is 0.7745. Repeated high-confidence mistakes across models suggest label noise/ambiguity, limiting single-model ceiling near 0.78. With one experiment left, the main risk is degrading the current best. No existing member addition shows positive expected gain, so the safest final action is to lock in exp12.

Decision: The current best is experiment 12, a soft-voting ensemble of RoBERTa experiments 8, 9, and 11, with validation accuracy 0.78723. All single models are at most 0.77766, and adding any existing model to the ensemble lowers the score: exp13 average is 0.7745 and exp14 average is 0.7777. With only one experiment left, no remaining experiment can plausibly beat 0.78723; a new single RoBERTa would need to exceed the best single model by about 0.01, which the seed history makes very unlikely. Stopping preserves the best validation score.


## Selection and final model

- Stop: no_plausible_improvement — The current best is experiment 12, a soft-voting ensemble of RoBERTa experiments 8, 9, and 11, with validation accuracy 0.78723. All single models are at most 0.77766, and adding any existing model to the ensemble lowers the score: exp13 average is 0.7745 and exp14 average is 0.7777. With only one experiment left, no remaining experiment can plausibly beat 0.78723; a new single RoBERTa would need to exceed the best single model by about 0.01, which the seed history makes very unlikely. Stopping preserves the best validation score.
- Selected experiment #12 (`soft_voting_ensemble`), validation accuracy = 0.7872
- Final model refit on train + validation: True
- Final model file: `final_model.joblib`
- **Test accuracy = 0.7550** (all: accuracy 0.7550, f1_macro 0.7549, balanced_accuracy 0.7550)

## LLM usage

- Model: `DeepSeek-V4-Pro`; calls: 50; calls with unknown usage (booked at their worst-case cost): 2
- Tokens: input 636490, output 430002
- Price (RMB per million tokens): input 8.869344, output 26.608032 (verified)
- Listed price: USD 1.32 / 3.96 per million tokens; source: https://api-docs.deepseek.com/quick_start/pricing/
- **Cost: 17.086755738624 RMB** of a 20 RMB budget
