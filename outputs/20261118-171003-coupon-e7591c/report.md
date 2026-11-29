# Run 20261118-171003-coupon-e7591c

- Mode: **formal**, planner: **llm**, elapsed: 94.8 min
- Task: tabular / binary, metric: `accuracy`
- Hardware: {"cpu_cores": 16, "gpu": true, "gpu_name": "NVIDIA GeForce RTX 5060", "gpu_memory_gb": 7.9}

## Experiments

| # | Algorithm | Validation accuracy | Runtime (s) | Status | Reason given by the planner |
|---:|---|---:|---:|---|---|
| 1 | `hist_gradient_boosting` | 0.7517 | 42.2 | success | No experiments yet. Histogram gradient boosting is usually the strongest single tabular model and has native categorical support, so it is the best first baseline. A search over learning_rate, tree complexity, min_samples_leaf, and l2_regularization should find a strong setting without excessive run |
| 2 | `hist_gradient_boosting` | 0.7463 | 89.7 | success | The current HGB is the best single model at 0.7517 but overfits (train 0.8875 vs val 0.7517) and relies heavily on coupon. The reviewed feature code adds ordered frequency encodings and explicit coupon-context interactions; runner checks show the interaction columns have higher training mutual infor |
| 3 | `extra_trees` | 0.7542 | 153.2 | success | Best HGB is 0.7517 and the second HGB with engineered interactions is within noise (0.7463); averaging them gives no gain (0.7502). The next highest-value step is a diverse model family for later soft-voting. Extra Trees is a robust bagged-tree model likely to disagree with HGB and provide ensemble  |
| 4 | `random_forest` | 0.7522 | 199.9 | success | Current best ET 0.7542 and HGB 0.7517 are within noise; their soft-voting average 0.7576 is only +0.0034 over best, not significant. Need another strong, diverse member. Random forest with ordinal encodings and coupon-context interactions is a robust bagged-tree model likely near best and adds diver |
| 5 | `extra_trees` | 0.7424 | 61.9 | success | Best ET overfits heavily (train 0.987 vs val 0.754, gap 0.233). Previous ET search chose min_samples_leaf 2 and depth 50, likely overfit. A search restricted to stronger regularization (min_samples_leaf 5-50, depth 10-50, max_features 0.05-0.5) directly targets the largest gap and has lower risk tha |
| 6 | `extra_trees` | 0.7547 | 620.7 | success | Best ET 0.7542 overfits but is best; reviews suggest refining ET around the max_features lower bound. I improve that candidate with a targeted row-wise feature coupon_venue_freq that maps each coupon to the ordinal frequency of its corresponding venue (e.g., Coffee House -> CoffeeHouse_ord). This di |
| 7 | `extra_trees` | 0.7635 | 619.4 | success | Current best is extra_trees exp6 at 0.75468, but all top models are within one standard error (0.0095), so no ensemble is justified. The remaining highest-value move is to improve the best single model. The proposed ET candidate keeps the strong exp6 configuration and adds ordered encodings plus the |

Parameters of each experiment:

- #1 `hist_gradient_boosting` {"learning_rate": 0.06, "max_iter": 400, "max_leaf_nodes": 31, "min_samples_leaf": 20, "l2_regularization": 0.0, "early_stopping": true, "class_weight": "none"} seed 42 — searched 9 trials (21 pruned) in 41.4 s; chose {'learning_rate': 0.10502105436744279, 'max_leaf_nodes': 92, 'min_samples_leaf': 6, 'l2_regularization': 19.398197043239886}
  - search space: {"parameters": {"learning_rate": {"low": 0.01, "high": 0.5, "log": true}, "max_leaf_nodes": {"low": 4, "high": 128, "log": false}, "min_samples_leaf": {"low": 2, "high": 200, "log": false}, "l2_regularization": {"low": 0.0, "high": 20.0, "log": false}}, "trials": 30, "folds": 3, "max_minutes": 15}
  - search (train-split CV): 9 trials, 21 pruned, 41.4 s; {"cv_accuracy_of_fixed_parameters": 0.72724, "best_cv_accuracy": 0.7334, "best_cv_fold_scores": [0.73466, 0.72616, 0.73937]}; chosen {"learning_rate": 0.10502105436744279, "max_leaf_nodes": 92, "min_samples_leaf": 6, "l2_regularization": 19.398197043239886}
  - fit: {"train_accuracy_on_sample": 0.8875, "validation_accuracy": 0.7517, "generalization_gap": 0.1358}
- #2 `hist_gradient_boosting` {"learning_rate": 0.105, "max_iter": 600, "max_leaf_nodes": 92, "min_samples_leaf": 6, "l2_regularization": 19.4, "early_stopping": true, "class_weight": "none"} seed 42 — searched 15 trials (15 pruned) in 86.8 s; chose {'learning_rate': 0.04029695576831731, 'max_leaf_nodes': 75, 'min_samples_leaf': 46, 'l2_regularization': 5.824582803960839}
  - search space: {"parameters": {"learning_rate": {"low": 0.02, "high": 0.2, "log": true}, "max_leaf_nodes": {"low": 16, "high": 128, "log": false}, "min_samples_leaf": {"low": 5, "high": 100, "log": false}, "l2_regularization": {"low": 0.0, "high": 20.0, "log": false}}, "trials": 30, "folds": 3, "max_minutes": 15}
  - search (train-split CV): 15 trials, 15 pruned, 86.8 s; {"cv_accuracy_of_fixed_parameters": 0.73057, "best_cv_accuracy": 0.73106, "best_cv_fold_scores": [0.73725, 0.72616, 0.72976]}; chosen {"learning_rate": 0.04029695576831731, "max_leaf_nodes": 75, "min_samples_leaf": 46, "l2_regularization": 5.824582803960839}
  - fit: {"train_accuracy_on_sample": 0.9145, "validation_accuracy": 0.7463, "generalization_gap": 0.1682}
  - versus best: {"best_experiment_id": 1, "prediction_disagreement": 0.1128, "validation_accuracy_of_average": 0.7502}
- #3 `extra_trees` {"n_estimators": 400, "max_depth": 0, "min_samples_leaf": 1, "max_features": 0.3, "class_weight": "none"} seed 42 — searched 22 trials (8 pruned) in 148.7 s; chose {'n_estimators': 469, 'max_depth': 50, 'min_samples_leaf': 2, 'max_features': 0.13427352292700004}
  - search space: {"parameters": {"n_estimators": {"low": 100, "high": 800, "log": false}, "max_depth": {"low": 0, "high": 64, "log": false}, "min_samples_leaf": {"low": 1, "high": 50, "log": false}, "max_features": {"low": 0.1, "high": 1.0, "log": false}}, "trials": 30, "folds": 3, "max_minutes": 10}
  - search (train-split CV): 22 trials, 8 pruned, 148.7 s; {"cv_accuracy_of_fixed_parameters": 0.73229, "best_cv_accuracy": 0.74264, "best_cv_fold_scores": [0.74095, 0.73725, 0.74972]}; chosen {"n_estimators": 469, "max_depth": 50, "min_samples_leaf": 2, "max_features": 0.13427352292700004}
  - fit: {"train_accuracy_on_sample": 0.987, "validation_accuracy": 0.7542, "generalization_gap": 0.2328}
  - versus best: {"best_experiment_id": 1, "prediction_disagreement": 0.1138, "validation_accuracy_of_average": 0.7576}
- #4 `random_forest` {"n_estimators": 400, "max_depth": 0, "min_samples_leaf": 1, "max_features": 0.3, "class_weight": "none"} seed 42 — searched 11 trials (9 pruned) in 189.1 s; chose {'n_estimators': 434, 'max_depth': 25, 'min_samples_leaf': 3, 'max_features': 0.720163433261058}
  - search space: {"parameters": {"n_estimators": {"low": 100, "high": 800, "log": false}, "max_depth": {"low": 0, "high": 64, "log": false}, "min_samples_leaf": {"low": 1, "high": 50, "log": false}, "max_features": {"low": 0.05, "high": 1.0, "log": false}}, "trials": 20, "folds": 3, "max_minutes": 10}
  - search (train-split CV): 11 trials, 9 pruned, 189.1 s; {"cv_accuracy_of_fixed_parameters": 0.73968, "best_cv_accuracy": 0.74289, "best_cv_fold_scores": [0.74242, 0.73466, 0.75157]}; chosen {"n_estimators": 434, "max_depth": 25, "min_samples_leaf": 3, "max_features": 0.720163433261058}
  - fit: {"train_accuracy_on_sample": 0.9375, "validation_accuracy": 0.7522, "generalization_gap": 0.1853}
  - versus best: {"best_experiment_id": 3, "prediction_disagreement": 0.0749, "validation_accuracy_of_average": 0.7542}
- #5 `extra_trees` {"n_estimators": 400, "max_depth": 30, "min_samples_leaf": 10, "max_features": 0.2, "class_weight": "none"} seed 42 — searched 9 trials (11 pruned) in 59.1 s; chose {'n_estimators': 205, 'max_depth': 26, 'min_samples_leaf': 5, 'max_features': 0.3914917488487614}
  - search space: {"parameters": {"n_estimators": {"low": 200, "high": 800, "log": false}, "max_depth": {"low": 10, "high": 50, "log": false}, "min_samples_leaf": {"low": 5, "high": 50, "log": false}, "max_features": {"low": 0.05, "high": 0.5, "log": false}}, "trials": 20, "folds": 3, "max_minutes": 10}
  - search (train-split CV): 9 trials, 11 pruned, 59.1 s; {"cv_accuracy_of_fixed_parameters": 0.72576, "best_cv_accuracy": 0.73192, "best_cv_fold_scores": [0.73245, 0.72469, 0.73863]}; chosen {"n_estimators": 205, "max_depth": 26, "min_samples_leaf": 5, "max_features": 0.3914917488487614}
  - fit: {"train_accuracy_on_sample": 0.9285, "validation_accuracy": 0.7424, "generalization_gap": 0.1861}
  - versus best: {"best_experiment_id": 3, "prediction_disagreement": 0.069, "validation_accuracy_of_average": 0.7512}
- #6 `extra_trees` {"n_estimators": 469, "max_depth": 50, "min_samples_leaf": 2, "max_features": 0.134, "class_weight": "none"} seed 42 — searched 16 trials (6 pruned) in 606.2 s; chose {'n_estimators': 582, 'max_depth': 53, 'min_samples_leaf': 3, 'max_features': 0.10824582803960839}
  - search space: {"parameters": {"n_estimators": {"low": 400, "high": 1000, "log": false}, "max_depth": {"low": 40, "high": 64, "log": false}, "min_samples_leaf": {"low": 1, "high": 5, "log": false}, "max_features": {"low": 0.05, "high": 0.25, "log": false}}, "trials": 30, "folds": 3, "max_minutes": 10}
  - search (train-split CV): 16 trials, 6 pruned, 606.2 s; {"cv_accuracy_of_fixed_parameters": 0.74547, "best_cv_accuracy": 0.74831, "best_cv_fold_scores": [0.74575, 0.73984, 0.75933]}; chosen {"n_estimators": 582, "max_depth": 53, "min_samples_leaf": 3, "max_features": 0.10824582803960839}
  - fit: {"train_accuracy_on_sample": 0.96, "validation_accuracy": 0.7547, "generalization_gap": 0.2053}
  - versus best: {"best_experiment_id": 3, "prediction_disagreement": 0.0458, "validation_accuracy_of_average": 0.7527}
- #7 `extra_trees` {"n_estimators": 582, "max_depth": 53, "min_samples_leaf": 3, "max_features": 0.108, "class_weight": "none"} seed 42 — searched 20 trials (10 pruned) in 615.7 s; chose {'n_estimators': 423, 'max_depth': 55, 'min_samples_leaf': 2, 'max_features': 0.07357969900253944}
  - search space: {"parameters": {"n_estimators": {"low": 400, "high": 1000, "log": false}, "max_depth": {"low": 40, "high": 64, "log": false}, "min_samples_leaf": {"low": 1, "high": 5, "log": false}, "max_features": {"low": 0.05, "high": 0.25, "log": false}}, "trials": 30, "folds": 3, "max_minutes": 20}
  - search (train-split CV): 20 trials, 10 pruned, 615.7 s; {"cv_accuracy_of_fixed_parameters": 0.74954, "best_cv_accuracy": 0.75028, "best_cv_fold_scores": [0.74834, 0.74649, 0.75601]}; chosen {"n_estimators": 423, "max_depth": 55, "min_samples_leaf": 2, "max_features": 0.07357969900253944}
  - fit: {"train_accuracy_on_sample": 0.984, "validation_accuracy": 0.7635, "generalization_gap": 0.2205}
  - versus best: {"best_experiment_id": 6, "prediction_disagreement": 0.0433, "validation_accuracy_of_average": 0.7586}

Feature code of experiment #2:

```python
def transform(df):
    df = df.copy()
    freq_cols = ['Bar', 'CoffeeHouse', 'CarryAway', 'RestaurantLessThan20', 'Restaurant20To50']
    freq_map = {'never': 0, 'less1': 1, '1~3': 2, '4~8': 3, 'gt8': 4}
    for c in freq_cols:
        df[c + '_ord'] = df[c].map(freq_map).fillna(-1)
    df['coupon_time'] = df['coupon'].astype(str) + '_' + df['time'].astype(str)
    df['coupon_expiration'] = df['coupon'].astype(str) + '_' + df['expiration'].astype(str)
    df['coupon_CoffeeHouse'] = df['coupon'].astype(str) + '_' + df['CoffeeHouse'].astype(str)
    df['coupon_Bar'] = df['coupon'].astype(str) + '_' + df['Bar'].astype(str)
    df['coupon_income'] = df['coupon'].astype(str) + '_' + df['income'].astype(str)
    df = df.drop(columns=['toCoupon_GEQ5min', 'direction_opp'])
    return df
```

Feature code of experiment #4:

```python
def transform(df):
    df = df.copy()
    freq_cols = ['Bar', 'CoffeeHouse', 'CarryAway', 'RestaurantLessThan20', 'Restaurant20To50']
    freq_map = {'never': 0, 'less1': 1, '1~3': 2, '4~8': 3, 'gt8': 4}
    for c in freq_cols:
        df[c + '_ord'] = df[c].map(freq_map).fillna(-1)
    time_map = {'7AM': 7, '10AM': 10, '2PM': 14, '6PM': 18, '10PM': 22}
    df['time_hour'] = df['time'].map(time_map).fillna(-1)
    age_map = {'below21': 20, '21': 21, '26': 26, '31': 31, '36': 36, '41': 41, '46': 46, '50plus': 55}
    df['age_num'] = df['age'].map(age_map).fillna(-1)
    income_map = {'Less than $12500': 0, '$12500 - $24999': 1, '$25000 - $37499': 2, '$37500 - $49999': 3, '$50000 - $62499': 4, '$62500 - $74999': 5, '$75000 - $87499': 6, '$87500 - $99999': 7, '$100000 or More': 8}
    df['income_num'] = df['income'].map(income_map).fillna(-1)
    df['coupon_time'] = df['coupon'].astype(str) + '_' + df['time'].astype(str)
    df['coupon_expiration'] = df['coupon'].astype(str) + '_' + df['expiration'].astype(str)
    df['coupon_CoffeeHouse'] = df['coupon'].astype(str) + '_' + df['CoffeeHouse'].astype(str)
    df['coupon_Bar'] = df['coupon'].astype(str) + '_' + df['Bar'].astype(str)
    df['coupon_income'] = df['coupon'].astype(str) + '_' + df['income'].astype(str)
    df = df.drop(columns=['toCoupon_GEQ5min', 'direction_opp'])
    return df
```

Feature code of experiment #6:

```python
def transform(df):
    df = df.copy()
    freq_cols = ['Bar', 'CoffeeHouse', 'CarryAway', 'RestaurantLessThan20', 'Restaurant20To50']
    freq_map = {'never': 0, 'less1': 1, '1~3': 2, '4~8': 3, 'gt8': 4}
    for c in freq_cols:
        df[c + '_ord'] = df[c].map(freq_map).fillna(-1)
    conditions = [
        df['coupon'] == 'Bar',
        df['coupon'] == 'Coffee House',
        df['coupon'] == 'Carry out & Take away',
        df['coupon'] == 'Restaurant(<20)',
        df['coupon'] == 'Restaurant(20-50)'
    ]
    choices = [df['Bar_ord'], df['CoffeeHouse_ord'], df['CarryAway_ord'], df['RestaurantLessThan20_ord'], df['Restaurant20To50_ord']]
    df['coupon_venue_freq'] = np.select(conditions, choices, default=-1)
    df = df.drop(columns=['toCoupon_GEQ5min', 'direction_opp'])
    return df
```

Feature code of experiment #7:

```python
def transform(df):
    df = df.copy()
    freq_cols = ['Bar', 'CoffeeHouse', 'CarryAway', 'RestaurantLessThan20', 'Restaurant20To50']
    freq_map = {'never': 0, 'less1': 1, '1~3': 2, '4~8': 3, 'gt8': 4}
    for c in freq_cols:
        df[c + '_ord'] = df[c].map(freq_map).fillna(-1)
    time_map = {'7AM': 7, '10AM': 10, '2PM': 14, '6PM': 18, '10PM': 22}
    df['time_hour'] = df['time'].map(time_map).fillna(-1)
    age_map = {'below21': 20, '21': 21, '26': 26, '31': 31, '36': 36, '41': 41, '46': 46, '50plus': 55}
    df['age_num'] = df['age'].map(age_map).fillna(-1)
    income_map = {'Less than $12500': 0, '$12500 - $24999': 1, '$25000 - $37499': 2, '$37500 - $49999': 3, '$50000 - $62499': 4, '$62500 - $74999': 5, '$75000 - $87499': 6, '$87500 - $99999': 7, '$100000 or More': 8}
    df['income_num'] = df['income'].map(income_map).fillna(-1)
    conditions = [
        df['coupon'] == 'Bar',
        df['coupon'] == 'Coffee House',
        df['coupon'] == 'Carry out & Take away',
        df['coupon'] == 'Restaurant(<20)',
        df['coupon'] == 'Restaurant(20-50)'
    ]
    choices = [df['Bar_ord'], df['CoffeeHouse_ord'], df['CarryAway_ord'], df['RestaurantLessThan20_ord'], df['Restaurant20To50_ord']]
    df['coupon_venue_freq'] = np.select(conditions, choices, default=-1)
    df['is_retired'] = (df['occupation'] == 'Retired').astype(int)
    df['is_high_income'] = (df['income_num'] >= 7).astype(int)
    df['is_age36'] = (df['age'] == '36').astype(int)
    df['is_10PM'] = (df['time'] == '10PM').astype(int)
    df['coupon_rest20_50'] = (df['coupon'] == 'Restaurant(20-50)').astype(int)
    df['coupon_venue_freq_time'] = df['coupon_venue_freq'] * df['time_hour']
    df = df.drop(columns=['toCoupon_GEQ5min', 'direction_opp'])
    return df
```

## Agent research notes

### Before experiment 1

Review 1 — bottleneck: No evidence yet; likely non-linear interactions among coupon, time, and user context, so model capacity/representation is the initial bottleneck.

No experiments yet. Data: 8117 train rows, 21 columns (14 categorical, 7 numeric), mild class imbalance (56.8% majority), accuracy metric, validation SE 0.0096. One numeric column is constant. Need first establish a strong non-linear baseline and a diverse second model for later ensemble. Histogram gradient boosting with native categorical support is the best first candidate; tune learning rate and tree complexity. Random forest gives a different bagged tree model. Logistic regression is a fast linear sanity check and potential ensemble member if it is not far behind. Differences below about 0.01 are noise.

Review 2 — bottleneck: No evidence yet; likely non-linear interactions among coupon, time, and user context, so model capacity/representation is the initial bottleneck.

No experiments yet. Data: 8117 train rows, 21 columns (14 categorical, 7 numeric), mild class imbalance (56.8% majority), accuracy metric, validation SE 0.0096. One numeric column is constant. Need first establish a strong non-linear baseline and a diverse second model for later ensemble. Histogram gradient boosting with native categorical support is the best first candidate; tune learning rate and tree complexity. Random forest gives a different bagged tree model. Logistic regression is a fast linear sanity check and potential ensemble member if it is not far behind. Differences below about 0.01 are noise.

Decision: No experiments yet. Histogram gradient boosting is usually the strongest single tabular model and has native categorical support, so it is the best first baseline. A search over learning_rate, tree complexity, min_samples_leaf, and l2_regularization should find a strong setting without excessive runtime (30 trials x 3 folds capped at 15 minutes). Random forest and logistic regression are useful later for diversity/ensembling, but the first experiment should establish the strongest single model.

### Before experiment 2

Review 1 — bottleneck: Representation/interactions and model diversity; the current single model overfits and relies heavily on coupon.

Single HGB is strong (0.7517) but overfits (train 0.8875 vs val 0.7517). Permutation importance shows coupon dominates, with CoffeeHouse/time/expiration/occupation/Bar/income next; weak slices include Retired, Restaurant(20-50), CarryAway less1, and high income. This suggests explicit coupon-context interactions and ordered frequency encodings may help, and a second diverse model is needed for later ensembling. Differences below about 0.01 are noise.

Review 2 — bottleneck: Representation/interactions and model diversity; the current single model overfits and relies heavily on coupon.

Single HGB is strong (0.7517) but overfits (train 0.8875 vs val 0.7517). Permutation importance shows coupon dominates, with CoffeeHouse/time/expiration/occupation/Bar/income next; weak slices include Retired, Restaurant(20-50), CarryAway less1, and high income. This suggests explicit coupon-context interactions and ordered frequency encodings may help, and a second diverse model is needed for later ensembling. Differences below about 0.01 are noise.

Decision: The current HGB is the best single model at 0.7517 but overfits (train 0.8875 vs val 0.7517) and relies heavily on coupon. The reviewed feature code adds ordered frequency encodings and explicit coupon-context interactions; runner checks show the interaction columns have higher training mutual information than the original coupon column (e.g. coupon_CoffeeHouse 0.060, coupon_time 0.059 vs coupon 0.037), suggesting useful domain structure. Re-tuning HGB with these features and stronger regularization is the highest expected immediate gain among the candidates. Random forest and MLP are better saved for later diversity/ensembling once the strongest single model is improved.

### Before experiment 3

Review 1 — bottleneck: Model diversity and overfitting; no single HGB variant improved, so need strong diverse members for ensembling.

Best HGB 0.7517; second HGB with engineered interactions 0.7463 is within noise (SE 0.0096), and averaging them 0.7502 gives no gain. Both overfit (train ~0.89-0.91 vs val ~0.75). Permutation importance shows coupon/time/context dominate; weak slices Restaurant(20-50), Retired, high income. Single HGB tuning/feature interactions appear exhausted; next value is diverse model families for a soft-voting ensemble. Class 0 recall 0.65 vs class 1 0.83, but accuracy metric means balanced weighting likely not helpful.

Review 2 — bottleneck: Model diversity and overfitting; no single HGB variant improved, so need strong diverse members for ensembling.

Best HGB 0.7517; second HGB with engineered interactions 0.7463 is within noise (SE 0.0096), and averaging them 0.7502 gives no gain. Both overfit (train ~0.89-0.91 vs val ~0.75). Permutation importance shows coupon/time/context dominate; weak slices Restaurant(20-50), Retired, high income. Single HGB tuning/feature interactions appear exhausted; next value is diverse model families for a soft-voting ensemble. Class 0 recall 0.65 vs class 1 0.83, but accuracy metric means balanced weighting likely not helpful.

Decision: Best HGB is 0.7517 and the second HGB with engineered interactions is within noise (0.7463); averaging them gives no gain (0.7502). The next highest-value step is a diverse model family for later soft-voting. Extra Trees is a robust bagged-tree model likely to disagree with HGB and provide ensemble diversity. Search over tree complexity and regularization within catalog ranges, fixing the max_depth search to low/high as required.

### Before experiment 4

Review 1 — bottleneck: Overfitting and lack of diverse strong models; current single-model differences and ensemble gain are within noise.

Best ET 0.7542 vs HGB 0.7517 is within noise (SE 0.0096). ET overfits heavily (train 0.987 vs val 0.754). HGB feature engineering did not improve. ET+HGB average 0.7576 is only +0.0034 over best, not significant. Weak slices: Restaurant(20-50), Retired, high income, age 36, 10PM; class 0 recall 0.65 vs class 1 0.83. Coupon/time/expiration dominate. Need stronger/diverse models and regularization before ensembling.

Review 2 — bottleneck: Overfitting and lack of diverse strong models; current single-model differences and ensemble gain are within noise.

Best ET 0.7542 vs HGB 0.7517 is within noise (SE 0.0096). ET overfits heavily (train 0.987 vs val 0.754). HGB feature engineering did not improve. ET+HGB average 0.7576 is only +0.0034 over best, not significant. Weak slices: Restaurant(20-50), Retired, high income, age 36, 10PM; class 0 recall 0.65 vs class 1 0.83. Coupon/time/expiration dominate. Need stronger/diverse models and regularization before ensembling.

Decision: Current best ET 0.7542 and HGB 0.7517 are within noise; their soft-voting average 0.7576 is only +0.0034 over best, not significant. Need another strong, diverse member. Random forest with ordinal encodings and coupon-context interactions is a robust bagged-tree model likely near best and adds diversity for later ensembling; the feature code passed runner checks and interaction columns have high training MI. MLP is riskier and may be too weak, so RF is the safer high-value next step.

### Before experiment 5

Review 1 — bottleneck: Overfitting and weak minority-class recall; current model differences and ensemble gains are within noise.

All top models are within noise (SE 0.0096): ET 0.7542, RF 0.7522, HGB 0.7517. ET+HGB average 0.7576 is only +0.0034 over best, not significant. ET overfits heavily (train 0.987 vs val 0.754), and class 0 recall is weak (~0.65 vs 0.83). Weak slices recur: Restaurant(20-50), Retired, high income, age 36, 10PM. Feature interactions did not clearly help HGB/RF. Main opportunities: stronger regularization for ET, improving minority-class recall, and adding a genuinely different model for later ensembling.

Review 2 — bottleneck: Overfitting and weak minority-class recall; current model differences and ensemble gains are within noise.

All top models are within noise (SE 0.0096): ET 0.7542, RF 0.7522, HGB 0.7517. ET+HGB average 0.7576 is only +0.0034 over best, not significant. ET overfits heavily (train 0.987 vs val 0.754), and class 0 recall is weak (~0.65 vs 0.83). Weak slices recur: Restaurant(20-50), Retired, high income, age 36, 10PM. Feature interactions did not clearly help HGB/RF. Main opportunities: stronger regularization for ET, improving minority-class recall, and adding a genuinely different model for later ensembling.

Decision: Best ET overfits heavily (train 0.987 vs val 0.754, gap 0.233). Previous ET search chose min_samples_leaf 2 and depth 50, likely overfit. A search restricted to stronger regularization (min_samples_leaf 5-50, depth 10-50, max_features 0.05-0.5) directly targets the largest gap and has lower risk than MLP; balanced HGB likely hurts accuracy. If this improves the best single model, it also improves any later ensemble.

### Before experiment 6

Review 1 — bottleneck: Validation plateau around 0.75; no model/ensemble gain above noise. Best ET may benefit from further variance reduction; HGB may benefit from lower learning rate with more iterations.

Best ET 0.7542, RF 0.7522, HGB 0.7517 are within noise (SE 0.0096). Regularized ET (exp5) dropped to 0.7424, so reducing overfit did not help; the best ET's low max_features (0.134, lower bound) and min_samples_leaf 2 suggest further variance reduction may help. Feature interactions did not improve HGB/RF. Class 0 recall ~0.65 vs class 1 ~0.83; models overpredict majority. Weak slices recur: Restaurant(20-50), Retired, high income, age 36, 10PM. ET+HGB average 0.7576 is only +0.0034, not significant, so ensemble not justified.

Review 2 — bottleneck: Validation plateau around 0.75; no model/ensemble gain above noise. Best ET may benefit from further variance reduction; HGB may benefit from lower learning rate with more iterations.

Best ET 0.7542, RF 0.7522, HGB 0.7517 are within noise (SE 0.0096). Regularized ET (exp5) dropped to 0.7424, so reducing overfit did not help; the best ET's low max_features (0.134, lower bound) and min_samples_leaf 2 suggest further variance reduction may help. Feature interactions did not improve HGB/RF. Class 0 recall ~0.65 vs class 1 ~0.83; models overpredict majority. Weak slices recur: Restaurant(20-50), Retired, high income, age 36, 10PM. ET+HGB average 0.7576 is only +0.0034, not significant, so ensemble not justified.

Decision: Best ET 0.7542 overfits but is best; reviews suggest refining ET around the max_features lower bound. I improve that candidate with a targeted row-wise feature coupon_venue_freq that maps each coupon to the ordinal frequency of its corresponding venue (e.g., Coffee House -> CoffeeHouse_ord). This directly encodes the strongest permutation-importance interaction (coupon and CoffeeHouse/Bar) as a numeric feature, avoiding the high-cardinality string interactions that did not help. Search around the best ET configuration with lower max_features and more trees; HGB lower-lr refinement is a fallback but has lower expected gain and HGB CV is below ET/RF.

### Before experiment 7

Review 1 — bottleneck: Validation plateau around 0.75; overfitting and weak class-0/slice accuracy; no ensemble gain above noise.

Best ET 0.7547, ET 0.7542, RF 0.7522, HGB 0.7517 are within one SE (0.0095). Exp6's gain over Exp3 is 0.0005, noise. Ensemble averages are also within noise (Exp3+Exp1 0.7576, +0.0034). ET still overfits (train 0.96 vs val 0.7547) and class 0 recall is 0.631 vs class 1 0.848. Weak slices recur: Restaurant(20-50), Retired, high income, age 36, 10PM. Coupon/time/expiration dominate; coupon_venue_freq gave a tiny gain but string interactions did not. The main opportunity is a final single-model improvement, not ensembling.

Review 2 — bottleneck: Validation plateau around 0.75; overfitting and weak class-0/slice accuracy; no ensemble gain above noise.

Best ET 0.7547, ET 0.7542, RF 0.7522, HGB 0.7517 are within one SE (0.0095). Exp6's gain over Exp3 is 0.0005, noise. Ensemble averages are also within noise (Exp3+Exp1 0.7576, +0.0034). ET still overfits (train 0.96 vs val 0.7547) and class 0 recall is 0.631 vs class 1 0.848. Weak slices recur: Restaurant(20-50), Retired, high income, age 36, 10PM. Coupon/time/expiration dominate; coupon_venue_freq gave a tiny gain but string interactions did not. The main opportunity is a final single-model improvement, not ensembling.

Decision: Current best is extra_trees exp6 at 0.75468, but all top models are within one standard error (0.0095), so no ensemble is justified. The remaining highest-value move is to improve the best single model. The proposed ET candidate keeps the strong exp6 configuration and adds ordered encodings plus the new interaction coupon_venue_freq_time, which has the highest training mutual information among the new features (0.071) and directly encodes the coupon/venue/time structure that permutation importance and weak slices point to. HGB refinement has lower expected gain because HGB CV and validation have been below ET/RF. The feature code passed runner checks, and the search stays within catalog ranges and remaining time.


## Selection and final model

- Stop: max_experiments_reached — Experiment limit reached
- Selected experiment #7 (`extra_trees`), validation accuracy = 0.7635
- Selection rule: highest validation accuracy (0.7635); one standard error on 2030 validation rows = 0.0094
- Final model refit on train + validation: True
- Final model file: `final_model.joblib`
- **Test accuracy = 0.7797** (all: accuracy 0.7797, f1_macro 0.7720, balanced_accuracy 0.7689)

## LLM usage

- Model: `DeepSeek-V4-Pro`; calls: 23; calls with unknown usage (booked at their worst-case cost): 1
- Tokens: input 340428, output 233243
- Price (RMB per million tokens): input 8.869344, output 26.608032 (verified)
- Listed price: USD 1.32 / 3.96 per million tokens; source: https://api-docs.deepseek.com/quick_start/pricing/
- **Cost: 9.225510247008 RMB** of a 20 RMB budget
