# Run 20261116-081213-coupon-1aec11

- Mode: **formal**, planner: **llm**, elapsed: 4.4 min
- Task: tabular / binary, metric: `accuracy`
- Hardware: {"cpu_cores": 16, "gpu": true, "gpu_name": "NVIDIA GeForce RTX 5060", "gpu_memory_gb": 7.9}

## Experiments

| # | Algorithm | Validation accuracy | Runtime (s) | Status | Reason given by the planner |
|---:|---|---:|---:|---|---|
| 1 | `hist_gradient_boosting` | 0.7443 | 0.5 | success | No experiments yet. Start with a strong tabular baseline: histogram gradient boosting has native categorical support and is usually the strongest single model on tabular data. |
| 2 | `random_forest` | 0.7512 | 4.8 | success | Hist gradient boosting is the only result so far (0.74433). A random forest is a diverse, robust tabular baseline that captures interactions and should be compared before tuning. |

Parameters of each experiment:

- #1 `hist_gradient_boosting` {"learning_rate": 0.06, "max_iter": 400, "max_leaf_nodes": 31, "min_samples_leaf": 20, "l2_regularization": 0.0, "early_stopping": true, "class_weight": "none"}
- #2 `random_forest` {"n_estimators": 400, "max_depth": 0, "min_samples_leaf": 1, "max_features": 0.3, "class_weight": "none"}

## Selection and final model

- Stop: llm_call_failed — LLM call failed: Request failed after sending; usage unknown, client blocked; keeping the best validated model
- Selected experiment #2 (`random_forest`), validation accuracy = 0.7512
- Final model refit on train + validation: True
- Final model file: `final_model.joblib`
- **Test accuracy = 0.7812** (all: accuracy 0.7812, f1_macro 0.7757, balanced_accuracy 0.7743)

## LLM usage

- Model: `DeepSeek-V4-Pro`; calls: 2; unresolved calls: 1
- Tokens: input 5719, output 1224
- Price (RMB per million tokens): input 8.869344, output 26.608032 (verified)
- Listed price: USD 1.32 / 3.96 per million tokens; source: https://api-docs.deepseek.com/quick_start/pricing/
- **Cost: 0.083292009504 RMB** of a 20 RMB budget
