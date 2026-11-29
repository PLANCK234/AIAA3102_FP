# Run 20261116-083925-coupon-e1e61b

- Mode: **formal**, planner: **llm**, elapsed: 16.9 min
- Task: tabular / binary, metric: `accuracy`
- Hardware: {"cpu_cores": 16, "gpu": true, "gpu_name": "NVIDIA GeForce RTX 5060", "gpu_memory_gb": 7.9}

## Experiments

| # | Algorithm | Validation accuracy | Runtime (s) | Status | Reason given by the planner |
|---:|---|---:|---:|---|---|
| 1 | `hist_gradient_boosting` | 0.7443 | 0.5 | success | Start with a strong, fast tabular baseline. Histogram gradient boosting has native categorical support and is usually the strongest single model for tabular binary classification, so it gives a high-quality initial validation accuracy to guide later tuning. |
| 2 | `random_forest` | 0.7512 | 18.2 | success | Histogram gradient boosting baseline achieved 0.74433. Next, run a diverse strong tree-bagging baseline to compare and later potentially ensemble; random forest is robust on tabular data and captures interactions. |
| 3 | `random_forest` | 0.7384 | 11.9 | success | Current best is random_forest (0.75123) with min_samples_leaf=1, which may overfit. Tune the best family by increasing min_samples_leaf to 5 while keeping other RF parameters fixed. |
| 4 | `extra_trees` | 0.7522 | 6.7 | success | Current best is random_forest at 0.75123. Extra trees is a strong, diverse tree baseline that often performs similarly and will help identify the best family or ensemble members. |
| 5 | `extra_trees` | 0.7394 | 16.4 | success | Best validation accuracy so far is extra_trees at 0.75222. Tune the most promising family by increasing max_features from 0.3 to 0.5 and n_estimators from 400 to 800 to reduce variance and potentially capture more interactions. |
| 6 | `extra_trees` | 0.7532 | 5.5 | success | Best model so far is extra_trees (exp4, accuracy 0.75222) with max_features=0.3. Tune one parameter at a time around it: try max_features=0.2 to see if slightly less feature randomness improves validation accuracy. |
| 7 | `extra_trees` | 0.7498 | 5.0 | success | Best model is extra_trees; lowering max_features from 0.3 to 0.2 improved validation accuracy to 0.7532. Continue tuning around this promising setting by trying max_features 0.1. |
| 8 | `extra_trees` | 0.7547 | 10.7 | success | ExtraTrees is the best family so far (id6 accuracy 0.7532 with max_features=0.2, n_estimators=400). Increasing to 800 trees may reduce variance and improve on the current best without changing the promising max_features setting. |
| 9 | `extra_trees` | 0.7532 | 44.9 | success | ExtraTrees is the best family so far. The best setting used max_features=0.2 and n_estimators=800 (id8, accuracy 0.75468), improving over n_estimators=400 with the same max_features (id6, 0.75320). Increasing to the maximum n_estimators=1000 may further reduce variance and improve validation accurac |
| 10 | `hist_gradient_boosting` | 0.7507 | 2.6 | success | Hist gradient boosting default was 0.74433, below the best extra_trees 0.75468, but it is often the strongest tabular model when tuned. I will try a lower learning rate with more iterations and more leaf capacity to see if it can surpass the tree ensembles. |
| 11 | `soft_voting_ensemble` | 0.7507 | 9.2 | success | Current best single models are extra_trees id8 (0.75468), random_forest id2 (0.75123), and hist_gradient_boosting id10 (0.75074). They are diverse algorithm families, so averaging their predicted probabilities may improve validation accuracy. |

Parameters of each experiment:

- #1 `hist_gradient_boosting` {"learning_rate": 0.06, "max_iter": 400, "max_leaf_nodes": 31, "min_samples_leaf": 20, "l2_regularization": 0.0, "early_stopping": true, "class_weight": "none"}
- #2 `random_forest` {"n_estimators": 400, "max_depth": 0, "min_samples_leaf": 1, "max_features": 0.3, "class_weight": "none"}
- #3 `random_forest` {"n_estimators": 400, "max_depth": 0, "min_samples_leaf": 5, "max_features": 0.3, "class_weight": "none"}
- #4 `extra_trees` {"n_estimators": 400, "max_depth": 0, "min_samples_leaf": 1, "max_features": 0.3, "class_weight": "none"}
- #5 `extra_trees` {"n_estimators": 800, "max_depth": 0, "min_samples_leaf": 1, "max_features": 0.5, "class_weight": "none"}
- #6 `extra_trees` {"n_estimators": 400, "max_depth": 0, "min_samples_leaf": 1, "max_features": 0.2, "class_weight": "none"}
- #7 `extra_trees` {"n_estimators": 400, "max_depth": 0, "min_samples_leaf": 1, "max_features": 0.1, "class_weight": "none"}
- #8 `extra_trees` {"n_estimators": 800, "max_depth": 0, "min_samples_leaf": 1, "max_features": 0.2, "class_weight": "none"}
- #9 `extra_trees` {"n_estimators": 1000, "max_depth": 0, "min_samples_leaf": 1, "max_features": 0.2, "class_weight": "none"}
- #10 `hist_gradient_boosting` {"learning_rate": 0.03, "max_iter": 1200, "max_leaf_nodes": 64, "min_samples_leaf": 20, "l2_regularization": 1.0, "early_stopping": true, "class_weight": "none"}
- #11 `soft_voting_ensemble` {"members": [8, 2, 10]} — average of experiments [8, 2, 10]

## Selection and final model

- Stop: portfolio_complete — Fallback after invalid LLM replies: Rule-based portfolio finished
- Selected experiment #8 (`extra_trees`), validation accuracy = 0.7547
- Final model refit on train + validation: True
- Final model file: `final_model.joblib`
- **Test accuracy = 0.7781** (all: accuracy 0.7781, f1_macro 0.7727, balanced_accuracy 0.7714)

## LLM usage

- Model: `DeepSeek-V4-Pro`; calls: 16; calls with unknown usage (booked at their worst-case cost): 1
- Tokens: input 64369, output 33457
- Price (RMB per million tokens): input 8.869344, output 26.608032 (verified)
- Listed price: USD 1.32 / 3.96 per million tokens; source: https://api-docs.deepseek.com/quick_start/pricing/
- **Cost: 1.461135730560 RMB** of a 20 RMB budget
