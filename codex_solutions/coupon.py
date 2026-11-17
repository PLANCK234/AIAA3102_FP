"""Direct coupon classification, validation selection, and final test."""

import json
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from catboost import CatBoostClassifier
from lightgbm import LGBMClassifier
from sklearn.metrics import accuracy_score, log_loss

BASE = Path(__file__).resolve().parent
DATA = BASE.parent / "in_vehicle_coupon_recommendation"
OUT = BASE / "results/tabular"


def load(split):
    return (pd.DataFrame(np.load(DATA / f"C_{split}.npy", allow_pickle=True)).fillna("<missing>").astype(str),
            np.load(DATA / f"y_{split}.npy").ravel())


def fit(family, parameters, features, labels):
    categories = {column: sorted(features[column].unique()) for column in features}
    models = []
    for seed in [42, 137, 2026]:
        if family == "catboost":
            model = CatBoostClassifier(**parameters, random_seed=seed, thread_count=8,
                                       loss_function="Logloss", verbose=False,
                                       allow_writing_files=False, cat_features=list(features.columns))
            model.fit(features, labels)
        else:
            model = LGBMClassifier(**parameters, random_state=seed, n_jobs=8, verbosity=-1,
                                    objective="binary", deterministic=True, force_col_wise=True)
            encoded = features.apply(lambda column: pd.Categorical(column, categories=categories[column.name]))
            model.fit(encoded, labels)
        models.append(model)
    return {"family": family, "parameters": parameters, "categories": categories, "models": models}


def predict(bundle, features):
    if bundle["family"] == "blend":
        return np.average([predict(member, features) for member in bundle["members"]], axis=0, weights=bundle["weights"])
    if bundle["family"] == "lightgbm":
        features = features.apply(lambda column: pd.Categorical(column, categories=bundle["categories"][column.name]))
    return np.mean([model.predict_proba(features) for model in bundle["models"]], axis=0)


def main():
    if (OUT / "summary.json").exists():
        print((OUT / "summary.json").read_text(), flush=True)
        return
    x, y = load("train")
    xv, yv = load("val")
    rows = [json.loads(line) for line in (OUT / "events.jsonl").read_text(encoding="utf8").splitlines()]
    completed = [row for row in rows if row["event"] == "cv_trial_finished" and row["family"] == "catboost"]
    best = max(completed, key=lambda row: row["cv_accuracy"])
    parameters = best["parameters"].copy()
    parameters["iterations"] = int(np.median(best["iterations"]))
    configurations = [("catboost", parameters)]
    for path in sorted(OUT.glob("lightgbm*/candidate.json")):
        configuration = json.loads(path.read_text())["configuration"]
        configurations.append(("lightgbm", configuration["parameters"]))
    candidates = []
    for index, (family, parameters) in enumerate(configurations):
        print(f"Fitting {family} candidate {index+1}", flush=True)
        bundle = fit(family, parameters, x, y)
        probabilities = predict(bundle, xv)
        candidates.append((f"{family}_{index}", bundle, probabilities))
    for index in range(1, len(configurations)):
        for weight in [0.25, 0.5, 0.75]:
            members = [candidates[0][1], candidates[index][1]]
            bundle = {"family": "blend", "members": members, "weights": [weight, 1-weight]}
            probabilities = weight*candidates[0][2] + (1-weight)*candidates[index][2]
            candidates.append((f"blend_{index}_{weight}", bundle, probabilities))
    scores = [{"name": name, "accuracy": float(accuracy_score(yv, probabilities.argmax(1))),
               "log_loss": float(log_loss(yv, probabilities))} for name, _, probabilities in candidates]
    (OUT / "validation_results.json").write_text(json.dumps(scores, indent=2), encoding="utf8")
    winner = max(range(len(scores)), key=lambda i: (scores[i]["accuracy"], -scores[i]["log_loss"]))
    name, bundle, _ = candidates[winner]
    print(f"Selected {scores[winner]}", flush=True)
    def refit(selected):
        if selected["family"] == "blend":
            return {"family": "blend", "members": [refit(member) for member in selected["members"]],
                    "weights": selected["weights"]}
        return fit(selected["family"], selected["parameters"], pd.concat([x, xv], ignore_index=True), np.r_[y, yv])
    final = refit(bundle)
    joblib.dump(final, OUT / "model.joblib")
    loaded = joblib.load(OUT / "model.joblib")
    assert np.allclose(predict(final, xv.iloc[:10]), predict(loaded, xv.iloc[:10]))
    with (OUT / "test_evaluation_started.json").open("x") as stream:
        json.dump({"selected": name, "validation": scores[winner]}, stream)
    xt, yt = load("test")
    probabilities = predict(loaded, xt)
    predictions = probabilities.argmax(1)
    pd.DataFrame({"row_id": np.arange(len(yt)), "prediction": predictions,
                  "probability_0": probabilities[:, 0], "probability_1": probabilities[:, 1]}).to_csv(OUT / "test_predictions.csv", index=False)
    summary = {"selected": name, "validation_accuracy": scores[winner]["accuracy"],
               "test_accuracy": float(accuracy_score(yt, predictions)), "correct": int((yt == predictions).sum()),
               "test_rows": len(yt), "test_evaluations": 1, "refit": "train+validation"}
    (OUT / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf8")
    print(summary, flush=True)


if __name__ == "__main__":
    main()
