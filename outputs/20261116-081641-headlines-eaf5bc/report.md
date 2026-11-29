# Run 20261116-081641-headlines-eaf5bc

- Mode: **formal**, planner: **llm**, elapsed: 46.4 min
- Task: text / binary, metric: `accuracy`
- Hardware: {"cpu_cores": 16, "gpu": true, "gpu_name": "NVIDIA GeForce RTX 5060", "gpu_memory_gb": 7.9}

## Experiments

| # | Algorithm | Validation accuracy | Runtime (s) | Status | Reason given by the planner |
|---:|---|---:|---:|---|---|
| 1 | `tfidf_linear_svm` | 0.6585 | 7.3 | success | No experiments yet; start with a strong, fast lexical baseline. TF-IDF + linear SVM is often the best lexical model and will give a quick validation accuracy reference. |
| 2 | `transformer_finetune` | 0.7489 | 122.0 | success | The only baseline is a fast lexical SVM at 0.6585. A pretrained transformer sentence-pair model is likely much stronger on two-text classification, and GPU time is ample. Start with the default distilroberta-base to establish a strong baseline before tuning. |
| 3 | `transformer_finetune` | 0.5585 | 183.6 | success | The transformer fine-tune is the best model so far (0.74894 vs 0.65851 for SVM). Trying a larger pretrained encoder, roberta-base, with the same successful settings is a natural next step and may improve accuracy. |
| 4 | `transformer_finetune` | 0.7234 | 320.8 | success | The best model so far is distilroberta-base at 0.7489, while roberta-base performed poorly (0.5585). The text columns have about 10% non-ASCII characters, suggesting non-English content, so a multilingual transformer may be more suitable than English-only models. |
| 5 | `transformer_finetune` | 0.7383 | 166.6 | success | Best model so far is distilroberta-base with validation accuracy 0.74894 and per-epoch scores still increasing (0.64149, 0.73404, 0.74894), suggesting more epochs may improve before overfitting. Keep other settings fixed and extend to 5 epochs. |
| 6 | `tfidf_pair_difference` | 0.6968 | 7.2 | success | The task has exactly two text columns, and tfidf_pair_difference is designed for this structure but has not been tried. It is fast and could provide a diverse lexical baseline for later ensembling; word+char may capture both word overlap and subword differences. |
| 7 | `transformer_finetune` | 0.7489 | 149.0 | success | Best model is distilroberta-base at accuracy 0.74894 with max_length=128, but headline_B can reach 195 characters, so some text is truncated. Increasing max_length to 256 may capture the full headline pair and improve validation accuracy while keeping other best settings fixed. |
| 8 | `transformer_finetune` | 0.7372 | 156.4 | success | Best model is transformer_finetune with distilroberta-base at lr 2e-05, accuracy 0.74894. Max_length 256 did not improve, and 5 epochs slightly overfit, so tune learning rate down to 1e-05 with 4 epochs to seek better generalization. |
| 9 | `soft_voting_ensemble` | 0.7362 | 47.0 | success | The best single model is distilroberta-base at 0.74894. We have diverse strong models: multilingual transformer (0.7234) and TF-IDF pair-difference (0.6968). Soft voting their probabilities may improve over the best single model. |
| 10 | `tfidf_logistic_regression` | 0.6681 | 29.3 | success | Fallback after invalid LLM replies: Rule-based portfolio: tfidf_logistic_regression |
| 11 | `transformer_finetune` | 0.7372 | 111.0 | success | Best model family is transformer_finetune with distilroberta-base (val accuracy 0.74894 at lr=2e-05). Lower lr=1e-05 was worse, so tune the learning rate slightly upward to 3e-05 while keeping other strong settings fixed. |
| 12 | `transformer_finetune` | 0.7372 | 199.5 | success | Best model is distilroberta-base at lr 2e-05, batch_size 32, max_length 128 (0.74894). With one experiment left, try a smaller batch size (16) around the best transformer settings to see if finer updates improve validation accuracy. |

Parameters of each experiment:

- #1 `tfidf_linear_svm` {"analyzer": "word+char", "max_ngram": 2, "min_df": 2, "max_features": 200000, "C": 0.5, "class_weight": "none"}
- #2 `transformer_finetune` {"model_name": "distilroberta-base", "epochs": 3, "learning_rate": 2e-05, "batch_size": 32, "max_length": 128, "pair_swap_augmentation": true} — best epoch 3; validation score per epoch [0.64149, 0.73404, 0.74894]
- #3 `transformer_finetune` {"model_name": "roberta-base", "epochs": 3, "learning_rate": 2e-05, "batch_size": 32, "max_length": 128, "pair_swap_augmentation": true} — best epoch 1; validation score per epoch [0.55851, 0.49149, 0.50851]
- #4 `transformer_finetune` {"model_name": "bert-base-multilingual-cased", "epochs": 3, "learning_rate": 2e-05, "batch_size": 32, "max_length": 128, "pair_swap_augmentation": true} — best epoch 1; validation score per epoch [0.7234, 0.69787, 0.70213]
- #5 `transformer_finetune` {"model_name": "distilroberta-base", "epochs": 5, "learning_rate": 2e-05, "batch_size": 32, "max_length": 128, "pair_swap_augmentation": true} — best epoch 4; validation score per epoch [0.51596, 0.71277, 0.73511, 0.7383, 0.7383]
- #6 `tfidf_pair_difference` {"analyzer": "word+char", "max_ngram": 2, "min_df": 2, "C": 0.5}
- #7 `transformer_finetune` {"model_name": "distilroberta-base", "epochs": 3, "learning_rate": 2e-05, "batch_size": 32, "max_length": 256, "pair_swap_augmentation": true} — best epoch 3; validation score per epoch [0.64149, 0.73404, 0.74894]
- #8 `transformer_finetune` {"model_name": "distilroberta-base", "epochs": 4, "learning_rate": 1e-05, "batch_size": 32, "max_length": 128, "pair_swap_augmentation": true} — best epoch 4; validation score per epoch [0.5883, 0.67766, 0.72234, 0.73723]
- #9 `soft_voting_ensemble` {"members": [2, 4, 6]} — average of experiments [2, 4, 6]
- #10 `tfidf_logistic_regression` {"analyzer": "word+char", "max_ngram": 2, "min_df": 2, "max_features": 200000, "C": 4.0, "class_weight": "none"}
- #11 `transformer_finetune` {"model_name": "distilroberta-base", "epochs": 3, "learning_rate": 3e-05, "batch_size": 32, "max_length": 128, "pair_swap_augmentation": true} — best epoch 3; validation score per epoch [0.59149, 0.71596, 0.73723]
- #12 `transformer_finetune` {"model_name": "distilroberta-base", "epochs": 3, "learning_rate": 2e-05, "batch_size": 16, "max_length": 128, "pair_swap_augmentation": true} — best epoch 3; validation score per epoch [0.6117, 0.73404, 0.73723]

## Selection and final model

- Stop: max_experiments_reached — Experiment limit reached
- Selected experiment #2 (`transformer_finetune`), validation accuracy = 0.7489
- Final model refit on train + validation: True
- Final model file: `final_model.joblib`
- **Test accuracy = 0.7129** (all: accuracy 0.7129, f1_macro 0.7129, balanced_accuracy 0.7130)

## LLM usage

- Model: `DeepSeek-V4-Pro`; calls: 15; unresolved calls: 0
- Tokens: input 45095, output 36337
- Price (RMB per million tokens): input 8.869344, output 26.608032 (verified)
- Listed price: USD 1.32 / 3.96 per million tokens; source: https://api-docs.deepseek.com/quick_start/pricing/
- **Cost: 1.366819126464 RMB** of a 20 RMB budget
