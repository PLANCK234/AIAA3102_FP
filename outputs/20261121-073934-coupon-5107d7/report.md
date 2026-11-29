# Run 20261121-073934-coupon-5107d7

- Mode: **formal**, planner: **llm**, elapsed: 69.2 min
- Task: tabular / binary, metric: `accuracy`
- Hardware: {"cpu_cores": 16, "gpu": true, "gpu_name": "NVIDIA GeForce RTX 5060", "gpu_memory_gb": 7.9}

## Experiments

| # | Algorithm | Validation accuracy | Runtime (s) | Status | Reason given by the planner |
|---:|---|---:|---:|---|---|
| 1 | `hist_gradient_boosting` | 0.7424 | 63.3 | success | No experiments have been run yet. The strongest first move is a tuned histogram gradient boosting model, the catalog's usual best single tabular family. I will combine it with the checked ordinal feature code: it keeps all original columns, adds numeric encodings for ordered categoricals (age, incom |
| 2 | `hist_gradient_boosting` | 0.7631 | 70.1 | success | Experiment 1 (HGB, val accuracy 0.74236, SE 0.0097) shows coupon is by far the top feature (permutation drop 0.121) and the weakest slice is coupon Restaurant(20-50) (0.6556). The runner-checked feature code adds coupon_visit_freq, whose training mutual information is 0.063 vs 0.036 for the raw coup |
| 3 | `extra_trees` | 0.7591 | 203.1 | success | Best is experiment 2 (HGB, validation accuracy 0.76305, SE 0.0094). The proposed data additions have low training mutual information (coupon_time_match 0.00659, is_retired 0.00101) and are unlikely to beat noise; averaging experiments 1 and 2 is 0.7606, below the best single model, so no ensemble ye |
| 4 | `hist_gradient_boosting` | 0.7557 | 22.7 | success | Best is experiment 2 (HGB, validation accuracy 0.76305); experiment 3 extra_trees is 0.75911, within the 0.0094 standard error, and averaging experiments 2 and 3 gives only 0.766 (+0.00295, below noise), so an ensemble or another tree-family probe is not justified now. The runner-checked interaction |
| 5 | `hist_gradient_boosting` | 0.7631 | 21.1 | success | Best is exp2 HGB 0.76305; exp3 0.75911 and exp4 0.75567 are within/below one SE (0.0094), and exp2+exp3 average 0.766 / exp2+exp4 average 0.77 are below a clear ensemble gain, so no ensemble. The only evidence-backed lever is exp2's l2_regularization search hitting its upper bound 4.933 with paramet |

Parameters of each experiment:

- #1 `hist_gradient_boosting` {"learning_rate": 0.06, "max_iter": 400, "max_leaf_nodes": 31, "min_samples_leaf": 20, "l2_regularization": 0.0, "early_stopping": true, "class_weight": "none"} seed 42 — searched 18 trials (12 pruned) in 62.2 s; chose {'learning_rate': 0.06762903362026335, 'max_leaf_nodes': 35, 'min_samples_leaf': 12, 'l2_regularization': 0.6534987583851115}
  - search space: {"parameters": {"learning_rate": {"low": 0.02, "high": 0.2, "log": true}, "max_leaf_nodes": {"low": 8, "high": 64, "log": false}, "min_samples_leaf": {"low": 10, "high": 100, "log": false}, "l2_regularization": {"low": 0.0, "high": 10.0, "log": false}}, "trials": 30, "folds": 3, "max_minutes": 15}
  - search (train-split CV): 18 trials, 12 pruned, 62.2 s; {"cv_accuracy_of_fixed_parameters": 0.73155, "best_cv_accuracy": 0.73278, "best_cv_fold_scores": [0.73319, 0.72247, 0.7427]}; chosen {"learning_rate": 0.06762903362026335, "max_leaf_nodes": 35, "min_samples_leaf": 12, "l2_regularization": 0.6534987583851115}
  - fit: {"train_accuracy_on_sample": 0.8385, "validation_accuracy": 0.7424, "generalization_gap": 0.0961}
- #2 `hist_gradient_boosting` {"learning_rate": 0.06762903362026335, "max_iter": 400, "max_leaf_nodes": 35, "min_samples_leaf": 12, "l2_regularization": 0.6534987583851115, "early_stopping": true, "class_weight": "none"} seed 42 — searched 16 trials (14 pruned) in 68.7 s; chose {'learning_rate': 0.09706524016132823, 'max_leaf_nodes': 37, 'min_samples_leaf': 19, 'l2_regularization': 4.933057607409644}
  - search space: {"parameters": {"learning_rate": {"low": 0.03, "high": 0.12, "log": true}, "max_leaf_nodes": {"low": 16, "high": 64, "log": false}, "min_samples_leaf": {"low": 5, "high": 50, "log": false}, "l2_regularization": {"low": 0.0, "high": 5.0, "log": false}}, "trials": 30, "folds": 3, "max_minutes": 15}
  - search (train-split CV): 16 trials, 14 pruned, 68.7 s; {"cv_accuracy_of_fixed_parameters": 0.74252, "best_cv_accuracy": 0.74523, "best_cv_fold_scores": [0.74575, 0.74169, 0.74824]}; chosen {"learning_rate": 0.09706524016132823, "max_leaf_nodes": 37, "min_samples_leaf": 19, "l2_regularization": 4.933057607409644}
  - fit: {"train_accuracy_on_sample": 0.881, "validation_accuracy": 0.7631, "generalization_gap": 0.1179}
  - versus best: {"best_experiment_id": 1, "prediction_disagreement": 0.0995, "validation_accuracy_of_average": 0.7606}
- #3 `extra_trees` {"n_estimators": 500, "max_depth": 0, "min_samples_leaf": 1, "max_features": 0.3, "class_weight": "none"} seed 42 — searched 21 trials (9 pruned) in 198.5 s; chose {'max_depth': 40, 'min_samples_leaf': 2, 'max_features': 0.08657482857428518, 'class_weight': 'none'}
  - search space: {"parameters": {"max_depth": {"low": 0, "high": 64, "log": false}, "min_samples_leaf": {"low": 1, "high": 50, "log": false}, "max_features": {"low": 0.05, "high": 1.0, "log": false}, "class_weight": {"choices": ["none", "balanced"]}}, "trials": 30, "folds": 3, "max_minutes": 15}
  - search (train-split CV): 21 trials, 9 pruned, 198.5 s; {"cv_accuracy_of_fixed_parameters": 0.73685, "best_cv_accuracy": 0.74818, "best_cv_fold_scores": [0.7476, 0.74316, 0.75379]}; chosen {"max_depth": 40, "min_samples_leaf": 2, "max_features": 0.08657482857428518, "class_weight": "none"}
  - fit: {"train_accuracy_on_sample": 0.986, "validation_accuracy": 0.7591, "generalization_gap": 0.2269}
  - versus best: {"best_experiment_id": 2, "prediction_disagreement": 0.1182, "validation_accuracy_of_average": 0.766}
- #4 `hist_gradient_boosting` {"learning_rate": 0.09706524016132823, "max_iter": 400, "max_leaf_nodes": 37, "min_samples_leaf": 19, "l2_regularization": 4.933057607409644, "early_stopping": true, "class_weight": "none"} seed 42 — searched 13 trials (17 pruned) in 22.3 s; chose {'learning_rate': 0.08520497444312158, 'min_samples_leaf': 82, 'l2_regularization': 1.5913540026906485, 'class_weight': 'none'}
  - search space: {"parameters": {"learning_rate": {"low": 0.03, "high": 0.12, "log": true}, "min_samples_leaf": {"low": 10, "high": 100, "log": false}, "l2_regularization": {"low": 0.0, "high": 20.0, "log": false}, "class_weight": {"choices": ["none", "balanced"]}}, "trials": 30, "folds": 3, "max_minutes": 15}
  - search (train-split CV): 13 trials, 17 pruned, 22.3 s; {"cv_accuracy_of_fixed_parameters": 0.73549, "best_cv_accuracy": 0.74178, "best_cv_fold_scores": [0.75277, 0.73023, 0.74233]}; chosen {"learning_rate": 0.08520497444312158, "min_samples_leaf": 82, "l2_regularization": 1.5913540026906485, "class_weight": "none"}
  - fit: {"train_accuracy_on_sample": 0.8435, "validation_accuracy": 0.7557, "generalization_gap": 0.0878}
  - versus best: {"best_experiment_id": 2, "prediction_disagreement": 0.1118, "validation_accuracy_of_average": 0.77}
- #5 `hist_gradient_boosting` {"learning_rate": 0.09706524016132823, "max_iter": 400, "max_leaf_nodes": 37, "min_samples_leaf": 19, "l2_regularization": 4.933057607409644, "early_stopping": true, "class_weight": "none"} seed 42 — searched 9 trials (21 pruned) in 20.5 s; chose {'learning_rate': 0.09706524016132823, 'max_leaf_nodes': 37, 'min_samples_leaf': 19, 'l2_regularization': 4.933057607409644}
  - search space: {"parameters": {"learning_rate": {"low": 0.03, "high": 0.12, "log": true}, "max_leaf_nodes": {"low": 16, "high": 64, "log": false}, "min_samples_leaf": {"low": 10, "high": 200, "log": false}, "l2_regularization": {"low": 0.0, "high": 20.0, "log": false}}, "trials": 30, "folds": 3, "max_minutes": 15}
  - search (train-split CV): 9 trials, 21 pruned, 20.5 s; {"cv_accuracy_of_fixed_parameters": 0.74523, "best_cv_accuracy": 0.74523, "best_cv_fold_scores": [0.74575, 0.74169, 0.74824]}; chosen {"learning_rate": 0.09706524016132823, "max_leaf_nodes": 37, "min_samples_leaf": 19, "l2_regularization": 4.933057607409644}
  - fit: {"train_accuracy_on_sample": 0.881, "validation_accuracy": 0.7631, "generalization_gap": 0.1179}
  - versus best: {"best_experiment_id": 2, "prediction_disagreement": 0.0, "validation_accuracy_of_average": 0.7631}

Feature code of experiment #1:

```python
def transform(df):
    out = df.copy()
    age_map = {'below21': 0, '21': 1, '26': 2, '31': 3, '36': 4, '41': 5, '46': 6, '50plus': 7}
    income_map = {'Less than $12500': 0, '$12500 - $24999': 1, '$25000 - $37499': 2, '$37500 - $49999': 3, '$50000 - $62499': 4, '$62500 - $74999': 5, '$75000 - $87499': 6, '$87500 - $99999': 7, '$100000 or More': 8}
    time_map = {'7AM': 7, '10AM': 10, '2PM': 14, '6PM': 18, '10PM': 22}
    freq_map = {'never': 0, 'less1': 1, '1~3': 2, '4~8': 3, 'gt8': 4}
    out['age_ordinal'] = out['age'].map(age_map)
    out['income_ordinal'] = out['income'].map(income_map)
    out['time_hour'] = out['time'].map(time_map)
    for col in ['Bar', 'CoffeeHouse', 'CarryAway', 'RestaurantLessThan20', 'Restaurant20To50']:
        out[col + '_ordinal'] = out[col].map(freq_map)
    out['expiration_hours'] = out['expiration'].map({'2h': 2, '1d': 24})
    out = out.drop(columns=['toCoupon_GEQ5min'])
    return out
```

Feature code of experiment #2:

```python
def transform(df):
    out = df.copy()
    age_map = {'below21': 0, '21': 1, '26': 2, '31': 3, '36': 4, '41': 5, '46': 6, '50plus': 7}
    income_map = {'Less than $12500': 0, '$12500 - $24999': 1, '$25000 - $37499': 2, '$37500 - $49999': 3, '$50000 - $62499': 4, '$62500 - $74999': 5, '$75000 - $87499': 6, '$87500 - $99999': 7, '$100000 or More': 8}
    time_map = {'7AM': 7, '10AM': 10, '2PM': 14, '6PM': 18, '10PM': 22}
    freq_map = {'never': 0, 'less1': 1, '1~3': 2, '4~8': 3, 'gt8': 4}
    out['age_ordinal'] = out['age'].map(age_map)
    out['income_ordinal'] = out['income'].map(income_map)
    out['time_hour'] = out['time'].map(time_map)
    for col in ['Bar', 'CoffeeHouse', 'CarryAway', 'RestaurantLessThan20', 'Restaurant20To50']:
        out[col + '_ordinal'] = out[col].map(freq_map)
    out['expiration_hours'] = out['expiration'].map({'2h': 2, '1d': 24})
    out = out.drop(columns=['toCoupon_GEQ5min'])
    out['coupon_visit_freq'] = np.select(
        [out['coupon'] == 'Bar', out['coupon'] == 'Coffee House', out['coupon'] == 'Carry out & Take away', out['coupon'] == 'Restaurant(<20)', out['coupon'] == 'Restaurant(20-50)'],
        [out['Bar_ordinal'], out['CoffeeHouse_ordinal'], out['CarryAway_ordinal'], out['RestaurantLessThan20_ordinal'], out['Restaurant20To50_ordinal']],
        default=np.nan
    )
    out['distance_ordinal'] = np.select(
        [out['toCoupon_GEQ25min'] == 1, out['toCoupon_GEQ15min'] == 1],
        [2, 1],
        default=0
    )
    return out
```

Feature code of experiment #3:

```python
def transform(df):
    out = df.copy()
    age_map = {'below21': 0, '21': 1, '26': 2, '31': 3, '36': 4, '41': 5, '46': 6, '50plus': 7}
    income_map = {'Less than $12500': 0, '$12500 - $24999': 1, '$25000 - $37499': 2, '$37500 - $49999': 3, '$50000 - $62499': 4, '$62500 - $74999': 5, '$75000 - $87499': 6, '$87500 - $99999': 7, '$100000 or More': 8}
    time_map = {'7AM': 7, '10AM': 10, '2PM': 14, '6PM': 18, '10PM': 22}
    freq_map = {'never': 0, 'less1': 1, '1~3': 2, '4~8': 3, 'gt8': 4}
    out['age_ordinal'] = out['age'].map(age_map)
    out['income_ordinal'] = out['income'].map(income_map)
    out['time_hour'] = out['time'].map(time_map)
    for col in ['Bar', 'CoffeeHouse', 'CarryAway', 'RestaurantLessThan20', 'Restaurant20To50']:
        out[col + '_ordinal'] = out[col].map(freq_map)
    out['expiration_hours'] = out['expiration'].map({'2h': 2, '1d': 24})
    out = out.drop(columns=['toCoupon_GEQ5min'])
    out['coupon_visit_freq'] = np.select(
        [out['coupon'] == 'Bar', out['coupon'] == 'Coffee House', out['coupon'] == 'Carry out & Take away', out['coupon'] == 'Restaurant(<20)', out['coupon'] == 'Restaurant(20-50)'],
        [out['Bar_ordinal'], out['CoffeeHouse_ordinal'], out['CarryAway_ordinal'], out['RestaurantLessThan20_ordinal'], out['Restaurant20To50_ordinal']],
        default=np.nan
    )
    out['distance_ordinal'] = np.select(
        [out['toCoupon_GEQ25min'] == 1, out['toCoupon_GEQ15min'] == 1],
        [2, 1],
        default=0
    )
    return out
```

Feature code of experiment #4:

```python
def transform(df):
    out = df.copy()
    age_map = {'below21': 0, '21': 1, '26': 2, '31': 3, '36': 4, '41': 5, '46': 6, '50plus': 7}
    income_map = {'Less than $12500': 0, '$12500 - $24999': 1, '$25000 - $37499': 2, '$37500 - $49999': 3, '$50000 - $62499': 4, '$62500 - $74999': 5, '$75000 - $87499': 6, '$87500 - $99999': 7, '$100000 or More': 8}
    time_map = {'7AM': 7, '10AM': 10, '2PM': 14, '6PM': 18, '10PM': 22}
    freq_map = {'never': 0, 'less1': 1, '1~3': 2, '4~8': 3, 'gt8': 4}
    out['age_ordinal'] = out['age'].map(age_map)
    out['income_ordinal'] = out['income'].map(income_map)
    out['time_hour'] = out['time'].map(time_map)
    for col in ['Bar', 'CoffeeHouse', 'CarryAway', 'RestaurantLessThan20', 'Restaurant20To50']:
        out[col + '_ordinal'] = out[col].map(freq_map)
    out['expiration_hours'] = out['expiration'].map({'2h': 2, '1d': 24})
    out = out.drop(columns=['toCoupon_GEQ5min'])
    out['coupon_visit_freq'] = np.select(
        [out['coupon'] == 'Bar', out['coupon'] == 'Coffee House', out['coupon'] == 'Carry out & Take away', out['coupon'] == 'Restaurant(<20)', out['coupon'] == 'Restaurant(20-50)'],
        [out['Bar_ordinal'], out['CoffeeHouse_ordinal'], out['CarryAway_ordinal'], out['RestaurantLessThan20_ordinal'], out['Restaurant20To50_ordinal']],
        default=np.nan
    )
    out['distance_ordinal'] = np.select(
        [out['toCoupon_GEQ25min'] == 1, out['toCoupon_GEQ15min'] == 1],
        [2, 1],
        default=0
    )
    out['coupon_time'] = out['coupon'].astype(str) + '_' + out['time'].astype(str)
    out['coupon_expiration'] = out['coupon'].astype(str) + '_' + out['expiration'].astype(str)
    out['time_expiration'] = out['time'].astype(str) + '_' + out['expiration'].astype(str)
    return out
```

Feature code of experiment #5:

```python
def transform(df):
    out = df.copy()
    age_map = {'below21': 0, '21': 1, '26': 2, '31': 3, '36': 4, '41': 5, '46': 6, '50plus': 7}
    income_map = {'Less than $12500': 0, '$12500 - $24999': 1, '$25000 - $37499': 2, '$37500 - $49999': 3, '$50000 - $62499': 4, '$62500 - $74999': 5, '$75000 - $87499': 6, '$87500 - $99999': 7, '$100000 or More': 8}
    time_map = {'7AM': 7, '10AM': 10, '2PM': 14, '6PM': 18, '10PM': 22}
    freq_map = {'never': 0, 'less1': 1, '1~3': 2, '4~8': 3, 'gt8': 4}
    out['age_ordinal'] = out['age'].map(age_map)
    out['income_ordinal'] = out['income'].map(income_map)
    out['time_hour'] = out['time'].map(time_map)
    for col in ['Bar', 'CoffeeHouse', 'CarryAway', 'RestaurantLessThan20', 'Restaurant20To50']:
        out[col + '_ordinal'] = out[col].map(freq_map)
    out['expiration_hours'] = out['expiration'].map({'2h': 2, '1d': 24})
    out = out.drop(columns=['toCoupon_GEQ5min'])
    out['coupon_visit_freq'] = np.select(
        [out['coupon'] == 'Bar', out['coupon'] == 'Coffee House', out['coupon'] == 'Carry out & Take away', out['coupon'] == 'Restaurant(<20)', out['coupon'] == 'Restaurant(20-50)'],
        [out['Bar_ordinal'], out['CoffeeHouse_ordinal'], out['CarryAway_ordinal'], out['RestaurantLessThan20_ordinal'], out['Restaurant20To50_ordinal']],
        default=np.nan
    )
    out['distance_ordinal'] = np.select(
        [out['toCoupon_GEQ25min'] == 1, out['toCoupon_GEQ15min'] == 1],
        [2, 1],
        default=0
    )
    return out
```

## Agent research notes

### Before experiment 1

Review 1 — bottleneck: No evidence yet; likely model capacity or representation, not seed variance.

No experiments have been run, so the first priority is a strong tabular baseline. Hist gradient boosting is the catalog's strongest single-model family and supports search; tuning learning_rate, max_leaf_nodes, min_samples_leaf and l2_regularization is the best first spend. The data has ordered categoricals (age, income, time, frequency) stored as strings; native categorical support may treat them unordered, so ordinal encodings are a plausible representation gain. A logistic regression with C/class_weight search is a cheap regularized linear baseline and possible ensemble member, but priors say linear models often trail tree models by 3-10 points. Bottleneck is unknown until the first model; likely representation/model capacity rather than seed variance.

Review 2 — bottleneck: No tuned baseline exists yet; the main limitation is unknown model capacity and lack of any validation reference.

No experiments have been run, so there is no evidence about overfitting, weak classes, or model-family gaps yet. Validation standard error is 0.0096, so differences below about 0.01 are noise. The data are tabular with 8117 train rows, 2030 validation rows, 21 input columns (14 categorical, 7 numeric) and very low missingness. Priors say gradient boosting is usually the strongest single tabular model, while linear models and MLPs are often 3-10 points lower. Therefore the first training investment should be a hyperparameter search on hist_gradient_boosting rather than hand-picked settings. A cheap logistic-regression search can serve as a calibration baseline and possible diverse ensemble member, but it is unlikely to be a finalist. Training tweaks of an already-tried model are premature until a tuned baseline exists.

Decision: No experiments have been run yet. The strongest first move is a tuned histogram gradient boosting model, the catalog's usual best single tabular family. I will combine it with the checked ordinal feature code: it keeps all original columns, adds numeric encodings for ordered categoricals (age, income, time, visit frequency, expiration), and drops the constant column toCoupon_GEQ5min. This gives the model order information without losing the native categorical representation, and the search tunes the key HGB parameters in one experiment. Logistic regression is a weaker first spend given the tabular priors.

### Before experiment 2

Review 1 — bottleneck: Representation: coupon-specific frequency and distance are not explicitly encoded; current ordinal features add little.

Only one HGB baseline exists (0.74236). Top features are coupon (0.121), CoffeeHouse (0.0455), expiration (0.0308), time (0.0268). Weakest slices include coupon Restaurant(20-50) (0.6556) and high income/retired. Current feature_code adds ordinals but permutation importance shows most ordinal columns have no measurable effect, so generic ordinals are not the bottleneck. The untested data hypothesis is coupon-specific visit frequency: the model must otherwise learn to select among five frequency columns based on coupon. Adding a row-wise coupon_visit_freq and a distance ordinal directly encodes that. Expected gain is modest because tree models can learn interactions, but it targets the top feature and a weak slice. A second data candidate could test dropping the low-value ordinal features to reduce noise, but that is lower priority.

Review 2 — bottleneck: Representation: missing explicit coupon-venue interaction; model overfits and class 0 is weak.

Only one HGB baseline exists (val acc 0.74236, SE 0.0097). It overfits (train 0.8385 vs val 0.7424) and under-recalls class 0 (0.629 vs 0.8284). Permutation importance shows coupon (0.121) and CoffeeHouse (0.0455) dominate, but the model lacks an explicit coupon-venue frequency match, which is likely the key interaction. The HGB search gain was tiny (CV 0.73155 -> 0.73278), so further training tweaks on the same representation are unlikely to beat noise; class_weight balanced is the only training idea worth a cheap test because the model overpredicts class 1. A second tree family (extra_trees) is a diverse ensemble candidate, expected within 1 SE alone.

Decision: Experiment 1 (HGB, val accuracy 0.74236, SE 0.0097) shows coupon is by far the top feature (permutation drop 0.121) and the weakest slice is coupon Restaurant(20-50) (0.6556). The runner-checked feature code adds coupon_visit_freq, whose training mutual information is 0.063 vs 0.036 for the raw coupon column, directly encoding the coupon-to-venue-frequency interaction the tree otherwise has to infer. This is a representation change targeting the main signal, not a training tweak, so it is the most promising next spend. Extra trees alone is unlikely to beat HGB by more than one SE and is better saved as a later diverse ensemble member.

### Before experiment 3

Review 1 — bottleneck: Representation: explicit coupon/time and weak-slice features are missing; the model still overfits and under-recalls class 0.

Best is experiment 2 (HGB, validation accuracy 0.76305), 2.2 standard errors above experiment 1 (0.74236), so the coupon_visit_freq representation gain is likely real. The available ensemble of experiments 1 and 2 averages 0.7606, below experiment 2 by noise, so no ensemble now. Model category is weak: a different tree family alone is unlikely to beat HGB by more than one standard error, but an extra_trees search is a diversity probe for a later ensemble. Data remains the main lever: experiment 2 still overfits (generalization gap 0.1179), class 0 recall is 0.6587, and weak slices include Retired (0.6154) and RestaurantLessThan20 never (0.6977). Time and coupon remain important, so an explicit coupon-time match and a retired flag are plausible; dropping redundant direction_opp may reduce noise.

Review 2 — bottleneck: Only one model family (HGB) has been tried; no diverse strong model exists for a potentially beneficial ensemble, and HGB still overfits with weak class-0 recall.

Best model is experiment 2 (HGB, validation accuracy 0.76305, SE 0.0094). Only the HGB family has been tried, so model diversity is the open question. HGB still overfits (train 0.881 vs validation 0.7631) and class 0 recall is only 0.6587. Averaging experiments 1 and 2 gives 0.7606, below the best single model, so the current ensemble is not useful; a strong diverse model is needed before any ensemble. Priors say extra trees and random forest usually finish within about one standard error of gradient boosting on tabular data, while MLP/logistic regression are typically 3-10 points lower. Therefore the valuable model experiments are a second tree family with the winning feature code, primarily for diversity and a possible later ensemble, not because it is expected to beat HGB alone.

Decision: Best is experiment 2 (HGB, validation accuracy 0.76305, SE 0.0094). The proposed data additions have low training mutual information (coupon_time_match 0.00659, is_retired 0.00101) and are unlikely to beat noise; averaging experiments 1 and 2 is 0.7606, below the best single model, so no ensemble yet. Only HGB has been tried, so a tuned extra_trees model with the winning experiment-2 feature code is the best diversity probe and possible ensemble member; priors say extra trees is within about one standard error of gradient boosting on tabular data.

### Before experiment 4

Review 1 — bottleneck: Overfitting and weak class-0 recall, likely representation-driven; model family and training tweaks are unlikely to give large gains.

Best is experiment 2 (HGB, validation accuracy 0.76305). Experiment 3 extra_trees is 0.75911, only 0.00394 below, which is within the 0.0094 validation standard error, so the model-family gap is noise. Experiment 2 still overfits (generalization gap 0.1179) and under-recalls class 0 (0.6587). Its l2_regularization search chose 4.933, at the upper end of the searched 0-5 range, so a training search extending regularization and testing class_weight is the only training idea with direct evidence. Expected gain is small: priors say training tweaks rarely beat noise. The model category is also weak: random forest is likely within noise of extra_trees, and averaging experiments 2 and 3 gives 0.766, only 0.00295 above the best, below one standard error, so an ensemble is not justified. I propose one training search and one random-forest diversity probe, both with low expected gain.

Review 2 — bottleneck: Overfitting and missing explicit interactions among the top features; model diversity is not the current bottleneck.

Best is experiment 2 (HGB, validation accuracy 0.76305); experiment 3 extra_trees is 0.75911, within one standard error (0.0094), so it is not a real improvement. Averaging experiments 2 and 3 gives 0.766, only +0.00295 over the best single model, below noise, so an ensemble is not justified now. Experiment 2 still overfits (train 0.881 vs validation 0.7631) and under-recalls class 0 (0.6587). Top features are coupon_visit_freq, coupon, time, expiration, so explicit interactions among these are the main untested data hypothesis. The experiment-2 search hit the upper bound for l2_regularization (4.933 with importance 0.894), so stronger regularization is the main training hypothesis. Model diversity is weak: extra_trees is within noise and the ensemble gain is below one standard error, so I do not propose another model experiment.

Decision: Best is experiment 2 (HGB, validation accuracy 0.76305); experiment 3 extra_trees is 0.75911, within the 0.0094 standard error, and averaging experiments 2 and 3 gives only 0.766 (+0.00295, below noise), so an ensemble or another tree-family probe is not justified now. The runner-checked interaction feature code adds coupon_time (training MI 0.05949), coupon_expiration (0.05186), and time_expiration (0.02109), comparable to coupon_visit_freq (0.06303), which was the representation change that lifted experiment 1 to experiment 2. Experiment 2's search also hit the upper bound for l2_regularization (4.933 of 5.0, parameter importance 0.894), so extending that range while testing the new interactions combines the two most evidence-backed levers in one search.

### Before experiment 5

Review 1 — bottleneck: Overfitting and weak class-0 recall; representation gains from exp2 are already captured, and further interactions/ensembles are below noise.

Best is exp2 HGB 0.76305; exp3 0.75911 and exp4 0.75567 are within/below one SE (0.0094), so no real improvement since exp2. Exp2 still overfits (gap 0.1179) and under-recalls class 0 (0.6587). Its search hit the l2 upper bound 4.933 (importance 0.894), so stronger regularization is the main untested training lever. Exp4's interaction features did not improve, and averaging exp2+exp4 gives 0.77 (+0.00695 < SE), so further hand-coded interactions/ensembles are not justified. Model diversity is weak: extra_trees is within noise and random forest likely similar. The last experiment should be a training search on the winning exp2 representation, extending regularization and min_samples_leaf; a data feature-selection candidate is a lower-priority alternative.

Review 2 — bottleneck: Representation/overfitting and weak class-0 recall; model family and training tweaks are not the current bottleneck.

Model/training evidence is weak. Best is experiment 2 HGB 0.76305. Extra trees (experiment 3) is 0.75911, 0.00394 below best, within the 0.0094 validation standard error. Experiment 4 HGB with interaction features is 0.75567, 0.00738 below best, also noise. Averaging experiments 2 and 3 gives 0.766, only +0.00295 over best, below one standard error, so an ensemble is not justified. Experiment 2's l2_regularization hit the searched upper bound (4.933 of 5.0, importance 0.894), but experiment 4 searched l2 to 20 and chose 1.59 with lower validation; class_weight importance was 0.021 and chose none. Priors say RF/ET/HGB finish within about one standard error and MLP/logistic are lower. Therefore no high-value model/training candidate remains; the last experiment is likely better spent on data, but low-priority diversity/regularization probes are listed.

Decision: Best is exp2 HGB 0.76305; exp3 0.75911 and exp4 0.75567 are within/below one SE (0.0094), and exp2+exp3 average 0.766 / exp2+exp4 average 0.77 are below a clear ensemble gain, so no ensemble. The only evidence-backed lever is exp2's l2_regularization search hitting its upper bound 4.933 with parameter importance 0.894; exp4's l2 search is not comparable because it used different interaction features that lowered validation. Weak-slice flags have very low MI and random forest is unlikely to beat HGB. Use the winning exp2 feature code and extend the HGB search over l2 0-20, min_samples_leaf 10-200, max_leaf_nodes 16-64, learning_rate 0.03-0.12.


## Selection and final model

- Stop: max_experiments_reached — Experiment limit reached
- Selected experiment #2 (`hist_gradient_boosting`), validation accuracy = 0.7631
- Selection rule: highest validation accuracy (0.7631); one standard error on 2030 validation rows = 0.0094
- Final model refit on train + validation: True
- Final model file: `final_model.joblib`
- **Test accuracy = 0.7710** (all: accuracy 0.7710, f1_macro 0.7643, balanced_accuracy 0.7623)

## LLM usage

- Model: `DeepSeek-V4-Pro`; calls: 16; calls with unknown usage (booked at their worst-case cost): 0
- Tokens: input 244841, output 137540
- Price (RMB per million tokens): input 8.869344, output 26.608032 (verified)
- Listed price: USD 1.32 / 3.96 per million tokens; source: https://api-docs.deepseek.com/quick_start/pricing/
- **Cost: 5.831247775584 RMB** of a 20 RMB budget
