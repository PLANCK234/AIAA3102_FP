"""Data loading, every fast algorithm, persistence and the ensemble, on synthetic data."""

import numpy as np
import pandas as pd
import pytest
from PIL import Image

from runtime.schemas import ExperimentConfig, TaskSpec
from tools.algorithm_catalog import ALGORITHMS, catalog_for_task
from tools.data_loading import load_development_data, load_test_split
from tools.data_profiler import profile_data
from tools.training import load_classifier, predict_split, refit_on_development_data, run_ensemble, run_experiment

TABULAR = ["logistic_regression", "random_forest", "extra_trees", "hist_gradient_boosting", "mlp"]


@pytest.mark.parametrize("algorithm", TABULAR)
def test_tabular_algorithm_trains_saves_and_reloads(tabular_task, tmp_path, algorithm):
    data = load_development_data(tabular_task)
    result = run_experiment(tabular_task, ExperimentConfig(algorithm), data, tmp_path / algorithm, 1)
    assert result.status == "success" and 0 <= result.validation_metrics["accuracy"] <= 1
    model = load_classifier(result.model_path)
    reloaded = model.predict(data.validation.features)
    assert len(reloaded) == len(data.validation)
    assert (tmp_path / algorithm / "validation_probabilities.npy").exists()


def test_tree_models_learn_the_interaction(tabular_task, tmp_path):
    data = load_development_data(tabular_task)
    result = run_experiment(tabular_task, ExperimentConfig("hist_gradient_boosting", {"early_stopping": False}),
                            data, tmp_path / "hgb", 1)
    assert result.validation_metrics["accuracy"] >= 0.8


def test_paired_npy_and_validation_fraction(tmp_path):
    features = np.array([[i, "a" if i % 2 else "b"] for i in range(60)], dtype=object)
    labels = np.array([0, 1] * 30)
    np.save(tmp_path / "X.npy", features)
    np.save(tmp_path / "y.npy", labels)
    task = TaskSpec("tabular", "binary", "accuracy", "label", tmp_path / "X.npy", train_labels_path=tmp_path / "y.npy",
                    feature_names=("number", "letter"), validation_fraction=0.25)
    data = load_development_data(task)
    assert len(data.train) == 45 and len(data.validation) == 15
    assert pd.api.types.is_numeric_dtype(data.train.features["number"])
    result = run_experiment(task, ExperimentConfig("logistic_regression"), data, tmp_path / "m", 1)
    assert result.validation_metrics["accuracy"] == 1.0


def test_text_models_and_pair_antisymmetry(text_pair_task, tmp_path):
    data = load_development_data(text_pair_task)
    assert data.input_columns == ["first", "second"]
    profile = profile_data(data, "text")
    assert "tfidf_pair_difference" in catalog_for_task("text", "binary", profile, False)
    for algorithm in ("tfidf_logistic_regression", "tfidf_linear_svm", "tfidf_pair_difference"):
        params = {"min_df": 1, "max_ngram": 1}
        result = run_experiment(text_pair_task, ExperimentConfig(algorithm, params), data, tmp_path / algorithm, 1)
        assert result.validation_metrics["accuracy"] >= 0.9, algorithm
    model = load_classifier(tmp_path / "tfidf_pair_difference" / "model.joblib")
    frame = data.validation.features
    swapped = frame.rename(columns={"first": "second", "second": "first"})
    assert np.allclose(model.predict_proba(frame)[:, 1], model.predict_proba(swapped)[:, 0])


def test_ensemble_and_refit(tabular_task, tmp_path):
    data = load_development_data(tabular_task)
    results, history = {}, {}
    for i, algorithm in enumerate(["random_forest", "hist_gradient_boosting"], 1):
        config = ExperimentConfig(algorithm)
        results[i] = run_experiment(tabular_task, config, data, tmp_path / str(i), i)
        history[i] = (config, results[i])
    config = ExperimentConfig("soft_voting_ensemble", {"members": [1, 2]})
    ensemble = run_ensemble(tabular_task, config, data, results, tmp_path / "3", 3)
    assert ensemble.status == "success"
    refit = refit_on_development_data(tabular_task, config, ensemble, data, history)
    predictions, metrics = predict_split(refit, load_test_split(tabular_task))
    assert len(predictions) == 40 and metrics["accuracy"] > 0.6
    with pytest.raises(ValueError, match="not a successful"):
        run_ensemble(tabular_task, ExperimentConfig("soft_voting_ensemble", {"members": [1, 9]}),
                     data, results, tmp_path / "4", 4)


def test_image_folder_and_cnn(tmp_path):
    rng = np.random.default_rng(0)
    for split, count in (("train", 24), ("val", 8)):
        for label, value in (("dark", 30), ("bright", 220)):
            folder = tmp_path / split / label
            folder.mkdir(parents=True)
            for i in range(count):
                pixels = np.clip(rng.normal(value, 10, size=(20, 20, 3)), 0, 255).astype(np.uint8)
                Image.fromarray(pixels).save(folder / f"{i}.png")
    task = TaskSpec("image", "binary", "accuracy", "label", tmp_path / "train", tmp_path / "val")
    data = load_development_data(task)
    assert profile_data(data, "image")["images"]["median_width"] == 20
    params = {"epochs": 4, "image_size": 16, "batch_size": 8, "augmentation": "none", "learning_rate": 0.005}
    result = run_experiment(task, ExperimentConfig("simple_cnn", params), data, tmp_path / "cnn", 1)
    assert result.validation_metrics["accuracy"] >= 0.9
    assert "best epoch" in result.notes
    reloaded = load_classifier(result.model_path)
    assert list(reloaded.predict(data.validation.features)).count("dark") == 8
    config = ExperimentConfig("simple_cnn", params)
    final = refit_on_development_data(task, config, result, data, {1: (config, result)})
    assert final.training_summary["refit"] is False  # deep models keep their validated weights


def test_catalog_entries_have_valid_defaults():
    from runtime.schemas import validate_parameters

    for name, entry in ALGORITHMS.items():
        if name != "soft_voting_ensemble":
            validate_parameters(entry["parameters"], {})


def test_transformer_with_a_tiny_cached_model(text_pair_task):
    pytest.importorskip("transformers")
    from models.transformer import TransformerClassifier

    data = load_development_data(text_pair_task)
    model = TransformerClassifier("google/bert_uncased_L-2_H-128_A-2", epochs=1, batch_size=16, max_length=16)
    try:
        model.fit(data.train.features, data.train.labels, validation=(data.validation.features, data.validation.labels))
    except OSError:
        pytest.skip("tiny test model not available offline")
    import pickle

    restored = pickle.loads(pickle.dumps(model))
    assert np.allclose(restored.predict_proba(data.validation.features), model.predict_proba(data.validation.features),
                       atol=1e-3)
