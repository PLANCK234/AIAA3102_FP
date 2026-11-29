# Run 20261116-091200-coupon-2a98a5

- Mode: **formal**, planner: **llm**, elapsed: 121.8 min
- Task: tabular / binary, metric: `accuracy`
- Hardware: {"cpu_cores": 16, "gpu": true, "gpu_name": "NVIDIA GeForce RTX 5060", "gpu_memory_gb": 7.9}

## Experiments

| # | Algorithm | Validation accuracy | Runtime (s) | Status | Reason given by the planner |
|---:|---|---:|---:|---|---|
| 1 | `hist_gradient_boosting` | 0.7443 | 1.1 | success | No experiments yet. Start with a strong tabular baseline: histogram gradient boosting has native categorical support, handles the small missing fractions, and is usually among the strongest single models for binary tabular accuracy. |
| 2 | `random_forest` | 0.7532 | 21.1 | success | Histogram gradient boosting baseline achieved 0.74433. Add a diverse strong tree-ensemble baseline to compare and later use in ensembles; random forest is robust on tabular data and captures interactions. |
| 3 | `extra_trees` | 0.7507 | 27.0 | success | Random forest is the current best at 0.7532. Extra trees is a strong, diverse tree ensemble that often performs similarly and will be useful for later soft voting; run a comparable baseline. |
| 4 | `hist_gradient_boosting` | 0.7458 | 2.2 | success | Hist gradient boosting default was fast but underperformed random forest (0.744 vs 0.753). Lower learning rate with more boosting iterations often improves tabular accuracy, so tune HGB with learning_rate=0.03 and max_iter=1000 while keeping other defaults. |
| 5 | `hist_gradient_boosting` | 0.7453 | 2.6 | success | Hist gradient boosting is a strong tabular model and experiment 4 improved by lowering learning_rate to 0.03. Its max_leaf_nodes=31 may be underfitting interactions, so increasing capacity to 64 is a promising next tuning step. |
| 6 | `random_forest` | 0.7399 | 29.3 | success | Random forest is the current best (0.7532) with min_samples_leaf=1, which can overfit. Try a smoother RF with more trees and min_samples_leaf=5 to reduce variance and potentially improve validation accuracy. |
| 7 | `soft_voting_ensemble` | 0.7557 | 4.2 | success | Current top models are random_forest (0.7532), extra_trees (0.7507), and hist_gradient_boosting (0.7458). Averaging their predicted probabilities is a cheap way to combine strong but different tree/boosting models and may improve validation accuracy. |
| 8 | `random_forest` | 0.7532 | 30.9 | success | Best single model is random_forest at 0.7532 with max_features=0.3 and min_samples_leaf=1. Exploring a lower max_features=0.2 with more trees may reduce variance and improve the strongest base model, which can then improve the voting ensemble. |
| 9 | `soft_voting_ensemble` | 0.7532 | 13.6 | success | Current best is soft_voting_ensemble of experiments 2,3,4. Experiment 8 is another strong random forest with different max_features and more trees, so adding it may reduce variance and improve the ensemble. |
| 10 | `mlp` | 0.7271 | 26.8 | success | Current best is a tree-based soft voting ensemble at 0.75567. No neural network has been tried yet; an MLP may capture different interactions and serve as a diverse ensemble member later. |
| 11 | `logistic_regression` | 0.6616 | 0.2 | success | Add a fast linear baseline that has not been tried yet; logistic regression provides a diverse model for later soft-voting ensembles and helps identify whether linear structure is competitive. |
| 12 | `random_forest` | 0.7498 | 39.3 | success | Random forest is the strongest single model so far (validation accuracy 0.7532). Tuning max_features upward from 0.2/0.3 to 0.5 may let trees use more interactions and improve accuracy, and a stronger RF can also improve a later soft-voting ensemble. |
| 13 | `hist_gradient_boosting` | 0.7522 | 6.9 | success | Hist gradient boosting improved when lowering learning_rate from 0.06 to 0.03 (0.74433 -> 0.74581). Trying a further lower learning_rate with more iterations may continue to improve the strongest boosting baseline, and a stronger member can improve soft voting ensembles. |
| 14 | `soft_voting_ensemble` | 0.7532 | 6.6 | success | Best current is soft voting of RF(2), ET(3), and HGB(4). HGB experiment 13 improved over experiment 4, so replacing the weaker HGB member with the stronger one may improve the ensemble. |
| 15 | `random_forest` | 0.7567 | 23.9 | success | Random forest is the strongest individual model (0.7532). Lowering max_features from 0.2/0.3 to 0.1 may decorrelate trees and improve accuracy; min_samples_leaf=1 and unlimited depth were best. |
| 16 | `random_forest` | 0.7527 | 21.1 | success | Random forest improved as max_features decreased from 0.5 to 0.1 (0.74975 -> 0.7532 -> 0.75665). Testing the catalog minimum 0.05 may further improve or reveal the best region. |
| 17 | `extra_trees` | 0.7493 | 37.6 | success | Random forest improved substantially with max_features=0.1 (experiment 15, accuracy 0.75665). Extra trees is a diverse tree ensemble and has not been tested at this promising low max_features setting; it may improve on its previous 0.75074 and later contribute to a voting ensemble. |
| 18 | `random_forest` | 0.7414 | 19.6 | success | Best individual is random_forest id15 with max_features=0.1, min_samples_leaf=1, n_estimators=1000 (val accuracy 0.75665). Explore nearby regularization by increasing min_samples_leaf to 2 to reduce possible overfitting while keeping the promising max_features=0.1. |
| 19 | `soft_voting_ensemble` | 0.7557 | 11.3 | success | Best single model is RF exp15 (0.75665). The strongest prior ensemble exp7 combined RF exp2, ET exp3, and HGB exp4 and reached 0.75567. Replacing the weaker RF exp2 with the best RF exp15 in a similar diverse ensemble may improve over both exp15 and exp7. |
| 20 | `random_forest` | 0.7557 | 27.8 | success | Best model is random_forest with max_features=0.1 (validation accuracy 0.75665). Tuning the most promising family around that setting by trying a nearby max_features=0.12. |
| 21 | `soft_voting_ensemble` | 0.7527 | 11.4 | success | Best single models are RF id15 (0.75665), HGB id13 (0.75222), and ET id3 (0.75074). The ensemble [15,3,4] with a weaker HGB member reached 0.75567, so combining the best HGB with the best RF and ET may improve. |
| 22 | `hist_gradient_boosting` | 0.7433 | 5.3 | success | Hist gradient boosting improved as learning_rate decreased (0.06->0.03->0.01), with best HGB at lr=0.01 and max_leaf_nodes=31 (0.75222). Increasing capacity to max_leaf_nodes=64 at the best low learning rate may capture more interactions and improve accuracy. |
| 23 | `hist_gradient_boosting` | 0.7493 | 4.7 | success | Histogram gradient boosting is the closest non-ensemble competitor to the best random forest (0.75222 vs 0.75665). Lowering learning_rate from 0.06 to 0.01 improved it, so I will now add mild L2 regularization to reduce overfitting while keeping the best HGB settings from experiment 13. |
| 24 | `hist_gradient_boosting` | 0.7463 | 5.0 | success | Histogram gradient boosting improved substantially when lowering learning_rate to 0.01 (experiment 13: 0.75222 vs 0.74433 default). Experiment 22 showed max_leaf_nodes 64 was worse than 31, so I will try a smaller tree complexity, max_leaf_nodes 16, to see if it further reduces overfitting and impro |
| 25 | `hist_gradient_boosting` | 0.7429 | 4.6 | success | Hist gradient boosting is the strongest non-ensemble after random forest, and its best run (exp 13) used learning_rate 0.01, max_leaf_nodes 31, min_samples_leaf 20. min_samples_leaf has not been tuned; lowering it to 10 may capture more signal and improve accuracy, and a stronger diverse model could |
| 26 | `random_forest` | 0.7532 | 19.1 | success | Best model is random_forest with max_features=0.1 and full depth (exp15, accuracy 0.75665). Exploring a depth limit around that setting may reduce overfitting and improve validation accuracy. |
| 27 | `random_forest` | 0.7567 | 8.5 | success | Best model is random_forest exp15 with max_features=0.1 (accuracy 0.75665); nearby max_features 0.12 gives 0.75567 and 0.05 gives 0.75271. Refine the peak by testing max_features=0.09. |
| 28 | `hist_gradient_boosting` | 0.7507 | 1.2 | success | Hist gradient boosting is the strongest diverse member after random forest. Its best so far used learning_rate 0.01 with max_iter 2000 (0.75222); testing learning_rate 0.02 with max_iter 2000 explores an untested region and may improve the member for later soft voting with top random forests. |
| 29 | `random_forest` | 0.7552 | 8.0 | success | Best random forest settings (max_features 0.1, unlimited depth, min_samples_leaf 1) reached 0.75665. Trying a different random seed with the same strong parameters to test variance and possibly improve. |
| 30 | `soft_voting_ensemble` | 0.7576 | 12.9 | success | Top random forest experiments 15 and 27 both reach 0.75665, and 20 reaches 0.75567. Averaging their predicted probabilities may reduce variance and improve validation accuracy beyond the current best. |
| 31 | `random_forest` | 0.7542 | 7.6 | success | Best individual models are random forests with max_features 0.09-0.12; exploring slightly lower max_features 0.08 may improve or provide another strong ensemble member. |
| 32 | `soft_voting_ensemble` | 0.7527 | 11.8 | success | Current best is soft_voting_ensemble of random forests 15, 27, 20 at accuracy 0.75764. Hist gradient boosting experiment 13 is the strongest non-RF model at 0.75222 and likely adds diverse errors; adding it to the best ensemble may improve accuracy. |
| 33 | `random_forest` | 0.7517 | 8.4 | success | Best RF is at max_features 0.1 (0.75665); 0.09 also gives 0.75665 and 0.12 gives 0.75567. Testing the untried neighboring value 0.11 to see if it improves single-model accuracy and can be used in a voting ensemble. |
| 34 | `random_forest` | 0.7591 | 7.8 | success | Best single model is random_forest with max_features around 0.09-0.12 (experiments 15/27/20). Running the strongest RF configuration with a different random seed adds diversity for a later soft_voting_ensemble and may slightly improve validation accuracy. |
| 35 | `soft_voting_ensemble` | 0.7581 | 11.7 | success | Best single model is RF exp34 (0.75911); exp15 and exp27 are strong RFs (0.75665). Soft voting of similar strong RFs previously improved over its members (exp30 [15,27,20] reached 0.75764), so try an ensemble of the best RFs [34,15,27] to reduce variance and potentially beat 0.75911. |
| 36 | `random_forest` | 0.7512 | 4.6 | success | Fallback after invalid LLM replies: Rule-based portfolio: random_forest |
| 37 | `random_forest` | 0.7502 | 8.5 | success | Best model is random_forest with max_features=0.1 (id34, accuracy 0.75911). Class_weight 'balanced' is untried for random_forest and may help with the mild class imbalance, so test it around the best RF settings. |
| 38 | `random_forest` | 0.7552 | 8.4 | success | Best single model is random_forest id34 with max_features=0.1 and unlimited depth (val acc 0.75911). Random forests vary with seed; running the same strong configuration with a new seed may find a better tree ensemble and is cheap (~8s). |
| 39 | `random_forest` | 0.7502 | 7.8 | success | Best validation accuracy so far is random_forest with max_features=0.1 (experiment 34, 0.75911). The same parameters vary with seed (0.75517-0.75911), so trying another seed may find a better model. |
| 40 | `random_forest` | 0.7547 | 7.9 | success | Best model is RF id34 with max_features 0.1, n_estimators 1000, min_samples_leaf 1, max_depth 0. Running the same strong configuration with a different random seed to exploit variance and possibly improve on 0.75911. |
| 41 | `extra_trees` | 0.7522 | 6.1 | success | Fallback after invalid LLM replies: Rule-based portfolio: extra_trees |
| 42 | `hist_gradient_boosting` | 0.7621 | 3.8 | success | Hist gradient boosting is the second-best family at 0.75222 (experiment 13) with early_stopping true, which holds out 10% of training rows internally. Disabling early stopping uses all training rows and may improve accuracy while keeping the best HGB settings. |
| 43 | `soft_voting_ensemble` | 0.7655 | 4.2 | success | Experiment 42 (hist_gradient_boosting, early_stopping=false) is the best single model at 0.76207, and experiment 34 is the best random forest at 0.75911. They are strong, different model families, so averaging their predicted probabilities may reduce variance and improve validation accuracy. |
| 44 | `soft_voting_ensemble` | 0.7601 | 6.4 | success | The best current model is soft_voting_ensemble [42,34] with validation accuracy 0.76552. Adding the best extra_trees model (experiment 41, accuracy 0.75222) introduces a different tree ensemble family and may reduce correlated errors, potentially improving the ensemble. |
| 45 | `hist_gradient_boosting` | 0.7542 | 4.0 | success | Best single model is HGB with early_stopping false (exp42, acc 0.76207). Since disabling early stopping can overfit, try adding L2 regularization 1.0 to the same HGB configuration to see if it improves validation accuracy. |
| 46 | `hist_gradient_boosting` | 0.7576 | 4.0 | success | Best single model is hist_gradient_boosting with early_stopping false (exp42, acc 0.76207). Its min_samples_leaf was 20; trying 30 may reduce overfitting and improve validation accuracy, potentially yielding a stronger ensemble member with RF exp34. |
| 47 | `soft_voting_ensemble` | 0.7640 | 4.9 | success | Best current is soft_voting [42,34] at 0.76552. HGB 42 (early_stopping=false) is the best single model at 0.76207, and HGB 46 is another strong HGB variant at 0.75764. Adding a second strong HGB member may reduce variance and improve the ensemble, whereas adding extra_trees in experiment 44 hurt. |
| 48 | `hist_gradient_boosting` | 0.7557 | 7.1 | success | Best single model is hist_gradient_boosting experiment 42 (accuracy 0.76207) with early_stopping=false and max_leaf_nodes=31. Testing one change to max_leaf_nodes=64 under early_stopping=false to see if more capacity improves; the early_stopping=true version with 64 leaves was worse, but full traini |
| 49 | `hist_gradient_boosting` | 0.7635 | 4.3 | success | Best single model is HGB exp42 with early_stopping=false and class_weight=none (val accuracy 0.76207). Class_weight='balanced' is an untested variant that may shift the model to handle the minority class better and could improve accuracy or ensemble diversity. If it improves, we can ensemble it with |
| 50 | `soft_voting_ensemble` | 0.7616 | 4.8 | success | Best single models are HGB id49 (0.76355) and RF id34 (0.75911); best ensemble id43 [42,34] reached 0.76552. Since id49 is stronger than id42, a two-member ensemble of id49 and id34 may improve on the current best. |

Parameters of each experiment:

- #1 `hist_gradient_boosting` {"learning_rate": 0.06, "max_iter": 400, "max_leaf_nodes": 31, "min_samples_leaf": 20, "l2_regularization": 0.0, "early_stopping": true, "class_weight": "none"}
- #2 `random_forest` {"n_estimators": 500, "max_depth": 0, "min_samples_leaf": 1, "max_features": 0.3, "class_weight": "none"}
- #3 `extra_trees` {"n_estimators": 500, "max_depth": 0, "min_samples_leaf": 1, "max_features": 0.3, "class_weight": "none"}
- #4 `hist_gradient_boosting` {"learning_rate": 0.03, "max_iter": 1000, "max_leaf_nodes": 31, "min_samples_leaf": 20, "l2_regularization": 0.0, "early_stopping": true, "class_weight": "none"}
- #5 `hist_gradient_boosting` {"learning_rate": 0.03, "max_iter": 1000, "max_leaf_nodes": 64, "min_samples_leaf": 20, "l2_regularization": 0.0, "early_stopping": true, "class_weight": "none"}
- #6 `random_forest` {"n_estimators": 1000, "max_depth": 0, "min_samples_leaf": 5, "max_features": 0.3, "class_weight": "none"}
- #7 `soft_voting_ensemble` {"members": [2, 3, 4]} — average of experiments [2, 3, 4]
- #8 `random_forest` {"n_estimators": 1000, "max_depth": 0, "min_samples_leaf": 1, "max_features": 0.2, "class_weight": "none"}
- #9 `soft_voting_ensemble` {"members": [2, 3, 4, 8]} — average of experiments [2, 3, 4, 8]
- #10 `mlp` {"hidden_units": 256, "hidden_layers": 2, "alpha": 0.001, "learning_rate": 0.001, "max_epochs": 200}
- #11 `logistic_regression` {"C": 1.0, "class_weight": "none"}
- #12 `random_forest` {"n_estimators": 1000, "max_depth": 0, "min_samples_leaf": 1, "max_features": 0.5, "class_weight": "none"}
- #13 `hist_gradient_boosting` {"learning_rate": 0.01, "max_iter": 2000, "max_leaf_nodes": 31, "min_samples_leaf": 20, "l2_regularization": 0.0, "early_stopping": true, "class_weight": "none"}
- #14 `soft_voting_ensemble` {"members": [2, 3, 13]} — average of experiments [2, 3, 13]
- #15 `random_forest` {"n_estimators": 1000, "max_depth": 0, "min_samples_leaf": 1, "max_features": 0.1, "class_weight": "none"}
- #16 `random_forest` {"n_estimators": 1000, "max_depth": 0, "min_samples_leaf": 1, "max_features": 0.05, "class_weight": "none"}
- #17 `extra_trees` {"n_estimators": 1000, "max_depth": 0, "min_samples_leaf": 1, "max_features": 0.1, "class_weight": "none"}
- #18 `random_forest` {"n_estimators": 1000, "max_depth": 0, "min_samples_leaf": 2, "max_features": 0.1, "class_weight": "none"}
- #19 `soft_voting_ensemble` {"members": [15, 3, 4]} — average of experiments [15, 3, 4]
- #20 `random_forest` {"n_estimators": 1000, "max_depth": 0, "min_samples_leaf": 1, "max_features": 0.12, "class_weight": "none"}
- #21 `soft_voting_ensemble` {"members": [15, 13, 3]} — average of experiments [15, 13, 3]
- #22 `hist_gradient_boosting` {"learning_rate": 0.01, "max_iter": 2000, "max_leaf_nodes": 64, "min_samples_leaf": 20, "l2_regularization": 0.0, "early_stopping": true, "class_weight": "none"}
- #23 `hist_gradient_boosting` {"learning_rate": 0.01, "max_iter": 2000, "max_leaf_nodes": 31, "min_samples_leaf": 20, "l2_regularization": 1.0, "early_stopping": true, "class_weight": "none"}
- #24 `hist_gradient_boosting` {"learning_rate": 0.01, "max_iter": 2000, "max_leaf_nodes": 16, "min_samples_leaf": 20, "l2_regularization": 0.0, "early_stopping": true, "class_weight": "none"}
- #25 `hist_gradient_boosting` {"learning_rate": 0.01, "max_iter": 2000, "max_leaf_nodes": 31, "min_samples_leaf": 10, "l2_regularization": 0.0, "early_stopping": true, "class_weight": "none"}
- #26 `random_forest` {"n_estimators": 1000, "max_depth": 16, "min_samples_leaf": 1, "max_features": 0.1, "class_weight": "none"}
- #27 `random_forest` {"n_estimators": 1000, "max_depth": 0, "min_samples_leaf": 1, "max_features": 0.09, "class_weight": "none"}
- #28 `hist_gradient_boosting` {"learning_rate": 0.02, "max_iter": 2000, "max_leaf_nodes": 31, "min_samples_leaf": 20, "l2_regularization": 0.0, "early_stopping": true, "class_weight": "none"}
- #29 `random_forest` {"n_estimators": 1000, "max_depth": 0, "min_samples_leaf": 1, "max_features": 0.1, "class_weight": "none"}
- #30 `soft_voting_ensemble` {"members": [15, 27, 20]} — average of experiments [15, 27, 20]
- #31 `random_forest` {"n_estimators": 1000, "max_depth": 0, "min_samples_leaf": 1, "max_features": 0.08, "class_weight": "none"}
- #32 `soft_voting_ensemble` {"members": [15, 27, 20, 13]} — average of experiments [15, 27, 20, 13]
- #33 `random_forest` {"n_estimators": 1000, "max_depth": 0, "min_samples_leaf": 1, "max_features": 0.11, "class_weight": "none"}
- #34 `random_forest` {"n_estimators": 1000, "max_depth": 0, "min_samples_leaf": 1, "max_features": 0.1, "class_weight": "none"}
- #35 `soft_voting_ensemble` {"members": [34, 15, 27]} — average of experiments [34, 15, 27]
- #36 `random_forest` {"n_estimators": 400, "max_depth": 0, "min_samples_leaf": 1, "max_features": 0.3, "class_weight": "none"}
- #37 `random_forest` {"n_estimators": 1000, "max_depth": 0, "min_samples_leaf": 1, "max_features": 0.1, "class_weight": "balanced"}
- #38 `random_forest` {"n_estimators": 1000, "max_depth": 0, "min_samples_leaf": 1, "max_features": 0.1, "class_weight": "none"}
- #39 `random_forest` {"n_estimators": 1000, "max_depth": 0, "min_samples_leaf": 1, "max_features": 0.1, "class_weight": "none"}
- #40 `random_forest` {"n_estimators": 1000, "max_depth": 0, "min_samples_leaf": 1, "max_features": 0.1, "class_weight": "none"}
- #41 `extra_trees` {"n_estimators": 400, "max_depth": 0, "min_samples_leaf": 1, "max_features": 0.3, "class_weight": "none"}
- #42 `hist_gradient_boosting` {"learning_rate": 0.01, "max_iter": 2000, "max_leaf_nodes": 31, "min_samples_leaf": 20, "l2_regularization": 0.0, "early_stopping": false, "class_weight": "none"}
- #43 `soft_voting_ensemble` {"members": [42, 34]} — average of experiments [42, 34]
- #44 `soft_voting_ensemble` {"members": [42, 34, 41]} — average of experiments [42, 34, 41]
- #45 `hist_gradient_boosting` {"learning_rate": 0.01, "max_iter": 2000, "max_leaf_nodes": 31, "min_samples_leaf": 20, "l2_regularization": 1.0, "early_stopping": false, "class_weight": "none"}
- #46 `hist_gradient_boosting` {"learning_rate": 0.01, "max_iter": 2000, "max_leaf_nodes": 31, "min_samples_leaf": 30, "l2_regularization": 0.0, "early_stopping": false, "class_weight": "none"}
- #47 `soft_voting_ensemble` {"members": [42, 34, 46]} — average of experiments [42, 34, 46]
- #48 `hist_gradient_boosting` {"learning_rate": 0.01, "max_iter": 2000, "max_leaf_nodes": 64, "min_samples_leaf": 20, "l2_regularization": 0.0, "early_stopping": false, "class_weight": "none"}
- #49 `hist_gradient_boosting` {"learning_rate": 0.01, "max_iter": 2000, "max_leaf_nodes": 31, "min_samples_leaf": 20, "l2_regularization": 0.0, "early_stopping": false, "class_weight": "balanced"}
- #50 `soft_voting_ensemble` {"members": [49, 34]} — average of experiments [49, 34]

## Selection and final model

- Stop: max_experiments_reached — Experiment limit reached
- Selected experiment #43 (`soft_voting_ensemble`), validation accuracy = 0.7655
- Final model refit on train + validation: True
- Final model file: `final_model.joblib`
- **Test accuracy = 0.7828** (all: accuracy 0.7828, f1_macro 0.7765, balanced_accuracy 0.7743)

## LLM usage

- Model: `DeepSeek-V4-Pro`; calls: 64; calls with unknown usage (booked at their worst-case cost): 0
- Tokens: input 424821, output 292270
- Price (RMB per million tokens): input 8.869344, output 26.608032 (verified)
- Listed price: USD 1.32 / 3.96 per million tokens; source: https://api-docs.deepseek.com/quick_start/pricing/
- **Cost: 11.544613100064 RMB** of a 20 RMB budget
