# Run 20261121-120449-headlines-2caf95

- Mode: **formal**, planner: **llm**, elapsed: 136.1 min
- Task: text / binary, metric: `accuracy`
- Hardware: {"cpu_cores": 16, "gpu": true, "gpu_name": "NVIDIA GeForce RTX 5060", "gpu_memory_gb": 7.9}

## Experiments

| # | Algorithm | Validation accuracy | Runtime (s) | Status | Reason given by the planner |
|---:|---|---:|---:|---|---|
| 1 | `transformer_finetune` | 0.5223 | 56.4 | success | No experiments yet, so start with the strongest likely text baseline. A pretrained transformer fine-tuned on the headline pair should capture semantics and relation between the two inputs. Use distilroberta-base for speed on the available GPU, max_length 128 since headlines are short, and learning_r |
| 2 | `transformer_finetune` | 0.7670 | 145.8 | success | Experiment 1 fine-tuned distilroberta-base without pair-swap and stayed near chance (validation accuracy 0.52234 vs majority baseline 0.5117, SE 0.0163; training loss barely moved from 0.6959 to 0.6931). Its confident mistakes all have true label 0 for pairs where headline_A is the clickbait-style v |
| 3 | `transformer_finetune` | 0.7085 | 223.5 | success | Experiment 2 (roberta-base with pair-swap augmentation) is best at validation accuracy 0.76702, with SE 0.0138. The proposed training tweak (lr 5e-6, 5 epochs) is unlikely to beat this by more than one SE: prior evidence says training tweaks of a working model rarely do, while model changes are the  |
| 4 | `transformer_finetune` | 0.7660 | 448.1 | success | Experiment 2 (roberta-base, pair-swap) is best at validation accuracy 0.7670. Experiment 3 (multilingual) is significantly lower at 0.7085, and averaging experiments 2 and 1 gives only 0.7681 (+0.0011, below the validation SE 0.0138), so an ensemble is not worthwhile. All catalog pretrained checkpoi |
| 5 | `transformer_finetune` | 0.7670 | 204.3 | success | Best is exp2 roberta-base with pair-swap at validation accuracy 0.76702. Exp4's training tweak is only 0.00106 away, below the validation SE 0.0138, and exp3 multilingual is clearly worse. The review's fact-check confirms headline_B max is 195 characters while exp2 used max_length 128, so some discr |
| 6 | `transformer_finetune` | 0.7553 | 202.2 | success | Best is exp2 roberta-base with pair-swap at validation accuracy 0.76702. Exp5 max_length 256 reproduced exp2 exactly (disagreement 0.0), so truncation is not the bottleneck. Exp4 training tweak is 0.76596, within the validation SE 0.0138, and exp3 multilingual is clearly worse at 0.70851. The exp2+e |
| 7 | `transformer_finetune` | 0.7766 | 209.4 | success | Best remains exp2/5 roberta-base with pair-swap at validation accuracy 0.76702. Exp4 training tweak (0.76596) and exp6 style tags (0.75532) are within the validation SE 0.0138, and the exp2+exp4 ensemble average is only +0.0075, below one SE, so an ensemble is not justified. Priors favor representat |
| 8 | `transformer_finetune` | 0.7426 | 225.2 | success | Best exp7 (0.7766) is only +0.0096 over exp2, below the validation SE 0.0136, and the last three experiments are all data changes, so the next must be model or training. All catalog checkpoints have been tried, and the exp2+exp7 ensemble average is only +0.0053 over exp7, below one SE, so an ensembl |
| 9 | `transformer_finetune` | 0.7606 | 330.6 | success | The last three experiments (6,7,8) are all data changes and the best score has not improved by more than one standard error (exp7 0.7766 vs exp2 0.76702, +0.0096 < SE 0.0136), so the next experiment must be model or training. All catalog transformer checkpoints have been tried, and the exp2+exp7 ens |
| 10 | `transformer_finetune` | 0.5000 | 199.9 | success | Best is exp7 at 0.7766, only +0.0096 over exp2 (0.76702), below the validation SE 0.0136, so no improvement is confirmed. Training tweaks have not helped: exp4 0.76596, exp8 0.74255, exp9 0.76064, and priors say training tweaks rarely beat the best. All catalog transformer checkpoints have been trie |
| 11 | `transformer_finetune` | 0.7606 | 260.6 | success | Best is exp7 at 0.7766, only +0.0096 over exp2 (0.76702), below the validation SE 0.0136, so no improvement is confirmed. Training tweaks have not beaten exp7 (exp4 0.76596, exp8 0.74255, exp9 0.76064), and the exp2+exp7 ensemble average is only +0.0053 over exp7, below one SE, so an ensemble is not |
| 12 | `transformer_finetune` | 0.7628 | 203.0 | success | Best exp7 (0.7766) is only +0.0096 over exp2 (0.76702), below the validation SE 0.0136, so no confirmed improvement. Training tweaks have not beaten exp7: exp4 0.76596, exp8 0.74255, exp9 0.76064. The exp2+exp7 ensemble average is 0.7819, only +0.0053 over exp7, below one SE, so an ensemble is not j |

Parameters of each experiment:

- #1 `transformer_finetune` {"model_name": "distilroberta-base", "epochs": 3, "learning_rate": 1e-05, "batch_size": 32, "max_length": 128, "pair_swap_augmentation": false, "device": "auto", "encoder_lr_scale": 1.0, "freeze_encoder_epochs": 0} seed 42 — best epoch 2; validation score per epoch [0.52128, 0.52234, 0.50638]; COLLAPSED: no better than always predicting the majority class (0.5117); stopped early
  - fit: {"train_accuracy_on_sample": 0.5275, "validation_accuracy": 0.5223, "generalization_gap": 0.0052}
- #2 `transformer_finetune` {"model_name": "roberta-base", "epochs": 3, "learning_rate": 1e-05, "batch_size": 32, "max_length": 128, "pair_swap_augmentation": true, "device": "auto", "encoder_lr_scale": 1.0, "freeze_encoder_epochs": 0} seed 42 — best epoch 3; validation score per epoch [0.6734, 0.76277, 0.76702]
  - fit: {"train_accuracy_on_sample": 0.819, "validation_accuracy": 0.767, "generalization_gap": 0.052}
  - versus best: {"best_experiment_id": 1, "prediction_disagreement": 0.4894, "validation_accuracy_of_average": 0.7681}
- #3 `transformer_finetune` {"model_name": "bert-base-multilingual-cased", "epochs": 3, "learning_rate": 1e-05, "batch_size": 32, "max_length": 128, "pair_swap_augmentation": true, "device": "auto", "encoder_lr_scale": 1.0, "freeze_encoder_epochs": 0} seed 42 — best epoch 3; validation score per epoch [0.69468, 0.70532, 0.70851]
  - fit: {"train_accuracy_on_sample": 0.8605, "validation_accuracy": 0.7085, "generalization_gap": 0.152}
  - versus best: {"best_experiment_id": 2, "prediction_disagreement": 0.2245, "validation_accuracy_of_average": 0.7649}
- #4 `transformer_finetune` {"model_name": "roberta-base", "epochs": 5, "learning_rate": 1e-05, "batch_size": 32, "max_length": 128, "pair_swap_augmentation": true, "device": "auto", "encoder_lr_scale": 0.5, "freeze_encoder_epochs": 0} seed 42 — best epoch 2; validation score per epoch [0.62234, 0.76596, 0.76383, 0.75957, 0.76383]; stopped early: no validation improvement for several epochs
  - fit: {"train_accuracy_on_sample": 0.7215, "validation_accuracy": 0.766, "generalization_gap": -0.0445}
  - versus best: {"best_experiment_id": 2, "prediction_disagreement": 0.1309, "validation_accuracy_of_average": 0.7745}
- #5 `transformer_finetune` {"model_name": "roberta-base", "epochs": 3, "learning_rate": 1e-05, "batch_size": 32, "max_length": 256, "pair_swap_augmentation": true, "device": "auto", "encoder_lr_scale": 1.0, "freeze_encoder_epochs": 0} seed 42 — best epoch 3; validation score per epoch [0.6734, 0.76277, 0.76702]
  - fit: {"train_accuracy_on_sample": 0.819, "validation_accuracy": 0.767, "generalization_gap": 0.052}
  - versus best: {"best_experiment_id": 2, "prediction_disagreement": 0.0, "validation_accuracy_of_average": 0.767}
- #6 `transformer_finetune` {"model_name": "roberta-base", "epochs": 3, "learning_rate": 1e-05, "batch_size": 32, "max_length": 128, "pair_swap_augmentation": true, "device": "auto", "encoder_lr_scale": 1.0, "freeze_encoder_epochs": 0} seed 42 — best epoch 3; validation score per epoch [0.59894, 0.73511, 0.75532]
  - fit: {"train_accuracy_on_sample": 0.7955, "validation_accuracy": 0.7553, "generalization_gap": 0.0402}
  - versus best: {"best_experiment_id": 2, "prediction_disagreement": 0.1096, "validation_accuracy_of_average": 0.7691}
- #7 `transformer_finetune` {"model_name": "roberta-base", "epochs": 3, "learning_rate": 1e-05, "batch_size": 32, "max_length": 256, "pair_swap_augmentation": true, "device": "auto", "encoder_lr_scale": 1.0, "freeze_encoder_epochs": 0} seed 42 — best epoch 3; validation score per epoch [0.69894, 0.77553, 0.7766]
  - fit: {"train_accuracy_on_sample": 0.838, "validation_accuracy": 0.7766, "generalization_gap": 0.0614}
  - versus best: {"best_experiment_id": 2, "prediction_disagreement": 0.0926, "validation_accuracy_of_average": 0.7819}
- #8 `transformer_finetune` {"model_name": "roberta-base", "epochs": 4, "learning_rate": 1e-05, "batch_size": 32, "max_length": 256, "pair_swap_augmentation": true, "device": "auto", "encoder_lr_scale": 1.0, "freeze_encoder_epochs": 1} seed 42 — best epoch 4; validation score per epoch [0.50319, 0.52766, 0.71383, 0.74255]
  - fit: {"train_accuracy_on_sample": 0.72, "validation_accuracy": 0.7426, "generalization_gap": -0.0226}
  - versus best: {"best_experiment_id": 7, "prediction_disagreement": 0.166, "validation_accuracy_of_average": 0.7777}
- #9 `transformer_finetune` {"model_name": "roberta-base", "epochs": 5, "learning_rate": 5e-06, "batch_size": 32, "max_length": 256, "pair_swap_augmentation": true, "device": "auto", "encoder_lr_scale": 1.0, "freeze_encoder_epochs": 0} seed 42 — best epoch 5; validation score per epoch [0.5766, 0.71596, 0.75106, 0.75957, 0.76064]
  - fit: {"train_accuracy_on_sample": 0.808, "validation_accuracy": 0.7606, "generalization_gap": 0.0474}
  - versus best: {"best_experiment_id": 7, "prediction_disagreement": 0.0819, "validation_accuracy_of_average": 0.7766}
- #10 `transformer_finetune` {"model_name": "roberta-base", "epochs": 3, "learning_rate": 1e-05, "batch_size": 32, "max_length": 256, "pair_swap_augmentation": true, "device": "auto", "encoder_lr_scale": 1.0, "freeze_encoder_epochs": 0} seed 42 — best epoch 2; validation score per epoch [0.49468, 0.5, 0.49468]; COLLAPSED: no better than always predicting the majority class (0.5117); stopped early
  - fit: {"train_accuracy_on_sample": 0.5225, "validation_accuracy": 0.5, "generalization_gap": 0.0225}
  - versus best: {"best_experiment_id": 7, "prediction_disagreement": 0.4851, "validation_accuracy_of_average": 0.7766}
- #11 `transformer_finetune` {"model_name": "roberta-base", "epochs": 3, "learning_rate": 1e-05, "batch_size": 32, "max_length": 256, "pair_swap_augmentation": true, "device": "auto", "encoder_lr_scale": 1.0, "freeze_encoder_epochs": 0} seed 42 — best epoch 2; validation score per epoch [0.61489, 0.76064, 0.74787]
  - fit: {"train_accuracy_on_sample": 0.7295, "validation_accuracy": 0.7606, "generalization_gap": -0.0311}
  - versus best: {"best_experiment_id": 7, "prediction_disagreement": 0.1223, "validation_accuracy_of_average": 0.7702}
- #12 `transformer_finetune` {"model_name": "roberta-base", "epochs": 3, "learning_rate": 1e-05, "batch_size": 32, "max_length": 256, "pair_swap_augmentation": true, "device": "auto", "encoder_lr_scale": 1.0, "freeze_encoder_epochs": 0} seed 42 — best epoch 3; validation score per epoch [0.64681, 0.75957, 0.76277]
  - fit: {"train_accuracy_on_sample": 0.8095, "validation_accuracy": 0.7628, "generalization_gap": 0.0467}
  - versus best: {"best_experiment_id": 7, "prediction_disagreement": 0.0883, "validation_accuracy_of_average": 0.7787}

Feature code of experiment #6:

```python
def transform(df):
    out = df.copy()
    def style(s):
        s = str(s)
        tags = []
        if '?' in s:
            tags.append('HAS_QUESTION')
        if any(ch.isdigit() for ch in s):
            tags.append('HAS_NUMBER')
        if s.startswith(('This ', 'Here', 'How ', 'Why ', 'When ', 'What ')):
            tags.append('HAS_WH')
        if len(s.split()) > 20:
            tags.append('LONG')
        else:
            tags.append('SHORT')
        if tags:
            return ' '.join(tags) + ' | ' + s
        return s
    out['headline_A'] = [style(x) for x in df['headline_A']]
    out['headline_B'] = [style(x) for x in df['headline_B']]
    return out
```

Feature code of experiment #7:

```python
def transform(df):
    out = df.copy()
    def shared_words(a, b):
        ta = set(str(a).lower().split())
        tb = set(str(b).lower().split())
        return ' '.join(sorted(ta & tb))
    out['headline_A'] = [f"{a} [SHARED] {shared_words(a, b)} [LEN] {len(str(a).split())}" for a, b in zip(df['headline_A'], df['headline_B'])]
    out['headline_B'] = [f"{b} [SHARED] {shared_words(a, b)} [LEN] {len(str(b).split())}" for a, b in zip(df['headline_A'], df['headline_B'])]
    return out
```

Feature code of experiment #8:

```python
def transform(df):
    out = df.copy()
    def shared_words(a, b):
        ta = set(str(a).lower().split())
        tb = set(str(b).lower().split())
        return ' '.join(sorted(ta & tb))
    out['headline_A'] = [f'{a} [SHARED] {shared_words(a, b)} [LEN] {len(str(a).split())}' for a, b in zip(df['headline_A'], df['headline_B'])]
    out['headline_B'] = [f'{b} [SHARED] {shared_words(a, b)} [LEN] {len(str(b).split())}' for a, b in zip(df['headline_A'], df['headline_B'])]
    return out
```

Feature code of experiment #9:

```python
def transform(df):
    out = df.copy()
    def shared_words(a, b):
        ta = set(str(a).lower().split())
        tb = set(str(b).lower().split())
        return ' '.join(sorted(ta & tb))
    out['headline_A'] = [f'{a} [SHARED] {shared_words(a, b)} [LEN] {len(str(a).split())}' for a, b in zip(df['headline_A'], df['headline_B'])]
    out['headline_B'] = [f'{b} [SHARED] {shared_words(a, b)} [LEN] {len(str(b).split())}' for a, b in zip(df['headline_A'], df['headline_B'])]
    return out
```

Feature code of experiment #10:

```python
def transform(df):
    out = df.copy()
    stop = set('a an the is are was were be been being have has had do does did but and or because as until while of at by for with about against between into through during before after above below to from up down in out on off over under again further then once here there when where why how all any both each few more most other some such no nor not only own same so than too very can will just don should now'.split())
    def toks(s):
        return [w.lower() for w in str(s).split() if w.lower() not in stop]
    def feats(a, b):
        ta = toks(a)
        tb = toks(b)
        sa = set(ta)
        sb = set(tb)
        shared = sa & sb
        union = sa | sb
        ratio = len(shared) / max(1, len(union))
        tags = []
        tags.append(f'[OVR {ratio:.2f}]')
        tags.append(f'[SHN {len(shared)}]')
        tags.append(f'[LEND {abs(len(str(a).split()) - len(str(b).split()))}]')
        if '?' in str(a) and '?' in str(b):
            tags.append('[BOTH_Q]')
        if any(ch.isdigit() for ch in str(a)) and any(ch.isdigit() for ch in str(b)):
            tags.append('[BOTH_NUM]')
        return ' '.join(tags)
    out['headline_A'] = [f'{a} {feats(a, b)}' for a, b in zip(df['headline_A'], df['headline_B'])]
    out['headline_B'] = [f'{b} {feats(a, b)}' for a, b in zip(df['headline_A'], df['headline_B'])]
    return out
```

Feature code of experiment #11:

```python
def transform(df):
    out = df.copy()
    def toks(s):
        return [w.lower() for w in str(s).split()]
    def shared(a, b):
        sa = set(toks(a))
        sb = set(toks(b))
        return ' '.join(sorted(sa & sb))
    def unique(a, b):
        sa = set(toks(a))
        sb = set(toks(b))
        return ' '.join(sorted(sa - sb))
    def lendiff(a, b):
        return abs(len(str(a).split()) - len(str(b).split()))
    out['headline_A'] = [f'{a} [SHARED] {shared(a, b)} [UNIQUE] {unique(a, b)} [LEND] {lendiff(a, b)}' for a, b in zip(df['headline_A'], df['headline_B'])]
    out['headline_B'] = [f'{b} [SHARED] {shared(a, b)} [UNIQUE] {unique(b, a)} [LEND] {lendiff(a, b)}' for a, b in zip(df['headline_A'], df['headline_B'])]
    return out
```

Feature code of experiment #12:

```python
def transform(df):
    out = df.copy()
    def shared_words(a, b):
        ta = set(str(a).lower().split())
        tb = set(str(b).lower().split())
        sw = ' '.join(sorted(ta & tb))
        return sw if sw else 'none'
    out['headline_A'] = [f'{a} Shared words: {shared_words(a, b)}. Length: {len(str(a).split())}.' for a, b in zip(df['headline_A'], df['headline_B'])]
    out['headline_B'] = [f'{b} Shared words: {shared_words(a, b)}. Length: {len(str(b).split())}.' for a, b in zip(df['headline_A'], df['headline_B'])]
    return out
```

## Agent research notes

### Before experiment 1

Review 1 — bottleneck: Unknown whether pretrained transformer semantics fit the headline-pair task; model choice is the main lever, not data noise.

No experiments yet. The validation SE is 0.0141, so only differences above about 0.014 are meaningful. Classes are balanced (0.503 majority), so chance is about 0.503. Headlines are short (mean ~15 words, max 195 chars), so max_length 128 is ample. The main initial hypothesis is that a pretrained transformer can capture the relation between the two headlines. I would start with a safe fine-tune at lr 1e-5 rather than the catalog default 2e-5, because base-size transformer runs at 2e-5 or above often collapse. I would not propose a data candidate now: raw pretrained text is the strong representation, and pair-swap augmentation is likely inappropriate because the examples suggest a symmetric same-story relation, so swapping would not flip the label. A training variation is only useful as a fallback if the first run overfits or is unstable.

Decision: No experiments yet, so start with the strongest likely text baseline. A pretrained transformer fine-tuned on the headline pair should capture semantics and relation between the two inputs. Use distilroberta-base for speed on the available GPU, max_length 128 since headlines are short, and learning_rate 1e-5 instead of the default 2e-5 because base-size transformer runs at 2e-5 or above often collapse to chance. Pair-swap augmentation is not enabled because the task does not state that swapping the two headlines reverses the label.

### Before experiment 2

Review 1 — bottleneck: The model is not learning the relation between the two headlines; the most likely missing piece is pair-swap augmentation for an order-sensitive label, not model capacity or regularization.

Experiment 1 fine-tuned distilroberta-base at lr 1e-5 without pair-swap and stayed near chance: validation accuracy 0.52234 vs the validation majority baseline 0.5117, with SE 0.0163. Training loss barely moved (0.6959 to 0.6931), so the model did not learn the headline relation. This matches the prior that text pairs whose label compares the two inputs need pair-swap augmentation; without it fine-tuning often stays near chance. The examples are consistent with an order-sensitive label, so swapping would flip the label. The top candidate is therefore a data change: enable pair_swap_augmentation. A larger model is the second candidate, keeping pair-swap on, because capacity may help once the task is learnable. A training search is third and lower priority; it should also keep pair-swap on. I would not propose a pure training tweak without pair-swap, because the first run did not learn at all.

Decision: Experiment 1 fine-tuned distilroberta-base without pair-swap and stayed near chance (validation accuracy 0.52234 vs majority baseline 0.5117, SE 0.0163; training loss barely moved from 0.6959 to 0.6931). Its confident mistakes all have true label 0 for pairs where headline_A is the clickbait-style version and headline_B is the informative version, e.g. 'Dear Men...' vs 'To The Men...' and 'Talking Toys...' vs '41 Seconds...'. This implies the label is order-sensitive (which headline is clickbait), so swapping the two headlines flips the label. The prior says such two-column comparison tasks need pair-swap augmentation. I choose roberta-base with pair-swap rather than distilroberta with pair-swap because roberta-base is the strongest English model in the catalog and the prior says clear gains come from larger pretrained models; combining the likely missing augmentation with a stronger model gives the best expected validation score. Learning rate 1e-5 is safe for a base-size model, and runtime is cheap.

### Before experiment 3

Review 1 — bottleneck: Pretrained checkpoint fit and mild overfitting; representation is adequate after pair-swap augmentation.

Experiment 1 (distilroberta, no swap) collapsed near chance at 0.5223 vs majority 0.5117. Experiment 2 (roberta-base, pair-swap) reached 0.7670, confirming the order-sensitive label and the value of pair-swap augmentation. The train-vs-validation gap is 0.052 (0.819 vs 0.767), so there is mild overfitting but no severe instability. Validation SE is 0.0138, so only differences above about 0.014 are meaningful. The main remaining levers are an untried pretrained checkpoint and a slower training schedule. I do not propose a data candidate: raw pretrained text plus pair-swap is already the strong representation, and no feature-engineering hypothesis is supported by the error analysis.

Decision: Experiment 2 (roberta-base with pair-swap augmentation) is best at validation accuracy 0.76702, with SE 0.0138. The proposed training tweak (lr 5e-6, 5 epochs) is unlikely to beat this by more than one SE: prior evidence says training tweaks of a working model rarely do, while model changes are the more promising lever. The only untried pretrained checkpoint is bert-base-multilingual-cased; the data has non-ASCII fraction near 0.1, so a multilingual encoder may handle any non-English headlines better. An ensemble of experiments 1 and 2 gives only 0.7681, not a clear gain over 0.7670. Therefore try the multilingual model with the same safe learning rate and pair-swap augmentation.

### Before experiment 4

Review 1 — bottleneck: Mild overfitting of the best roberta-base model; representation and model diversity are adequate or limited.

Best is exp2 roberta-base with pair-swap at 0.7670. Exp3 multilingual is significantly lower (0.7085, -0.0585 > SE 0.0138). Exp2 has mild overfit gap 0.052. Data category: raw pretrained text plus pair-swap is already strong; no feature-engineering hypothesis is supported by the errors. Model category: all catalog checkpoints are tried; exp2+exp3 average is 0.7649, lower than best, and exp2+exp1 average 0.7681 is only +0.0011, so no ensemble gain. Training is the only plausible lever: lower encoder lr and longer schedule may reduce mild overfitting, though priors say training tweaks rarely beat by >1 SE.

Decision: Experiment 2 (roberta-base, pair-swap) is best at validation accuracy 0.7670. Experiment 3 (multilingual) is significantly lower at 0.7085, and averaging experiments 2 and 1 gives only 0.7681 (+0.0011, below the validation SE 0.0138), so an ensemble is not worthwhile. All catalog pretrained checkpoints have been tried, and raw text with pair-swap is already a strong representation, so data/model changes are unpromising. The best remaining lever is a training change to reduce the mild overfitting of experiment 2 (generalization gap 0.052): keep roberta-base with pair-swap but lower the encoder learning rate and train longer.

### Before experiment 5

Review 1 — bottleneck: Input truncation of headline_B; model diversity is exhausted and training tweaks have not improved validation.

Best is exp2 roberta-base with pair-swap at validation accuracy 0.76702. Exp4 training change (encoder_lr_scale 0.5, 5 epochs) is 0.76596, only 0.00106 away, below the validation SE 0.0138, so it is noise. Exp3 multilingual is significantly worse at 0.70851. Exp1 without pair-swap collapsed. Pair-swap and roberta-base are confirmed; training tweaks have not moved validation. The clearest remaining representation issue is truncation: headline_B max is 195 characters but max_length is 128. Model category is unpromising: all catalog checkpoints have been tried, and the exp2+exp4 average is 0.7745, only +0.0075 over best, below one SE. Training category is weak but a batch-size change is the only untried training lever.

Decision: Best is exp2 roberta-base with pair-swap at validation accuracy 0.76702. Exp4's training tweak is only 0.00106 away, below the validation SE 0.0138, and exp3 multilingual is clearly worse. The review's fact-check confirms headline_B max is 195 characters while exp2 used max_length 128, so some discriminative suffix may be truncated. This is a data/representation change rather than another weak training tweak, and it is the most plausible remaining lever. Ensemble of exp2+exp4 gives only +0.0075, below one SE, so not worth it yet.

### Before experiment 6

Review 1 — bottleneck: No strong bottleneck; best model has mild overfitting (gap 0.052) and remaining differences are within validation noise.

Best remains exp2 roberta-base pair-swap at 0.76702. Exp5 max_length 256 reproduced exp2 exactly (disagreement 0.0), so truncation is not the bottleneck. Exp4 training change is 0.76596, within noise (SE 0.0138). Exp3 multilingual is 0.70851, clearly worse. Ensemble exp2+exp4 gives 0.7745, only +0.0075 below one SE, so not worth. Model category is exhausted: all catalog checkpoints tried and ensemble gain not clear. Remaining candidates are weak; training batch size and explicit style features are the only untried levers.

Decision: Best is exp2 roberta-base with pair-swap at validation accuracy 0.76702. Exp5 max_length 256 reproduced exp2 exactly (disagreement 0.0), so truncation is not the bottleneck. Exp4 training tweak is 0.76596, within the validation SE 0.0138, and exp3 multilingual is clearly worse at 0.70851. The exp2+exp4 ensemble is only +0.0075, below one SE, so not worth running. The last three experiments cover model, training, and data, so no category restriction applies. Given priors that training tweaks rarely beat a working model while representation changes can help, the most plausible remaining lever is explicit style markers for question/number/WH-start/length cues. I prepend the markers so they are not truncated for long headlines.

### Before experiment 7

Review 1 — bottleneck: No strong bottleneck; best model mildly overfits (gap 0.052) and remaining differences are within validation noise.

Best remains exp2/5 roberta-base with pair-swap at 0.76702. Exp5 max_length 256 is identical (disagreement 0.0), so truncation is not the bottleneck. Exp4 training tweak 0.76596 and exp6 style tags 0.75532 are within the validation SE 0.0138; exp3 multilingual is clearly worse. The exp2+exp4 ensemble average is 0.7745, only +0.0075 below one SE, so not worth. Model category is exhausted: all catalog checkpoints tried and no ensemble gain. Remaining plausible levers are weak: a training method not yet tried (freeze encoder first) and a data representation that adds explicit row-wise comparison cues without replacing the original sentence pair.

Decision: Best remains exp2/5 roberta-base with pair-swap at validation accuracy 0.76702. Exp4 training tweak (0.76596) and exp6 style tags (0.75532) are within the validation SE 0.0138, and the exp2+exp4 ensemble average is only +0.0075, below one SE, so an ensemble is not justified. Priors favor representation changes over further training tweaks. The proposed data change adds row-wise shared-word and length cues at the end of each headline; unlike exp6's prepended style tags, this is safe under pair-swap because each headline carries its own length and shared words are symmetric. max_length 256 avoids truncation after appending cues.

### Before experiment 8

Review 1 — bottleneck: No strong bottleneck; mild overfitting and validation noise dominate. Model family is exhausted and data changes are unconfirmed; training is the only untried allowed lever.

Best exp7 (0.7766) is only 0.0096 above exp2 (0.76702), below the validation SE 0.0136, so the shared-word/length feature is not confirmed. The last three experiments are all data changes and the best did not improve by more than one SE, so the next experiment must be model or training. Model category is exhausted: all three catalog checkpoints have been tried, and the exp2+exp7 average is 0.7819, only +0.0053 over exp7, below one SE with near-identical members (disagreement 0.0926), so an ensemble is not justified. Training is the only remaining allowed category. The best model mildly overfits (exp7 gap 0.0614), so a small Optuna search over learning rate and freeze_encoder_epochs on the reliable roberta-base pair-swap baseline is the most reasonable next step.

Decision: Best exp7 (0.7766) is only +0.0096 over exp2, below the validation SE 0.0136, and the last three experiments are all data changes, so the next must be model or training. All catalog checkpoints have been tried, and the exp2+exp7 ensemble average is only +0.0053 over exp7, below one SE, so an ensemble is not justified. Training is the remaining allowed category; transformer_finetune does not support search, so I run a single training change on the exp7 representation: freeze the encoder for the first epoch and extend to 4 epochs to warm up the head and reduce the 0.0614 train-validation gap.

### Before experiment 9

Review 1 — bottleneck: Mild overfitting and validation noise dominate; model family is exhausted and data changes are unconfirmed. Training is the only remaining allowed lever.

Best exp7 (0.7766) is only +0.0096 over exp2 (0.76702), below the validation SE 0.0136, so no confirmed improvement. The last three experiments (6, 7, 8) all have change_type data, so the next experiment must be model or training. Model category is not promising: all three catalog checkpoints have been tried, and the exp2+exp7 ensemble average is 0.7819, only +0.0053 over exp7, below one SE. Training is the only viable category. Exp8 freeze_encoder_epochs=1 hurt (0.74255), and exp4 encoder_lr_scale=0.5 was within noise (0.76596). The best model mildly overfits (exp7 gap 0.0614), so a lower learning rate is the most plausible training lever; a larger batch is a weaker second option.

Decision: The last three experiments (6,7,8) are all data changes and the best score has not improved by more than one standard error (exp7 0.7766 vs exp2 0.76702, +0.0096 < SE 0.0136), so the next experiment must be model or training. All catalog transformer checkpoints have been tried, and the exp2+exp7 ensemble average is only +0.0053 over exp7, below one SE, so an ensemble is not justified. Training is the remaining category. Between the two training candidates, lowering the learning rate to 5e-6 for 5 epochs on the exp7 representation is more plausible than batch_size 64 because exp7 has a mild train-validation gap of 0.0614 and a lower learning rate directly targets overfitting; batch-size changes are weaker and training tweaks rarely beat the best, but this is the best allowed lever.

### Before experiment 10

Review 1 — bottleneck: No confirmed bottleneck; validation noise dominates. Best model mildly overfits (exp7 gap 0.0614), and most differences are within noise. The likely real lever is representation of headline similarity, but it is unproven.

Best exp7 (0.7766) is only +0.0096 over exp2 (0.76702), below the validation SE 0.0136, so no improvement is confirmed. Exp7's shared-word/length representation is unconfirmed. Training changes did not beat exp7: exp8 freeze_encoder_epochs=1 scored 0.74255, exp9 lr 5e-6 scored 0.76064, exp4 encoder_lr_scale=0.5 scored 0.76596. Model category is not proposed: all three catalog checkpoints have been tried, and the exp2+exp7 ensemble average is 0.7819, only +0.0053 over exp7, below one SE. Last three change types are data, data, training, so no forced category. Remaining plausible levers are a refined row-wise comparison representation and a minimal training extension of the best run.

Decision: Best is exp7 at 0.7766, only +0.0096 over exp2 (0.76702), below the validation SE 0.0136, so no improvement is confirmed. Training tweaks have not helped: exp4 0.76596, exp8 0.74255, exp9 0.76064, and priors say training tweaks rarely beat the best. All catalog transformer checkpoints have been tried, and the exp2+exp7 ensemble average is only +0.0053 over exp7, below one SE. The most plausible remaining lever is a refined row-wise comparison representation: candidate 1 builds on exp7's shared-word/length cue with symmetric content-word overlap ratio, shared content-word count, length difference, and both-question/both-number flags. Candidate 2 is just a training extension and is unlikely to help. Runner checks passed for candidate 1.

### Before experiment 11

Review 1 — bottleneck: No confirmed bottleneck; validation noise dominates. Best model mildly overfits (exp7 gap 0.0614) and representation differences are unproven.

Best exp7 (0.7766) is unconfirmed: only +0.0096 over exp2 (0.76702), below the validation SE 0.0136. Training tweaks did not beat exp7 (exp4 0.76596, exp8 0.74255, exp9 0.76064). Model category is weak: all three catalog checkpoints have been tried, and the exp2+exp7 average is 0.7819, only +0.0053 over exp7, below one SE, so an ensemble is not justified. Last three change types are data, training, data, so no forced category. The most plausible lever remains representation: exp7's shared-word/length feature is the only non-noise-looking gain, while exp10's stopword/ratio tags collapsed to 0.5. A refined row-wise comparison adding actual unique words and length difference to exp7's shared words may make the contrast explicit without the disruptive numeric tags that collapsed exp10. A smaller-batch training run on exp7's representation is a fallback, but training tweaks have a poor prior.

Decision: Best is exp7 at 0.7766, only +0.0096 over exp2 (0.76702), below the validation SE 0.0136, so no improvement is confirmed. Training tweaks have not beaten exp7 (exp4 0.76596, exp8 0.74255, exp9 0.76064), and the exp2+exp7 ensemble average is only +0.0053 over exp7, below one SE, so an ensemble is not justified. The most plausible remaining lever is representation: exp7's shared-word/length feature is the only non-noise-looking gain, while exp10's more complex numeric tags collapsed to 0.5. Candidate 1 adds actual unique words and length difference to exp7's representation, making the headline contrast more explicit without the disruptive numeric tags that collapsed exp10. The training candidate (batch_size 16) has a poor prior and is unlikely to help.

### Before experiment 12

Review 1 — bottleneck: No confirmed bottleneck; validation noise dominates. Best model mildly overfits (exp7 gap 0.0614). The only plausible lever is representation of headline similarity, but it is unproven.

Best exp7 (0.7766) is only +0.0096 over exp2 (0.76702), below the validation SE 0.0136, so no improvement is confirmed. Training tweaks have not beaten exp7: exp4 0.76596, exp8 0.74255, exp9 0.76064. Model category is weak: all three catalog checkpoints have been tried, and the exp2+exp7 ensemble average is 0.7819, only +0.0053 over exp7, below one SE, so an ensemble is not justified. Last three change types are training, data, data, so no forced category. The only non-noise-looking lever is exp7's shared-word/length representation; exp10's numeric tags collapsed to 0.5 and exp11's unique-word addition scored 0.76064. A careful data refinement that keeps exp7's simple lexical overlap but expresses it as a natural-language comparison is the most plausible final experiment. A smaller-batch training run on exp7's representation is a fallback but has a poor prior.

Decision: Best exp7 (0.7766) is only +0.0096 over exp2 (0.76702), below the validation SE 0.0136, so no confirmed improvement. Training tweaks have not beaten exp7: exp4 0.76596, exp8 0.74255, exp9 0.76064. The exp2+exp7 ensemble average is 0.7819, only +0.0053 over exp7, below one SE, so an ensemble is not justified. The only plausible remaining lever is a data refinement of exp7's shared-word/length representation. I choose a concise natural-language version of the review candidate: it keeps exp7's useful shared-word signal but replaces bracket tags with natural phrases and explicitly says 'none' when there is no overlap, while avoiding the verbose sentence that risks diluting the headlines.


## Selection and final model

- Stop: max_experiments_reached — Experiment limit reached
- Selected experiment #7 (`transformer_finetune`), validation accuracy = 0.7766
- Selection rule: highest validation accuracy (0.7766); one standard error on 940 validation rows = 0.0136
- Final model refit on train + validation: True
- Final model file: `final_model.joblib`
- **Test accuracy = 0.7522** (all: accuracy 0.7522, f1_macro 0.7521, balanced_accuracy 0.7522)

## LLM usage

- Model: `DeepSeek-V4-Pro`; calls: 25; calls with unknown usage (booked at their worst-case cost): 0
- Tokens: input 346834, output 206219
- Price (RMB per million tokens): input 8.869344, output 26.608032 (verified)
- Listed price: USD 1.32 / 3.96 per million tokens; source: https://api-docs.deepseek.com/quick_start/pricing/
- **Cost: 8.563271807904 RMB** of a 20 RMB budget
