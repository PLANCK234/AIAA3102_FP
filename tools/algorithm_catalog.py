"""The menu of candidate algorithms the agent may choose from.

Each entry says which modality it serves, what it does, when it applies, and
the allowed range of every parameter. The runner sends the filtered catalog to
the planner; both the planner and the trainers validate parameters with
runtime.schemas.validate_parameters.
"""

from __future__ import annotations

from runtime.schemas import ENSEMBLE_ALGORITHM


def _float(low, high, default):
    return {"type": "float", "min": low, "max": high, "default": default}


def _int(low, high, default):
    return {"type": "int", "min": low, "max": high, "default": default}


def _choice(choices, default):
    return {"type": "choice", "choices": list(choices), "default": default}


def _bool(default):
    return {"type": "bool", "default": default}


CLASS_WEIGHT = _choice(["none", "balanced"], "none")
AUGMENTATION = _choice(["none", "crop", "crop_flip"], "crop_flip")  # flips are wrong for e.g. digits or text
TRANSFORMER_MODELS = ["distilroberta-base", "roberta-base", "bert-base-multilingual-cased"]

ALGORITHMS: dict[str, dict] = {
    # ----------------------------- tabular ----------------------------- #
    "logistic_regression": {
        "modality": "tabular",
        "summary": "Linear model on one-hot categoricals and standardized numerics. Fast, strong when "
                   "effects are additive; a good first baseline.",
        "parameters": {"C": _float(0.001, 100.0, 1.0), "class_weight": CLASS_WEIGHT},
    },
    "random_forest": {
        "modality": "tabular",
        "summary": "Bagged decision trees on one-hot features. Robust, little tuning, captures interactions.",
        "parameters": {"n_estimators": _int(50, 1000, 400), "max_depth": _int(0, 64, 0),
                       "min_samples_leaf": _int(1, 50, 1), "max_features": _float(0.05, 1.0, 0.3),
                       "class_weight": CLASS_WEIGHT},
        "notes": "max_depth 0 means unlimited.",
    },
    "extra_trees": {
        "modality": "tabular",
        "summary": "Extremely randomized trees; often similar to random forest with lower variance.",
        "parameters": {"n_estimators": _int(50, 1000, 400), "max_depth": _int(0, 64, 0),
                       "min_samples_leaf": _int(1, 50, 1), "max_features": _float(0.05, 1.0, 0.3),
                       "class_weight": CLASS_WEIGHT},
    },
    "hist_gradient_boosting": {
        "modality": "tabular",
        "summary": "Histogram gradient boosting with native categorical support. Usually the strongest "
                   "single model on tabular data; tune learning_rate, max_leaf_nodes and l2_regularization.",
        "parameters": {"learning_rate": _float(0.01, 0.5, 0.06), "max_iter": _int(50, 2000, 400),
                       "max_leaf_nodes": _int(4, 128, 31), "min_samples_leaf": _int(2, 200, 20),
                       "l2_regularization": _float(0.0, 20.0, 0.0), "early_stopping": _bool(True),
                       "class_weight": CLASS_WEIGHT},
        "notes": "early_stopping holds out 10% of the training rows internally.",
    },
    "mlp": {
        "modality": "tabular",
        "summary": "Small fully connected neural network on one-hot/standardized features.",
        "parameters": {"hidden_units": _int(16, 512, 128), "hidden_layers": _int(1, 3, 2),
                       "alpha": _float(1e-6, 1.0, 1e-4), "learning_rate": _float(1e-4, 1e-2, 1e-3),
                       "max_epochs": _int(10, 300, 100)},
    },
    # ------------------------------ text ------------------------------- #
    "tfidf_logistic_regression": {
        "modality": "text",
        "summary": "TF-IDF n-grams of every text column (separate vocabularies) + logistic regression. "
                   "Fast lexical baseline.",
        "parameters": {"analyzer": _choice(["word", "char_wb", "word+char"], "word+char"),
                       "max_ngram": _int(1, 5, 2), "min_df": _int(1, 10, 2),
                       "max_features": _int(5000, 400000, 200000), "C": _float(0.01, 100.0, 4.0),
                       "class_weight": CLASS_WEIGHT},
        "notes": "For char_wb the n-gram range is 2..max(max_ngram,3)+2.",
    },
    "tfidf_linear_svm": {
        "modality": "text",
        "summary": "TF-IDF n-grams + linear SVM (probabilities via calibration). Often the best lexical model.",
        "parameters": {"analyzer": _choice(["word", "char_wb", "word+char"], "word+char"),
                       "max_ngram": _int(1, 5, 2), "min_df": _int(1, 10, 2),
                       "max_features": _int(5000, 400000, 200000), "C": _float(0.01, 10.0, 0.5),
                       "class_weight": CLASS_WEIGHT},
    },
    "tfidf_pair_difference": {
        "modality": "text",
        "requires": "binary task with exactly two text columns",
        "summary": "For comparing two texts: shared TF-IDF, features = vec(text_1) - vec(text_2), "
                   "trained on both orders with flipped labels so the model is antisymmetric.",
        "parameters": {"analyzer": _choice(["word", "char_wb", "word+char"], "word"),
                       "max_ngram": _int(1, 4, 2), "min_df": _int(1, 10, 2), "C": _float(0.01, 100.0, 0.5)},
    },
    "transformer_finetune": {
        "modality": "text",
        "refit": False,  # seed-sensitive: the validated weights are delivered, never retrained blind
        "summary": "Fine-tune a pretrained transformer encoder. Two text columns are encoded as a sentence "
                   "pair. Usually the most accurate text model; minutes per run on GPU, much slower on CPU.",
        "parameters": {"model_name": _choice(TRANSFORMER_MODELS, "distilroberta-base"),
                       "epochs": _int(1, 8, 3), "learning_rate": _float(5e-6, 1e-4, 2e-5),
                       "batch_size": _int(8, 64, 32), "max_length": _int(16, 512, 128),
                       "pair_swap_augmentation": _bool(False),
                       "device": _choice(["auto", "cpu", "cuda"], "auto"),
                       "encoder_lr_scale": _float(0.01, 1.0, 1.0),
                       "freeze_encoder_epochs": _int(0, 7, 0)},
        "notes": "Results vary with random_seed. pair_swap_augmentation applies only to binary two-column tasks: "
                 "adds swapped pairs with flipped labels and averages both orders at prediction time. "
                 "Enable swap only when exchanging texts reverses the label, as stated in the task. "
                 "Two text columns alone do not imply this. device auto uses the GPU when one is available "
                 "(fp16 mixed precision) and the CPU otherwise; on CPU training is much slower. "
                 "encoder_lr_scale multiplies the encoder learning rate; the head uses learning_rate. "
                 "freeze_encoder_epochs must be less than epochs. "
                 "bert-base-multilingual-cased suits non-English text.",
    },
    # ------------------------------ image ------------------------------ #
    "simple_cnn": {
        "modality": "image",
        "refit": False,
        "summary": "Small convolutional network with batch norm trained from scratch. Good for small or "
                   "low-resolution images.",
        "parameters": {"epochs": _int(1, 60, 15), "learning_rate": _float(1e-4, 1e-2, 1e-3),
                       "batch_size": _int(8, 256, 64), "image_size": _int(16, 128, 64),
                       "augmentation": AUGMENTATION},
    },
    "pretrained_resnet": {
        "modality": "image",
        "refit": False,
        "summary": "ImageNet-pretrained ResNet fine-tuned on the task. Strong for natural images.",
        "parameters": {"depth": _choice([18, 50], 18), "epochs": _int(1, 30, 6),
                       "learning_rate": _float(1e-5, 1e-2, 3e-4), "batch_size": _int(8, 128, 32),
                       "image_size": _int(32, 320, 160), "freeze_backbone": _bool(False),
                       "augmentation": AUGMENTATION},
        "notes": "freeze_backbone trains only the last layer (fast, fewer parameters).",
    },
    # ---------------------------- any modality ------------------------- #
    ENSEMBLE_ALGORITHM: {
        "modality": "any",
        "summary": "Average the predicted probabilities of 2-5 earlier successful experiments "
                   "(no retraining). Helps when members are strong but different.",
        "parameters": {"members": {"type": "experiment_ids", "min_items": 2, "max_items": 5}},
    },
}


def catalog_for_task(modality: str, task_type: str, data_profile: dict, gpu_available: bool) -> dict:
    """Return the algorithms that apply to this task, with an availability note."""
    text_columns = len(data_profile.get("text_columns", []))
    catalog = {}
    for name, entry in ALGORITHMS.items():
        if entry["modality"] not in (modality, "any"):
            continue
        if name == "tfidf_pair_difference" and not (task_type == "binary" and text_columns == 2):
            continue
        item = {k: v for k, v in entry.items() if k not in ("modality", "refit")}
        if supports_search(name):
            item["supports_search"] = True
        if name in ("transformer_finetune", "pretrained_resnet", "simple_cnn") and not gpu_available:
            item["notes"] = (item.get("notes", "") + " No GPU detected: training runs on CPU and is slow.").strip()
        catalog[name] = item
    return catalog


def supports_search(algorithm: str) -> bool:
    """Optuna search needs many cheap fits: classic models only, no deep models or ensembles."""
    entry = ALGORITHMS.get(algorithm, {})
    return algorithm != ENSEMBLE_ALGORITHM and entry.get("refit", True) and entry.get("modality") != "image"


def parameter_specs(algorithm: str) -> dict:
    if algorithm not in ALGORITHMS:
        raise ValueError(f"Unknown algorithm {algorithm!r}")
    return ALGORITHMS[algorithm]["parameters"]
