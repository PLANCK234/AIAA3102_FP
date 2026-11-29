# Run 20261116-123024-coupon-b82307

- Mode: **formal**, planner: **llm**, elapsed: 24.9 min
- Task: tabular / binary, metric: `accuracy`
- Hardware: {"cpu_cores": 16, "gpu": true, "gpu_name": "NVIDIA GeForce RTX 5060", "gpu_memory_gb": 7.9}

## Experiments

| # | Algorithm | Validation accuracy | Runtime (s) | Status | Reason given by the planner |
|---:|---|---:|---:|---|---|
| 1 | `hist_gradient_boosting` | 0.7443 | 0.5 | success | No experiments have been run yet. Histogram gradient boosting is usually the strongest single tabular model, supports native categoricals, and early stopping reduces overfitting. Establishing this strong baseline first gives the best reference for later feature engineering or ensemble decisions. |
| 2 | `hist_gradient_boosting` | 0.7443 | 0.6 | success | The baseline HGB has validation accuracy 0.744 with class-0 recall only 0.631 and a 0.098 generalization gap. The runner checks confirm the proposed feature engineering is valid and the new coupon_time and coupon_expiration interactions have the highest mutual information with the label (0.059 and 0 |
| 3 | `extra_trees` | 0.7350 | 9.2 | success | The two HGB runs tie at 0.7443, but averaging them already gives 0.7478, so variance/diversity is a real bottleneck. Extra trees with the same engineered ordinal/interaction features adds a diverse model for a later ensemble; regularized HGB is less diverse and soft voting now is premature with 3 ex |
| 4 | `random_forest` | 0.7478 | 6.0 | success | HGB has plateaued at 0.7443, and averaging exp1+exp3 already gives 0.7483, so a diverse new model is the best use of the penultimate experiment. The proposed coupon_habit_ord feature has mutual information 0.063 and coupon_habit_never 0.048, both stronger than the original coupon column (0.037), dir |
| 5 | `soft_voting_ensemble` | 0.7498 | 1.1 | success | With one experiment left, the best single model is exp4 at 0.7478. Diagnostics already show that averaging exp1 and exp4 gives 0.7498, which is higher than the known exp1+exp2 average (0.7478) and exp1+exp3 average (0.7483). Exp2 is similar to exp1 (both HGB, disagreement 0.1034) and exp3 is weaker  |

Parameters of each experiment:

- #1 `hist_gradient_boosting` {"learning_rate": 0.06, "max_iter": 400, "max_leaf_nodes": 31, "min_samples_leaf": 20, "l2_regularization": 0.0, "early_stopping": true, "class_weight": "none"} seed 42
  - fit: {"train_accuracy_on_sample": 0.8425, "validation_accuracy": 0.7443, "generalization_gap": 0.0982}
- #2 `hist_gradient_boosting` {"learning_rate": 0.05, "max_iter": 800, "max_leaf_nodes": 63, "min_samples_leaf": 15, "l2_regularization": 1.0, "early_stopping": true, "class_weight": "none"} seed 42
  - fit: {"train_accuracy_on_sample": 0.89, "validation_accuracy": 0.7443, "generalization_gap": 0.1457}
  - versus best: {"best_experiment_id": 1, "prediction_disagreement": 0.1034, "validation_accuracy_of_average": 0.7478}
- #3 `extra_trees` {"n_estimators": 600, "max_depth": 0, "min_samples_leaf": 5, "max_features": 0.4, "class_weight": "none"} seed 42
  - fit: {"train_accuracy_on_sample": 0.937, "validation_accuracy": 0.735, "generalization_gap": 0.202}
  - versus best: {"best_experiment_id": 1, "prediction_disagreement": 0.1227, "validation_accuracy_of_average": 0.7483}
- #4 `random_forest` {"n_estimators": 600, "max_depth": 0, "min_samples_leaf": 5, "max_features": 0.3, "class_weight": "none"} seed 42
  - fit: {"train_accuracy_on_sample": 0.8725, "validation_accuracy": 0.7478, "generalization_gap": 0.1247}
  - versus best: {"best_experiment_id": 1, "prediction_disagreement": 0.1207, "validation_accuracy_of_average": 0.7498}
- #5 `soft_voting_ensemble` {"members": [1, 4]} seed 42 — average of experiments [1, 4]
  - fit: {"train_accuracy_on_sample": 0.8675, "validation_accuracy": 0.7498, "generalization_gap": 0.1177}
  - versus best: {"best_experiment_id": 4, "prediction_disagreement": 0.0709, "validation_accuracy_of_average": 0.7483}

Feature code of experiment #2:

```python
def transform(df):
    df = df.copy()
    age_map = {'below21':20,'21':21,'26':26,'31':31,'36':36,'41':41,'46':46,'50plus':55}
    income_map = {'Less than $12500':12500,'$12500 - $24999':18750,'$25000 - $37499':31250,'$37500 - $49999':43750,'$50000 - $62499':56250,'$62500 - $74999':68750,'$75000 - $87499':81250,'$87500 - $99999':93750,'$100000 or More':110000}
    freq_map = {'never':0,'less1':0.5,'1~3':2,'4~8':6,'gt8':10}
    time_map = {'7AM':7,'10AM':10,'2PM':14,'6PM':18,'10PM':22}
    exp_map = {'2h':2,'1d':24}
    df['age_ord'] = df['age'].map(age_map)
    df['income_ord'] = df['income'].map(income_map)
    for c in ['Bar','CoffeeHouse','CarryAway','RestaurantLessThan20','Restaurant20To50']:
        df[c+'_ord'] = df[c].map(freq_map)
    df['time_ord'] = df['time'].map(time_map)
    df['expiration_ord'] = df['expiration'].map(exp_map)
    df['coupon_time'] = df['coupon'] + '_' + df['time']
    df['coupon_expiration'] = df['coupon'] + '_' + df['expiration']
    df = df.drop(columns=['toCoupon_GEQ5min','direction_opp'])
    return df
```

Feature code of experiment #3:

```python
def transform(df):
    df = df.copy()
    age_map = {'below21':20,'21':21,'26':26,'31':31,'36':36,'41':41,'46':46,'50plus':55}
    income_map = {'Less than $12500':12500,'$12500 - $24999':18750,'$25000 - $37499':31250,'$37500 - $49999':43750,'$50000 - $62499':56250,'$62500 - $74999':68750,'$75000 - $87499':81250,'$87500 - $99999':93750,'$100000 or More':110000}
    freq_map = {'never':0,'less1':0.5,'1~3':2,'4~8':6,'gt8':10}
    time_map = {'7AM':7,'10AM':10,'2PM':14,'6PM':18,'10PM':22}
    exp_map = {'2h':2,'1d':24}
    df['age_ord'] = df['age'].map(age_map)
    df['income_ord'] = df['income'].map(income_map)
    for c in ['Bar','CoffeeHouse','CarryAway','RestaurantLessThan20','Restaurant20To50']:
        df[c+'_ord'] = df[c].map(freq_map)
    df['time_ord'] = df['time'].map(time_map)
    df['expiration_ord'] = df['expiration'].map(exp_map)
    df['coupon_time'] = df['coupon'] + '_' + df['time']
    df['coupon_expiration'] = df['coupon'] + '_' + df['expiration']
    df = df.drop(columns=['toCoupon_GEQ5min','direction_opp'])
    return df
```

Feature code of experiment #4:

```python
def transform(df):
    df = df.copy()
    age_map = {'below21':20,'21':21,'26':26,'31':31,'36':36,'41':41,'46':46,'50plus':55}
    income_map = {'Less than $12500':12500,'$12500 - $24999':18750,'$25000 - $37499':31250,'$37500 - $49999':43750,'$50000 - $62499':56250,'$62500 - $74999':68750,'$75000 - $87499':81250,'$87500 - $99999':93750,'$100000 or More':110000}
    freq_map = {'never':0,'less1':0.5,'1~3':2,'4~8':6,'gt8':10}
    time_map = {'7AM':7,'10AM':10,'2PM':14,'6PM':18,'10PM':22}
    exp_map = {'2h':2,'1d':24}
    df['age_ord'] = df['age'].map(age_map)
    df['income_ord'] = df['income'].map(income_map)
    for c in ['Bar','CoffeeHouse','CarryAway','RestaurantLessThan20','Restaurant20To50']:
        df[c+'_ord'] = df[c].map(freq_map).fillna(-1)
    df['time_ord'] = df['time'].map(time_map)
    df['expiration_ord'] = df['expiration'].map(exp_map)
    df['coupon_time'] = df['coupon'] + '_' + df['time']
    df['coupon_expiration'] = df['coupon'] + '_' + df['expiration']
    coupon_to_col = {'Bar':'Bar_ord','Coffee House':'CoffeeHouse_ord','Carry out & Take away':'CarryAway_ord','Restaurant(<20)':'RestaurantLessThan20_ord','Restaurant(20-50)':'Restaurant20To50_ord'}
    conds = [df['coupon'] == k for k in coupon_to_col]
    choices = [df[v] for v in coupon_to_col.values()]
    df['coupon_habit_ord'] = np.select(conds, choices, default=-1)
    df['coupon_habit_never'] = (df['coupon_habit_ord'] == 0).astype(int)
    df = df.drop(columns=['toCoupon_GEQ5min','direction_opp'])
    return df
```

## Agent research notes

### Before experiment 1

Review 1 — bottleneck: No evidence yet; the likely bottleneck is capturing non-linear interactions and ordered categorical structure while avoiding noise from constant/redundant features.

No experiments have been run yet, so the first priority is to establish strong baselines and test the most promising model family. The data is tabular with 21 columns, mild class imbalance (56.8% positive), and a few notable issues: toCoupon_GEQ5min is constant, direction_same and direction_opp are exact complements, and several categorical features are ordinal in nature (age, income, visit frequencies, expiration, time). Histogram gradient boosting with native categorical support is usually the strongest single tabular model and should be the first baseline. A random forest provides a robust, interaction-heavy comparison and later ensemble diversity. A third experiment should test feature engineering that encodes ordinal structure and removes constant/redundant columns; this is likely to help if the models do not discover the ordering themselves.

Review 2 — bottleneck: No evidence yet; the likely bottleneck is capturing non-linear interactions and ordered categorical structure while avoiding noise from constant/redundant features.

No experiments have been run yet, so the first priority is to establish strong baselines and test the most promising model family. The data is tabular with 21 columns, mild class imbalance (56.8% positive), and a few notable issues: toCoupon_GEQ5min is constant, direction_same and direction_opp are exact complements, and several categorical features are ordinal in nature (age, income, visit frequencies, expiration, time). Histogram gradient boosting with native categorical support is usually the strongest single tabular model and should be the first baseline. A random forest provides a robust, interaction-heavy comparison and later ensemble diversity. A third experiment should test feature engineering that encodes ordinal structure and removes constant/redundant columns; this is likely to help if the models do not discover the ordering themselves.

Decision: No experiments have been run yet. Histogram gradient boosting is usually the strongest single tabular model, supports native categoricals, and early stopping reduces overfitting. Establishing this strong baseline first gives the best reference for later feature engineering or ensemble decisions.

### Before experiment 2

Review 1 — bottleneck: Underfitting class 0 and moderate overfitting; ordinal and interaction structure is not encoded.

Single HGB baseline: val accuracy 0.744, generalization gap 0.098, class-0 recall 0.631 vs class-1 recall 0.830. Coupon dominates permutation importance, followed by CoffeeHouse, expiration, time, occupation. Weak slices include Retired, Restaurant(20-50), age 36, Student, and high income. This suggests the model underfits class 0 and misses ordinal/interaction structure. Constant toCoupon_GEQ5min and redundant direction_opp add noise. Next experiments should encode ordinal categories and interactions, then add model diversity and test class weighting.

Review 2 — bottleneck: Underfitting class 0 and moderate overfitting; ordinal and interaction structure is not encoded.

Single HGB baseline: val accuracy 0.744, generalization gap 0.098, class-0 recall 0.631 vs class-1 recall 0.830. Coupon dominates permutation importance, followed by CoffeeHouse, expiration, time, occupation. Weak slices include Retired, Restaurant(20-50), age 36, Student, and high income. This suggests the model underfits class 0 and misses ordinal/interaction structure. Constant toCoupon_GEQ5min and redundant direction_opp add noise. Next experiments should encode ordinal categories and interactions, then add model diversity and test class weighting.

Decision: The baseline HGB has validation accuracy 0.744 with class-0 recall only 0.631 and a 0.098 generalization gap. The runner checks confirm the proposed feature engineering is valid and the new coupon_time and coupon_expiration interactions have the highest mutual information with the label (0.059 and 0.052), stronger than the original coupon column (0.037). Encoding ordinal categories (age, income, visit frequency, time, expiration) and dropping the constant/redundant columns should help HGB capture ordered structure it currently treats as unordered categorical. Among the reviewed candidates, the non-balanced HGB with engineered features is the highest expected gain for accuracy while avoiding the risk of balanced class weighting lowering majority-class accuracy.

### Before experiment 3

Review 1 — bottleneck: Variance and overfitting: single HGB has plateaued, feature engineering overfits, and averaging two similar models already improves.

Two HGB runs tie at 0.7443. Exp2's ordinal/interaction features improved class-0 recall (0.631 to 0.646) but increased the generalization gap (0.098 to 0.146) with no accuracy gain. Coupon/time/expiration dominate; weak slices include Restaurant(20-50), high income, age 36, retired, and student. Averaging exp1 and exp2 gives 0.7478, so variance/diversity is a real bottleneck. Next steps: add a diverse tree model, regularize HGB to reduce overfitting, then ensemble the best models.

Review 2 — bottleneck: Variance and overfitting: single HGB has plateaued, feature engineering overfits, and averaging two similar models already improves.

Two HGB runs tie at 0.7443. Exp2's ordinal/interaction features improved class-0 recall (0.631 to 0.646) but increased the generalization gap (0.098 to 0.146) with no accuracy gain. Coupon/time/expiration dominate; weak slices include Restaurant(20-50), high income, age 36, retired, and student. Averaging exp1 and exp2 gives 0.7478, so variance/diversity is a real bottleneck. Next steps: add a diverse tree model, regularize HGB to reduce overfitting, then ensemble the best models.

Decision: The two HGB runs tie at 0.7443, but averaging them already gives 0.7478, so variance/diversity is a real bottleneck. Extra trees with the same engineered ordinal/interaction features adds a diverse model for a later ensemble; regularized HGB is less diverse and soft voting now is premature with 3 experiments remaining.

### Before experiment 4

Review 1 — bottleneck: Variance/overfitting and missing coupon-venue-habit interaction; single models plateau and averaging already improves.

Evidence: HGB plateaued at 0.7443; exp2's ordinal/interaction features improved class-0 recall (0.631 to 0.646) but raised the generalization gap to 0.146 with no accuracy gain. Extra trees alone is 0.735, but averaging exp1+exp3 gives 0.7483, so variance/diversity is a real bottleneck. Coupon and venue-habit features dominate; weak slices Restaurant(20-50), high income, age 36, retired/student suggest an untested coupon-venue-habit interaction. With two experiments left, the best path is to train one more diverse model with that interaction, then use the last experiment to soft-vote.

Review 2 — bottleneck: Variance/overfitting and missing coupon-venue-habit interaction; single models plateau and averaging already improves.

Evidence: HGB plateaued at 0.7443; exp2's ordinal/interaction features improved class-0 recall (0.631 to 0.646) but raised the generalization gap to 0.146 with no accuracy gain. Extra trees alone is 0.735, but averaging exp1+exp3 gives 0.7483, so variance/diversity is a real bottleneck. Coupon and venue-habit features dominate; weak slices Restaurant(20-50), high income, age 36, retired/student suggest an untested coupon-venue-habit interaction. With two experiments left, the best path is to train one more diverse model with that interaction, then use the last experiment to soft-vote.

Decision: HGB has plateaued at 0.7443, and averaging exp1+exp3 already gives 0.7483, so a diverse new model is the best use of the penultimate experiment. The proposed coupon_habit_ord feature has mutual information 0.063 and coupon_habit_never 0.048, both stronger than the original coupon column (0.037), directly encoding the coupon-venue-habit interaction that weak slices suggest is missing. Random forest adds tree-bagging diversity for a final soft vote, while another regularized HGB would be too similar to exp2 and soft voting now would leave no room to add a member.

### Before experiment 5

Review 1 — bottleneck: Variance/diversity: single models plateau around 0.744-0.748 and overfit; averaging diverse models gives the best validation score.

Best single is RF exp4 at 0.7478; HGB exp1/exp2 at 0.7443; ET exp3 at 0.735. Pairwise soft votes show diversity gain: exp1+exp4=0.7498, exp1+exp3=0.7483, exp1+exp2=0.7478. Class-0 recall remains weak (0.62-0.65) and weak slices persist (Restaurant(20-50), high income, age 36/41, Retired/Student). Feature engineering added useful ordinal/interaction/coupon-habit features but increased overfitting (gaps 0.12-0.20). With one experiment left, another single model is unlikely to beat the known ensemble; the final experiment should lock in the best soft vote.

Review 2 — bottleneck: Variance/diversity: single models plateau around 0.744-0.748 and overfit; averaging diverse models gives the best validation score.

Best single is RF exp4 at 0.7478; HGB exp1/exp2 at 0.7443; ET exp3 at 0.735. Pairwise soft votes show diversity gain: exp1+exp4=0.7498, exp1+exp3=0.7483, exp1+exp2=0.7478. Class-0 recall remains weak (0.62-0.65) and weak slices persist (Restaurant(20-50), high income, age 36/41, Retired/Student). Feature engineering added useful ordinal/interaction/coupon-habit features but increased overfitting (gaps 0.12-0.20). With one experiment left, another single model is unlikely to beat the known ensemble; the final experiment should lock in the best soft vote.

Decision: With one experiment left, the best single model is exp4 at 0.7478. Diagnostics already show that averaging exp1 and exp4 gives 0.7498, which is higher than the known exp1+exp2 average (0.7478) and exp1+exp3 average (0.7483). Exp2 is similar to exp1 (both HGB, disagreement 0.1034) and exp3 is weaker (0.735), so adding either risks diluting the best known pair. Lock in the soft vote of exp1 and exp4.


## Selection and final model

- Stop: max_experiments_reached — Experiment limit reached
- Selected experiment #5 (`soft_voting_ensemble`), validation accuracy = 0.7498
- Final model refit on train + validation: True
- Final model file: `final_model.joblib`
- **Test accuracy = 0.7765** (all: accuracy 0.7765, f1_macro 0.7695, balanced_accuracy 0.7670)

## LLM usage

- Model: `DeepSeek-V4-Pro`; calls: 15; calls with unknown usage (booked at their worst-case cost): 0
- Tokens: input 144387, output 105524
- Price (RMB per million tokens): input 8.869344, output 26.608032 (verified)
- Listed price: USD 1.32 / 3.96 per million tokens; source: https://api-docs.deepseek.com/quick_start/pricing/
- **Cost: 4.088403940896 RMB** of a 20 RMB budget
