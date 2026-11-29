# Run 20261120-061907-coupon-2262cb

- Mode: **formal**, planner: **llm**, elapsed: 85.0 min
- Task: tabular / binary, metric: `accuracy`
- Hardware: {"cpu_cores": 16, "gpu": true, "gpu_name": "NVIDIA GeForce RTX 5060", "gpu_memory_gb": 7.9}

## Experiments

| # | Algorithm | Validation accuracy | Runtime (s) | Status | Reason given by the planner |
|---:|---|---:|---:|---|---|
| 1 | `hist_gradient_boosting` | 0.7512 | 58.9 | success | No experiments have been run yet, so the first priority is a strong tuned baseline. Histogram gradient boosting is likely the strongest single tabular model and has native categorical support, which suits the many categorical columns. A cross-validation search over learning_rate, max_leaf_nodes, min |
| 2 | `hist_gradient_boosting` | 0.7631 | 173.2 | success | Experiment 1 (hist gradient boosting, validation accuracy 0.75123) overfits (gap 0.0943) and has weak class-0 recall (0.6484). Permutation importance shows coupon (0.1265) and CoffeeHouse (0.0528) dominate, and weakest slices are Retired and Restaurant(20-50). The runner's feature checks show strong |
| 3 | `random_forest` | 0.7586 | 440.7 | success | Only boosted trees have been tried; best is experiment 2 at validation accuracy 0.76305. The gain over experiment 1 is 0.01182, about 1.3 validation SE (0.0094), so real but modest. Averaging experiments 1 and 2 gives 0.7621, below the best single model, so an ensemble is not yet justified. The data |
| 4 | `hist_gradient_boosting` | 0.7640 | 155.5 | success | Best is experiment 2 (hist GB, validation accuracy 0.76305); experiment 3 RF is 0.75862, within the 0.0094 validation SE, and the exp2+exp3 average is only 0.764 (+0.00095), so an ensemble is not justified yet. Experiment 2 still overfits (generalization gap 0.1259) and class 0 recall is 0.6484. The |

Parameters of each experiment:

- #1 `hist_gradient_boosting` {"learning_rate": 0.06, "max_iter": 600, "max_leaf_nodes": 31, "min_samples_leaf": 20, "l2_regularization": 0.0, "early_stopping": true, "class_weight": "none"} seed 42 — searched 12 trials (18 pruned) in 58.1 s; chose {'learning_rate': 0.09769719544992438, 'max_leaf_nodes': 27, 'min_samples_leaf': 16, 'l2_regularization': 0.230211479600468}
  - search space: {"parameters": {"learning_rate": {"low": 0.01, "high": 0.2, "log": true}, "max_leaf_nodes": {"low": 8, "high": 64, "log": false}, "min_samples_leaf": {"low": 10, "high": 100, "log": true}, "l2_regularization": {"low": 0.01, "high": 10.0, "log": true}}, "trials": 30, "folds": 3, "max_minutes": 20}
  - search (train-split CV): 12 trials, 18 pruned, 58.1 s; {"cv_accuracy_of_fixed_parameters": 0.73192, "best_cv_accuracy": 0.73389, "best_cv_fold_scores": [0.73762, 0.72764, 0.73641]}; chosen {"learning_rate": 0.09769719544992438, "max_leaf_nodes": 27, "min_samples_leaf": 16, "l2_regularization": 0.230211479600468}
  - fit: {"train_accuracy_on_sample": 0.8455, "validation_accuracy": 0.7512, "generalization_gap": 0.0943}
- #2 `hist_gradient_boosting` {"learning_rate": 0.09769719544992438, "max_iter": 600, "max_leaf_nodes": 27, "min_samples_leaf": 16, "l2_regularization": 0.230211479600468, "early_stopping": true, "class_weight": "none"} seed 42 — searched 13 trials (17 pruned) in 164.4 s; chose {'learning_rate': 0.012982393418877265, 'max_leaf_nodes': 62, 'min_samples_leaf': 10, 'l2_regularization': 0.2829414663472106}
  - search space: {"parameters": {"learning_rate": {"low": 0.01, "high": 0.2, "log": true}, "max_leaf_nodes": {"low": 8, "high": 64, "log": false}, "min_samples_leaf": {"low": 10, "high": 100, "log": true}, "l2_regularization": {"low": 0.01, "high": 10.0, "log": true}}, "trials": 30, "folds": 3, "max_minutes": 20}
  - search (train-split CV): 13 trials, 17 pruned, 164.4 s; {"cv_accuracy_of_fixed_parameters": 0.73993, "best_cv_accuracy": 0.74227, "best_cv_fold_scores": [0.74427, 0.73873, 0.74381]}; chosen {"learning_rate": 0.012982393418877265, "max_leaf_nodes": 62, "min_samples_leaf": 10, "l2_regularization": 0.2829414663472106}
  - fit: {"train_accuracy_on_sample": 0.889, "validation_accuracy": 0.7631, "generalization_gap": 0.1259}
  - versus best: {"best_experiment_id": 1, "prediction_disagreement": 0.1133, "validation_accuracy_of_average": 0.7621}
- #3 `random_forest` {"n_estimators": 400, "max_depth": 0, "min_samples_leaf": 1, "max_features": 0.3, "class_weight": "none"} seed 42 — searched 14 trials (6 pruned) in 429.7 s; chose {'n_estimators': 344, 'max_depth': 23, 'min_samples_leaf': 1, 'max_features': 0.10852286612041004, 'class_weight': 'none'}
  - search space: {"parameters": {"n_estimators": {"low": 100, "high": 800, "log": false}, "max_depth": {"low": 0, "high": 32, "log": false}, "min_samples_leaf": {"low": 1, "high": 50, "log": true}, "max_features": {"low": 0.1, "high": 0.8, "log": false}, "class_weight": {"choices": ["none", "balanced"]}}, "trials": 20, "folds": 3, "max_minutes": 20}
  - search (train-split CV): 14 trials, 6 pruned, 429.7 s; {"cv_accuracy_of_fixed_parameters": 0.74486, "best_cv_accuracy": 0.74634, "best_cv_fold_scores": [0.74575, 0.74132, 0.75194]}; chosen {"n_estimators": 344, "max_depth": 23, "min_samples_leaf": 1, "max_features": 0.10852286612041004, "class_weight": "none"}
  - fit: {"train_accuracy_on_sample": 0.991, "validation_accuracy": 0.7586, "generalization_gap": 0.2324}
  - versus best: {"best_experiment_id": 2, "prediction_disagreement": 0.1246, "validation_accuracy_of_average": 0.764}
- #4 `hist_gradient_boosting` {"learning_rate": 0.012982393418877265, "max_iter": 600, "max_leaf_nodes": 62, "min_samples_leaf": 10, "l2_regularization": 0.2829414663472106, "early_stopping": true, "class_weight": "none"} seed 42 — searched 16 trials (4 pruned) in 149.1 s; chose {'learning_rate': 0.010431982299823027, 'max_leaf_nodes': 64, 'min_samples_leaf': 11, 'l2_regularization': 0.34216427680345884, 'class_weight': 'none'}
  - search space: {"parameters": {"learning_rate": {"low": 0.01, "high": 0.05, "log": true}, "max_leaf_nodes": {"low": 8, "high": 64, "log": false}, "min_samples_leaf": {"low": 10, "high": 200, "log": true}, "l2_regularization": {"low": 0.1, "high": 20.0, "log": true}, "class_weight": {"choices": ["none", "balanced"]}}, "trials": 20, "folds": 3, "max_minutes": 20}
  - search (train-split CV): 16 trials, 4 pruned, 149.1 s; {"cv_accuracy_of_fixed_parameters": 0.74165, "best_cv_accuracy": 0.74264, "best_cv_fold_scores": [0.74612, 0.73651, 0.74529]}; chosen {"learning_rate": 0.010431982299823027, "max_leaf_nodes": 64, "min_samples_leaf": 11, "l2_regularization": 0.34216427680345884, "class_weight": "none"}
  - fit: {"train_accuracy_on_sample": 0.876, "validation_accuracy": 0.764, "generalization_gap": 0.112}
  - versus best: {"best_experiment_id": 2, "prediction_disagreement": 0.0335, "validation_accuracy_of_average": 0.7591}

Feature code of experiment #2:

```python
def transform(df):
    out = df.copy()
    time_order = {"7AM": 0, "10AM": 1, "2PM": 2, "6PM": 3, "10PM": 4}
    age_order = {"below21": 0, "21": 1, "26": 2, "31": 3, "36": 4, "41": 5, "46": 6, "50plus": 7}
    income_order = {"Less than $12500": 0, "$12500 - $24999": 1, "$25000 - $37499": 2, "$37500 - $49999": 3, "$50000 - $62499": 4, "$62500 - $74999": 5, "$75000 - $87499": 6, "$87500 - $99999": 7, "$100000 or More": 8}
    freq_order = {"never": 0, "less1": 1, "1~3": 2, "4~8": 3, "gt8": 4}
    out["time_ordinal"] = out["time"].map(time_order)
    out["age_ordinal"] = out["age"].map(age_order)
    out["income_ordinal"] = out["income"].map(income_order)
    out["expiration_2h"] = (out["expiration"] == "2h").astype(int)
    freq_cols = ["Bar", "CoffeeHouse", "CarryAway", "RestaurantLessThan20", "Restaurant20To50"]
    for c in freq_cols:
        out[c + "_ord"] = out[c].map(freq_order).fillna(-1)
    out["total_visit_freq"] = out[[c + "_ord" for c in freq_cols]].sum(axis=1)
    coupon = out["coupon"]
    out["coupon_venue_freq"] = np.select(
        [coupon == "Coffee House", coupon == "Restaurant(<20)", coupon == "Restaurant(20-50)", coupon == "Carry out & Take away", coupon == "Bar"],
        [out["CoffeeHouse_ord"], out["RestaurantLessThan20_ord"], out["Restaurant20To50_ord"], out["CarryAway_ord"], out["Bar_ord"]],
        default=-1
    )
    out["coupon_venue_never"] = (out["coupon_venue_freq"] == 0).astype(int)
    out["coupon_venue_regular"] = (out["coupon_venue_freq"] >= 3).astype(int)
    out["coupon_time"] = coupon + "_" + out["time"]
    out["coupon_expiration"] = coupon + "_" + out["expiration"]
    out["coffee_morning"] = ((coupon == "Coffee House") & (out["time"].isin(["7AM", "10AM"]))).astype(int)
    out["restaurant_20_50"] = (coupon == "Restaurant(20-50)").astype(int)
    out["retired"] = (out["occupation"] == "Retired").astype(int)
    out = out.drop(columns=["toCoupon_GEQ5min", "direction_opp"])
    return out
```

Feature code of experiment #3:

```python
def transform(df):
    out = df.copy()
    time_order = {'7AM': 0, '10AM': 1, '2PM': 2, '6PM': 3, '10PM': 4}
    age_order = {'below21': 0, '21': 1, '26': 2, '31': 3, '36': 4, '41': 5, '46': 6, '50plus': 7}
    income_order = {'Less than $12500': 0, '$12500 - $24999': 1, '$25000 - $37499': 2, '$37500 - $49999': 3, '$50000 - $62499': 4, '$62500 - $74999': 5, '$75000 - $87499': 6, '$87500 - $99999': 7, '$100000 or More': 8}
    freq_order = {'never': 0, 'less1': 1, '1~3': 2, '4~8': 3, 'gt8': 4}
    out['time_ordinal'] = out['time'].map(time_order)
    out['age_ordinal'] = out['age'].map(age_order)
    out['income_ordinal'] = out['income'].map(income_order)
    out['expiration_2h'] = (out['expiration'] == '2h').astype(int)
    freq_cols = ['Bar', 'CoffeeHouse', 'CarryAway', 'RestaurantLessThan20', 'Restaurant20To50']
    for c in freq_cols:
        out[c + '_ord'] = out[c].map(freq_order).fillna(-1)
    out['total_visit_freq'] = out[[c + '_ord' for c in freq_cols]].sum(axis=1)
    coupon = out['coupon']
    out['coupon_venue_freq'] = np.select(
        [coupon == 'Coffee House', coupon == 'Restaurant(<20)', coupon == 'Restaurant(20-50)', coupon == 'Carry out & Take away', coupon == 'Bar'],
        [out['CoffeeHouse_ord'], out['RestaurantLessThan20_ord'], out['Restaurant20To50_ord'], out['CarryAway_ord'], out['Bar_ord']],
        default=-1
    )
    out['coupon_venue_never'] = (out['coupon_venue_freq'] == 0).astype(int)
    out['coupon_venue_regular'] = (out['coupon_venue_freq'] >= 3).astype(int)
    out['coupon_time'] = coupon + '_' + out['time']
    out['coupon_expiration'] = coupon + '_' + out['expiration']
    out['coffee_morning'] = ((coupon == 'Coffee House') & (out['time'].isin(['7AM', '10AM']))).astype(int)
    out['restaurant_20_50'] = (coupon == 'Restaurant(20-50)').astype(int)
    out['retired'] = (out['occupation'] == 'Retired').astype(int)
    out = out.drop(columns=['toCoupon_GEQ5min', 'direction_opp'])
    return out
```

Feature code of experiment #4:

```python
def transform(df):
    out = df.copy()
    time_order = {'7AM': 0, '10AM': 1, '2PM': 2, '6PM': 3, '10PM': 4}
    age_order = {'below21': 0, '21': 1, '26': 2, '31': 3, '36': 4, '41': 5, '46': 6, '50plus': 7}
    income_order = {'Less than $12500': 0, '$12500 - $24999': 1, '$25000 - $37499': 2, '$37500 - $49999': 3, '$50000 - $62499': 4, '$62500 - $74999': 5, '$75000 - $87499': 6, '$87500 - $99999': 7, '$100000 or More': 8}
    freq_order = {'never': 0, 'less1': 1, '1~3': 2, '4~8': 3, 'gt8': 4}
    out['time_ordinal'] = out['time'].map(time_order)
    out['age_ordinal'] = out['age'].map(age_order)
    out['income_ordinal'] = out['income'].map(income_order)
    out['expiration_2h'] = (out['expiration'] == '2h').astype(int)
    freq_cols = ['Bar', 'CoffeeHouse', 'CarryAway', 'RestaurantLessThan20', 'Restaurant20To50']
    for c in freq_cols:
        out[c + '_ord'] = out[c].map(freq_order).fillna(-1)
    out['total_visit_freq'] = out[[c + '_ord' for c in freq_cols]].sum(axis=1)
    coupon = out['coupon']
    out['coupon_venue_freq'] = np.select(
        [coupon == 'Coffee House', coupon == 'Restaurant(<20)', coupon == 'Restaurant(20-50)', coupon == 'Carry out & Take away', coupon == 'Bar'],
        [out['CoffeeHouse_ord'], out['RestaurantLessThan20_ord'], out['Restaurant20To50_ord'], out['CarryAway_ord'], out['Bar_ord']],
        default=-1
    )
    out['coupon_venue_never'] = (out['coupon_venue_freq'] == 0).astype(int)
    out['coupon_time'] = coupon + '_' + out['time']
    out['coupon_expiration'] = coupon + '_' + out['expiration']
    out = out.drop(columns=['toCoupon_GEQ5min', 'direction_opp'])
    return out
```

## Agent research notes

### Before experiment 1

Review 1 — bottleneck: No fitted models yet; the main limitation is establishing a strong baseline and determining whether linear additive structure suffices or interactions require tree models.

No experiments have been run, so all proposals are initial baselines. The validation standard error is 0.0096, so only differences above about 0.01 should be treated as real. The data are mostly complete (missing_cell_fraction 0.0029) and only mildly imbalanced (majority 0.5684). toCoupon_GEQ5min is constant and direction_same/direction_opp are complementary, so they can be dropped or ignored. A strong gradient-boosted model with native categorical support is the best first model candidate. A tuned logistic regression is a fast linear baseline that tests whether additive effects suffice. Ordinal feature engineering is speculative before any baseline but cheap and targets clearly ordered columns (time, expiration, age, income, visit frequencies).

Review 2 — bottleneck: No baseline yet; the main limitation is lack of tuned training for strong tabular models before diagnosing representation or variance.

No experiments have been run, so there is no evidence yet about over/under-fitting, weak classes, or model-family gaps. The data is small tabular with 21 columns, mild class imbalance (majority 0.5684), and validation SE 0.0096, so differences below about 0.01 are noise. Some columns are constant or redundant (toCoupon_GEQ5min, direction_same/direction_opp), but tree and linear models can mostly ignore them. The main need is a tuned strong baseline. As the training reviewer, I propose CV-based hyperparameter searches for three algorithms; these are training changes (capacity, regularization, class weighting) and use only the train split, keeping validation clean. Hist gradient boosting is likely the strongest single model; random forest and logistic regression provide robust comparisons and help detect whether non-linear interactions matter.

Decision: No experiments have been run yet, so the first priority is a strong tuned baseline. Histogram gradient boosting is likely the strongest single tabular model and has native categorical support, which suits the many categorical columns. A cross-validation search over learning_rate, max_leaf_nodes, min_samples_leaf, and l2_regularization uses only the train split and should fit comfortably within the remaining time. Logistic regression is cheaper but likely weaker; feature engineering is speculative before any baseline. Validation SE is 0.0096, so I will treat small differences as noise.

### Before experiment 2

Review 1 — bottleneck: Representation: ordered categories and coupon-venue interactions are not explicit; the model overfits and class 0 is weak.

Only one strong baseline exists (hist GB validation accuracy 0.75123). It overfits (generalization gap 0.0943) and class 0 recall is 0.6484 versus class 1 recall 0.8293. Permutation importance shows coupon (0.1265) and CoffeeHouse (0.0528) dominate, followed by expiration, time, occupation, and income. Weakest slices are occupation Retired (accuracy 0.6, gap -0.1512) and coupon Restaurant(20-50) (accuracy 0.6598, gap -0.0915). This suggests representation is a bottleneck: ordered categories (time, age, income, visit frequencies) are treated as unordered, and the coupon-venue frequency interaction is not explicit. Constant/redundant columns (toCoupon_GEQ5min, direction_opp) add noise. Data candidates should encode these structures and target weak slices; differences below 0.0096 are noise.

Review 2 — bottleneck: Moderate overfitting plus weak class-0 and weak-slice accuracy; coupon-context interactions dominate and ordered categorical structure may be underexploited.

One tuned hist gradient boosting baseline exists: validation accuracy 0.75123, SE 0.0096. It moderately overfits (train sample 0.8455 vs validation 0.7512, gap 0.0943). Class 0 recall is much weaker than class 1 (0.6484 vs 0.8293). Coupon dominates permutation importance (0.1265), followed by CoffeeHouse, expiration, time, occupation, income. Weakest slices are Retired (0.6), Restaurant(20-50) (0.6598), and Business & Financial (0.6739). The evidence supports diversifying with another tree family, testing ordered feature encoding, and addressing class imbalance/regularization. A linear model is likely weaker but could be a diverse ensemble member later; no ensemble is justified yet.

Decision: Experiment 1 (hist gradient boosting, validation accuracy 0.75123) overfits (gap 0.0943) and has weak class-0 recall (0.6484). Permutation importance shows coupon (0.1265) and CoffeeHouse (0.0528) dominate, and weakest slices are Retired and Restaurant(20-50). The runner's feature checks show strong new features: coupon_venue_freq MI 0.064, coupon_time MI 0.059, coupon_expiration MI 0.052, coupon_venue_never MI 0.048, and total_visit_freq MI 0.015. Combining these interactions with ordinal encodings targets the representation bottleneck directly. I use the tuned hist gradient boosting parameters from experiment 1 as fixed values and run a CV search to retune for the new feature space, which is affordable and more informative than a single hand-picked setting.

### Before experiment 3

Review 1 — bottleneck: Overfitting plus weak class-0 recall; engineered features improved class 1 but not class 0, and weak slices remain in high income, age 36/41, and low visit frequency.

Experiment 2 improved to 0.76305 from 0.75123, about 1.3 standard errors (SE 0.0094), so the feature gain is modest but plausible. The model still overfits (gap 0.1259) and class 0 recall is unchanged at 0.6484 while class 1 recall rose to 0.8501, so the engineered features mainly helped the majority class. Remaining weak slices are high income, age 36/41, and low visit frequency. Averaging experiments 1 and 2 gives 0.7621, below the best single model, so an ensemble is not yet justified. Next steps should diversify the model family and refine features toward the weak slices.

Review 2 — bottleneck: Model-family diversity: only boosted trees have been tried, so there is no evidence whether another inductive bias improves weak class 0 or reduces overfitting.

Only hist_gradient_boosting has been run; best is experiment 2 at validation accuracy 0.76305. The gain over experiment 1 (0.75123) is 0.01182, about 1.3 validation SE (0.0094), so real but modest. Averaging experiments 1 and 2 gives 0.7621, below experiment 2 by 0.00095, so an ensemble is not yet justified. Experiment 2 still overfits (generalization gap 0.1259) and class 0 recall is 0.6484. The main missing evidence is model-family diversity: no bagged tree, neural net, or linear model has been tried. I propose three model searches; extra trees is omitted as redundant with random forest.

Decision: Only boosted trees have been tried; best is experiment 2 at validation accuracy 0.76305. The gain over experiment 1 is 0.01182, about 1.3 validation SE (0.0094), so real but modest. Averaging experiments 1 and 2 gives 0.7621, below the best single model, so an ensemble is not yet justified. The data-refinement candidate adds weak-slice indicators whose runner-checked mutual information is negligible (high_income 0.00018, age_36_41 8e-05, carryaway_less1 0.0008) and interactions that largely duplicate existing coupon_time/coupon_expiration, so it is riskier and less informative than model diversity. I choose a random forest search using experiment 2's engineered features, because raw features would discard the 0.0118 validation gain from those features; a strong bagged-tree model also provides a diverse future ensemble member if it lands within noise of the best.

### Before experiment 4

Review 1 — bottleneck: Overfitting and weak class 0 recall; engineered features improved class 1 only.

Best is experiment 2 (hist GB, 0.76305). Experiment 3 (RF, 0.75862) is 0.00443 lower, within the 0.0094 validation SE, so it is not an improvement. Both tree models overfit: gaps 0.1259 (exp2) and 0.2324 (exp3), and class 0 recall is stuck near 0.648. The engineered features mainly improved class 1 (0.8501) while class 0 stayed 0.6484. Averaging exp2+exp3 gives 0.764, only 0.00095 above the best, so an ensemble is not justified. The main bottleneck is overfitting and weak class 0/slices. I propose a training search that adds class_weight and stronger regularization to hist GB, and a model search for an MLP as a diverse family. Expected gains are modest; the training candidate is the more promising.

Decision: Best is experiment 2 (hist GB, validation accuracy 0.76305); experiment 3 RF is 0.75862, within the 0.0094 validation SE, and the exp2+exp3 average is only 0.764 (+0.00095), so an ensemble is not justified yet. Experiment 2 still overfits (generalization gap 0.1259) and class 0 recall is 0.6484. The reviewed training search on hist GB with stronger regularization and a class_weight choice directly targets that overfitting/class-0 weakness, using the checked simplified feature set that drops no-effect columns from experiment 2. The MLP candidate is less promising and riskier on this small tabular data.


## Selection and final model

- Stop: llm_call_failed — LLM call failed: 3 calls with unknown usage; client blocked for this run; keeping the best validated model
- Selected experiment #4 (`hist_gradient_boosting`), validation accuracy = 0.7640
- Selection rule: highest validation accuracy (0.7640); one standard error on 2030 validation rows = 0.0094
- Final model refit on train + validation: True
- Final model file: `final_model.joblib`
- **Test accuracy = 0.7627** (all: accuracy 0.7627, f1_macro 0.7548, balanced_accuracy 0.7523)

## LLM usage

- Model: `DeepSeek-V4-Pro`; calls: 14; calls with unknown usage (booked at their worst-case cost): 3
- Tokens: input 288016, output 198038
- Price (RMB per million tokens): input 8.869344, output 26.608032 (verified)
- Listed price: USD 1.32 / 3.96 per million tokens; source: https://api-docs.deepseek.com/quick_start/pricing/
- **Cost: 7.823914422720 RMB** of a 20 RMB budget
