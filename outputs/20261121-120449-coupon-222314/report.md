# Run 20261121-120449-coupon-222314

- Mode: **formal**, planner: **llm**, elapsed: 86.1 min
- Task: tabular / binary, metric: `accuracy`
- Hardware: {"cpu_cores": 16, "gpu": true, "gpu_name": "NVIDIA GeForce RTX 5060", "gpu_memory_gb": 7.9}

## Experiments

| # | Algorithm | Validation accuracy | Runtime (s) | Status | Reason given by the planner |
|---:|---|---:|---:|---|---|
| 1 | `hist_gradient_boosting` | 0.7498 | 35.4 | success | No experiments yet, so the first priority is a strong, tuned baseline. Histogram gradient boosting is usually the strongest single model on tabular data and supports native categoricals, so it is the best first candidate. The random forest with ordinal features is a reasonable second model but is le |
| 2 | `hist_gradient_boosting` | 0.7483 | 1.3 | success | Experiment 1 (hist gradient boosting) is the only model at validation accuracy 0.74975 with SE 0.0096. Its permutation importance is dominated by coupon, CoffeeHouse, time, and expiration, and several of these are ordered categoricals currently treated as unordered. The data candidate directly targe |
| 3 | `hist_gradient_boosting` | 0.7631 | 93.3 | success | Experiments 1 and 2 are tied within noise (0.74975 vs 0.74828, SE 0.0096), so exp2's ordinal/time interactions did not help and increased the train-validation gap (0.1507 vs 0.1202). The venue-match feature is the most promising data change: the runner check shows coupon_venue_freq_ord has training  |
| 4 | `random_forest` | 0.7547 | 222.0 | success | Best is experiment 3 (HGB with venue-match features) at validation accuracy 0.76305, about 1.4 SE above experiment 1 (0.74975, SE 0.0094). Only hist_gradient_boosting has been run, so the largest remaining gap is model diversity. The data candidate's extra weak-slice/frequency-count features have ve |
| 5 | `hist_gradient_boosting` | 0.7552 | 92.4 | success | Best is experiment 3 (HGB with venue-match features) at validation accuracy 0.76305. Experiment 4 random forest is within one standard error (0.75468 vs 0.76305, SE 0.0094), and the exp3+exp4 average is only 0.766, a 0.00295 gain below one SE, so an ensemble or another similar tree model is not curr |
| 6 | `hist_gradient_boosting` | 0.7635 | 88.9 | success | Best is exp3 HGB with venue-match features at 0.76305. Exp4 RF (0.75468) and exp5 HGB with time/expiration interactions (0.75517) are within 1 SE (0.0094), and the exp3+exp4 average is only 0.766 (+0.00295 < SE), so an ensemble or another similar tree model is not supported. The remaining untested r |
| 7 | `hist_gradient_boosting` | 0.7611 | 41.4 | success | Best is exp6 at 0.76355, only +0.0005 over exp3 (0.76305) and far below the validation SE of 0.0094, so no real improvement yet. The exp6+exp3 average is 0.7675 (+0.00395 < 1 SE), so an ensemble is not supported. Extra trees is likely within 1 SE of RF (exp4 0.75468), and training tweaks have a poor |
| 8 | `extra_trees` | 0.7458 | 55.2 | success | The last three experiments (5, 6, 7) are all data changes and the best score improved only 0.0005 over experiment 3, far below the validation standard error of 0.0094, so the next experiment must be model or training. Training tweaks have a poor prior (0 of 34 beat by more than one SE) and HGB hyper |
| 9 | `hist_gradient_boosting` | 0.7650 | 20.8 | success | Best is experiment 6 (HGB, 0.76355). The only remaining ensemble signal, averaging experiments 8 and 6, gives 0.77, only +0.00645 over best, below the validation SE of 0.0094, so soft voting is not supported. The reviewed data candidate adds weak-slice/missingness flags whose runner-checked mutual i |

Parameters of each experiment:

- #1 `hist_gradient_boosting` {"learning_rate": 0.06, "max_iter": 400, "max_leaf_nodes": 31, "min_samples_leaf": 20, "l2_regularization": 0.0, "early_stopping": true, "class_weight": "none"} seed 42 — searched 16 trials (14 pruned) in 34.2 s; chose {'learning_rate': 0.028504687778447044, 'max_leaf_nodes': 52, 'l2_regularization': 9.672837389498163}
  - search space: {"parameters": {"learning_rate": {"low": 0.02, "high": 0.2, "log": true}, "max_leaf_nodes": {"low": 8, "high": 64, "log": false}, "l2_regularization": {"low": 0.0, "high": 10.0, "log": false}}, "trials": 30, "folds": 3, "max_minutes": 20}
  - search (train-split CV): 16 trials, 14 pruned, 34.2 s; {"cv_accuracy_of_fixed_parameters": 0.72724, "best_cv_accuracy": 0.73167, "best_cv_fold_scores": [0.73319, 0.72616, 0.73567]}; chosen {"learning_rate": 0.028504687778447044, "max_leaf_nodes": 52, "l2_regularization": 9.672837389498163}
  - fit: {"train_accuracy_on_sample": 0.87, "validation_accuracy": 0.7498, "generalization_gap": 0.1202}
- #2 `hist_gradient_boosting` {"learning_rate": 0.028504687778447044, "max_iter": 400, "max_leaf_nodes": 52, "min_samples_leaf": 20, "l2_regularization": 9.672837389498163, "early_stopping": true, "class_weight": "none"} seed 42
  - fit: {"train_accuracy_on_sample": 0.899, "validation_accuracy": 0.7483, "generalization_gap": 0.1507}
  - versus best: {"best_experiment_id": 1, "prediction_disagreement": 0.102, "validation_accuracy_of_average": 0.7507}
- #3 `hist_gradient_boosting` {"learning_rate": 0.028504687778447044, "max_iter": 400, "max_leaf_nodes": 52, "min_samples_leaf": 20, "l2_regularization": 9.672837389498163, "early_stopping": true, "class_weight": "none"} seed 42 — searched 13 trials (7 pruned) in 88.7 s; chose {'l2_regularization': 9.672837389498163, 'max_leaf_nodes': 52, 'min_samples_leaf': 20}
  - search space: {"parameters": {"l2_regularization": {"low": 0.0, "high": 20.0, "log": false}, "max_leaf_nodes": {"low": 8, "high": 64, "log": false}, "min_samples_leaf": {"low": 10, "high": 200, "log": false}}, "trials": 20, "folds": 3, "max_minutes": 15}
  - search (train-split CV): 13 trials, 7 pruned, 88.7 s; {"cv_accuracy_of_fixed_parameters": 0.74289, "best_cv_accuracy": 0.74289, "best_cv_fold_scores": [0.74427, 0.73725, 0.74713]}; chosen {"l2_regularization": 9.672837389498163, "max_leaf_nodes": 52, "min_samples_leaf": 20}
  - fit: {"train_accuracy_on_sample": 0.8675, "validation_accuracy": 0.7631, "generalization_gap": 0.1044}
  - versus best: {"best_experiment_id": 1, "prediction_disagreement": 0.0833, "validation_accuracy_of_average": 0.7596}
- #4 `random_forest` {"n_estimators": 400, "max_depth": 0, "min_samples_leaf": 1, "max_features": 0.3, "class_weight": "none"} seed 42 — searched 13 trials (7 pruned) in 204.6 s; chose {'n_estimators': 400, 'max_depth': 0, 'min_samples_leaf': 1, 'max_features': 0.3, 'class_weight': 'none'}
  - search space: {"parameters": {"n_estimators": {"low": 100, "high": 1000, "log": false}, "max_depth": {"low": 0, "high": 32, "log": false}, "min_samples_leaf": {"low": 1, "high": 50, "log": false}, "max_features": {"low": 0.1, "high": 0.8, "log": false}, "class_weight": {"choices": ["none", "balanced"]}}, "trials": 20, "folds": 3, "max_minutes": 15}
  - search (train-split CV): 13 trials, 7 pruned, 204.6 s; {"cv_accuracy_of_fixed_parameters": 0.74707, "best_cv_accuracy": 0.74707, "best_cv_fold_scores": [0.74649, 0.74058, 0.75416]}; chosen {"n_estimators": 400, "max_depth": 0, "min_samples_leaf": 1, "max_features": 0.3, "class_weight": "none"}
  - fit: {"train_accuracy_on_sample": 0.9915, "validation_accuracy": 0.7547, "generalization_gap": 0.2368}
  - versus best: {"best_experiment_id": 3, "prediction_disagreement": 0.1148, "validation_accuracy_of_average": 0.766}
- #5 `hist_gradient_boosting` {"learning_rate": 0.028504687778447044, "max_iter": 400, "max_leaf_nodes": 52, "min_samples_leaf": 20, "l2_regularization": 9.672837389498163, "early_stopping": true, "class_weight": "none"} seed 42 — searched 14 trials (2 pruned) in 90.0 s; chose {'l2_regularization': 1.1806382625190412, 'max_leaf_nodes': 59, 'min_samples_leaf': 22}
  - search space: {"parameters": {"l2_regularization": {"low": 0.0, "high": 20.0, "log": false}, "max_leaf_nodes": {"low": 8, "high": 64, "log": false}, "min_samples_leaf": {"low": 10, "high": 200, "log": false}}, "trials": 16, "folds": 3, "max_minutes": 10}
  - search (train-split CV): 14 trials, 2 pruned, 90.0 s; {"cv_accuracy_of_fixed_parameters": 0.74153, "best_cv_accuracy": 0.74202, "best_cv_fold_scores": [0.74242, 0.7354, 0.74824]}; chosen {"l2_regularization": 1.1806382625190412, "max_leaf_nodes": 59, "min_samples_leaf": 22}
  - fit: {"train_accuracy_on_sample": 0.869, "validation_accuracy": 0.7552, "generalization_gap": 0.1138}
  - versus best: {"best_experiment_id": 3, "prediction_disagreement": 0.0837, "validation_accuracy_of_average": 0.7635}
- #6 `hist_gradient_boosting` {"learning_rate": 0.028504687778447044, "max_iter": 400, "max_leaf_nodes": 52, "min_samples_leaf": 20, "l2_regularization": 9.672837389498163, "early_stopping": true, "class_weight": "none"} seed 42 — searched 12 trials (8 pruned) in 84.9 s; chose {'l2_regularization': 9.672837389498163, 'max_leaf_nodes': 52, 'min_samples_leaf': 20}
  - search space: {"parameters": {"l2_regularization": {"low": 0.0, "high": 20.0, "log": false}, "max_leaf_nodes": {"low": 8, "high": 64, "log": false}, "min_samples_leaf": {"low": 10, "high": 200, "log": false}}, "trials": 20, "folds": 3, "max_minutes": 15}
  - search (train-split CV): 12 trials, 8 pruned, 84.9 s; {"cv_accuracy_of_fixed_parameters": 0.74498, "best_cv_accuracy": 0.74498, "best_cv_fold_scores": [0.74982, 0.73577, 0.74935]}; chosen {"l2_regularization": 9.672837389498163, "max_leaf_nodes": 52, "min_samples_leaf": 20}
  - fit: {"train_accuracy_on_sample": 0.8785, "validation_accuracy": 0.7635, "generalization_gap": 0.115}
  - versus best: {"best_experiment_id": 3, "prediction_disagreement": 0.0478, "validation_accuracy_of_average": 0.7675}
- #7 `hist_gradient_boosting` {"learning_rate": 0.028504687778447044, "max_iter": 400, "max_leaf_nodes": 52, "min_samples_leaf": 20, "l2_regularization": 9.672837389498163, "early_stopping": true, "class_weight": "none"} seed 42 — searched 16 trials (4 pruned) in 40.0 s; chose {'l2_regularization': 4.730731541119426, 'max_leaf_nodes': 60, 'min_samples_leaf': 40}
  - search space: {"parameters": {"l2_regularization": {"low": 0.0, "high": 20.0, "log": false}, "max_leaf_nodes": {"low": 8, "high": 64, "log": false}, "min_samples_leaf": {"low": 10, "high": 200, "log": false}}, "trials": 20, "folds": 3, "max_minutes": 15}
  - search (train-split CV): 16 trials, 4 pruned, 40.0 s; {"cv_accuracy_of_fixed_parameters": 0.74289, "best_cv_accuracy": 0.74535, "best_cv_fold_scores": [0.74945, 0.74021, 0.7464]}; chosen {"l2_regularization": 4.730731541119426, "max_leaf_nodes": 60, "min_samples_leaf": 40}
  - fit: {"train_accuracy_on_sample": 0.883, "validation_accuracy": 0.7611, "generalization_gap": 0.1219}
  - versus best: {"best_experiment_id": 6, "prediction_disagreement": 0.0478, "validation_accuracy_of_average": 0.7675}
- #8 `extra_trees` {"n_estimators": 400, "max_depth": 0, "min_samples_leaf": 1, "max_features": 0.3, "class_weight": "none"} seed 42 — searched 9 trials (3 pruned) in 48.1 s; chose {'n_estimators': 400, 'max_depth': 0, 'min_samples_leaf': 1, 'max_features': 0.3, 'class_weight': 'none'}
  - search space: {"parameters": {"n_estimators": {"low": 100, "high": 1000, "log": false}, "max_depth": {"low": 0, "high": 32, "log": false}, "min_samples_leaf": {"low": 1, "high": 50, "log": false}, "max_features": {"low": 0.1, "high": 0.8, "log": false}, "class_weight": {"choices": ["none", "balanced"]}}, "trials": 12, "folds": 3, "max_minutes": 10}
  - search (train-split CV): 9 trials, 3 pruned, 48.1 s; {"cv_accuracy_of_fixed_parameters": 0.735, "best_cv_accuracy": 0.735, "best_cv_fold_scores": [0.7306, 0.73171, 0.7427]}; chosen {"n_estimators": 400, "max_depth": 0, "min_samples_leaf": 1, "max_features": 0.3, "class_weight": "none"}
  - fit: {"train_accuracy_on_sample": 0.9925, "validation_accuracy": 0.7458, "generalization_gap": 0.2467}
  - versus best: {"best_experiment_id": 6, "prediction_disagreement": 0.135, "validation_accuracy_of_average": 0.77}
- #9 `hist_gradient_boosting` {"learning_rate": 0.028504687778447044, "max_iter": 400, "max_leaf_nodes": 52, "min_samples_leaf": 20, "l2_regularization": 9.672837389498163, "early_stopping": true, "class_weight": "balanced"} seed 42 — searched 8 trials (4 pruned) in 19.7 s; chose {'class_weight': 'none', 'l2_regularization': 3.6364993441420124, 'min_samples_leaf': 45}
  - search space: {"parameters": {"class_weight": {"choices": ["none", "balanced"]}, "l2_regularization": {"low": 0.0, "high": 20.0, "log": false}, "min_samples_leaf": {"low": 10, "high": 200, "log": false}}, "trials": 12, "folds": 3, "max_minutes": 10}
  - search (train-split CV): 8 trials, 4 pruned, 19.7 s; {"cv_accuracy_of_fixed_parameters": 0.7382, "best_cv_accuracy": 0.74621, "best_cv_fold_scores": [0.74575, 0.74205, 0.75083]}; chosen {"class_weight": "none", "l2_regularization": 3.6364993441420124, "min_samples_leaf": 45}
  - fit: {"train_accuracy_on_sample": 0.881, "validation_accuracy": 0.765, "generalization_gap": 0.116}
  - versus best: {"best_experiment_id": 6, "prediction_disagreement": 0.0458, "validation_accuracy_of_average": 0.7635}

Feature code of experiment #2:

```python
def transform(df):
    freq_map = {'never': 0, 'less1': 1, '1~3': 2, '4~8': 4, 'gt8': 8}
    time_map = {'7AM': 7, '10AM': 10, '2PM': 14, '6PM': 18, '10PM': 22}
    exp_map = {'2h': 2, '1d': 24}
    age_map = {'below21': 20, '21': 21, '26': 26, '31': 31, '36': 36, '41': 41, '46': 46, '50plus': 50}
    income_map = {'Less than $12500': 12500, '$12500 - $24999': 12500, '$25000 - $37499': 25000, '$37500 - $49999': 37500, '$50000 - $62499': 50000, '$62500 - $74999': 62500, '$75000 - $87499': 75000, '$87500 - $99999': 87500, '$100000 or More': 100000}
    df['time_hour'] = df['time'].map(time_map)
    df['expiration_hours'] = df['expiration'].map(exp_map)
    df['age_num'] = df['age'].map(age_map)
    df['income_num'] = df['income'].map(income_map)
    for col in ['Bar', 'CoffeeHouse', 'CarryAway', 'RestaurantLessThan20', 'Restaurant20To50']:
        df[col + '_ord'] = df[col].map(freq_map)
    df['coupon_time'] = df['coupon'].astype(str) + '_' + df['time'].astype(str)
    df['coupon_expiration'] = df['coupon'].astype(str) + '_' + df['expiration'].astype(str)
    df = df.drop(columns=['toCoupon_GEQ5min', 'direction_opp'])
    return df
```

Feature code of experiment #3:

```python
def transform(df):
    freq_map = {'never': 0, 'less1': 1, '1~3': 2, '4~8': 4, 'gt8': 8}
    df['coupon_venue_freq_ord'] = np.select(
        [df['coupon'] == 'Bar', df['coupon'] == 'Coffee House', df['coupon'] == 'Carry out & Take away', df['coupon'] == 'Restaurant(<20)', df['coupon'] == 'Restaurant(20-50)'],
        [df['Bar'].map(freq_map), df['CoffeeHouse'].map(freq_map), df['CarryAway'].map(freq_map), df['RestaurantLessThan20'].map(freq_map), df['Restaurant20To50'].map(freq_map)],
        default=-1
    )
    df['coupon_venue_freq_ord'] = df['coupon_venue_freq_ord'].fillna(-1)
    df['coupon_venue_freq_never'] = (df['coupon_venue_freq_ord'] == 0).astype(int)
    df = df.drop(columns=['toCoupon_GEQ5min', 'direction_opp'])
    return df
```

Feature code of experiment #4:

```python
def transform(df):
    freq_map = {'never': 0, 'less1': 1, '1~3': 2, '4~8': 4, 'gt8': 8}
    df['coupon_venue_freq_ord'] = np.select(
        [df['coupon'] == 'Bar', df['coupon'] == 'Coffee House', df['coupon'] == 'Carry out & Take away', df['coupon'] == 'Restaurant(<20)', df['coupon'] == 'Restaurant(20-50)'],
        [df['Bar'].map(freq_map), df['CoffeeHouse'].map(freq_map), df['CarryAway'].map(freq_map), df['RestaurantLessThan20'].map(freq_map), df['Restaurant20To50'].map(freq_map)],
        default=-1
    )
    df['coupon_venue_freq_ord'] = df['coupon_venue_freq_ord'].fillna(-1)
    df['coupon_venue_freq_never'] = (df['coupon_venue_freq_ord'] == 0).astype(int)
    df = df.drop(columns=['toCoupon_GEQ5min', 'direction_opp'])
    return df
```

Feature code of experiment #5:

```python
def transform(df):
    freq_map = {'never': 0, 'less1': 1, '1~3': 2, '4~8': 4, 'gt8': 8}
    time_map = {'7AM': 7, '10AM': 10, '2PM': 14, '6PM': 18, '10PM': 22}
    exp_map = {'2h': 2, '1d': 24}
    df['coupon_venue_freq_ord'] = np.select(
        [df['coupon'] == 'Bar', df['coupon'] == 'Coffee House', df['coupon'] == 'Carry out & Take away', df['coupon'] == 'Restaurant(<20)', df['coupon'] == 'Restaurant(20-50)'],
        [df['Bar'].map(freq_map), df['CoffeeHouse'].map(freq_map), df['CarryAway'].map(freq_map), df['RestaurantLessThan20'].map(freq_map), df['Restaurant20To50'].map(freq_map)],
        default=-1
    )
    df['coupon_venue_freq_ord'] = df['coupon_venue_freq_ord'].fillna(-1)
    df['coupon_venue_freq_never'] = (df['coupon_venue_freq_ord'] == 0).astype(int)
    df['time_hour'] = df['time'].map(time_map)
    df['expiration_hours'] = df['expiration'].map(exp_map)
    df['coupon_venue_freq_ord_x_exp'] = df['coupon_venue_freq_ord'] * df['expiration_hours']
    df['coupon_venue_freq_ord_x_time'] = df['coupon_venue_freq_ord'] * df['time_hour']
    df = df.drop(columns=['toCoupon_GEQ5min', 'direction_opp'])
    return df
```

Feature code of experiment #6:

```python
def transform(df):
    freq_map = {'never': 0, 'less1': 1, '1~3': 2, '4~8': 4, 'gt8': 8}
    freq_cols = ['Bar', 'CoffeeHouse', 'CarryAway', 'RestaurantLessThan20', 'Restaurant20To50']
    df['coupon_venue_freq_ord'] = np.select(
        [df['coupon'] == 'Bar', df['coupon'] == 'Coffee House', df['coupon'] == 'Carry out & Take away', df['coupon'] == 'Restaurant(<20)', df['coupon'] == 'Restaurant(20-50)'],
        [df['Bar'].map(freq_map), df['CoffeeHouse'].map(freq_map), df['CarryAway'].map(freq_map), df['RestaurantLessThan20'].map(freq_map), df['Restaurant20To50'].map(freq_map)],
        default=-1
    )
    df['coupon_venue_freq_ord'] = df['coupon_venue_freq_ord'].fillna(-1)
    df['coupon_venue_freq_never'] = (df['coupon_venue_freq_ord'] == 0).astype(int)
    for col in freq_cols:
        df[col + '_ord'] = df[col].map(freq_map)
    df['freq_profile_mean'] = df[[col + '_ord' for col in freq_cols]].mean(axis=1).fillna(0)
    df['coupon_venue_freq_ord_minus_mean'] = df['coupon_venue_freq_ord'] - df['freq_profile_mean']
    df = df.drop(columns=[col + '_ord' for col in freq_cols] + ['toCoupon_GEQ5min', 'direction_opp'])
    return df
```

Feature code of experiment #7:

```python
def transform(df):
    freq_map = {'never': 0, 'less1': 1, '1~3': 2, '4~8': 4, 'gt8': 8}
    freq_cols = ['Bar', 'CoffeeHouse', 'CarryAway', 'RestaurantLessThan20', 'Restaurant20To50']
    df['coupon_venue_freq_ord'] = np.select(
        [df['coupon'] == 'Bar', df['coupon'] == 'Coffee House', df['coupon'] == 'Carry out & Take away', df['coupon'] == 'Restaurant(<20)', df['coupon'] == 'Restaurant(20-50)'],
        [df['Bar'].map(freq_map), df['CoffeeHouse'].map(freq_map), df['CarryAway'].map(freq_map), df['RestaurantLessThan20'].map(freq_map), df['Restaurant20To50'].map(freq_map)],
        default=-1
    )
    df['coupon_venue_freq_ord'] = df['coupon_venue_freq_ord'].fillna(-1)
    df['coupon_venue_freq_never'] = (df['coupon_venue_freq_ord'] == 0).astype(int)
    for col in freq_cols:
        df[col + '_ord'] = df[col].map(freq_map)
    df['freq_profile_mean'] = df[[col + '_ord' for col in freq_cols]].mean(axis=1).fillna(0)
    df['freq_profile_max'] = df[[col + '_ord' for col in freq_cols]].max(axis=1).fillna(0)
    df['freq_profile_min'] = df[[col + '_ord' for col in freq_cols]].min(axis=1).fillna(0)
    df['coupon_venue_freq_ord_minus_mean'] = df['coupon_venue_freq_ord'] - df['freq_profile_mean']
    df['coupon_venue_freq_ord_minus_max'] = df['coupon_venue_freq_ord'] - df['freq_profile_max']
    df['coupon_venue_freq_ord_minus_min'] = df['coupon_venue_freq_ord'] - df['freq_profile_min']
    df['coupon_is_top_venue'] = (df['coupon_venue_freq_ord'] == df['freq_profile_max']).astype(int)
    df['coupon_is_bottom_venue'] = (df['coupon_venue_freq_ord'] == df['freq_profile_min']).astype(int)
    df = df.drop(columns=[col + '_ord' for col in freq_cols] + ['toCoupon_GEQ5min', 'direction_opp'])
    return df
```

Feature code of experiment #8:

```python
def transform(df):
    freq_map = {'never': 0, 'less1': 1, '1~3': 2, '4~8': 4, 'gt8': 8}
    freq_cols = ['Bar', 'CoffeeHouse', 'CarryAway', 'RestaurantLessThan20', 'Restaurant20To50']
    df['coupon_venue_freq_ord'] = np.select(
        [df['coupon'] == 'Bar', df['coupon'] == 'Coffee House', df['coupon'] == 'Carry out & Take away', df['coupon'] == 'Restaurant(<20)', df['coupon'] == 'Restaurant(20-50)'],
        [df['Bar'].map(freq_map), df['CoffeeHouse'].map(freq_map), df['CarryAway'].map(freq_map), df['RestaurantLessThan20'].map(freq_map), df['Restaurant20To50'].map(freq_map)],
        default=-1
    )
    df['coupon_venue_freq_ord'] = df['coupon_venue_freq_ord'].fillna(-1)
    df['coupon_venue_freq_never'] = (df['coupon_venue_freq_ord'] == 0).astype(int)
    for col in freq_cols:
        df[col + '_ord'] = df[col].map(freq_map)
    df['freq_profile_mean'] = df[[col + '_ord' for col in freq_cols]].mean(axis=1).fillna(0)
    df['coupon_venue_freq_ord_minus_mean'] = df['coupon_venue_freq_ord'] - df['freq_profile_mean']
    df = df.drop(columns=[col + '_ord' for col in freq_cols] + ['toCoupon_GEQ5min', 'direction_opp'])
    return df
```

Feature code of experiment #9:

```python
def transform(df):
    freq_map = {'never': 0, 'less1': 1, '1~3': 2, '4~8': 4, 'gt8': 8}
    freq_cols = ['Bar', 'CoffeeHouse', 'CarryAway', 'RestaurantLessThan20', 'Restaurant20To50']
    df['coupon_venue_freq_ord'] = np.select(
        [df['coupon'] == 'Bar', df['coupon'] == 'Coffee House', df['coupon'] == 'Carry out & Take away', df['coupon'] == 'Restaurant(<20)', df['coupon'] == 'Restaurant(20-50)'],
        [df['Bar'].map(freq_map), df['CoffeeHouse'].map(freq_map), df['CarryAway'].map(freq_map), df['RestaurantLessThan20'].map(freq_map), df['Restaurant20To50'].map(freq_map)],
        default=-1
    )
    df['coupon_venue_freq_ord'] = df['coupon_venue_freq_ord'].fillna(-1)
    df['coupon_venue_freq_never'] = (df['coupon_venue_freq_ord'] == 0).astype(int)
    for col in freq_cols:
        df[col + '_ord'] = df[col].map(freq_map)
    df['freq_profile_mean'] = df[[col + '_ord' for col in freq_cols]].mean(axis=1).fillna(0)
    df['coupon_venue_freq_ord_minus_mean'] = df['coupon_venue_freq_ord'] - df['freq_profile_mean']
    df = df.drop(columns=[col + '_ord' for col in freq_cols] + ['toCoupon_GEQ5min', 'direction_opp'])
    return df
```

## Agent research notes

### Before experiment 1

Review 1 — bottleneck: No baseline yet; the main need is to establish a strong model and test whether ordered categorical encoding helps.

No experiments yet. The validation standard error is 0.0096, so only differences above about 0.01 are meaningful. Majority fraction is 0.5684, so chance accuracy is 0.5684. The data is small (8117 train rows) with 21 columns, mostly ordered categoricals; toCoupon_GEQ5min is constant and can be dropped. I propose two first experiments: a tuned histogram gradient boosting model as the strongest single-model baseline, and a random forest on ordinal-encoded features to test representation and add a diverse model family. Training category is premature because no model has been trained yet, so there is no existing optimisation or regularisation to adjust. Later, after these baselines, a training search on the best family or an ensemble of the two diverse models can be considered.

Decision: No experiments yet, so the first priority is a strong, tuned baseline. Histogram gradient boosting is usually the strongest single model on tabular data and supports native categoricals, so it is the best first candidate. The random forest with ordinal features is a reasonable second model but is less likely to beat a tuned histogram boosting model as the first baseline. The search tunes the key regularisation parameters (learning rate, tree complexity, L2) within catalog ranges and is well within the remaining time.

### Before experiment 2

Review 1 — bottleneck: Representation: ordered categoricals and key interactions are not explicitly encoded; model diversity is also missing.

Only one strong baseline exists: hist gradient boosting with validation accuracy 0.74975 and SE 0.0096. The train-vs-validation gap is 0.1202 and class 0 recall is 0.6473 vs class 1 recall 0.8276, so there is some overfitting/class imbalance, but the metric is accuracy so class_weight gains may be limited. Permutation importance shows coupon, CoffeeHouse, time, and expiration dominate; the frequency columns are ordered but currently treated as unordered categoricals, so ordinal encoding plus coupon-time/expiration interactions is the most promising data change. A random forest adds model diversity for a later ensemble. Training is lower priority because experiment 1 already searched learning_rate, max_leaf_nodes, and l2_regularization; further training tweaks are unlikely to beat the best by more than one SE.

Decision: Experiment 1 (hist gradient boosting) is the only model at validation accuracy 0.74975 with SE 0.0096. Its permutation importance is dominated by coupon, CoffeeHouse, time, and expiration, and several of these are ordered categoricals currently treated as unordered. The data candidate directly targets this with ordinal encodings and coupon-time/expiration interactions, so it has the best chance to improve the best score. Random forest adds diversity but is likely within 1 SE of the current best; further training tweaks are lower priority. I fixed the rejected feature code by moving the loop inside transform.

### Before experiment 3

Review 1 — bottleneck: Representation and model diversity: only HGB has been tried, and the strongest signal (coupon/venue frequency interaction) is not explicitly encoded; overfitting and class-0 recall are secondary.

Two HGB runs are statistically tied (0.74975 vs 0.74828, SE 0.0096); experiment 2's ordinal/interaction features did not improve. The model overfits somewhat (train sample 0.87 vs validation 0.7498) and class 0 recall is 0.6473 vs class 1 recall 0.8276. Permutation importance is dominated by coupon (0.1265) and CoffeeHouse (0.0538), so the most promising data change is to encode whether the coupon's venue matches the user's self-reported frequency at that venue. Model diversity is missing: only HGB has been tried, so a tuned random forest is the best model candidate and could later form an ensemble; averaging experiments 1 and 2 gives only 0.7507, below one SE, so no ensemble now. Training is the weakest category because experiment 1 already searched learning_rate, max_leaf_nodes and l2_regularization, and priors say training tweaks rarely beat by more than one SE, but a small class_weight/min_samples_leaf search is still worth one test for the class-0 recall gap.

Decision: Experiments 1 and 2 are tied within noise (0.74975 vs 0.74828, SE 0.0096), so exp2's ordinal/time interactions did not help and increased the train-validation gap (0.1507 vs 0.1202). The venue-match feature is the most promising data change: the runner check shows coupon_venue_freq_ord has training MI 0.063 versus 0.0365 for raw coupon, and it directly encodes the dominant coupon/CoffeeHouse interaction. I simplify exp2's feature set to avoid its overfitting and add a small HGB search over regularization/min_samples_leaf because the representation changes. A random forest is a reasonable diversity candidate but likely within one SE of HGB, and training-only tweaks are weakest.

### Before experiment 4

Review 1 — bottleneck: Model diversity is missing; representation still has room around weak slices and frequency profiles, while training tweaks are unlikely to add much.

Best is experiment 3, HGB with venue-match features, at validation accuracy 0.76305 (SE 0.0094). Exp3 beats exp1 by 0.0133, about 1.4 SE, so representation changes can help. Only HGB has been run, so model diversity is the largest gap. Averaging exp1 and exp3 gives 0.7596, below exp3, so no ensemble now. Class 0 recall is 0.653 vs class 1 0.8466, and the weakest slice is Retired at 0.6308, suggesting targeted features or class weighting may help, but accuracy metric limits balanced weighting. Propose one candidate per category: a tuned random forest on exp3 features for model diversity; new row-wise frequency-profile and weak-slice flags for data; and a controlled HGB training search over class_weight/learning_rate. Training is weakest given priors and exp3 already searched regularization.

Decision: Best is experiment 3 (HGB with venue-match features) at validation accuracy 0.76305, about 1.4 SE above experiment 1 (0.74975, SE 0.0094). Only hist_gradient_boosting has been run, so the largest remaining gap is model diversity. The data candidate's extra weak-slice/frequency-count features have very low training MI (0.0057, 0.0019, 0.0010, 0.00014) and are unlikely to help; the training candidate is a low-gain HGB tweak. A tuned random forest on the proven experiment-3 representation is the strongest diverse model candidate and can later support an ensemble if it is strong and disagrees.

### Before experiment 5

Review 1 — bottleneck: Representation: top signals are coupon/venue frequency, expiration, time, and occupation; model diversity is not enough to ensemble.

Best is experiment 3, HGB with venue-match features, at validation accuracy 0.76305. Experiment 4 random forest is within one standard error (0.75468 vs 0.76305, SE 0.0094), and the exp3+exp4 average is 0.766, only 0.00295 above best, so model diversity/ensemble is not currently supported. Experiment 3 permutation importance is led by coupon, expiration, time, and coupon_venue_freq features, so the main remaining opportunity is representation: explicit numeric time/expiration and their interactions with coupon_venue_freq_ord. Class 0 recall remains lower (0.653 vs 0.8466) and the weakest slice is Retired (0.6308), so a training search over class_weight/learning_rate is a secondary, low-gain option.

Decision: Best is experiment 3 (HGB with venue-match features) at validation accuracy 0.76305. Experiment 4 random forest is within one standard error (0.75468 vs 0.76305, SE 0.0094), and the exp3+exp4 average is only 0.766, a 0.00295 gain below one SE, so an ensemble or another similar tree model is not currently supported. The strongest remaining opportunity is representation: the runner check shows the proposed interactions coupon_venue_freq_ord_x_exp (MI 0.07736) and coupon_venue_freq_ord_x_time (MI 0.06886) have higher training association than raw coupon (0.03655) and the existing venue-frequency feature (0.06401), and they target the top permutation features from experiment 3 (coupon, expiration, time, coupon_venue_freq_ord). The training candidate is a low-gain class_weight/learning_rate tweak and is less promising. I choose the data candidate with a small HGB search to control overfitting.

### Before experiment 6

Review 1 — bottleneck: Representation: absolute coupon-venue frequency is encoded, but row-wise relative frequency context is not; model diversity and training tweaks are not currently supported by the evidence.

Best is exp3 HGB 0.76305. Exp4 RF 0.75468 and exp5 0.75517 are within 1 SE (0.0094), so no real improvement since exp3. Exp5's time/expiration interactions had high permutation importance but did not lift validation, suggesting overfitting/redundancy. Exp3+exp4 average is 0.766, only +0.00295 < SE, so ensemble not supported. The main untested representation hypothesis is relative venue frequency: exp3 encodes absolute coupon-venue frequency but not whether that venue is above/below the user's typical frequency across all five venue columns. Model and training categories are weak: extra_trees is similar to RF and priors say tree models stay within 1 SE; training tweaks were already searched and priors say they rarely beat. I would spend the next experiment on the data candidate only.

Decision: Best is exp3 HGB with venue-match features at 0.76305. Exp4 RF (0.75468) and exp5 HGB with time/expiration interactions (0.75517) are within 1 SE (0.0094), and the exp3+exp4 average is only 0.766 (+0.00295 < SE), so an ensemble or another similar tree model is not supported. The remaining untested representation is relative venue frequency: the runner check shows coupon_venue_freq_ord_minus_mean has training MI 0.05481 and freq_profile_mean 0.00721, extending the proven exp3 venue-match feature. I choose the reviewed data candidate with a small HGB search to adapt regularization to the new features.

### Before experiment 7

Review 1 — bottleneck: Representation has been heavily mined; remaining error is concentrated in small demographic/behavioral slices and class 0, with no large expected gain from model or training changes.

Best exp6 0.76355 is only +0.0005 over exp3 0.76305, far below the validation SE 0.0094; exp4 RF 0.75468 and exp5 0.75517 are also within 1 SE. Exp6 vs exp3 averaging gives 0.7675, only +0.00395, so an ensemble is not supported. Data features in exp5/6 did not improve meaningfully. Persistent errors remain: class 0 recall 0.6712 vs class 1 0.8336, and the weakest slice is occupation Retired at 0.6154 gap -0.1482. Model diversity is weak: RF is within 1 SE and extra_trees is usually similar to RF. Training is low-prior but is the only other lever for the class-0 gap and the 0.115 train-val gap. The most plausible data candidate targets persistent weak slices with explicit flags/interactions, but expected gain is small and small-slice overfitting is the main risk.

Decision: Best is exp6 at 0.76355, only +0.0005 over exp3 (0.76305) and far below the validation SE of 0.0094, so no real improvement yet. The exp6+exp3 average is 0.7675 (+0.00395 < 1 SE), so an ensemble is not supported. Extra trees is likely within 1 SE of RF (exp4 0.75468), and training tweaks have a poor prior. The only clear gain so far came from a representation change: exp3's coupon-venue frequency feature lifted accuracy by 0.0133 over exp1. I therefore choose a data candidate that extends exp6's relative venue-frequency representation with row-wise max/min and top/bottom-venue flags. The reviewed weak-slice flags have very low training MI (0.00101, 0.00014, 0.00018, 0.0008) and overfit small slices, so I prefer these venue-frequency context features instead.

### Before experiment 8

Review 1 — bottleneck: No large remaining signal; error is concentrated in class 0 and small demographic slices, and model/training changes are likely within noise.

Best is exp6 HGB 0.76355; exp3 0.76305, exp7 0.76108, and exp4 RF 0.75468 are all within 1 SE (0.0094). The last three experiments (5,6,7) are data changes and best improved only 0.0005 over exp3, so the next experiment must be model or training. Representation beyond exp3 has not improved: exp5 0.75517, exp6 +0.0005, exp7 0.76108. Ensemble is not supported: exp6+exp3 average is 0.7675, only +0.00395 < SE. Remaining error is class 0 recall 0.6712 vs 0.8336 and small slices such as Retired 0.6154. Model category is weak because RF is within 1 SE and extra_trees is usually similar; training category is weak because HGB hyperparameters were already searched and priors say training tweaks rarely beat by >1 SE. The only untested training lever is class_weight balanced, targeting class 0. Data category is argued against by the category rule and recent null results.

Decision: The last three experiments (5, 6, 7) are all data changes and the best score improved only 0.0005 over experiment 3, far below the validation standard error of 0.0094, so the next experiment must be model or training. Training tweaks have a poor prior (0 of 34 beat by more than one SE) and HGB hyperparameters were already searched; the only untried model family is extra_trees. It is likely near random forest (0.75468, within noise of best 0.76355) but is the most promising remaining category and may add diversity. I choose extra_trees with the proven experiment 6 feature representation and a modest search.

### Before experiment 9

Review 1 — bottleneck: Class-0 underprediction and small demographic slices; representation and model family gains are largely exhausted.

Best remains exp6 HGB 0.76355. Exp7 0.76108 and exp8 ET 0.74581 did not improve; exp8+exp6 average 0.77 is only +0.00645 over best, below SE 0.0094, so soft voting is not supported. Data changes since exp3 have been null: exp5 0.75517, exp6 +0.0005, exp7 0.76108. The persistent signal is class-0 recall 0.6712 vs 0.8336 and weak slices such as Retired 0.6154. The only untested training lever is class_weight balanced, which directly targets class-0 underprediction; accuracy could improve if it corrects more false negatives than it creates false positives. Model category is not supported: only soft voting remains and predicted gain is below noise. Data category is weak but one small missingness/weak-slice flag candidate is included with low expected gain.

Decision: Best is experiment 6 (HGB, 0.76355). The only remaining ensemble signal, averaging experiments 8 and 6, gives 0.77, only +0.00645 over best, below the validation SE of 0.0094, so soft voting is not supported. The reviewed data candidate adds weak-slice/missingness flags whose runner-checked mutual information is near zero (0.00023-0.00101), and recent data changes have been null. The untested training lever with the clearest rationale is class_weight='balanced': experiment 6 underpredicts class 0 (recall 0.6712 vs 0.8336 for class 1), and balanced weighting directly targets that mismatch. I choose the training candidate with a small search over class_weight, l2_regularization and min_samples_leaf to adapt regularization.

### Before experiment 10

Review 1 — bottleneck: Class-0 underprediction and small demographic slices; no large remaining signal.

Best exp9 0.76502 is only +0.00147 over exp6 0.76355, below the validation SE 0.0094, so no real improvement. Top HGB/RF/ET scores are all within noise. Data features since exp3 have been null: exp5 0.75517, exp6 0.76355, exp7 0.76108. Exp9's training search chose class_weight none, leaving class-0 recall at 0.6724 vs 0.8354 for class 1, and the weakest slice remains occupation Retired at 0.6308 gap -0.1343. Model category is not supported: exp8+exp6 averaging gives 0.77, only +0.00645 over exp6 and below one SE, and no other model family remains. The only remaining levers are explicit weak-slice/missingness data flags and a training change targeting class 0; both have small expected gains and real overfitting/noise risk.

Decision: Best is experiment 9 at validation accuracy 0.76502. The validation standard error is 0.0094, so differences below about 0.0094 are noise. The remaining candidates all have expected gains below one SE: the weak-slice/missingness data flags have runner-checked mutual information near zero (0.00002-0.00101), and experiment 9's own search already chose class_weight 'none' over 'balanced' in CV. The only ensemble evidence, averaging experiments 8 and 6, gives 0.77, which is only +0.00498 above the best single model and below one SE. No remaining experiment can plausibly improve the best validation score by more than noise.


## Selection and final model

- Stop: no plausible improvement above noise — Best is experiment 9 at validation accuracy 0.76502. The validation standard error is 0.0094, so differences below about 0.0094 are noise. The remaining candidates all have expected gains below one SE: the weak-slice/missingness data flags have runner-checked mutual information near zero (0.00002-0.00101), and experiment 9's own search already chose class_weight 'none' over 'balanced' in CV. The only ensemble evidence, averaging experiments 8 and 6, gives 0.77, which is only +0.00498 above the best single model and below one SE. No remaining experiment can plausibly improve the best validation score by more than noise.
- Selected experiment #9 (`hist_gradient_boosting`), validation accuracy = 0.7650
- Selection rule: highest validation accuracy (0.7650); one standard error on 2030 validation rows = 0.0094
- Final model refit on train + validation: True
- Final model file: `final_model.joblib`
- **Test accuracy = 0.7718** (all: accuracy 0.7718, f1_macro 0.7644, balanced_accuracy 0.7618)

## LLM usage

- Model: `DeepSeek-V4-Pro`; calls: 21; calls with unknown usage (booked at their worst-case cost): 0
- Tokens: input 357366, output 218340
- Price (RMB per million tokens): input 8.869344, output 26.608032 (verified)
- Listed price: USD 1.32 / 3.96 per million tokens; source: https://api-docs.deepseek.com/quick_start/pricing/
- **Cost: 8.979199694784 RMB** of a 20 RMB budget
