# Run 20261201-180733-flowers-bf0ece

- Mode: **formal**, planner: **llm**, elapsed: 63.0 min
- Task: image / multiclass, metric: `accuracy`
- Hardware: {"cpu_cores": 16, "gpu": true, "gpu_name": "NVIDIA GeForce RTX 5060", "gpu_memory_gb": 7.9}

## Experiments

| # | Algorithm | Validation accuracy | Runtime (s) | Status | Reason given by the planner |
|---:|---|---:|---:|---|---|
| 1 | `pretrained_resnet` | 0.9088 | 56.0 | success | No experiments yet, so establish a strong pretrained baseline. The task has 102 flower classes with only 10 images/class, so a pretrained ResNet with augmentation is the right family. Among the candidates, full fine-tuning ResNet18 at 224px with a low learning rate is the safest strong first run: fr |
| 2 | `pretrained_resnet` | 0.9343 | 60.2 | success | Baseline ResNet18 at 224px reached 0.9088 validation accuracy (SE 0.009). The main bottleneck is fine-grained flower detail with only 10 images per class, and median images are 667x500, so 224px discards useful detail. A 320px input is a representation change that directly targets this bottleneck an |
| 3 | `pretrained_resnet` | 0.9441 | 545.4 | success | Experiment 2 improved clearly over experiment 1 (0.93431 vs 0.90882, about 3.3x the validation SE of 0.0078) by increasing image size to 320. The remaining bottleneck is fine-grained 102-class flower recognition with only 10 images per class, and ResNet18 still misses several visually similar classe |
| 4 | `soft_voting_ensemble` | 0.9520 | 6.6 | success | Best single model is experiment 3 (ResNet50, 320px) at 0.94412. Its versus_best diagnostic shows that averaging experiment 2 (ResNet18, 320px) and experiment 3 gives validation accuracy 0.952, a gain of 0.00788 over the best single model, which is above the validation standard error of 0.0072. The t |
| 5 | `pretrained_resnet` | 0.9324 | 781.2 | success | Best is ensemble [2,3] at 0.95196, but the best single model (exp3, ResNet50 320px) has validation accuracy 0.94412 with a generalization gap of 0.0559 and plateaued at epoch 11/12. Data and model levers are largely exhausted: image_size is already at the catalog max 320, crop_flip is the strongest  |

Parameters of each experiment:

- #1 `pretrained_resnet` {"depth": 18, "epochs": 12, "learning_rate": 0.0001, "batch_size": 32, "image_size": 224, "freeze_backbone": false, "augmentation": "crop_flip"} seed 42 — best epoch 12; validation score per epoch [0.0098, 0.15294, 0.57647, 0.74412, 0.82451, 0.87451, 0.88922, 0.90686, 0.90196, 0.9049, 0.90784, 0.90882]
  - fit: {"train_accuracy_on_sample": 1.0, "validation_accuracy": 0.9088, "generalization_gap": 0.0912}
- #2 `pretrained_resnet` {"depth": 18, "epochs": 12, "learning_rate": 0.0001, "batch_size": 16, "image_size": 320, "freeze_backbone": false, "augmentation": "crop_flip"} seed 42 — best epoch 11; validation score per epoch [0.01667, 0.35882, 0.68039, 0.78627, 0.85196, 0.8902, 0.90588, 0.91569, 0.93137, 0.93235, 0.93431, 0.93333]
  - fit: {"train_accuracy_on_sample": 1.0, "validation_accuracy": 0.9343, "generalization_gap": 0.0657}
  - versus best: {"best_experiment_id": 1, "prediction_disagreement": 0.0814, "validation_accuracy_of_average": 0.9304}
- #3 `pretrained_resnet` {"depth": 50, "epochs": 12, "learning_rate": 0.0001, "batch_size": 16, "image_size": 320, "freeze_backbone": false, "augmentation": "crop_flip"} seed 42 — best epoch 11; validation score per epoch [0.02255, 0.18235, 0.5951, 0.75294, 0.8549, 0.89706, 0.91176, 0.92059, 0.94216, 0.93137, 0.94412, 0.93725]
  - fit: {"train_accuracy_on_sample": 1.0, "validation_accuracy": 0.9441, "generalization_gap": 0.0559}
  - versus best: {"best_experiment_id": 2, "prediction_disagreement": 0.0735, "validation_accuracy_of_average": 0.952}
- #4 `soft_voting_ensemble` {"members": [2, 3]} seed 42 — average of experiments [2, 3]
  - fit: {"train_accuracy_on_sample": 1.0, "validation_accuracy": 0.952, "generalization_gap": 0.048}
  - versus best: {"best_experiment_id": 3, "prediction_disagreement": 0.0186, "validation_accuracy_of_average": 0.95}
- #5 `pretrained_resnet` {"depth": 50, "epochs": 20, "learning_rate": 5e-05, "batch_size": 16, "image_size": 320, "freeze_backbone": false, "augmentation": "crop_flip"} seed 42 — best epoch 16; validation score per epoch [0.01765, 0.02843, 0.08431, 0.30196, 0.55588, 0.66765, 0.75882, 0.82745, 0.86275, 0.89216, 0.91176, 0.90882, 0.92451, 0.91471, 0.92451, 0.93235, 0.92941, 0.92843, 0.92745, 0.92549]
  - fit: {"train_accuracy_on_sample": 1.0, "validation_accuracy": 0.9324, "generalization_gap": 0.0676}
  - versus best: {"best_experiment_id": 4, "prediction_disagreement": 0.0412, "validation_accuracy_of_average": 0.9461}

## Agent research notes

### Before experiment 1

Review 1 — bottleneck: Small data (10 images/class) and 102 classes; need pretrained features and augmentation to avoid overfitting.

No experiments yet. Data: 1020 train/1020 val, 102 classes, 10 images/class; validation SE 0.0136. Median image 667x500, so default image_size 160 discards detail. Main bottleneck is small per-class data with many classes; pretrained ResNet + augmentation is the only viable family in catalog. Propose three initial alternatives: full fine-tune ResNet18 at 224 with low lr; frozen ResNet50 at 224 to use stronger features with less overfit; higher-resolution ResNet18 at 320. Differences below ~1.4% are noise, so first run should be a strong baseline, then compare only if gap > SE. Catalog does not mark supports_search, so use single settings.

Decision: No experiments yet, so establish a strong pretrained baseline. The task has 102 flower classes with only 10 images/class, so a pretrained ResNet with augmentation is the right family. Among the candidates, full fine-tuning ResNet18 at 224px with a low learning rate is the safest strong first run: frozen ResNet50 features are likely too generic for fine-grained flowers, and 320px costs more compute with higher overfit risk before we have any baseline. Validation SE is 0.0136, so this run will be the reference for later comparisons.

### Before experiment 2

Review 1 — bottleneck: Fine-grained 102-class flower recognition with small per-class data; baseline is strong but weak on several visually similar classes.

Baseline ResNet18 at 224px, lr 1e-4, crop_flip reached validation accuracy 0.90882 with generalization gap 0.0912 and best epoch 12, still improving slightly. Weak classes include lotus, snapdragon, sweet_pea at recall 0.5. Validation SE is 0.009, so a real improvement must exceed about 0.9 points. Main bottleneck is likely fine-grained visual detail with only 10 images per class. All three categories are viable: data via higher resolution, model via ResNet50, and training via longer/lower-lr fine-tuning.

Decision: Baseline ResNet18 at 224px reached 0.9088 validation accuracy (SE 0.009). The main bottleneck is fine-grained flower detail with only 10 images per class, and median images are 667x500, so 224px discards useful detail. A 320px input is a representation change that directly targets this bottleneck and has the largest expected gain among the candidates. Training-only tweaks rarely beat the best by more than one standard error, so I prefer the data change first; ResNet50 remains a strong fallback if this does not help.

### Before experiment 3

Review 1 — bottleneck: Fine-grained 102-class flower recognition with only 10 images per class; ResNet18 at 320 still slightly overfits and misses several visually similar classes.

Experiment 2's 320px ResNet18 is a real improvement over experiment 1: 0.93431 vs 0.90882, a gap of 0.02549, about 3.3x the validation SE 0.0078. Best epoch 11/12 and generalization gap 0.0657 indicate mild overfitting; weak classes remain snapdragon 0.5, sweet_pea 0.6, rose 0.6. The data category is largely exhausted: image_size is already at the catalog max 320 and crop_flip is the strongest augmentation. The main remaining levers are model capacity and training regularisation. ResNet50 at 320 is the strongest next test; a lower-lr longer training run is a lower-priority fallback because training-only tweaks rarely beat the best by more than one SE. The existing ensemble average (0.9304) is below experiment 2, so ensembling is not promising now.

Decision: Experiment 2 improved clearly over experiment 1 (0.93431 vs 0.90882, about 3.3x the validation SE of 0.0078) by increasing image size to 320. The remaining bottleneck is fine-grained 102-class flower recognition with only 10 images per class, and ResNet18 still misses several visually similar classes. The strongest next lever is a model-capacity change: ResNet50 at 320px, the same successful recipe but with a deeper pretrained backbone. Training-only tweaks rarely beat the best by more than one SE, and the current ensemble average (0.9304) is below experiment 2, so a new single model is preferred.

### Before experiment 4

Decision: Best single model is experiment 3 (ResNet50, 320px) at 0.94412. Its versus_best diagnostic shows that averaging experiment 2 (ResNet18, 320px) and experiment 3 gives validation accuracy 0.952, a gain of 0.00788 over the best single model, which is above the validation standard error of 0.0072. The two members differ in model depth and disagree on 7.35% of predictions, so this is a diverse ensemble rather than near-identical seed copies. Training-only tweaks are unlikely to beat the best by more than one standard error, so the ensemble is the highest expected-value next step.

### Before experiment 5

Review 1 — bottleneck: Mild overfitting of the best single ResNet50 and exhausted data/model levers; need better training regularisation.

Best is ensemble [2,3] at 0.95196, only 0.00784 above ResNet50 single (0.94412), about 1.17 SE. ResNet50 overfits mildly (train 1.0, gap 0.0559) and plateaued at epoch 11/12. Data category is exhausted: image_size is already at catalog max 320 and crop_flip is the strongest augmentation. Model category is also weak: only ResNet18/50 exist and both strong variants have been used; freeze_backbone would reduce capacity. The remaining lever is training regularisation. The catalog does not mark search support, so a single lower-lr longer run is proposed: ResNet50 at 320px with lr 5e-5 for 20 epochs. This targets the overfitting directly and may improve the single model enough to be delivered instead of the ensemble.

Decision: Best is ensemble [2,3] at 0.95196, but the best single model (exp3, ResNet50 320px) has validation accuracy 0.94412 with a generalization gap of 0.0559 and plateaued at epoch 11/12. Data and model levers are largely exhausted: image_size is already at the catalog max 320, crop_flip is the strongest augmentation, and depth 50 has been used. The remaining plausible lever is training regularization. Lowering the learning rate to 5e-5 and extending to 20 epochs targets the mild overfitting directly. Training-only tweaks rarely beat the best by more than one standard error, but this may improve the single model and, if it lands within one standard error of the ensemble, yields a simpler delivered model; it is the highest expected-value remaining option.

### Before experiment 6

Decision: Best is ensemble [2,3] at 0.95196. The only catalog algorithms are pretrained_resnet and soft_voting_ensemble. ResNet18/50 at 320px with crop_flip are already used; exp5's training tweak (lower lr, longer) fell to 0.93235, and priors say training/seed tweaks rarely beat the best by more than one SE. Available ensembles of existing members are predicted or known to be no better (exp4 vs exp3 average 0.95; adding exp5 to exp4 gives 0.9461). No experiment can plausibly improve the hidden score.


## Selection and final model

- Stop: catalog exhausted and no ensemble gain above noise — Best is ensemble [2,3] at 0.95196. The only catalog algorithms are pretrained_resnet and soft_voting_ensemble. ResNet18/50 at 320px with crop_flip are already used; exp5's training tweak (lower lr, longer) fell to 0.93235, and priors say training/seed tweaks rarely beat the best by more than one SE. Available ensembles of existing members are predicted or known to be no better (exp4 vs exp3 average 0.95; adding exp5 to exp4 gives 0.9461). No experiment can plausibly improve the hidden score.
- Selected experiment #4 (`soft_voting_ensemble`), validation accuracy = 0.9520
- Selection rule: highest validation accuracy (0.9520); one standard error on 1020 validation rows = 0.0067; no single model within one standard error, ensemble kept
- Final model refit on train + validation: True
- Final model file: `final_model.joblib`
- **Test accuracy = 0.9351** (all: accuracy 0.9351, f1_macro 0.9342, balanced_accuracy 0.9487)

## LLM usage

- Model: `DeepSeek-V4-Pro`; calls: 15; calls with unknown usage (booked at their worst-case cost): 2
- Tokens: input 182378, output 173908
- Price (RMB per million tokens): input 8.869344, output 26.608032 (verified)
- Listed price: USD 1.32 / 3.96 per million tokens; source: https://api-docs.deepseek.com/quick_start/pricing/
- **Cost: 6.244922849088 RMB** of a 20 RMB budget
