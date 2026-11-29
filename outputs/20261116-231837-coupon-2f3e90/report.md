# Run 20261116-231837-coupon-2f3e90

- Mode: **formal**, planner: **llm**, elapsed: 85.7 min
- Task: tabular / binary, metric: `accuracy`
- Hardware: {"cpu_cores": 16, "gpu": true, "gpu_name": "NVIDIA GeForce RTX 5060", "gpu_memory_gb": 7.9}

## Experiments

| # | Algorithm | Validation accuracy | Runtime (s) | Status | Reason given by the planner |
|---:|---|---:|---:|---|---|
| 1 | `hist_gradient_boosting` | 0.7522 | 27.3 | success | No experiments yet. Hist gradient boosting is usually the strongest single tabular model and supports native categoricals; tuning its key parameters with CV is the highest expected gain. I include low-risk row-wise ordinal encoding of clearly ordered categoricals (age, income, education, visit frequ |
| 2 | `hist_gradient_boosting` | 0.7350 | 66.2 | success | The current HGB is best at 0.7522 but overfits (train 0.9055 vs validation 0.7522). The runner checks show explicit interaction features have much higher mutual information with the label than the original coupon column (coupon_CoffeeHouse 0.064, coupon_time 0.059, coupon_expiration 0.052 vs coupon  |
| 3 | `hist_gradient_boosting` | 0.7557 | 38.7 | success | Best HGB (exp1) has 0.7522 but overfits (train 0.9055 vs val 0.7522). Exp2's high-cardinality string interactions lowered validation to 0.735, so I avoid those. Candidate 2 adds low-cardinality numeric domain features: coupon_venue_freq has MI 0.064 vs coupon 0.037, plus time_hour, expiration_hours, |
| 4 | `extra_trees` | 0.7414 | 93.0 | success | Current best HGB (exp3, 0.7557) is only 0.0035 above exp1, within the 0.0095 validation SE, and exp1+exp3 averaging gives 0.7576, also within noise. The most plausible real gain is model diversity: ExtraTrees is a decorrelated tree family that may disagree with HGB enough to improve a later ensemble |
| 5 | `hist_gradient_boosting` | 0.7601 | 49.9 | success | Best HGB exp3 0.7557 is only noise above exp1, and it still overfits (train 0.876 vs val 0.7557) with class-0 recall 0.655. The reviews' HGB candidate is the highest-value next test: it keeps native categoricals for age/income/education/frequency instead of only ordinal encoding, adds the strong cou |
| 6 | `hist_gradient_boosting` | 0.7586 | 42.1 | success | Best exp5 HGB 0.7601 (SE 0.0095) still overfits (train 0.877 vs val 0.7601). Exp5 searched max_iter 400 and chose lr 0.066; lower learning rates with more boosting iterations were not explored. I keep the proven exp5 feature set (coupon_venue_freq MI 0.064) and search a lower-lr/higher-regularizatio |
| 7 | `hist_gradient_boosting` | 0.7645 | 63.2 | success | Best exp5 0.7601 and exp6 0.75862 differ by noise (SE 0.0095). The strongest untested signals are coupon_meal (MI 0.059) and coupon_expiration (MI 0.052), much higher than raw time/expiration. I drop the proposed weak-slice flags because their MI is near zero. Search regularizes to avoid exp2-style  |

Parameters of each experiment:

- #1 `hist_gradient_boosting` {"learning_rate": 0.06, "max_iter": 400, "max_leaf_nodes": 31, "min_samples_leaf": 20, "l2_regularization": 0.0, "early_stopping": true, "class_weight": "none"} seed 42 — searched 14 trials (16 pruned) in 26.7 s; chose {'learning_rate': 0.23682287921642634, 'max_leaf_nodes': 121, 'min_samples_leaf': 9, 'l2_regularization': 19.272679383569468}
  - search space: {"parameters": {"learning_rate": {"low": 0.01, "high": 0.5, "log": true}, "max_leaf_nodes": {"low": 4, "high": 128, "log": false}, "min_samples_leaf": {"low": 2, "high": 200, "log": true}, "l2_regularization": {"low": 0.0, "high": 20.0, "log": false}}, "trials": 30, "folds": 3, "max_minutes": 20}
  - search (train-split CV): 14 trials, 16 pruned, 26.7 s; {"cv_accuracy_of_fixed_parameters": 0.72933, "best_cv_accuracy": 0.73512, "best_cv_fold_scores": [0.73947, 0.72912, 0.73678]}; chosen {"learning_rate": 0.23682287921642634, "max_leaf_nodes": 121, "min_samples_leaf": 9, "l2_regularization": 19.272679383569468}
  - fit: {"train_accuracy_on_sample": 0.9055, "validation_accuracy": 0.7522, "generalization_gap": 0.1533}
- #2 `hist_gradient_boosting` {"learning_rate": 0.23682287921642634, "max_iter": 600, "max_leaf_nodes": 121, "min_samples_leaf": 9, "l2_regularization": 19.272679383569468, "early_stopping": true, "class_weight": "none"} seed 42 — searched 20 trials (10 pruned) in 65.4 s; chose {'learning_rate': 0.04409502463129445, 'max_leaf_nodes': 79, 'min_samples_leaf': 2, 'l2_regularization': 2.437482041258854}
  - search space: {"parameters": {"learning_rate": {"low": 0.01, "high": 0.5, "log": true}, "max_leaf_nodes": {"low": 4, "high": 128, "log": false}, "min_samples_leaf": {"low": 2, "high": 200, "log": true}, "l2_regularization": {"low": 0.0, "high": 20.0, "log": false}}, "trials": 30, "folds": 3, "max_minutes": 20}
  - search (train-split CV): 20 trials, 10 pruned, 65.4 s; {"cv_accuracy_of_fixed_parameters": 0.72453, "best_cv_accuracy": 0.73278, "best_cv_fold_scores": [0.73947, 0.72469, 0.7342]}; chosen {"learning_rate": 0.04409502463129445, "max_leaf_nodes": 79, "min_samples_leaf": 2, "l2_regularization": 2.437482041258854}
  - fit: {"train_accuracy_on_sample": 0.8585, "validation_accuracy": 0.735, "generalization_gap": 0.1235}
  - versus best: {"best_experiment_id": 1, "prediction_disagreement": 0.1305, "validation_accuracy_of_average": 0.7522}
- #3 `hist_gradient_boosting` {"learning_rate": 0.23682287921642634, "max_iter": 400, "max_leaf_nodes": 121, "min_samples_leaf": 9, "l2_regularization": 19.272679383569468, "early_stopping": true, "class_weight": "none"} seed 42 — searched 16 trials (14 pruned) in 38.0 s; chose {'learning_rate': 0.1730054062043722, 'max_leaf_nodes': 125, 'min_samples_leaf': 11, 'l2_regularization': 9.923426331463041}
  - search space: {"parameters": {"learning_rate": {"low": 0.02, "high": 0.3, "log": true}, "max_leaf_nodes": {"low": 8, "high": 128, "log": false}, "min_samples_leaf": {"low": 5, "high": 100, "log": true}, "l2_regularization": {"low": 0.0, "high": 20.0, "log": false}}, "trials": 30, "folds": 3, "max_minutes": 15}
  - search (train-split CV): 16 trials, 14 pruned, 38.0 s; {"cv_accuracy_of_fixed_parameters": 0.73808, "best_cv_accuracy": 0.73968, "best_cv_fold_scores": [0.74723, 0.73319, 0.73863]}; chosen {"learning_rate": 0.1730054062043722, "max_leaf_nodes": 125, "min_samples_leaf": 11, "l2_regularization": 9.923426331463041}
  - fit: {"train_accuracy_on_sample": 0.876, "validation_accuracy": 0.7557, "generalization_gap": 0.1203}
  - versus best: {"best_experiment_id": 1, "prediction_disagreement": 0.1039, "validation_accuracy_of_average": 0.7576}
- #4 `extra_trees` {"n_estimators": 500, "max_depth": 0, "min_samples_leaf": 1, "max_features": 0.3, "class_weight": "none"} seed 42 — searched 25 trials (5 pruned) in 90.1 s; chose {'max_depth': 17, 'min_samples_leaf': 2, 'max_features': 0.718470325728228}
  - search space: {"parameters": {"max_depth": {"low": 0, "high": 64, "log": false}, "min_samples_leaf": {"low": 1, "high": 50, "log": true}, "max_features": {"low": 0.05, "high": 1.0, "log": false}}, "trials": 30, "folds": 3, "max_minutes": 15}
  - search (train-split CV): 25 trials, 5 pruned, 90.1 s; {"cv_accuracy_of_fixed_parameters": 0.72576, "best_cv_accuracy": 0.73278, "best_cv_fold_scores": [0.73577, 0.72284, 0.73974]}; chosen {"max_depth": 17, "min_samples_leaf": 2, "max_features": 0.718470325728228}
  - fit: {"train_accuracy_on_sample": 0.9785, "validation_accuracy": 0.7414, "generalization_gap": 0.2371}
  - versus best: {"best_experiment_id": 3, "prediction_disagreement": 0.1236, "validation_accuracy_of_average": 0.7532}
- #5 `hist_gradient_boosting` {"learning_rate": 0.1730054062043722, "max_iter": 400, "max_leaf_nodes": 125, "min_samples_leaf": 11, "l2_regularization": 9.923426331463041, "early_stopping": true, "class_weight": "none"} seed 42 — searched 21 trials (9 pruned) in 49.1 s; chose {'class_weight': 'none', 'learning_rate': 0.06619168880019784, 'max_leaf_nodes': 65, 'min_samples_leaf': 13, 'l2_regularization': 11.563742553071368}
  - search space: {"parameters": {"class_weight": {"choices": ["none", "balanced"]}, "learning_rate": {"low": 0.02, "high": 0.3, "log": true}, "max_leaf_nodes": {"low": 8, "high": 128, "log": false}, "min_samples_leaf": {"low": 5, "high": 200, "log": true}, "l2_regularization": {"low": 0.0, "high": 20.0, "log": false}}, "trials": 30, "folds": 3, "max_minutes": 15}
  - search (train-split CV): 21 trials, 9 pruned, 49.1 s; {"cv_accuracy_of_fixed_parameters": 0.73882, "best_cv_accuracy": 0.74572, "best_cv_fold_scores": [0.7476, 0.74353, 0.74603]}; chosen {"class_weight": "none", "learning_rate": 0.06619168880019784, "max_leaf_nodes": 65, "min_samples_leaf": 13, "l2_regularization": 11.563742553071368}
  - fit: {"train_accuracy_on_sample": 0.877, "validation_accuracy": 0.7601, "generalization_gap": 0.1169}
  - versus best: {"best_experiment_id": 3, "prediction_disagreement": 0.0783, "validation_accuracy_of_average": 0.7655}
- #6 `hist_gradient_boosting` {"learning_rate": 0.03, "max_iter": 1000, "max_leaf_nodes": 65, "min_samples_leaf": 13, "l2_regularization": 11.563742553071368, "early_stopping": true, "class_weight": "none"} seed 42 — searched 12 trials (18 pruned) in 41.4 s; chose {'learning_rate': 0.07830805708693195, 'max_leaf_nodes': 57, 'min_samples_leaf': 36, 'l2_regularization': 6.48268349712826}
  - search space: {"parameters": {"learning_rate": {"low": 0.02, "high": 0.1, "log": true}, "max_leaf_nodes": {"low": 31, "high": 100, "log": false}, "min_samples_leaf": {"low": 10, "high": 200, "log": true}, "l2_regularization": {"low": 5.0, "high": 20.0, "log": false}}, "trials": 30, "folds": 3, "max_minutes": 15}
  - search (train-split CV): 12 trials, 18 pruned, 41.4 s; {"cv_accuracy_of_fixed_parameters": 0.7451, "best_cv_accuracy": 0.74547, "best_cv_fold_scores": [0.74945, 0.74058, 0.7464]}; chosen {"learning_rate": 0.07830805708693195, "max_leaf_nodes": 57, "min_samples_leaf": 36, "l2_regularization": 6.48268349712826}
  - fit: {"train_accuracy_on_sample": 0.878, "validation_accuracy": 0.7586, "generalization_gap": 0.1194}
  - versus best: {"best_experiment_id": 5, "prediction_disagreement": 0.0399, "validation_accuracy_of_average": 0.7606}
- #7 `hist_gradient_boosting` {"learning_rate": 0.066, "max_iter": 600, "max_leaf_nodes": 65, "min_samples_leaf": 13, "l2_regularization": 11.563742553071368, "early_stopping": true, "class_weight": "none"} seed 42 — searched 23 trials (7 pruned) in 62.1 s; chose {'learning_rate': 0.08214793937910086, 'max_leaf_nodes': 91, 'min_samples_leaf': 14, 'l2_regularization': 16.483102713205863}
  - search space: {"parameters": {"learning_rate": {"low": 0.02, "high": 0.15, "log": true}, "max_leaf_nodes": {"low": 31, "high": 100, "log": false}, "min_samples_leaf": {"low": 10, "high": 200, "log": true}, "l2_regularization": {"low": 5.0, "high": 20.0, "log": false}}, "trials": 30, "folds": 3, "max_minutes": 15}
  - search (train-split CV): 23 trials, 7 pruned, 62.1 s; {"cv_accuracy_of_fixed_parameters": 0.74005, "best_cv_accuracy": 0.74449, "best_cv_fold_scores": [0.75129, 0.73984, 0.74233]}; chosen {"learning_rate": 0.08214793937910086, "max_leaf_nodes": 91, "min_samples_leaf": 14, "l2_regularization": 16.483102713205863}
  - fit: {"train_accuracy_on_sample": 0.9215, "validation_accuracy": 0.7645, "generalization_gap": 0.157}
  - versus best: {"best_experiment_id": 5, "prediction_disagreement": 0.0911, "validation_accuracy_of_average": 0.765}

Feature code of experiment #1:

```python
def transform(df):
    df = df.copy()
    if 'toCoupon_GEQ5min' in df.columns:
        df = df.drop(columns=['toCoupon_GEQ5min'])
    age_order = {'below21': 0, '21': 1, '26': 2, '31': 3, '36': 4, '41': 5, '46': 6, '50plus': 7}
    income_order = {'Less than $12500': 0, '$12500 - $24999': 1, '$25000 - $37499': 2, '$37500 - $49999': 3, '$50000 - $62499': 4, '$62500 - $74999': 5, '$75000 - $87499': 6, '$87500 - $99999': 7, '$100000 or More': 8}
    education_order = {'Some High School': 0, 'High School Graduate': 1, 'Some college - no degree': 2, 'Associates degree': 3, 'Bachelors degree': 4, 'Graduate degree (Masters or Doctorate)': 5}
    freq_order = {'never': 0, 'less1': 1, '1~3': 2, '4~8': 3, 'gt8': 4}
    df['age'] = df['age'].map(age_order)
    df['income'] = df['income'].map(income_order)
    df['education'] = df['education'].map(education_order)
    for col in ['Bar', 'CoffeeHouse', 'CarryAway', 'RestaurantLessThan20', 'Restaurant20To50']:
        df[col] = df[col].map(freq_order)
    return df
```

Feature code of experiment #2:

```python
def transform(df):
    df = df.copy()
    if 'toCoupon_GEQ5min' in df.columns:
        df = df.drop(columns=['toCoupon_GEQ5min'])
    for col in ['Bar', 'CoffeeHouse', 'CarryAway', 'RestaurantLessThan20', 'Restaurant20To50']:
        df[col] = df[col].fillna('missing')
    df['coupon_time'] = df['coupon'].astype(str) + '_' + df['time'].astype(str)
    df['coupon_expiration'] = df['coupon'].astype(str) + '_' + df['expiration'].astype(str)
    df['coupon_CoffeeHouse'] = df['coupon'].astype(str) + '_' + df['CoffeeHouse'].astype(str)
    age_order = {'below21': 0, '21': 1, '26': 2, '31': 3, '36': 4, '41': 5, '46': 6, '50plus': 7}
    income_order = {'Less than $12500': 0, '$12500 - $24999': 1, '$25000 - $37499': 2, '$37500 - $49999': 3, '$50000 - $62499': 4, '$62500 - $74999': 5, '$75000 - $87499': 6, '$87500 - $99999': 7, '$100000 or More': 8}
    education_order = {'Some High School': 0, 'High School Graduate': 1, 'Some college - no degree': 2, 'Associates degree': 3, 'Bachelors degree': 4, 'Graduate degree (Masters or Doctorate)': 5}
    freq_order = {'missing': -1, 'never': 0, 'less1': 1, '1~3': 2, '4~8': 3, 'gt8': 4}
    df['age'] = df['age'].map(age_order)
    df['income'] = df['income'].map(income_order)
    df['education'] = df['education'].map(education_order)
    for col in ['Bar', 'CoffeeHouse', 'CarryAway', 'RestaurantLessThan20', 'Restaurant20To50']:
        df[col] = df[col].map(freq_order)
    return df
```

Feature code of experiment #3:

```python
def transform(df):
    df = df.copy()
    if 'toCoupon_GEQ5min' in df.columns:
        df = df.drop(columns=['toCoupon_GEQ5min'])
    df['time_hour'] = df['time'].map({'7AM': 7, '10AM': 10, '2PM': 14, '6PM': 18, '10PM': 22})
    df['expiration_hours'] = df['expiration'].map({'2h': 2, '1d': 24})
    age_order = {'below21': 0, '21': 1, '26': 2, '31': 3, '36': 4, '41': 5, '46': 6, '50plus': 7}
    income_order = {'Less than $12500': 0, '$12500 - $24999': 1, '$25000 - $37499': 2, '$37500 - $49999': 3, '$50000 - $62499': 4, '$62500 - $74999': 5, '$75000 - $87499': 6, '$87500 - $99999': 7, '$100000 or More': 8}
    education_order = {'Some High School': 0, 'High School Graduate': 1, 'Some college - no degree': 2, 'Associates degree': 3, 'Bachelors degree': 4, 'Graduate degree (Masters or Doctorate)': 5}
    freq_order = {'missing': -1, 'never': 0, 'less1': 1, '1~3': 2, '4~8': 3, 'gt8': 4}
    df['age'] = df['age'].map(age_order)
    df['income'] = df['income'].map(income_order)
    df['education'] = df['education'].map(education_order)
    for col in ['Bar', 'CoffeeHouse', 'CarryAway', 'RestaurantLessThan20', 'Restaurant20To50']:
        df[col] = df[col].fillna('missing')
        df[col] = df[col].map(freq_order)
    df['coupon_venue_freq'] = np.select(
        [df['coupon'] == 'Coffee House', df['coupon'] == 'Restaurant(<20)', df['coupon'] == 'Restaurant(20-50)', df['coupon'] == 'Carry out & Take away', df['coupon'] == 'Bar'],
        [df['CoffeeHouse'], df['RestaurantLessThan20'], df['Restaurant20To50'], df['CarryAway'], df['Bar']],
        default=-1
    )
    df['distance'] = df['toCoupon_GEQ15min'] + df['toCoupon_GEQ25min']
    return df
```

Feature code of experiment #4:

```python
def transform(df):
    df = df.copy()
    if 'toCoupon_GEQ5min' in df.columns:
        df = df.drop(columns=['toCoupon_GEQ5min'])
    df['time_hour'] = df['time'].map({'7AM': 7, '10AM': 10, '2PM': 14, '6PM': 18, '10PM': 22})
    df['expiration_hours'] = df['expiration'].map({'2h': 2, '1d': 24})
    age_order = {'below21': 0, '21': 1, '26': 2, '31': 3, '36': 4, '41': 5, '46': 6, '50plus': 7}
    income_order = {'Less than $12500': 0, '$12500 - $24999': 1, '$25000 - $37499': 2, '$37500 - $49999': 3, '$50000 - $62499': 4, '$62500 - $74999': 5, '$75000 - $87499': 6, '$87500 - $99999': 7, '$100000 or More': 8}
    education_order = {'Some High School': 0, 'High School Graduate': 1, 'Some college - no degree': 2, 'Associates degree': 3, 'Bachelors degree': 4, 'Graduate degree (Masters or Doctorate)': 5}
    freq_order = {'missing': -1, 'never': 0, 'less1': 1, '1~3': 2, '4~8': 3, 'gt8': 4}
    df['age'] = df['age'].map(age_order)
    df['income'] = df['income'].map(income_order)
    df['education'] = df['education'].map(education_order)
    for col in ['Bar', 'CoffeeHouse', 'CarryAway', 'RestaurantLessThan20', 'Restaurant20To50']:
        df[col] = df[col].fillna('missing')
        df[col] = df[col].map(freq_order)
    df['coupon_venue_freq'] = np.select(
        [df['coupon'] == 'Coffee House', df['coupon'] == 'Restaurant(<20)', df['coupon'] == 'Restaurant(20-50)', df['coupon'] == 'Carry out & Take away', df['coupon'] == 'Bar'],
        [df['CoffeeHouse'], df['RestaurantLessThan20'], df['Restaurant20To50'], df['CarryAway'], df['Bar']],
        default=-1
    )
    df['distance'] = df['toCoupon_GEQ15min'] + df['toCoupon_GEQ25min']
    return df
```

Feature code of experiment #5:

```python
def transform(df):
    df = df.copy()
    if 'toCoupon_GEQ5min' in df.columns:
        df = df.drop(columns=['toCoupon_GEQ5min'])
    df['time_hour'] = df['time'].map({'7AM': 7, '10AM': 10, '2PM': 14, '6PM': 18, '10PM': 22})
    df['expiration_hours'] = df['expiration'].map({'2h': 2, '1d': 24})
    age_order = {'below21': 0, '21': 1, '26': 2, '31': 3, '36': 4, '41': 5, '46': 6, '50plus': 7}
    income_order = {'Less than $12500': 0, '$12500 - $24999': 1, '$25000 - $37499': 2, '$37500 - $49999': 3, '$50000 - $62499': 4, '$62500 - $74999': 5, '$75000 - $87499': 6, '$87500 - $99999': 7, '$100000 or More': 8}
    education_order = {'Some High School': 0, 'High School Graduate': 1, 'Some college - no degree': 2, 'Associates degree': 3, 'Bachelors degree': 4, 'Graduate degree (Masters or Doctorate)': 5}
    freq_order = {'missing': -1, 'never': 0, 'less1': 1, '1~3': 2, '4~8': 3, 'gt8': 4}
    df['age_ord'] = df['age'].map(age_order)
    df['income_ord'] = df['income'].map(income_order)
    df['education_ord'] = df['education'].map(education_order)
    for col in ['Bar', 'CoffeeHouse', 'CarryAway', 'RestaurantLessThan20', 'Restaurant20To50']:
        df[col] = df[col].fillna('missing')
        df[col + '_ord'] = df[col].map(freq_order)
    df['coupon_venue_freq'] = np.select(
        [df['coupon'] == 'Coffee House', df['coupon'] == 'Restaurant(<20)', df['coupon'] == 'Restaurant(20-50)', df['coupon'] == 'Carry out & Take away', df['coupon'] == 'Bar'],
        [df['CoffeeHouse_ord'], df['RestaurantLessThan20_ord'], df['Restaurant20To50_ord'], df['CarryAway_ord'], df['Bar_ord']],
        default=-1
    )
    df['distance'] = df['toCoupon_GEQ15min'] + df['toCoupon_GEQ25min']
    return df
```

Feature code of experiment #6:

```python
def transform(df):
    df = df.copy()
    if 'toCoupon_GEQ5min' in df.columns:
        df = df.drop(columns=['toCoupon_GEQ5min'])
    df['time_hour'] = df['time'].map({'7AM': 7, '10AM': 10, '2PM': 14, '6PM': 18, '10PM': 22})
    df['expiration_hours'] = df['expiration'].map({'2h': 2, '1d': 24})
    age_order = {'below21': 0, '21': 1, '26': 2, '31': 3, '36': 4, '41': 5, '46': 6, '50plus': 7}
    income_order = {'Less than $12500': 0, '$12500 - $24999': 1, '$25000 - $37499': 2, '$37500 - $49999': 3, '$50000 - $62499': 4, '$62500 - $74999': 5, '$75000 - $87499': 6, '$87500 - $99999': 7, '$100000 or More': 8}
    education_order = {'Some High School': 0, 'High School Graduate': 1, 'Some college - no degree': 2, 'Associates degree': 3, 'Bachelors degree': 4, 'Graduate degree (Masters or Doctorate)': 5}
    freq_order = {'missing': -1, 'never': 0, 'less1': 1, '1~3': 2, '4~8': 3, 'gt8': 4}
    df['age_ord'] = df['age'].map(age_order)
    df['income_ord'] = df['income'].map(income_order)
    df['education_ord'] = df['education'].map(education_order)
    for col in ['Bar', 'CoffeeHouse', 'CarryAway', 'RestaurantLessThan20', 'Restaurant20To50']:
        df[col] = df[col].fillna('missing')
        df[col + '_ord'] = df[col].map(freq_order)
    df['coupon_venue_freq'] = np.select(
        [df['coupon'] == 'Coffee House', df['coupon'] == 'Restaurant(<20)', df['coupon'] == 'Restaurant(20-50)', df['coupon'] == 'Carry out & Take away', df['coupon'] == 'Bar'],
        [df['CoffeeHouse_ord'], df['RestaurantLessThan20_ord'], df['Restaurant20To50_ord'], df['CarryAway_ord'], df['Bar_ord']],
        default=-1
    )
    df['distance'] = df['toCoupon_GEQ15min'] + df['toCoupon_GEQ25min']
    return df
```

Feature code of experiment #7:

```python
def transform(df):
    df = df.copy()
    if 'toCoupon_GEQ5min' in df.columns:
        df = df.drop(columns=['toCoupon_GEQ5min'])
    time_hour = {'7AM': 7, '10AM': 10, '2PM': 14, '6PM': 18, '10PM': 22}
    df['time_hour'] = df['time'].map(time_hour)
    df['meal_time'] = df['time_hour'].map({7: 'breakfast', 10: 'morning', 14: 'lunch', 18: 'dinner', 22: 'night'})
    df['expiration_hours'] = df['expiration'].map({'2h': 2, '1d': 24})
    age_order = {'below21': 0, '21': 1, '26': 2, '31': 3, '36': 4, '41': 5, '46': 6, '50plus': 7}
    income_order = {'Less than $12500': 0, '$12500 - $24999': 1, '$25000 - $37499': 2, '$37500 - $49999': 3, '$50000 - $62499': 4, '$62500 - $74999': 5, '$75000 - $87499': 6, '$87500 - $99999': 7, '$100000 or More': 8}
    education_order = {'Some High School': 0, 'High School Graduate': 1, 'Some college - no degree': 2, 'Associates degree': 3, 'Bachelors degree': 4, 'Graduate degree (Masters or Doctorate)': 5}
    freq_order = {'missing': -1, 'never': 0, 'less1': 1, '1~3': 2, '4~8': 3, 'gt8': 4}
    df['age_ord'] = df['age'].map(age_order)
    df['income_ord'] = df['income'].map(income_order)
    df['education_ord'] = df['education'].map(education_order)
    for col in ['Bar', 'CoffeeHouse', 'CarryAway', 'RestaurantLessThan20', 'Restaurant20To50']:
        df[col] = df[col].fillna('missing')
        df[col + '_ord'] = df[col].map(freq_order)
    df['coupon_venue_freq'] = np.select(
        [df['coupon'] == 'Coffee House', df['coupon'] == 'Restaurant(<20)', df['coupon'] == 'Restaurant(20-50)', df['coupon'] == 'Carry out & Take away', df['coupon'] == 'Bar'],
        [df['CoffeeHouse_ord'], df['RestaurantLessThan20_ord'], df['Restaurant20To50_ord'], df['CarryAway_ord'], df['Bar_ord']],
        default=-1
    )
    df['distance'] = df['toCoupon_GEQ15min'] + df['toCoupon_GEQ25min']
    df['coupon_meal'] = df['coupon'].astype(str) + '_' + df['meal_time'].astype(str)
    df['coupon_expiration'] = df['coupon'].astype(str) + '_' + df['expiration'].astype(str)
    return df
```

## Agent research notes

### Before experiment 1

Review 1 — bottleneck: Unknown until baselines exist; likely nonlinear interactions among coupon, time, and demographic features plus categorical representation.

No experiments yet. Data is tabular binary with slight class imbalance (majority 0.568), 21 mostly categorical columns, small missingness, and validation SE 0.0096, so only differences above about 0.01 are meaningful. First experiments should establish a fast linear baseline and tune strong nonlinear models. Hist gradient boosting is likely the strongest single model; ExtraTrees adds a lower-variance tree model useful for later ensembling. Search spaces are kept to 2-4 important parameters and modest trial counts to stay within time.

Review 2 — bottleneck: Unknown until baselines exist; likely nonlinear interactions among coupon, time, and demographic features plus categorical representation.

No experiments yet. Data is tabular binary with slight class imbalance (majority 0.568), 21 mostly categorical columns, small missingness, and validation SE 0.0096, so only differences above about 0.01 are meaningful. First experiments should establish a fast linear baseline and tune strong nonlinear models. Hist gradient boosting is likely the strongest single model; ExtraTrees adds a lower-variance tree model useful for later ensembling. Search spaces are kept to 2-4 important parameters and modest trial counts to stay within time.

Decision: No experiments yet. Hist gradient boosting is usually the strongest single tabular model and supports native categoricals; tuning its key parameters with CV is the highest expected gain. I include low-risk row-wise ordinal encoding of clearly ordered categoricals (age, income, education, visit frequency) and drop the constant column toCoupon_GEQ5min. Logistic and ExtraTrees are deferred: logistic is likely weaker, ExtraTrees can be added later for ensemble diversity.

### Before experiment 2

Review 1 — bottleneck: Overfitting and lack of model diversity; key coupon/time/expiration/CoffeeHouse interactions are likely underused.

Single HGB with ordinal encoding reaches 0.7522 (SE 0.0096). It overfits: train sample accuracy 0.9055 vs validation 0.7522 (gap 0.153), and class 0 recall is only 0.669 vs 0.815 for class 1. Permutation importance shows coupon dominates (0.1357), followed by CoffeeHouse, time, expiration, occupation. Weak slices include Retired, high income, age 41, and low restaurant frequency. The main opportunity is not more HGB tuning alone but diversity for ensembling and explicit interactions among the top features. Differences below about 0.01 are noise.

Review 2 — bottleneck: Overfitting and lack of model diversity; key coupon/time/expiration/CoffeeHouse interactions are likely underused.

Single HGB with ordinal encoding reaches 0.7522 (SE 0.0096). It overfits: train sample accuracy 0.9055 vs validation 0.7522 (gap 0.153), and class 0 recall is only 0.669 vs 0.815 for class 1. Permutation importance shows coupon dominates (0.1357), followed by CoffeeHouse, time, expiration, occupation. Weak slices include Retired, high income, age 41, and low restaurant frequency. The main opportunity is not more HGB tuning alone but diversity for ensembling and explicit interactions among the top features. Differences below about 0.01 are noise.

Decision: The current HGB is best at 0.7522 but overfits (train 0.9055 vs validation 0.7522). The runner checks show explicit interaction features have much higher mutual information with the label than the original coupon column (coupon_CoffeeHouse 0.064, coupon_time 0.059, coupon_expiration 0.052 vs coupon 0.037), so adding them to HGB is the highest expected gain. I start the search from the previous best HGB hyperparameters and tune learning_rate, max_leaf_nodes, min_samples_leaf, and l2_regularization to control overfitting. ExtraTrees is deferred: it is likely weaker solo and is mainly useful later for ensemble diversity.

### Before experiment 3

Review 1 — bottleneck: Overfitting and lack of model diversity; high-cardinality interactions hurt.

Best HGB (exp1) has validation accuracy 0.7522 (SE 0.0096) but overfits: train sample 0.9055 vs validation 0.7522, and class-0 recall is only 0.669 vs class-1 0.815. Exp2's high-cardinality string interactions lowered validation to 0.735 (significant) and averaging exp1+exp2 gave no gain (0.7522), so those interactions are not useful. Top features remain coupon, CoffeeHouse, time, expiration, occupation. The main need is diversity and lower-cardinality domain features rather than more HGB tuning alone.

Review 2 — bottleneck: Overfitting and lack of model diversity; high-cardinality interactions hurt.

Best HGB (exp1) has validation accuracy 0.7522 (SE 0.0096) but overfits: train sample 0.9055 vs validation 0.7522, and class-0 recall is only 0.669 vs class-1 0.815. Exp2's high-cardinality string interactions lowered validation to 0.735 (significant) and averaging exp1+exp2 gave no gain (0.7522), so those interactions are not useful. Top features remain coupon, CoffeeHouse, time, expiration, occupation. The main need is diversity and lower-cardinality domain features rather than more HGB tuning alone.

Decision: Best HGB (exp1) has 0.7522 but overfits (train 0.9055 vs val 0.7522). Exp2's high-cardinality string interactions lowered validation to 0.735, so I avoid those. Candidate 2 adds low-cardinality numeric domain features: coupon_venue_freq has MI 0.064 vs coupon 0.037, plus time_hour, expiration_hours, and distance. This targets the strongest signal while reducing overfitting risk. ExtraTrees/MLP are deferred for later ensemble diversity.

### Before experiment 4

Review 1 — bottleneck: Overfitting and low class-0 recall; lack of diverse models; current improvements are noise.

Best exp3 0.7557 is only 0.0035 above exp1 (SE 0.0095), so the feature change is not yet a real gain. Exp2 high-cardinality interactions hurt. Exp3 still overfits (train 0.876 vs val 0.7557) and class 0 recall is 0.655 vs 0.832. Averaging exp1+exp3 gives 0.7576, +0.0019, within noise, so current ensemble gain is not meaningful. Need a different model family or targeted regularization, not more HGB tuning.

Review 2 — bottleneck: Overfitting and low class-0 recall; lack of diverse models; current improvements are noise.

Best exp3 0.7557 is only 0.0035 above exp1 (SE 0.0095), so the feature change is not yet a real gain. Exp2 high-cardinality interactions hurt. Exp3 still overfits (train 0.876 vs val 0.7557) and class 0 recall is 0.655 vs 0.832. Averaging exp1+exp3 gives 0.7576, +0.0019, within noise, so current ensemble gain is not meaningful. Need a different model family or targeted regularization, not more HGB tuning.

Decision: Current best HGB (exp3, 0.7557) is only 0.0035 above exp1, within the 0.0095 validation SE, and exp1+exp3 averaging gives 0.7576, also within noise. The most plausible real gain is model diversity: ExtraTrees is a decorrelated tree family that may disagree with HGB enough to improve a later ensemble. I use the exp3 feature set, which had the strongest low-cardinality feature (coupon_venue_freq MI 0.064), and search key ExtraTrees regularization parameters. The previous ExtraTrees candidate was rejected only because search.max_depth used choices; fixed to a valid low/high range inside the catalog.

### Before experiment 5

Review 1 — bottleneck: Overfitting and limited model diversity; categorical encoding/class imbalance may be hurting class 0 and weak slices.

Best HGB 0.7557 (SE 0.0095); exp1/exp3 differences are noise. HGB still overfits (train 0.876 vs val 0.7557) and class 0 recall is 0.655 vs 0.832. Weak slices: Retired, age 41/36, high income. Extra trees 0.7414 and averaging with HGB gives 0.7532, so tree diversity alone doesn't help. The next highest-value tests are (1) whether HGB's ordinal encoding of age/income/education/frequency discards useful categorical structure and whether balanced class weight helps weak slices, and (2) whether an MLP provides a genuinely different model for a later ensemble.

Review 2 — bottleneck: Overfitting and limited model diversity; categorical encoding/class imbalance may be hurting class 0 and weak slices.

Best HGB 0.7557 (SE 0.0095); exp1/exp3 differences are noise. HGB still overfits (train 0.876 vs val 0.7557) and class 0 recall is 0.655 vs 0.832. Weak slices: Retired, age 41/36, high income. Extra trees 0.7414 and averaging with HGB gives 0.7532, so tree diversity alone doesn't help. The next highest-value tests are (1) whether HGB's ordinal encoding of age/income/education/frequency discards useful categorical structure and whether balanced class weight helps weak slices, and (2) whether an MLP provides a genuinely different model for a later ensemble.

Decision: Best HGB exp3 0.7557 is only noise above exp1, and it still overfits (train 0.876 vs val 0.7557) with class-0 recall 0.655. The reviews' HGB candidate is the highest-value next test: it keeps native categoricals for age/income/education/frequency instead of only ordinal encoding, adds the strong coupon_venue_freq feature, and searches class_weight plus regularization. I widen the search to include exp3's best region (max_leaf_nodes up to 128, min_samples_leaf from 5, l2 0-20) and start from exp3's best parameters so the first trial directly measures the feature change. MLP/ensemble diversity is deferred because ExtraTrees already showed no meaningful ensemble gain and MLP solo is unlikely to beat HGB.

### Before experiment 6

Review 1 — bottleneck: HGB overfitting and weak class-0/slice performance; recent validation differences are noise.

Best exp5 HGB 0.7601 is only 0.0044 above exp3 (SE 0.0095), so not a real gain. Averaging exp3+exp5 gives 0.7655, +0.0054, also within noise, so an ensemble is not yet justified. HGB still overfits (train 0.877 vs val 0.7601) and class-0 recall is 0.660 vs 0.836. Weak slices remain Retired, age 36/41, high income, Restaurant(20-50), Bar less1. ExtraTrees added no ensemble gain. The main opportunity is targeted low-cardinality features for weak slices plus stronger regularization, and a genuinely different model family for possible diversity.

Review 2 — bottleneck: HGB overfitting and weak class-0/slice performance; recent validation differences are noise.

Best exp5 HGB 0.7601 is only 0.0044 above exp3 (SE 0.0095), so not a real gain. Averaging exp3+exp5 gives 0.7655, +0.0054, also within noise, so an ensemble is not yet justified. HGB still overfits (train 0.877 vs val 0.7601) and class-0 recall is 0.660 vs 0.836. Weak slices remain Retired, age 36/41, high income, Restaurant(20-50), Bar less1. ExtraTrees added no ensemble gain. The main opportunity is targeted low-cardinality features for weak slices plus stronger regularization, and a genuinely different model family for possible diversity.

Decision: Best exp5 HGB 0.7601 (SE 0.0095) still overfits (train 0.877 vs val 0.7601). Exp5 searched max_iter 400 and chose lr 0.066; lower learning rates with more boosting iterations were not explored. I keep the proven exp5 feature set (coupon_venue_freq MI 0.064) and search a lower-lr/higher-regularization region with max_iter 1000. The reviewed weak-slice flags have very low MI (<=0.004), so I avoid them; MLP diversity is deferred.

### Before experiment 7

Review 1 — bottleneck: HGB overfitting and weak class-0/slice performance; validation differences are noise.

Best exp5 0.7601 and exp6 0.75862 differ by 0.0015, far below SE 0.0095; all top HGB differences are noise. ExtraTrees is lower. Ensemble exp3+exp5 gives 0.7655 (+0.0054), within noise, so not justified. HGB still overfits (train ~0.877 vs val ~0.760) and class 0 recall ~0.66 vs 0.836. Weak slices: Retired, age 36/41, high income, Restaurant(20-50), Bar less1. Permutation importance: coupon_venue_freq, coupon, time, expiration, occupation. Lower-lr/higher-reg search didn't help. With one experiment left, the best test is whether low-cardinality domain interactions (meal time, coupon-expiration) and weak-slice flags can improve HGB without overfitting.

Review 2 — bottleneck: HGB overfitting and weak class-0/slice performance; validation differences are noise.

Best exp5 0.7601 and exp6 0.75862 differ by 0.0015, far below SE 0.0095; all top HGB differences are noise. ExtraTrees is lower. Ensemble exp3+exp5 gives 0.7655 (+0.0054), within noise, so not justified. HGB still overfits (train ~0.877 vs val ~0.760) and class 0 recall ~0.66 vs 0.836. Weak slices: Retired, age 36/41, high income, Restaurant(20-50), Bar less1. Permutation importance: coupon_venue_freq, coupon, time, expiration, occupation. Lower-lr/higher-reg search didn't help. With one experiment left, the best test is whether low-cardinality domain interactions (meal time, coupon-expiration) and weak-slice flags can improve HGB without overfitting.

Decision: Best exp5 0.7601 and exp6 0.75862 differ by noise (SE 0.0095). The strongest untested signals are coupon_meal (MI 0.059) and coupon_expiration (MI 0.052), much higher than raw time/expiration. I drop the proposed weak-slice flags because their MI is near zero. Search regularizes to avoid exp2-style overfit from high-cardinality interactions. MLP is unlikely to beat HGB and no ensemble can be run afterward.


## Selection and final model

- Stop: max_experiments_reached — Experiment limit reached
- Selected experiment #7 (`hist_gradient_boosting`), validation accuracy = 0.7645
- Selection rule: highest validation accuracy (0.7645); one standard error on 2030 validation rows = 0.0094
- Final model refit on train + validation: True
- Final model file: `final_model.joblib`
- **Test accuracy = 0.7714** (all: accuracy 0.7714, f1_macro 0.7649, balanced_accuracy 0.7630)

## LLM usage

- Model: `DeepSeek-V4-Pro`; calls: 26; calls with unknown usage (booked at their worst-case cost): 0
- Tokens: input 425787, output 374712
- Price (RMB per million tokens): input 8.869344, output 26.608032 (verified)
- Listed price: USD 1.32 / 3.96 per million tokens; source: https://api-docs.deepseek.com/quick_start/pricing/
- **Cost: 13.746800260512 RMB** of a 20 RMB budget
