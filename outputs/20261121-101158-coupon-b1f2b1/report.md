# Run 20261121-101158-coupon-b1f2b1

- Mode: **formal**, planner: **llm**, elapsed: 59.4 min
- Task: tabular / binary, metric: `accuracy`
- Hardware: {"cpu_cores": 16, "gpu": true, "gpu_name": "NVIDIA GeForce RTX 5060", "gpu_memory_gb": 7.9}

## Experiments

| # | Algorithm | Validation accuracy | Runtime (s) | Status | Reason given by the planner |
|---:|---|---:|---:|---|---|
| 1 | `hist_gradient_boosting` | 0.7463 | 18.5 | success | No experiments yet, so the first priority is a strong tabular baseline. Histogram gradient boosting is usually the strongest single model on tabular data and has native categorical support, so it is a better first choice than the random-forest ordinal-encoding candidate. A small Optuna search over t |
| 2 | `hist_gradient_boosting` | 0.7399 | 15.6 | success | Experiment 1 HGB is 0.74631 (SE 0.0097). Permutation importance shows coupon dominates (0.116) with CoffeeHouse/time/expiration next, so explicit coupon-context interactions are the most promising representation change. The runner check shows the new interaction columns have higher training MI than  |
| 3 | `extra_trees` | 0.7537 | 69.9 | success | Best is experiment 1 HGB at 0.74631 (SE 0.0097). Experiment 2's data/ordinal change scored 0.7399, 0.0064 below best, so it is noise and does not justify another data-only HGB run. The weak-slice flag candidate has low training MI (0.0041 or less) and is unlikely to beat the best by more than one SE |
| 4 | `extra_trees` | 0.7552 | 74.9 | success | Best is experiment 3 extra_trees at 0.75369, only 0.00738 above HGB and within the 0.0096 SE. The most promising untested representation is coupon_visit_freq, which directly maps coupon to the corresponding venue-frequency column; the runner check shows MI 0.06401 vs 0.03655 for raw coupon. Applying |
| 5 | `random_forest` | 0.7621 | 63.3 | success | Best is experiment 4 extra_trees at 0.75517 (SE 0.0095). Its gain over experiment 3 is only 0.00148, so the representation is not proven, but coupon_visit_freq has high MI and is the top permutation feature. With one experiment left, random_forest is the only untried strong tree family and a model-d |

Parameters of each experiment:

- #1 `hist_gradient_boosting` {"learning_rate": 0.06, "max_iter": 400, "max_leaf_nodes": 31, "min_samples_leaf": 20, "l2_regularization": 0.0, "early_stopping": true, "class_weight": "none"} seed 42 — searched 11 trials (9 pruned) in 18.2 s; chose {'learning_rate': 0.11874157920283407, 'max_leaf_nodes': 39, 'l2_regularization': 0.9168940609572835, 'max_iter': 727}
  - search space: {"parameters": {"learning_rate": {"low": 0.02, "high": 0.2, "log": true}, "max_leaf_nodes": {"low": 8, "high": 64, "log": false}, "l2_regularization": {"low": 0.0, "high": 10.0, "log": false}, "max_iter": {"low": 100, "high": 800, "log": false}}, "trials": 20, "folds": 3, "max_minutes": 20}
  - search (train-split CV): 11 trials, 9 pruned, 18.2 s; {"cv_accuracy_of_fixed_parameters": 0.72724, "best_cv_accuracy": 0.73586, "best_cv_fold_scores": [0.73577, 0.73023, 0.74159]}; chosen {"learning_rate": 0.11874157920283407, "max_leaf_nodes": 39, "l2_regularization": 0.9168940609572835, "max_iter": 727}
  - fit: {"train_accuracy_on_sample": 0.855, "validation_accuracy": 0.7463, "generalization_gap": 0.1087}
- #2 `hist_gradient_boosting` {"learning_rate": 0.11874157920283407, "max_iter": 727, "max_leaf_nodes": 39, "min_samples_leaf": 20, "l2_regularization": 0.9168940609572835, "early_stopping": true, "class_weight": "none"} seed 42 — searched 12 trials (8 pruned) in 15.0 s; chose {'learning_rate': 0.047377279007281566, 'max_leaf_nodes': 62, 'l2_regularization': 7.319939418114051, 'max_iter': 519}
  - search space: {"parameters": {"learning_rate": {"low": 0.02, "high": 0.2, "log": true}, "max_leaf_nodes": {"low": 8, "high": 64, "log": false}, "l2_regularization": {"low": 0.0, "high": 10.0, "log": false}, "max_iter": {"low": 100, "high": 800, "log": false}}, "trials": 20, "folds": 3, "max_minutes": 20}
  - search (train-split CV): 12 trials, 8 pruned, 15.0 s; {"cv_accuracy_of_fixed_parameters": 0.72219, "best_cv_accuracy": 0.72822, "best_cv_fold_scores": [0.73466, 0.72284, 0.72717]}; chosen {"learning_rate": 0.047377279007281566, "max_leaf_nodes": 62, "l2_regularization": 7.319939418114051, "max_iter": 519}
  - fit: {"train_accuracy_on_sample": 0.8695, "validation_accuracy": 0.7399, "generalization_gap": 0.1296}
  - versus best: {"best_experiment_id": 1, "prediction_disagreement": 0.1187, "validation_accuracy_of_average": 0.7478}
- #3 `extra_trees` {"n_estimators": 400, "max_depth": 0, "min_samples_leaf": 1, "max_features": 0.3, "class_weight": "none"} seed 42 — searched 9 trials (11 pruned) in 65.3 s; chose {'max_depth': 26, 'min_samples_leaf': 2, 'max_features': 0.19863136517869714, 'n_estimators': 408}
  - search space: {"parameters": {"max_depth": {"low": 0, "high": 64, "log": false}, "min_samples_leaf": {"low": 1, "high": 50, "log": false}, "max_features": {"low": 0.05, "high": 1.0, "log": false}, "n_estimators": {"low": 50, "high": 1000, "log": false}}, "trials": 20, "folds": 3, "max_minutes": 20}
  - search (train-split CV): 9 trials, 11 pruned, 65.3 s; {"cv_accuracy_of_fixed_parameters": 0.73426, "best_cv_accuracy": 0.74091, "best_cv_fold_scores": [0.73799, 0.73836, 0.7464]}; chosen {"max_depth": 26, "min_samples_leaf": 2, "max_features": 0.19863136517869714, "n_estimators": 408}
  - fit: {"train_accuracy_on_sample": 0.99, "validation_accuracy": 0.7537, "generalization_gap": 0.2363}
  - versus best: {"best_experiment_id": 1, "prediction_disagreement": 0.1286, "validation_accuracy_of_average": 0.7502}
- #4 `extra_trees` {"n_estimators": 408, "max_depth": 26, "min_samples_leaf": 2, "max_features": 0.19863136517869714, "class_weight": "none"} seed 42 — searched 10 trials (10 pruned) in 70.0 s; chose {'max_depth': 26, 'min_samples_leaf': 2, 'max_features': 0.19863136517869714, 'n_estimators': 408}
  - search space: {"parameters": {"max_depth": {"low": 0, "high": 64, "log": false}, "min_samples_leaf": {"low": 1, "high": 50, "log": false}, "max_features": {"low": 0.05, "high": 1.0, "log": false}, "n_estimators": {"low": 50, "high": 1000, "log": false}}, "trials": 20, "folds": 3, "max_minutes": 20}
  - search (train-split CV): 10 trials, 10 pruned, 70.0 s; {"cv_accuracy_of_fixed_parameters": 0.73894, "best_cv_accuracy": 0.73894, "best_cv_fold_scores": [0.74169, 0.7354, 0.73974]}; chosen {"max_depth": 26, "min_samples_leaf": 2, "max_features": 0.19863136517869714, "n_estimators": 408}
  - fit: {"train_accuracy_on_sample": 0.9885, "validation_accuracy": 0.7552, "generalization_gap": 0.2333}
  - versus best: {"best_experiment_id": 3, "prediction_disagreement": 0.0448, "validation_accuracy_of_average": 0.7547}
- #5 `random_forest` {"n_estimators": 400, "max_depth": 0, "min_samples_leaf": 1, "max_features": 0.3, "class_weight": "none"} seed 42 — searched 10 trials (10 pruned) in 57.6 s; chose {'max_depth': 0, 'min_samples_leaf': 1, 'max_features': 0.3, 'n_estimators': 400}
  - search space: {"parameters": {"max_depth": {"low": 0, "high": 64, "log": false}, "min_samples_leaf": {"low": 1, "high": 50, "log": false}, "max_features": {"low": 0.05, "high": 1.0, "log": false}, "n_estimators": {"low": 50, "high": 1000, "log": false}}, "trials": 20, "folds": 3, "max_minutes": 20}
  - search (train-split CV): 10 trials, 10 pruned, 57.6 s; {"cv_accuracy_of_fixed_parameters": 0.7451, "best_cv_accuracy": 0.7451, "best_cv_fold_scores": [0.74649, 0.74169, 0.74713]}; chosen {"max_depth": 0, "min_samples_leaf": 1, "max_features": 0.3, "n_estimators": 400}
  - fit: {"train_accuracy_on_sample": 0.9925, "validation_accuracy": 0.7621, "generalization_gap": 0.2304}
  - versus best: {"best_experiment_id": 4, "prediction_disagreement": 0.0335, "validation_accuracy_of_average": 0.7571}

Feature code of experiment #1:

```python
def transform(df):
    df = df.copy()
    df = df.drop(columns=['toCoupon_GEQ5min', 'direction_opp'])
    return df
```

Feature code of experiment #2:

```python
def transform(df):
    df = df.copy()
    df = df.drop(columns=['toCoupon_GEQ5min', 'direction_opp'])
    freq_order = {'never': 0, 'less1': 1, '1~3': 2, '4~8': 3, 'gt8': 4}
    for col in ['Bar', 'CoffeeHouse', 'CarryAway', 'RestaurantLessThan20', 'Restaurant20To50']:
        df[col] = df[col].map(freq_order)
    age_order = {'below21': 0, '21': 1, '26': 2, '31': 3, '36': 4, '41': 5, '46': 6, '50plus': 7}
    df['age'] = df['age'].map(age_order)
    income_order = {'Less than $12500': 0, '$12500 - $24999': 1, '$25000 - $37499': 2, '$37500 - $49999': 3, '$50000 - $62499': 4, '$62500 - $74999': 5, '$75000 - $87499': 6, '$87500 - $99999': 7, '$100000 or More': 8}
    df['income'] = df['income'].map(income_order)
    time_order = {'7AM': 7, '10AM': 10, '2PM': 14, '6PM': 18, '10PM': 22}
    df['time'] = df['time'].map(time_order)
    df['expiration'] = df['expiration'].map({'2h': 2, '1d': 24})
    df['coupon_time'] = df['coupon'].map(str) + '_' + df['time'].map(str)
    df['coupon_expiration'] = df['coupon'].map(str) + '_' + df['expiration'].map(str)
    df['coupon_CoffeeHouse'] = df['coupon'].map(str) + '_' + df['CoffeeHouse'].map(str)
    return df
```

Feature code of experiment #3:

```python
def transform(df):
    df = df.copy()
    df = df.drop(columns=['toCoupon_GEQ5min', 'direction_opp'])
    return df
```

Feature code of experiment #4:

```python
def transform(df):
    df = df.copy()
    df = df.drop(columns=['toCoupon_GEQ5min', 'direction_opp'])
    conditions = [
        df['coupon'] == 'Coffee House',
        df['coupon'] == 'Restaurant(<20)',
        df['coupon'] == 'Restaurant(20-50)',
        df['coupon'] == 'Carry out & Take away',
        df['coupon'] == 'Bar'
    ]
    choices = [df['CoffeeHouse'], df['RestaurantLessThan20'], df['Restaurant20To50'], df['CarryAway'], df['Bar']]
    df['coupon_visit_freq'] = np.select(conditions, choices, default='never')
    df['coupon_time'] = df['coupon'].astype(str) + '_' + df['time'].astype(str)
    df['coupon_expiration'] = df['coupon'].astype(str) + '_' + df['expiration'].astype(str)
    return df
```

Feature code of experiment #5:

```python
def transform(df):
    df = df.copy()
    df = df.drop(columns=['toCoupon_GEQ5min', 'direction_opp'])
    conditions = [
        df['coupon'] == 'Coffee House',
        df['coupon'] == 'Restaurant(<20)',
        df['coupon'] == 'Restaurant(20-50)',
        df['coupon'] == 'Carry out & Take away',
        df['coupon'] == 'Bar'
    ]
    choices = [df['CoffeeHouse'], df['RestaurantLessThan20'], df['Restaurant20To50'], df['CarryAway'], df['Bar']]
    df['coupon_visit_freq'] = np.select(conditions, choices, default='never')
    df['coupon_time'] = df['coupon'].astype(str) + '_' + df['time'].astype(str)
    df['coupon_expiration'] = df['coupon'].astype(str) + '_' + df['expiration'].astype(str)
    return df
```

## Agent research notes

### Before experiment 1

Review 1 — bottleneck: No trained model yet; the main limitation is lack of a strong baseline. The data also has constant/redundant columns and ordered categoricals that may benefit from representation cleanup.

No experiments yet. The data is tabular binary with 8117 train rows, 2030 validation rows, 21 columns, and very low missingness (0.0029). Majority fraction is 0.5684, so chance accuracy is about 0.5684; validation SE is 0.0096. Two columns are useless or redundant: toCoupon_GEQ5min is constant, and direction_opp is the complement of direction_same. Most predictors are low-cardinality categoricals, and several frequency columns have a natural order. The first priority is a strong nonlinear baseline with native categorical support: hist gradient boosting with a small Optuna search. The second priority is representation cleanup and ordinal encoding using a different tree family to test whether ordered encodings help. Training-only tweaks are premature because no model has been trained yet.

Decision: No experiments yet, so the first priority is a strong tabular baseline. Histogram gradient boosting is usually the strongest single model on tabular data and has native categorical support, so it is a better first choice than the random-forest ordinal-encoding candidate. A small Optuna search over the key HGB parameters should find a configuration near the achievable accuracy. I also drop the verified constant column toCoupon_GEQ5min and the redundant complement direction_opp, which is safe and removes useless inputs.

### Before experiment 2

Review 1 — bottleneck: Feature representation: coupon dominates and its interactions with time/expiration/CoffeeHouse are likely underused; secondary bottleneck is lack of a diverse strong model for future ensembling.

Only one strong HGB baseline exists (validation accuracy 0.74631, SE 0.0097). It overfits moderately (train 0.855 vs validation 0.7463) and is weaker on class 0 (recall 0.6301 vs 0.8345). Coupon dominates permutation importance (0.116), with CoffeeHouse/time/expiration next, so coupon-context interactions are the most promising representation hypothesis. A different tree family is worth one model-category run for diversity, though likely within one SE of HGB. Training category is not proposed: experiment 1 already searched HGB's key training parameters, and class_weight balanced would target class 0 recall but accuracy is the metric and class 1 is the majority, so it is unlikely to beat the best by more than one SE.

Decision: Experiment 1 HGB is 0.74631 (SE 0.0097). Permutation importance shows coupon dominates (0.116) with CoffeeHouse/time/expiration next, so explicit coupon-context interactions are the most promising representation change. The runner check shows the new interaction columns have higher training MI than the original coupon column. Extra trees is a diverse model but unlikely to beat HGB by more than one SE on its own; a representation gain on the strongest family is more valuable now.

### Before experiment 3

Review 1 — bottleneck: Model diversity and overfitting: HGB is strong but overfits moderately and class 0 recall is weak; representation changes did not help.

Best is experiment 1 HGB at validation accuracy 0.74631 (SE 0.0097). Experiment 2's ordinal/interaction representation scored 0.7399, 0.0064 below best, so that data change is noise or slightly harmful; its generalization gap also widened to 0.1296 vs 0.1087. Coupon remains dominant in permutation importance (0.116), with CoffeeHouse/time/expiration next. Class 0 recall is weaker (0.6301 vs 0.8345). The main remaining opportunity is a diverse strong model, not more HGB training tweaks: experiment 1 already searched HGB and experiment 2's search did not improve. A data candidate targeting weak slices is plausible but hand flags rarely move tree models more than one SE. Training category is not proposed: exp1 already tuned HGB, and class_weight balanced would target class 0 but accuracy is the metric and the expected gain is below one SE.

Decision: Best is experiment 1 HGB at 0.74631 (SE 0.0097). Experiment 2's data/ordinal change scored 0.7399, 0.0064 below best, so it is noise and does not justify another data-only HGB run. The weak-slice flag candidate has low training MI (0.0041 or less) and is unlikely to beat the best by more than one SE. The strongest remaining move is a diverse strong model: extra_trees is a different tree family from HGB and, if it disagrees enough, can later form a useful ensemble. A small Optuna search over key extra_trees parameters is cheap and more informative than a single hand-picked setting.

### Before experiment 4

Review 1 — bottleneck: Representation: the coupon-venue frequency interaction is not explicitly encoded; best ET also overfits and misses class 0.

Best ET 0.75369 is only 0.00738 above HGB 0.74631, within SE 0.0096, so no family is clearly superior. ET overfits heavily (train 0.99 vs val 0.7537) and class 0 recall is weak (0.6553 vs 0.8284), so errors are concentrated in class 0. Coupon and CoffeeHouse dominate permutation importance, and coupon types map directly to the five frequency columns; a row-wise coupon_visit_freq feature is the most promising untested representation. Exp2's ordinal+interaction representation did not help, but it confounded ordinal encoding with interactions and did not include this direct frequency match. Training category is weakest: exp3 already searched ET's key parameters; only class_weight remains untested and accuracy metric makes a large gain unlikely. Model diversity is limited to random_forest, likely within one SE but worth one run.

Decision: Best is experiment 3 extra_trees at 0.75369, only 0.00738 above HGB and within the 0.0096 SE. The most promising untested representation is coupon_visit_freq, which directly maps coupon to the corresponding venue-frequency column; the runner check shows MI 0.06401 vs 0.03655 for raw coupon. Applying this representation to the best family (extra_trees) with a search directly targets the best score, unlike the HGB/RF candidates that would likely remain within noise of ET. I keep raw categoricals and add coupon_time/coupon_expiration as well, since exp2's drop was confounded with ordinal encoding and these interactions also have high MI.

### Before experiment 5

Review 1 — bottleneck: Overfitting and weak class 0; the coupon_visit_freq representation is strong but only tested on extra_trees.

Best is experiment 4 extra_trees at validation accuracy 0.75517, only 0.00148 above experiment 3 and 0.00886 above HGB, all within the 0.0095 standard error. Experiment 4 overfits heavily (train 0.9885 vs validation 0.7552) and class 0 recall is weak (0.6473 vs 0.8371). The direct coupon_visit_freq representation is the top permutation feature (0.0822), so the representation is useful but only tested on extra_trees. With one experiment left, the most prudent candidates are: (1) random_forest with experiment 4's feature code, the last untuned strong tree family; and (2) HGB with experiment 4's feature code, since HGB overfits less and may use the representation differently. Training is not proposed: extra_trees was already searched, and class_weight/regularization tweaks are unlikely to beat the best by more than one standard error. Averaging near-identical ET runs is also not useful: experiment 4 vs experiment 3 average is 0.7547, below 0.75517.

Decision: Best is experiment 4 extra_trees at 0.75517 (SE 0.0095). Its gain over experiment 3 is only 0.00148, so the representation is not proven, but coupon_visit_freq has high MI and is the top permutation feature. With one experiment left, random_forest is the only untried strong tree family and a model-diversity move. HGB with the same features is less promising because experiment 2's HGB interaction run scored 0.7399, below HGB baseline 0.74631. A small Optuna search over RF key parameters is cheap and gives the best chance to match or slightly beat extra_trees.


## Selection and final model

- Stop: max_experiments_reached — Experiment limit reached
- Selected experiment #5 (`random_forest`), validation accuracy = 0.7621
- Selection rule: highest validation accuracy (0.7621); one standard error on 2030 validation rows = 0.0095
- Final model refit on train + validation: True
- Final model file: `final_model.joblib`
- **Test accuracy = 0.7639** (all: accuracy 0.7639, f1_macro 0.7572, balanced_accuracy 0.7554)

## LLM usage

- Model: `DeepSeek-V4-Pro`; calls: 11; calls with unknown usage (booked at their worst-case cost): 0
- Tokens: input 133336, output 106048
- Price (RMB per million tokens): input 8.869344, output 26.608032 (verified)
- Listed price: USD 1.32 / 3.96 per million tokens; source: https://api-docs.deepseek.com/quick_start/pricing/
- **Cost: 4.004331429120 RMB** of a 20 RMB budget
