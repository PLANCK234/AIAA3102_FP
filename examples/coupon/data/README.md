# In-vehicle coupon recommendation

Predict whether a driver accepts a coupon offered while driving (`1` = accept, `0` = decline).
Each `C_*.npy` holds the features (load with `np.load(path, allow_pickle=True)`); `y_*.npy` holds the labels in the
same row order. Splits: 8,117 train, 2,030 validation, 2,537 test rows.

Columns, left to right: `temperature`, `time`, `coupon`, `expiration`, `gender`, `age`, `maritalStatus`,
`has_children`, `education`, `occupation`, `income`, `Bar`, `CoffeeHouse`, `CarryAway`, `RestaurantLessThan20`,
`Restaurant20To50`, `toCoupon_GEQ5min`, `toCoupon_GEQ15min`, `toCoupon_GEQ25min`, `direction_same`,
`direction_opp` (`GEQ` = at least, `opp` = opposite direction).

Source: [UCI Machine Learning Repository, dataset 603](https://archive.ics.uci.edu/dataset/603/in+vehicle+coupon+recommendation)
(CC BY 4.0).
