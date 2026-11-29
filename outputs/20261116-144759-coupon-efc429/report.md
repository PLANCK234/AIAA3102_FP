# Run 20261116-144759-coupon-efc429

- Mode: **formal**, planner: **llm**, elapsed: 128.4 min
- Task: tabular / binary, metric: `accuracy`
- Hardware: {"cpu_cores": 16, "gpu": true, "gpu_name": "NVIDIA GeForce RTX 5060", "gpu_memory_gb": 7.9}

## Experiments

| # | Algorithm | Validation accuracy | Runtime (s) | Status | Reason given by the planner |
|---:|---|---:|---:|---|---|
| 1 | `hist_gradient_boosting` | 0.7537 | 63.4 | success | No experiments have been run yet, so the first action should establish the strongest likely single-model baseline. Histogram gradient boosting has native categorical support, captures interactions among coupon/time/demographics, and is usually the best tabular model. A well-designed search over lear |
| 2 | `hist_gradient_boosting` | 0.7409 | 59.1 | success | Current best histGB 0.7537 has overfitting and weak slices. The proposed feature engineering is promising but drops original categoricals; I keep them and add ordinal encodings, expiration_hours, weak-slice flags, and coupon_time interaction (MI 0.059 vs coupon 0.037). Searching histGB with these fe |
| 3 | `random_forest` | 0.7512 | 115.6 | success | Exp1 histGB is best at 0.7537; Exp2's hand-crafted ordinal/interaction features lowered validation to 0.7409, so I will not reuse that feature code. The next highest-value move is a strong, diverse tree model for later soft voting. Random forest on the original features is likely to reach ~0.73-0.75 |
| 4 | `soft_voting_ensemble` | 0.7576 | 1.5 | success | The versus_best diagnostic for experiment 3 shows that averaging the predictions of experiments 1 and 3 yields validation accuracy 0.7576, beating the current best single model (0.7537), with 12.1% prediction disagreement. This is a low-risk, no-training improvement and directly follows the soft_vot |
| 5 | `mlp` | 0.7187 | 45.3 | success | Current best is soft voting of histGB and RF at 0.7576; single models plateau around 0.75 and Exp2 feature engineering hurt, so the main lever is adding a diverse model for later ensembling. Among candidates, ExtraTrees is likely too correlated with RF, logistic may be too weak, while MLP learns non |
| 6 | `extra_trees` | 0.7483 | 181.4 | success | Current best is soft_voting_ensemble of histGB (exp1) and RF (exp3) at 0.7576. MLP was weak (0.7187) and averaging it with the best lowered accuracy to 0.7419, so weak diverse models can hurt. ExtraTrees is the strongest untried model family: it should reach roughly RF-level accuracy (~0.75) while a |
| 7 | `hist_gradient_boosting` | 0.7473 | 21.4 | success | Best is soft vote of histGB exp1 and RF exp3 at 0.7576, but both under-predict class 0: exp1 recall 0.6495 vs 0.8328 for class 1, and exp3 recall 0.6279 vs 0.8449. ExtraTrees and MLP did not improve the ensemble, so diversity gains are exhausted. The strongest single model is histGB (0.7537), and ba |
| 8 | `logistic_regression` | 0.6650 | 6.3 | success | Best is soft_voting_ensemble exp1+exp3 at 0.7576. Single models plateau around 0.75, and MLP, ExtraTrees, and balanced histGB did not improve the ensemble. Logistic regression is the only untested model family and may add linear diversity to the ensemble. The other candidates re-tune existing models |
| 9 | `random_forest` | 0.7488 | 65.8 | success | Best is soft vote exp1+exp3 at 0.7576. Existing single models plateau around 0.75 and class-0 recall is weak (RF 0.6279). Balanced histGB (exp7) improved class-0 recall to 0.7009 but lost accuracy (0.7473), and averaging it with best gives 0.7562, so a 3-member vote with exp7 is unlikely to beat bes |
| 10 | `hist_gradient_boosting` | 0.7631 | 30.2 | success | Best is still soft vote exp1+exp3 at 0.7576. The proposed targeted feature coupon_visit_freq has mutual information 0.064, much higher than the strongest original column coupon (0.0365), and directly encodes the coupon-venue frequency interaction that permutation importance shows dominates. HistGrad |
| 11 | `random_forest` | 0.7567 | 76.6 | success | Exp10's coupon_visit_freq feature is the best single model (0.7631). Existing soft votes with exp4 (0.7621) and likely exp9 do not beat it. The highest expected gain is a diverse RF using the same winning feature, then a later soft vote with exp10 if errors decorrelate. RF original 0.7512 and balanc |
| 12 | `hist_gradient_boosting` | 0.7552 | 24.1 | success | Exp10's coupon_visit_freq feature is the best single model (0.7631). The runner checks show two new interactions have higher mutual information than the winning feature: coupon_visit_freq_x_expiration (0.07695) and coupon_visit_freq_x_time (0.07094), while the proposed weak-slice flags have negligib |
| 13 | `hist_gradient_boosting` | 0.7547 | 18.3 | success | Best is exp10 histGB with coupon_visit_freq/never at 0.7631. The runner check shows coupon_visit_freq_ratio has MI 0.07331, higher than coupon_visit_freq (0.064), suggesting relative preference adds signal. Exp12's time/expiration interactions overfit CV, so I use only the single strongest new featu |

Parameters of each experiment:

- #1 `hist_gradient_boosting` {"learning_rate": 0.06, "max_iter": 500, "max_leaf_nodes": 31, "min_samples_leaf": 20, "l2_regularization": 0.0, "early_stopping": true, "class_weight": "none"} seed 42 — searched 24 trials (6 pruned) in 62.9 s; chose {'learning_rate': 0.10652969374061308, 'max_leaf_nodes': 24, 'min_samples_leaf': 40, 'l2_regularization': 0.0013034020041485695}
  - search space: {"parameters": {"learning_rate": {"low": 0.02, "high": 0.2, "log": true}, "max_leaf_nodes": {"low": 8, "high": 64, "log": false}, "min_samples_leaf": {"low": 10, "high": 100, "log": false}, "l2_regularization": {"low": 0.001, "high": 10.0, "log": true}}, "trials": 30, "folds": 3, "max_minutes": 20}
  - search (train-split CV): 24 trials, 6 pruned, 62.9 s; {"cv_accuracy_of_fixed_parameters": 0.7302, "best_cv_accuracy": 0.7313, "best_cv_fold_scores": [0.73688, 0.73023, 0.7268]}; chosen {"learning_rate": 0.10652969374061308, "max_leaf_nodes": 24, "min_samples_leaf": 40, "l2_regularization": 0.0013034020041485695}
  - fit: {"train_accuracy_on_sample": 0.878, "validation_accuracy": 0.7537, "generalization_gap": 0.1243}
- #2 `hist_gradient_boosting` {"learning_rate": 0.1065, "max_iter": 800, "max_leaf_nodes": 24, "min_samples_leaf": 40, "l2_regularization": 0.0013, "early_stopping": true, "class_weight": "none"} seed 42 — searched 17 trials (13 pruned) in 57.9 s; chose {'learning_rate': 0.04865218834723861, 'max_leaf_nodes': 44, 'min_samples_leaf': 19, 'l2_regularization': 0.6744652361408652, 'class_weight': 'none'}
  - search space: {"parameters": {"learning_rate": {"low": 0.02, "high": 0.2, "log": true}, "max_leaf_nodes": {"low": 8, "high": 64, "log": false}, "min_samples_leaf": {"low": 10, "high": 100, "log": false}, "l2_regularization": {"low": 0.0005, "high": 5.0, "log": true}, "class_weight": {"choices": ["none", "balanced"]}}, "trials": 30, "folds": 3, "max_minutes": 20}
  - search (train-split CV): 17 trials, 13 pruned, 57.9 s; {"cv_accuracy_of_fixed_parameters": 0.72699, "best_cv_accuracy": 0.73167, "best_cv_fold_scores": [0.72875, 0.7306, 0.73567]}; chosen {"learning_rate": 0.04865218834723861, "max_leaf_nodes": 44, "min_samples_leaf": 19, "l2_regularization": 0.6744652361408652, "class_weight": "none"}
  - fit: {"train_accuracy_on_sample": 0.8695, "validation_accuracy": 0.7409, "generalization_gap": 0.1286}
  - versus best: {"best_experiment_id": 1, "prediction_disagreement": 0.0956, "validation_accuracy_of_average": 0.7493}
- #3 `random_forest` {"n_estimators": 400, "max_depth": 0, "min_samples_leaf": 1, "max_features": 0.3, "class_weight": "none"} seed 42 — searched 16 trials (14 pruned) in 110.6 s; chose {'max_depth': 25, 'min_samples_leaf': 2, 'max_features': 0.167237034465234, 'class_weight': 'none'}
  - search space: {"parameters": {"max_depth": {"low": 0, "high": 32, "log": false}, "min_samples_leaf": {"low": 1, "high": 50, "log": false}, "max_features": {"low": 0.1, "high": 0.8, "log": false}, "class_weight": {"choices": ["none", "balanced"]}}, "trials": 30, "folds": 3, "max_minutes": 20}
  - search (train-split CV): 16 trials, 14 pruned, 110.6 s; {"cv_accuracy_of_fixed_parameters": 0.74141, "best_cv_accuracy": 0.74165, "best_cv_fold_scores": [0.73984, 0.73503, 0.75009]}; chosen {"max_depth": 25, "min_samples_leaf": 2, "max_features": 0.167237034465234, "class_weight": "none"}
  - fit: {"train_accuracy_on_sample": 0.962, "validation_accuracy": 0.7512, "generalization_gap": 0.2108}
  - versus best: {"best_experiment_id": 1, "prediction_disagreement": 0.1207, "validation_accuracy_of_average": 0.7576}
- #4 `soft_voting_ensemble` {"members": [1, 3]} seed 42 — average of experiments [1, 3]
  - fit: {"train_accuracy_on_sample": 0.923, "validation_accuracy": 0.7576, "generalization_gap": 0.1654}
  - versus best: {"best_experiment_id": 1, "prediction_disagreement": 0.0463, "validation_accuracy_of_average": 0.7557}
- #5 `mlp` {"hidden_units": 128, "hidden_layers": 2, "alpha": 0.0001, "learning_rate": 0.001, "max_epochs": 100} seed 42 — searched 9 trials (11 pruned) in 44.6 s; chose {'hidden_units': 45, 'hidden_layers': 1, 'alpha': 9.030268830961623e-06, 'learning_rate': 0.009165807417749104}
  - search space: {"parameters": {"hidden_units": {"low": 32, "high": 256, "log": false}, "hidden_layers": {"low": 1, "high": 3, "log": false}, "alpha": {"low": 1e-06, "high": 1.0, "log": true}, "learning_rate": {"low": 0.0001, "high": 0.01, "log": true}}, "trials": 20, "folds": 3, "max_minutes": 20}
  - search (train-split CV): 9 trials, 11 pruned, 44.6 s; {"cv_accuracy_of_fixed_parameters": 0.71332, "best_cv_accuracy": 0.71578, "best_cv_fold_scores": [0.71988, 0.70916, 0.7183]}; chosen {"hidden_units": 45, "hidden_layers": 1, "alpha": 9.030268830961623e-06, "learning_rate": 0.009165807417749104}
  - fit: {"train_accuracy_on_sample": 0.845, "validation_accuracy": 0.7187, "generalization_gap": 0.1263}
  - versus best: {"best_experiment_id": 4, "prediction_disagreement": 0.1522, "validation_accuracy_of_average": 0.7419}
- #6 `extra_trees` {"n_estimators": 400, "max_depth": 0, "min_samples_leaf": 1, "max_features": 0.3, "class_weight": "none"} seed 42 — searched 22 trials (8 pruned) in 175.5 s; chose {'max_depth': 17, 'min_samples_leaf': 2, 'max_features': 0.18209526068141219, 'class_weight': 'none'}
  - search space: {"parameters": {"max_depth": {"low": 0, "high": 32, "log": false}, "min_samples_leaf": {"low": 1, "high": 50, "log": false}, "max_features": {"low": 0.1, "high": 0.8, "log": false}, "class_weight": {"choices": ["none", "balanced"]}}, "trials": 30, "folds": 3, "max_minutes": 20}
  - search (train-split CV): 22 trials, 8 pruned, 175.5 s; {"cv_accuracy_of_fixed_parameters": 0.73229, "best_cv_accuracy": 0.74239, "best_cv_fold_scores": [0.73984, 0.73614, 0.7512]}; chosen {"max_depth": 17, "min_samples_leaf": 2, "max_features": 0.18209526068141219, "class_weight": "none"}
  - fit: {"train_accuracy_on_sample": 0.978, "validation_accuracy": 0.7483, "generalization_gap": 0.2297}
  - versus best: {"best_experiment_id": 4, "prediction_disagreement": 0.0764, "validation_accuracy_of_average": 0.7507}
- #7 `hist_gradient_boosting` {"learning_rate": 0.06, "max_iter": 800, "max_leaf_nodes": 31, "min_samples_leaf": 40, "l2_regularization": 0.0, "early_stopping": true, "class_weight": "balanced"} seed 42 — searched 14 trials (16 pruned) in 20.9 s; chose {'learning_rate': 0.06106013349764769, 'max_leaf_nodes': 40, 'min_samples_leaf': 37, 'l2_regularization': 0.004650710619165515}
  - search space: {"parameters": {"learning_rate": {"low": 0.02, "high": 0.2, "log": true}, "max_leaf_nodes": {"low": 8, "high": 64, "log": false}, "min_samples_leaf": {"low": 20, "high": 200, "log": false}, "l2_regularization": {"low": 0.001, "high": 20.0, "log": true}}, "trials": 30, "folds": 3, "max_minutes": 20}
  - search (train-split CV): 14 trials, 16 pruned, 20.9 s; {"cv_accuracy_of_fixed_parameters": 0.72441, "best_cv_accuracy": 0.72822, "best_cv_fold_scores": [0.73947, 0.72616, 0.71904]}; chosen {"learning_rate": 0.06106013349764769, "max_leaf_nodes": 40, "min_samples_leaf": 37, "l2_regularization": 0.004650710619165515}
  - fit: {"train_accuracy_on_sample": 0.864, "validation_accuracy": 0.7473, "generalization_gap": 0.1167}
  - versus best: {"best_experiment_id": 4, "prediction_disagreement": 0.0803, "validation_accuracy_of_average": 0.7562}
- #8 `logistic_regression` {"C": 1.0, "class_weight": "none"} seed 42 — searched 14 trials (16 pruned) in 6.2 s; chose {'C': 0.05767210213530601, 'class_weight': 'none'}
  - search space: {"parameters": {"C": {"low": 0.001, "high": 100.0, "log": true}, "class_weight": {"choices": ["none", "balanced"]}}, "trials": 30, "folds": 3, "max_minutes": 10}
  - search (train-split CV): 14 trials, 16 pruned, 6.2 s; {"cv_accuracy_of_fixed_parameters": 0.67044, "best_cv_accuracy": 0.67328, "best_cv_fold_scores": [0.68293, 0.66075, 0.67616]}; chosen {"C": 0.05767210213530601, "class_weight": "none"}
  - fit: {"train_accuracy_on_sample": 0.6815, "validation_accuracy": 0.665, "generalization_gap": 0.0165}
  - versus best: {"best_experiment_id": 4, "prediction_disagreement": 0.2158, "validation_accuracy_of_average": 0.7345}
- #9 `random_forest` {"n_estimators": 400, "max_depth": 16, "min_samples_leaf": 10, "max_features": 0.3, "class_weight": "balanced"} seed 42 — searched 9 trials (11 pruned) in 61.1 s; chose {'max_depth': 22, 'min_samples_leaf': 2, 'max_features': 0.3538991670715419}
  - search space: {"parameters": {"max_depth": {"low": 8, "high": 32, "log": false}, "min_samples_leaf": {"low": 1, "high": 50, "log": false}, "max_features": {"low": 0.1, "high": 0.5, "log": false}}, "trials": 20, "folds": 3, "max_minutes": 15}
  - search (train-split CV): 9 trials, 11 pruned, 61.1 s; {"cv_accuracy_of_fixed_parameters": 0.71751, "best_cv_accuracy": 0.73562, "best_cv_fold_scores": [0.73688, 0.72912, 0.74085]}; chosen {"max_depth": 22, "min_samples_leaf": 2, "max_features": 0.3538991670715419}
  - fit: {"train_accuracy_on_sample": 0.976, "validation_accuracy": 0.7488, "generalization_gap": 0.2272}
  - versus best: {"best_experiment_id": 4, "prediction_disagreement": 0.0867, "validation_accuracy_of_average": 0.7532}
- #10 `hist_gradient_boosting` {"learning_rate": 0.1065, "max_iter": 500, "max_leaf_nodes": 24, "min_samples_leaf": 40, "l2_regularization": 0.0013, "early_stopping": true, "class_weight": "none"} seed 42 — searched 18 trials (12 pruned) in 29.5 s; chose {'learning_rate': 0.06262296750467167, 'max_leaf_nodes': 57, 'min_samples_leaf': 32, 'l2_regularization': 0.6012480646480428}
  - search space: {"parameters": {"learning_rate": {"low": 0.02, "high": 0.2, "log": true}, "max_leaf_nodes": {"low": 8, "high": 64, "log": false}, "min_samples_leaf": {"low": 10, "high": 100, "log": false}, "l2_regularization": {"low": 0.001, "high": 10.0, "log": true}}, "trials": 30, "folds": 3, "max_minutes": 20}
  - search (train-split CV): 18 trials, 12 pruned, 29.5 s; {"cv_accuracy_of_fixed_parameters": 0.73475, "best_cv_accuracy": 0.74424, "best_cv_fold_scores": [0.74612, 0.74242, 0.74418]}; chosen {"learning_rate": 0.06262296750467167, "max_leaf_nodes": 57, "min_samples_leaf": 32, "l2_regularization": 0.6012480646480428}
  - fit: {"train_accuracy_on_sample": 0.882, "validation_accuracy": 0.7631, "generalization_gap": 0.1189}
  - versus best: {"best_experiment_id": 4, "prediction_disagreement": 0.0911, "validation_accuracy_of_average": 0.7621}
- #11 `random_forest` {"n_estimators": 400, "max_depth": 25, "min_samples_leaf": 2, "max_features": 0.167, "class_weight": "none"} seed 42 — searched 13 trials (7 pruned) in 71.7 s; chose {'max_depth': 31, 'min_samples_leaf': 1, 'max_features': 0.27978009902657597, 'class_weight': 'balanced'}
  - search space: {"parameters": {"max_depth": {"low": 8, "high": 32, "log": false}, "min_samples_leaf": {"low": 1, "high": 20, "log": false}, "max_features": {"low": 0.1, "high": 0.5, "log": false}, "class_weight": {"choices": ["none", "balanced"]}}, "trials": 20, "folds": 3, "max_minutes": 15}
  - search (train-split CV): 13 trials, 7 pruned, 71.7 s; {"cv_accuracy_of_fixed_parameters": 0.7451, "best_cv_accuracy": 0.74609, "best_cv_fold_scores": [0.74834, 0.73873, 0.7512]}; chosen {"max_depth": 31, "min_samples_leaf": 1, "max_features": 0.27978009902657597, "class_weight": "balanced"}
  - fit: {"train_accuracy_on_sample": 0.992, "validation_accuracy": 0.7567, "generalization_gap": 0.2353}
  - versus best: {"best_experiment_id": 10, "prediction_disagreement": 0.1256, "validation_accuracy_of_average": 0.7626}
- #12 `hist_gradient_boosting` {"learning_rate": 0.0626, "max_iter": 500, "max_leaf_nodes": 57, "min_samples_leaf": 32, "l2_regularization": 0.601, "early_stopping": true, "class_weight": "none"} seed 42 — searched 14 trials (6 pruned) in 23.5 s; chose {'learning_rate': 0.0514870433906587, 'max_leaf_nodes': 55, 'min_samples_leaf': 22, 'l2_regularization': 0.3889531169641681}
  - search space: {"parameters": {"learning_rate": {"low": 0.03, "high": 0.12, "log": true}, "max_leaf_nodes": {"low": 31, "high": 64, "log": false}, "min_samples_leaf": {"low": 20, "high": 100, "log": false}, "l2_regularization": {"low": 0.1, "high": 10.0, "log": true}}, "trials": 20, "folds": 3, "max_minutes": 15}
  - search (train-split CV): 14 trials, 6 pruned, 23.5 s; {"cv_accuracy_of_fixed_parameters": 0.7456, "best_cv_accuracy": 0.74966, "best_cv_fold_scores": [0.75277, 0.74464, 0.75157]}; chosen {"learning_rate": 0.0514870433906587, "max_leaf_nodes": 55, "min_samples_leaf": 22, "l2_regularization": 0.3889531169641681}
  - fit: {"train_accuracy_on_sample": 0.8625, "validation_accuracy": 0.7552, "generalization_gap": 0.1073}
  - versus best: {"best_experiment_id": 10, "prediction_disagreement": 0.0867, "validation_accuracy_of_average": 0.7606}
- #13 `hist_gradient_boosting` {"learning_rate": 0.0626, "max_iter": 500, "max_leaf_nodes": 57, "min_samples_leaf": 32, "l2_regularization": 0.601, "early_stopping": true, "class_weight": "none"} seed 42 — searched 13 trials (7 pruned) in 17.8 s; chose {'learning_rate': 0.07418626174736248, 'max_leaf_nodes': 42, 'min_samples_leaf': 33, 'l2_regularization': 1.471659592270834}
  - search space: {"parameters": {"learning_rate": {"low": 0.03, "high": 0.12, "log": true}, "max_leaf_nodes": {"low": 31, "high": 64, "log": false}, "min_samples_leaf": {"low": 20, "high": 100, "log": false}, "l2_regularization": {"low": 0.1, "high": 10.0, "log": true}}, "trials": 20, "folds": 3, "max_minutes": 15}
  - search (train-split CV): 13 trials, 7 pruned, 17.8 s; {"cv_accuracy_of_fixed_parameters": 0.73981, "best_cv_accuracy": 0.74498, "best_cv_fold_scores": [0.74871, 0.73947, 0.74677]}; chosen {"learning_rate": 0.07418626174736248, "max_leaf_nodes": 42, "min_samples_leaf": 33, "l2_regularization": 1.471659592270834}
  - fit: {"train_accuracy_on_sample": 0.862, "validation_accuracy": 0.7547, "generalization_gap": 0.1073}
  - versus best: {"best_experiment_id": 10, "prediction_disagreement": 0.0734, "validation_accuracy_of_average": 0.7606}

Feature code of experiment #2:

```python
def transform(df):
    df = df.copy()
    age_map = {'below21': 18, '21': 21, '26': 26, '31': 31, '36': 36, '41': 41, '46': 46, '50plus': 55}
    income_map = {'Less than $12500': 10000, '$12500 - $24999': 18750, '$25000 - $37499': 31250, '$37500 - $49999': 43750, '$50000 - $62499': 56250, '$62500 - $74999': 68750, '$75000 - $87499': 81250, '$87500 - $99999': 93750, '$100000 or More': 110000}
    freq_map = {'never': 0, 'less1': 0.5, '1~3': 2, '4~8': 6, 'gt8': 10}
    time_map = {'7AM': 7, '10AM': 10, '2PM': 14, '6PM': 18, '10PM': 22}
    df['age_ord'] = df['age'].map(age_map).astype(float)
    df['income_ord'] = df['income'].map(income_map).astype(float)
    df['time_hour'] = df['time'].map(time_map).astype(float)
    for col in ['Bar', 'CoffeeHouse', 'CarryAway', 'RestaurantLessThan20', 'Restaurant20To50']:
        df[col + '_ord'] = df[col].map(freq_map).astype(float)
    df['expiration_hours'] = df['expiration'].map({'1d': 24, '2h': 2}).astype(float)
    df['is_retired'] = (df['occupation'] == 'Retired').astype(int)
    df['is_student'] = (df['occupation'] == 'Student').astype(int)
    df['is_high_income'] = df['income'].isin(['$87500 - $99999', '$100000 or More']).astype(int)
    df['is_rest20_50'] = (df['coupon'] == 'Restaurant(20-50)').astype(int)
    df['coupon_time'] = df['coupon'] + '_' + df['time']
    df = df.drop(columns=['toCoupon_GEQ5min'])
    return df
```

Feature code of experiment #10:

```python
def transform(df):
    df = df.copy()
    freq_map = {'never': 0, 'less1': 0.5, '1~3': 2, '4~8': 6, 'gt8': 10}
    freq_cols = ['Bar', 'CoffeeHouse', 'CarryAway', 'RestaurantLessThan20', 'Restaurant20To50']
    for col in freq_cols:
        df[col + '_ord'] = df[col].map(freq_map).astype(float).fillna(-1)
    conds = [
        df['coupon'] == 'Bar',
        df['coupon'] == 'Coffee House',
        df['coupon'] == 'Carry out & Take away',
        df['coupon'] == 'Restaurant(<20)',
        df['coupon'] == 'Restaurant(20-50)',
    ]
    choices = [
        df['Bar_ord'],
        df['CoffeeHouse_ord'],
        df['CarryAway_ord'],
        df['RestaurantLessThan20_ord'],
        df['Restaurant20To50_ord'],
    ]
    df['coupon_visit_freq'] = np.select(conds, choices, default=-1)
    df['coupon_visit_never'] = (df['coupon_visit_freq'] == 0).astype(int)
    df = df.drop(columns=[col + '_ord' for col in freq_cols])
    return df
```

Feature code of experiment #11:

```python
def transform(df):
    df = df.copy()
    freq_map = {'never': 0, 'less1': 0.5, '1~3': 2, '4~8': 6, 'gt8': 10}
    freq_cols = ['Bar', 'CoffeeHouse', 'CarryAway', 'RestaurantLessThan20', 'Restaurant20To50']
    for col in freq_cols:
        df[col + '_ord'] = df[col].map(freq_map).astype(float).fillna(-1)
    conds = [
        df['coupon'] == 'Bar',
        df['coupon'] == 'Coffee House',
        df['coupon'] == 'Carry out & Take away',
        df['coupon'] == 'Restaurant(<20)',
        df['coupon'] == 'Restaurant(20-50)',
    ]
    choices = [
        df['Bar_ord'],
        df['CoffeeHouse_ord'],
        df['CarryAway_ord'],
        df['RestaurantLessThan20_ord'],
        df['Restaurant20To50_ord'],
    ]
    df['coupon_visit_freq'] = np.select(conds, choices, default=-1)
    df['coupon_visit_never'] = (df['coupon_visit_freq'] == 0).astype(int)
    df = df.drop(columns=[col + '_ord' for col in freq_cols])
    return df
```

Feature code of experiment #12:

```python
def transform(df):
    df = df.copy()
    freq_map = {'never': 0, 'less1': 0.5, '1~3': 2, '4~8': 6, 'gt8': 10}
    freq_cols = ['Bar', 'CoffeeHouse', 'CarryAway', 'RestaurantLessThan20', 'Restaurant20To50']
    for col in freq_cols:
        df[col + '_ord'] = df[col].map(freq_map).astype(float).fillna(-1)
    conds = [
        df['coupon'] == 'Bar',
        df['coupon'] == 'Coffee House',
        df['coupon'] == 'Carry out & Take away',
        df['coupon'] == 'Restaurant(<20)',
        df['coupon'] == 'Restaurant(20-50)',
    ]
    choices = [
        df['Bar_ord'],
        df['CoffeeHouse_ord'],
        df['CarryAway_ord'],
        df['RestaurantLessThan20_ord'],
        df['Restaurant20To50_ord'],
    ]
    df['coupon_visit_freq'] = np.select(conds, choices, default=-1)
    df['coupon_visit_never'] = (df['coupon_visit_freq'] == 0).astype(int)
    df['expiration_hours'] = df['expiration'].map({'1d': 24, '2h': 2}).astype(float)
    df['time_hour'] = df['time'].map({'7AM': 7, '10AM': 10, '2PM': 14, '6PM': 18, '10PM': 22}).astype(float)
    df['coupon_visit_freq_x_expiration'] = df['coupon_visit_freq'] * df['expiration_hours']
    df['coupon_visit_freq_x_time'] = df['coupon_visit_freq'] * df['time_hour']
    df = df.drop(columns=[col + '_ord' for col in freq_cols])
    return df
```

Feature code of experiment #13:

```python
def transform(df):
    df = df.copy()
    freq_map = {'never': 0, 'less1': 0.5, '1~3': 2, '4~8': 6, 'gt8': 10}
    freq_cols = ['Bar', 'CoffeeHouse', 'CarryAway', 'RestaurantLessThan20', 'Restaurant20To50']
    for col in freq_cols:
        df[col + '_ord'] = df[col].map(freq_map).astype(float).fillna(-1)
    conds = [
        df['coupon'] == 'Bar',
        df['coupon'] == 'Coffee House',
        df['coupon'] == 'Carry out & Take away',
        df['coupon'] == 'Restaurant(<20)',
        df['coupon'] == 'Restaurant(20-50)',
    ]
    choices = [
        df['Bar_ord'],
        df['CoffeeHouse_ord'],
        df['CarryAway_ord'],
        df['RestaurantLessThan20_ord'],
        df['Restaurant20To50_ord'],
    ]
    df['coupon_visit_freq'] = np.select(conds, choices, default=-1)
    df['coupon_visit_never'] = (df['coupon_visit_freq'] == 0).astype(int)
    other_sum = df['Bar_ord'] + df['CoffeeHouse_ord'] + df['CarryAway_ord'] + df['RestaurantLessThan20_ord'] + df['Restaurant20To50_ord'] - df['coupon_visit_freq']
    df['other_visit_freq_mean'] = other_sum / 4.0
    df['coupon_visit_freq_ratio'] = df['coupon_visit_freq'] / (df['other_visit_freq_mean'] + 2.0)
    df = df.drop(columns=[col + '_ord' for col in freq_cols] + ['other_visit_freq_mean'])
    return df
```

## Agent research notes

### Before experiment 1

Review 1 — bottleneck: Unknown yet; likely non-linear interactions among coupon, time, and demographics, so a strong tree/boosting baseline is needed before diagnosing representation or regularization issues.

No experiments yet. The data is tabular with 8,117 training rows, 21 features, slight class imbalance (56.8% positive), and accuracy as the metric. Most features are categorical, several are ordinal-like (age, income, visit frequency), one column is constant (toCoupon_GEQ5min), and direction_same/opp are complementary. Missingness is tiny. The main uncertainty is whether the signal is additive or interaction-heavy. Tree/boosting models with native categorical support are the strongest first test; a regularized linear model with ordinal encodings can serve as a fast, diverse baseline and later ensemble member. First experiments should use well-designed searches rather than single hand-picked settings.

Review 2 — bottleneck: Unknown yet; likely non-linear interactions among coupon, time, and demographics, so a strong tree/boosting baseline is needed before diagnosing representation or regularization issues.

No experiments yet. The data is tabular with 8,117 training rows, 21 features, slight class imbalance (56.8% positive), and accuracy as the metric. Most features are categorical, several are ordinal-like (age, income, visit frequency), one column is constant (toCoupon_GEQ5min), and direction_same/opp are complementary. Missingness is tiny. The main uncertainty is whether the signal is additive or interaction-heavy. Tree/boosting models with native categorical support are the strongest first test; a regularized linear model with ordinal encodings can serve as a fast, diverse baseline and later ensemble member. First experiments should use well-designed searches rather than single hand-picked settings.

Decision: No experiments have been run yet, so the first action should establish the strongest likely single-model baseline. Histogram gradient boosting has native categorical support, captures interactions among coupon/time/demographics, and is usually the best tabular model. A well-designed search over learning_rate, max_leaf_nodes, min_samples_leaf, and l2_regularization should find a strong setting while staying well within the 240-minute budget. The ordinal logistic regression candidate is a useful later diversity baseline but is unlikely to match boosting initially.

### Before experiment 2

Review 1 — bottleneck: Moderate overfitting plus representation: ordinal variables (age/income/frequency/time) are treated as unordered categories, and weak-slice interactions are not explicit.

One histGB run: val accuracy 0.7537, train sample 0.878 (gap 0.124). Class 0 recall 0.649 vs class 1 0.833, so the model overpredicts the majority class. Coupon, CoffeeHouse, time, expiration, occupation, income dominate; weakest slices are Retired, high income, Restaurant(20-50), age 36, Student. CV 0.731 vs val 0.754 suggests validation may be slightly optimistic. Main opportunity: better ordinal/interaction representation and a diverse second model for ensembling.

Review 2 — bottleneck: Moderate overfitting plus representation: ordinal variables (age/income/frequency/time) are treated as unordered categories, and weak-slice interactions are not explicit.

One histGB run: val accuracy 0.7537, train sample 0.878 (gap 0.124). Class 0 recall 0.649 vs class 1 0.833, so the model overpredicts the majority class. Coupon, CoffeeHouse, time, expiration, occupation, income dominate; weakest slices are Retired, high income, Restaurant(20-50), age 36, Student. CV 0.731 vs val 0.754 suggests validation may be slightly optimistic. Main opportunity: better ordinal/interaction representation and a diverse second model for ensembling.

Decision: Current best histGB 0.7537 has overfitting and weak slices. The proposed feature engineering is promising but drops original categoricals; I keep them and add ordinal encodings, expiration_hours, weak-slice flags, and coupon_time interaction (MI 0.059 vs coupon 0.037). Searching histGB with these features directly targets the best model and known errors; extra_trees/MLP are diversity plays for later ensembling, lower immediate expected gain.

### Before experiment 3

Review 1 — bottleneck: Moderate overfitting and weak class-0 recall; feature engineering is not the main lever.

Exp1 histGB remains best at 0.7537. Exp2's ordinal/interaction features lowered validation to 0.7409 despite similar CV, so that feature engineering did not transfer and likely added noise. The train-vs-validation gap (~0.124) and class-0 recall (0.649 vs 0.833 for class 1) indicate overfitting and weak minority-class recall. Permutation importance shows coupon, time, occupation, income, and CoffeeHouse matter. The main opportunity is model diversity for soft voting, not more hand-crafted features.

Review 2 — bottleneck: Moderate overfitting and weak class-0 recall; feature engineering is not the main lever.

Exp1 histGB remains best at 0.7537. Exp2's ordinal/interaction features lowered validation to 0.7409 despite similar CV, so that feature engineering did not transfer and likely added noise. The train-vs-validation gap (~0.124) and class-0 recall (0.649 vs 0.833 for class 1) indicate overfitting and weak minority-class recall. Permutation importance shows coupon, time, occupation, income, and CoffeeHouse matter. The main opportunity is model diversity for soft voting, not more hand-crafted features.

Decision: Exp1 histGB is best at 0.7537; Exp2's hand-crafted ordinal/interaction features lowered validation to 0.7409, so I will not reuse that feature code. The next highest-value move is a strong, diverse tree model for later soft voting. Random forest on the original features is likely to reach ~0.73-0.75 and can disagree with boosting in useful ways. A 30-trial search over max_depth, min_samples_leaf, max_features, and class_weight is well within the remaining time and should find a solid RF setting.

### Before experiment 4

Review 1 — bottleneck: Single-model overfitting and correlated errors; the largest available gain is from diverse model averaging rather than more feature engineering or tuning.

Best single models plateau around 0.75: histGB 0.7537 and RF 0.7512, both overfit (gaps 0.124/0.211) and have weak class-0 recall (0.65/0.63). Exp2's hand-crafted ordinal/interaction features hurt (0.7409), so further feature engineering is unlikely to help. Key evidence: averaging exp1+exp3 gives 0.7576 with 12.1% disagreement, so model diversity is the main lever. Permutation importance and weak slices point to coupon/time/occupation/income interactions, but trees already capture much of this.

Review 2 — bottleneck: Single-model overfitting and correlated errors; the largest available gain is from diverse model averaging rather than more feature engineering or tuning.

Best single models plateau around 0.75: histGB 0.7537 and RF 0.7512, both overfit (gaps 0.124/0.211) and have weak class-0 recall (0.65/0.63). Exp2's hand-crafted ordinal/interaction features hurt (0.7409), so further feature engineering is unlikely to help. Key evidence: averaging exp1+exp3 gives 0.7576 with 12.1% disagreement, so model diversity is the main lever. Permutation importance and weak slices point to coupon/time/occupation/income interactions, but trees already capture much of this.

Decision: The versus_best diagnostic for experiment 3 shows that averaging the predictions of experiments 1 and 3 yields validation accuracy 0.7576, beating the current best single model (0.7537), with 12.1% prediction disagreement. This is a low-risk, no-training improvement and directly follows the soft_voting_ensemble guidance.

### Before experiment 5

Review 1 — bottleneck: Single-model overfitting and correlated errors; largest available gain is from diverse model averaging.

Best is soft voting exp1+exp3 at 0.7576; single models plateau around 0.75. Exp2's ordinal/interaction features lowered validation to 0.7409, so feature engineering is not the main lever. RF and histGB disagree 12.1% and averaging improves, indicating diversity is valuable. Both overfit (gaps 0.12-0.21) and class 0 recall ~0.65 vs class 1 ~0.84. Search CV gains are tiny/noisy. Next experiments should add diverse model families for ensembling, not more feature engineering or tuning of the same models.

Review 2 — bottleneck: Single-model overfitting and correlated errors; largest available gain is from diverse model averaging.

Best is soft voting exp1+exp3 at 0.7576; single models plateau around 0.75. Exp2's ordinal/interaction features lowered validation to 0.7409, so feature engineering is not the main lever. RF and histGB disagree 12.1% and averaging improves, indicating diversity is valuable. Both overfit (gaps 0.12-0.21) and class 0 recall ~0.65 vs class 1 ~0.84. Search CV gains are tiny/noisy. Next experiments should add diverse model families for ensembling, not more feature engineering or tuning of the same models.

Decision: Current best is soft voting of histGB and RF at 0.7576; single models plateau around 0.75 and Exp2 feature engineering hurt, so the main lever is adding a diverse model for later ensembling. Among candidates, ExtraTrees is likely too correlated with RF, logistic may be too weak, while MLP learns non-linear boundaries differently from trees and should be strong enough to lift a 3-member soft vote. Search over hidden_units, hidden_layers, alpha, and learning_rate; original features only.

### Before experiment 6

Review 1 — bottleneck: Single-model overfitting and correlated errors, with weak class-0 recall; diversity averaging is the largest available gain.

Best is soft vote of histGB exp1 and RF exp3 at 0.7576. Single models plateau around 0.75; MLP is weak (0.7187) and averaging it with the best lowers to 0.7419. Exp2 feature engineering hurt, so original features are preferred. Both tree models overfit (gaps 0.12-0.21) and class 0 recall is weak (0.63-0.65 vs 0.84 for class 1). Coupon, time, expiration, occupation, income and CoffeeHouse dominate importance. Diversity averaging helps: RF and histGB disagree 12.1% and their average improved accuracy. The main remaining levers are adding a diverse tree model for ensembling and trying balanced/regularized boosting to reduce class-0 errors.

Review 2 — bottleneck: Single-model overfitting and correlated errors, with weak class-0 recall; diversity averaging is the largest available gain.

Best is soft vote of histGB exp1 and RF exp3 at 0.7576. Single models plateau around 0.75; MLP is weak (0.7187) and averaging it with the best lowers to 0.7419. Exp2 feature engineering hurt, so original features are preferred. Both tree models overfit (gaps 0.12-0.21) and class 0 recall is weak (0.63-0.65 vs 0.84 for class 1). Coupon, time, expiration, occupation, income and CoffeeHouse dominate importance. Diversity averaging helps: RF and histGB disagree 12.1% and their average improved accuracy. The main remaining levers are adding a diverse tree model for ensembling and trying balanced/regularized boosting to reduce class-0 errors.

Decision: Current best is soft_voting_ensemble of histGB (exp1) and RF (exp3) at 0.7576. MLP was weak (0.7187) and averaging it with the best lowered accuracy to 0.7419, so weak diverse models can hurt. ExtraTrees is the strongest untried model family: it should reach roughly RF-level accuracy (~0.75) while adding tree diversity beyond RF/histGB, and a later 3-member soft vote may improve on 0.7576. A search over max_depth, min_samples_leaf, max_features, and class_weight is cheap (~2 min) and uses original features only, since exp2's feature engineering hurt.

### Before experiment 7

Review 1 — bottleneck: Class-0 under-recall caused by overfitting and default class weighting; current model diversity gains are exhausted.

Best is soft vote of histGB exp1 and RF exp3 at 0.7576. Single models plateau around 0.75 and overfit: train-validation gaps 0.12-0.23. The clearest accuracy lever is class-0 under-recall: recall 0.63-0.65 vs 0.84 for class 1, and predicted class-0 counts are below true class-0 counts. Exp2's feature engineering hurt, so original features are preferred. ExtraTrees and MLP did not improve the ensemble, so further gains likely come from shifting class-0 predictions via balanced class weights and stronger regularization, then re-checking versus_best for ensembling.

Review 2 — bottleneck: Class-0 under-recall caused by overfitting and default class weighting; current model diversity gains are exhausted.

Best is soft vote of histGB exp1 and RF exp3 at 0.7576. Single models plateau around 0.75 and overfit: train-validation gaps 0.12-0.23. The clearest accuracy lever is class-0 under-recall: recall 0.63-0.65 vs 0.84 for class 1, and predicted class-0 counts are below true class-0 counts. Exp2's feature engineering hurt, so original features are preferred. ExtraTrees and MLP did not improve the ensemble, so further gains likely come from shifting class-0 predictions via balanced class weights and stronger regularization, then re-checking versus_best for ensembling.

Decision: Best is soft vote of histGB exp1 and RF exp3 at 0.7576, but both under-predict class 0: exp1 recall 0.6495 vs 0.8328 for class 1, and exp3 recall 0.6279 vs 0.8449. ExtraTrees and MLP did not improve the ensemble, so diversity gains are exhausted. The strongest single model is histGB (0.7537), and balanced class weights with stronger regularization directly target the class-0 under-recall while the search tunes regularization to avoid overcorrecting. This is more promising than balanced RF because histGB is stronger and less overfit, and more promising than logistic regression, which is likely too weak.

### Before experiment 8

Review 1 — bottleneck: Single-model overfitting and weak class0 recall; tree-model diversity gains are exhausted.

Best is soft vote of exp1+exp3 at 0.7576. Single models plateau around 0.75; MLP, ExtraTrees, and balanced histGB did not improve the ensemble. Exp2 feature engineering hurt, so avoid new features. Class0 recall remains weak (0.63-0.65 vs 0.84), but balanced histGB improved recall at cost of accuracy. CV gains are tiny and noisy. Main remaining levers: test the untested linear family for diversity, and reduce overfitting in the strongest single models with stronger regularization.

Review 2 — bottleneck: Single-model overfitting and weak class0 recall; tree-model diversity gains are exhausted.

Best is soft vote of exp1+exp3 at 0.7576. Single models plateau around 0.75; MLP, ExtraTrees, and balanced histGB did not improve the ensemble. Exp2 feature engineering hurt, so avoid new features. Class0 recall remains weak (0.63-0.65 vs 0.84), but balanced histGB improved recall at cost of accuracy. CV gains are tiny and noisy. Main remaining levers: test the untested linear family for diversity, and reduce overfitting in the strongest single models with stronger regularization.

Decision: Best is soft_voting_ensemble exp1+exp3 at 0.7576. Single models plateau around 0.75, and MLP, ExtraTrees, and balanced histGB did not improve the ensemble. Logistic regression is the only untested model family and may add linear diversity to the ensemble. The other candidates re-tune existing models in regions already explored: exp1 search favored very low l2_regularization, and exp3 search favored min_samples_leaf 1-6, so stronger regularization or higher min_samples_leaf is unlikely to help. Logistic is cheap and, if it reaches ~0.73-0.74 with decorrelated errors, a later soft vote may improve; if not, it costs little. Using original features because exp2 feature engineering hurt.

### Before experiment 9

Review 1 — bottleneck: Class-0 under-recall from overfitting/default weighting; current ensemble diversity gains are exhausted.

Best is soft vote of histGB exp1 and RF exp3 at 0.7576. Single models plateau around 0.75; MLP and logistic are too weak, and ExtraTrees/balanced histGB did not improve the ensemble. Tree models overfit (gaps 0.12-0.21) and class 0 recall is weak (0.63-0.65 vs 0.84 for class 1). Balanced histGB improved class 0 recall to 0.70 but lost too much class 1 accuracy. Exp2 feature engineering hurt, so original features are preferred. Remaining plausible levers: a balanced RF may improve class 0 recall while retaining class 1 better than histGB, and a cheap 3-member ensemble test with exp7 is worth checking.

Review 2 — bottleneck: Class-0 under-recall from overfitting/default weighting; current ensemble diversity gains are exhausted.

Best is soft vote of histGB exp1 and RF exp3 at 0.7576. Single models plateau around 0.75; MLP and logistic are too weak, and ExtraTrees/balanced histGB did not improve the ensemble. Tree models overfit (gaps 0.12-0.21) and class 0 recall is weak (0.63-0.65 vs 0.84 for class 1). Balanced histGB improved class 0 recall to 0.70 but lost too much class 1 accuracy. Exp2 feature engineering hurt, so original features are preferred. Remaining plausible levers: a balanced RF may improve class 0 recall while retaining class 1 better than histGB, and a cheap 3-member ensemble test with exp7 is worth checking.

Decision: Best is soft vote exp1+exp3 at 0.7576. Existing single models plateau around 0.75 and class-0 recall is weak (RF 0.6279). Balanced histGB (exp7) improved class-0 recall to 0.7009 but lost accuracy (0.7473), and averaging it with best gives 0.7562, so a 3-member vote with exp7 is unlikely to beat best. Feature engineering hurt in exp2 and new feature MI is low. A tuned balanced random forest is the most plausible remaining lever: RF has the lowest class-0 recall, so balanced weighting may gain more class-0 correct than it loses class-1, and a search over regularization can avoid overcorrecting.

### Before experiment 10

Review 1 — bottleneck: Missing explicit coupon-venue frequency interaction; single-model overfitting and exhausted ensemble diversity.

Best remains soft vote exp1+exp3 at 0.7576. Single models plateau around 0.75 and overfit (gaps 0.12-0.23). Balanced class weights improved class-0 recall but lowered accuracy, and exp2's broad feature engineering hurt. Permutation importance shows coupon and CoffeeHouse dominate, so the untested targeted interaction 'how often the driver visits the coupon's venue type' is the most promising remaining representation lever. Ensemble additions beyond exp1+exp3 have not beaten the best.

Review 2 — bottleneck: Missing explicit coupon-venue frequency interaction; single-model overfitting and exhausted ensemble diversity.

Best remains soft vote exp1+exp3 at 0.7576. Single models plateau around 0.75 and overfit (gaps 0.12-0.23). Balanced class weights improved class-0 recall but lowered accuracy, and exp2's broad feature engineering hurt. Permutation importance shows coupon and CoffeeHouse dominate, so the untested targeted interaction 'how often the driver visits the coupon's venue type' is the most promising remaining representation lever. Ensemble additions beyond exp1+exp3 have not beaten the best.

Decision: Best is still soft vote exp1+exp3 at 0.7576. The proposed targeted feature coupon_visit_freq has mutual information 0.064, much higher than the strongest original column coupon (0.0365), and directly encodes the coupon-venue frequency interaction that permutation importance shows dominates. HistGradientBoosting is the strongest single model and less overfit than RF, so testing this feature with a histGB search is the most promising remaining lever. The soft vote exp1+exp3+exp7 candidate is unlikely to beat best because its versus_best average was only 0.7562.

### Before experiment 11

Review 1 — bottleneck: Class-0 under-recall and lack of a diverse second model using the winning feature; single-model accuracy is plateauing.

Exp10's targeted coupon_visit_freq feature is the best single model (0.7631), improving over original histGB and the soft vote. The new feature is top importance (coupon_visit_never 0.055, coupon_visit_freq 0.035). Remaining errors concentrate in class 0 (recall 0.648 vs 0.850) and weak slices: Retired, CarryAway less1, age 36/41, Bar less1, Restaurant(20-50). Generalization gap is moderate (0.119). Averaging exp10 with exp4 gave 0.7621, below exp10, so existing ensemble members do not help. The main opportunity is a diverse strong model using the same winning feature representation, especially one with better class-0 recall, then soft-vote with exp10. Further weak-slice flags are plausible but exp2's flags had no effect.

Review 2 — bottleneck: Class-0 under-recall and lack of a diverse second model using the winning feature; single-model accuracy is plateauing.

Exp10's targeted coupon_visit_freq feature is the best single model (0.7631), improving over original histGB and the soft vote. The new feature is top importance (coupon_visit_never 0.055, coupon_visit_freq 0.035). Remaining errors concentrate in class 0 (recall 0.648 vs 0.850) and weak slices: Retired, CarryAway less1, age 36/41, Bar less1, Restaurant(20-50). Generalization gap is moderate (0.119). Averaging exp10 with exp4 gave 0.7621, below exp10, so existing ensemble members do not help. The main opportunity is a diverse strong model using the same winning feature representation, especially one with better class-0 recall, then soft-vote with exp10. Further weak-slice flags are plausible but exp2's flags had no effect.

Decision: Exp10's coupon_visit_freq feature is the best single model (0.7631). Existing soft votes with exp4 (0.7621) and likely exp9 do not beat it. The highest expected gain is a diverse RF using the same winning feature, then a later soft vote with exp10 if errors decorrelate. RF original 0.7512 and balanced RF 0.7488, so the feature may lift it; weak-slice flags have low MI and exp2 flags failed, so skip them.

### Before experiment 12

Review 1 — bottleneck: Class-0 under-recall and weak-slice errors; missing interactions between coupon_visit_freq and expiration/time/demographic slices; single-model plateau.

Exp10 (histGB + coupon_visit_freq/never) is best at 0.7631. Exp11 RF with the same features reaches 0.7567 and averaging with exp10 gives 0.7626, so RF is not diverse enough to help. Class-0 recall remains 0.648 vs 0.850, and weak slices are Retired, CarryAway less1, age 36/41, Bar less1, Restaurant(20-50). Exp2 broad feature engineering failed, but exp10's targeted coupon-venue frequency succeeded. Main remaining levers: class weighting, targeted interactions with expiration/time and weak-slice flags, and a diverse tree model for possible soft voting.

Review 2 — bottleneck: Class-0 under-recall and weak-slice errors; missing interactions between coupon_visit_freq and expiration/time/demographic slices; single-model plateau.

Exp10 (histGB + coupon_visit_freq/never) is best at 0.7631. Exp11 RF with the same features reaches 0.7567 and averaging with exp10 gives 0.7626, so RF is not diverse enough to help. Class-0 recall remains 0.648 vs 0.850, and weak slices are Retired, CarryAway less1, age 36/41, Bar less1, Restaurant(20-50). Exp2 broad feature engineering failed, but exp10's targeted coupon-venue frequency succeeded. Main remaining levers: class weighting, targeted interactions with expiration/time and weak-slice flags, and a diverse tree model for possible soft voting.

Decision: Exp10's coupon_visit_freq feature is the best single model (0.7631). The runner checks show two new interactions have higher mutual information than the winning feature: coupon_visit_freq_x_expiration (0.07695) and coupon_visit_freq_x_time (0.07094), while the proposed weak-slice flags have negligible MI and are dropped to avoid overfitting. Balanced class weighting previously hurt histGB accuracy (exp7 0.7473 vs exp1 0.7537), and ExtraTrees/RF with the same feature did not decorrelate enough to beat exp10 (exp11 average 0.7626). Therefore the highest expected gain is a histGB search using the winning feature plus only the two strong interactions.

### Before experiment 13

Review 1 — bottleneck: Single-model plateau around 0.763; class-0 under-recall; CV overfitting of new interactions.

Best is exp10 histGB with coupon_visit_freq/never at 0.7631. Exp12 added expiration/time interactions: CV rose to 0.7497 but validation fell to 0.7552, so CV gains are not reliable. RF/ExtraTrees with the same feature are not diverse enough: exp10+exp11 average 0.7626, exp10+exp12 0.7606. Class 0 recall remains 0.648 vs 0.850; weak slices include Retired, CarryAway less1, age 36/41, Bar less1, Restaurant(20-50). Broad feature engineering and weak-slice flags failed. Remaining levers: relative visit frequency vs other venues, a diverse model for soft voting, and focused regularization.

Review 2 — bottleneck: Single-model plateau around 0.763; class-0 under-recall; CV overfitting of new interactions.

Best is exp10 histGB with coupon_visit_freq/never at 0.7631. Exp12 added expiration/time interactions: CV rose to 0.7497 but validation fell to 0.7552, so CV gains are not reliable. RF/ExtraTrees with the same feature are not diverse enough: exp10+exp11 average 0.7626, exp10+exp12 0.7606. Class 0 recall remains 0.648 vs 0.850; weak slices include Retired, CarryAway less1, age 36/41, Bar less1, Restaurant(20-50). Broad feature engineering and weak-slice flags failed. Remaining levers: relative visit frequency vs other venues, a diverse model for soft voting, and focused regularization.

Decision: Best is exp10 histGB with coupon_visit_freq/never at 0.7631. The runner check shows coupon_visit_freq_ratio has MI 0.07331, higher than coupon_visit_freq (0.064), suggesting relative preference adds signal. Exp12's time/expiration interactions overfit CV, so I use only the single strongest new feature and fix the candidate's denominator to avoid missing values and exclude the coupon venue from the 'other' mean. HistGB search with regularization around exp10's winning parameters is the most promising next step.


## Selection and final model

- Stop: llm_budget_exhausted — LLM budget/call limit: Next LLM call could cost up to 1.5669 RMB but only 1.1255 RMB remain; keeping the best validated model
- Selected experiment #10 (`hist_gradient_boosting`), validation accuracy = 0.7631
- Final model refit on train + validation: True
- Final model file: `final_model.joblib`
- **Test accuracy = 0.7718** (all: accuracy 0.7718, f1_macro 0.7646, balanced_accuracy 0.7622)

## LLM usage

- Model: `DeepSeek-V4-Pro`; calls: 43; calls with unknown usage (booked at their worst-case cost): 2
- Tokens: input 835961, output 430700
- Price (RMB per million tokens): input 8.869344, output 26.608032 (verified)
- Listed price: USD 1.32 / 3.96 per million tokens; source: https://api-docs.deepseek.com/quick_start/pricing/
- **Cost: 18.874505061984 RMB** of a 20 RMB budget
