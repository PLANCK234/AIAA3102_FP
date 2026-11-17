"""Binary paired-text baselines and mixed-precision Transformer fine-tuning."""

from __future__ import annotations

import gc
import json
import math
import random
import time
from pathlib import Path

import joblib
import numpy as np
import torch
from sklearn.model_selection import StratifiedKFold
from transformers import AutoModelForSequenceClassification, AutoTokenizer, get_linear_schedule_with_warmup


from models.text import PairDifferenceClassifier


import hashlib
import os
import tempfile
from datetime import datetime, timezone
from sklearn.metrics import accuracy_score, balanced_accuracy_score, f1_score, log_loss
def timestamp():
    return datetime.now(timezone.utc).isoformat()


def write_json(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent,
                                     prefix=path.name, suffix=".tmp", delete=False) as stream:
        stream.write(json.dumps(value, ensure_ascii=False, indent=2, default=str))
        temporary = stream.name
    try:
        os.replace(temporary, path)
    finally:
        Path(temporary).unlink(missing_ok=True)


def record(directory, event, **values):
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    row = {"timestamp": timestamp(), "event": event, **values}
    with (directory / "events.jsonl").open("a", encoding="utf-8") as stream:
        stream.write(json.dumps(row, ensure_ascii=False, default=str) + "\n")
    print(json.dumps(row, ensure_ascii=False, default=str), flush=True)


def sha256(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def metrics(labels, probabilities):
    predictions = np.asarray(probabilities).argmax(axis=1)
    return {
        "accuracy": float(accuracy_score(labels, predictions)),
        "balanced_accuracy": float(balanced_accuracy_score(labels, predictions)),
        "f1_macro": float(f1_score(labels, predictions, average="macro")),
        "log_loss": float(log_loss(labels, probabilities, labels=np.arange(probabilities.shape[1]))),
    }


def save_candidate(directory, name, labels, probabilities, configuration, **extra):
    directory = Path(directory)
    candidate = directory / name
    candidate.mkdir(parents=True, exist_ok=True)
    probabilities = np.asarray(probabilities, dtype=np.float64)
    if not np.isfinite(probabilities).all():
        raise ValueError("Nonfinite candidate probabilities")
    np.save(candidate / "validation_probabilities.npy", probabilities)
    result = {"name": name, "configuration": configuration, "validation_metrics": metrics(labels, probabilities), **extra}
    write_json(candidate / "candidate.json", result)
    record(directory, "candidate_finished", **result)
    return result


def candidates(directory):
    return [json.loads(p.read_text(encoding="utf-8")) for p in sorted(Path(directory).glob("*/candidate.json"))]


def ensure_unfrozen(directory):
    if (Path(directory) / "frozen_selection.json").exists():
        raise RuntimeError("Selection is frozen. Further search requires a separate development run.")


def paired_texts(frame):
    if frame.shape[1] != 2:
        raise NotImplementedError("This text benchmark requires two input text columns")
    clean = frame.fillna("").astype(str)
    return clean.iloc[:, 0].tolist(), clean.iloc[:, 1].tolist()


def encode(tokenizer, first, second, max_length=128):
    encoded = tokenizer(first, second, truncation=True, max_length=max_length, padding=False)
    return [{key: values[index] for key, values in encoded.items()} for index in range(len(first))]


def padded_batch(tokenizer, examples, device):
    return tokenizer.pad(examples, padding=True, pad_to_multiple_of=8, return_tensors="pt").to(device)


def rank_logits(model, tokenizer, examples, device):
    batch = padded_batch(tokenizer, [row["first"] for row in examples] + [row["second"] for row in examples], device)
    output = model(**batch).logits
    scores = output[:, 1] - output[:, 0]
    margin = scores[:len(examples)] - scores[len(examples):]
    return torch.stack([-margin/2, margin/2], dim=1)


@torch.inference_mode()
def probabilities(model, tokenizer, frame, batch_size=24, max_length=128, architecture="cross_encoder"):
    first, second = paired_texts(frame)
    device = next(model.parameters()).device
    model.eval()
    if architecture == "shared_scorer":
        left = encode(tokenizer, first, None, max_length)
        right = encode(tokenizer, second, None, max_length)
        examples = [{"first": a, "second": b} for a, b in zip(left, right, strict=True)]
        output = []
        for start in range(0, len(examples), batch_size):
            with torch.autocast(device.type, dtype=torch.float16, enabled=device.type == "cuda"):
                logits = rank_logits(model, tokenizer, examples[start:start+batch_size], device)
            output.append(logits.float().softmax(-1).cpu().numpy())
        return np.concatenate(output)
    values = []
    for left, right in [(first, second), (second, first)]:
        examples = encode(tokenizer, left, right, max_length)
        output = []
        for start in range(0, len(examples), batch_size):
            batch = padded_batch(tokenizer, examples[start:start+batch_size], device)
            with torch.autocast(device.type, dtype=torch.float16, enabled=device.type == "cuda"):
                logits = model(**batch).logits
            output.append(logits.float().softmax(-1).cpu().numpy())
        values.append(np.concatenate(output))
    return (values[0] + values[1][:, ::-1]) / 2


def train(data, directory, model_name, seed, epochs, learning_rate, batch_size, architecture="cross_encoder"):
    directory = Path(directory)
    ensure_unfrozen(directory)
    if len(np.unique(data.train.labels)) != 2:
        raise NotImplementedError("Paired-text swap augmentation requires binary labels")
    torch.set_num_threads(4)
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    torch.cuda.manual_seed_all(seed)
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    if device.type == "cuda":
        torch.backends.cuda.matmul.allow_tf32 = True
    name = f"{model_name.split('/')[-1]}_s{seed}_lr{learning_rate:g}"
    if architecture == "shared_scorer":
        name += "_scorer"
    candidate_directory = directory / name
    if (candidate_directory / "candidate.json").exists():
        raise FileExistsError(f"Completed candidate already exists: {name}")
    candidate_directory.mkdir(parents=True, exist_ok=True)
    configuration = {"family": "transformer", "candidate": name, "model_name": model_name,
                     "seed": seed, "epochs": epochs, "learning_rate": learning_rate,
                     "batch_size": batch_size, "gradient_accumulation": 2, "max_length": 128,
                     "swap_augmentation": True, "swap_test_time_average": True,
                     "precision": "float16 autocast, gradient scaling, float32 parameters and optimizer states",
                     "architecture": architecture}
    record(directory, "transformer_started", configuration=configuration)
    cache = Path(__file__).resolve().parent / "cache" / "huggingface"
    # Reuse an already downloaded model read-only when available.
    try:
        tokenizer = AutoTokenizer.from_pretrained(model_name, local_files_only=True)
        model = AutoModelForSequenceClassification.from_pretrained(model_name, num_labels=2, local_files_only=True)
    except OSError:
        tokenizer = AutoTokenizer.from_pretrained(model_name, cache_dir=cache)
        model = AutoModelForSequenceClassification.from_pretrained(model_name, num_labels=2, cache_dir=cache)
    model.to(device)
    first, second = paired_texts(data.train.features)
    if architecture == "shared_scorer":
        left = encode(tokenizer, first, None)
        right = encode(tokenizer, second, None)
        examples = ([{"first": a, "second": b} for a, b in zip(left, right, strict=True)]
                    + [{"first": b, "second": a} for a, b in zip(left, right, strict=True)])
        lengths = [len(a["input_ids"]) for a in left+right]
    else:
        examples = encode(tokenizer, first, second) + encode(tokenizer, second, first)
        lengths = [len(row["input_ids"]) for row in examples]
    targets = np.r_[data.train.labels, 1 - data.train.labels]
    configuration["pretrained_commit"] = getattr(model.config, "_commit_hash", None)
    record(directory, "transformer_loaded", name=name, augmented_train_rows=len(targets),
           token_length_percentiles=np.percentile(lengths, [50, 90, 99, 100]).tolist(),
           parameter_count=sum(parameter.numel() for parameter in model.parameters()), device=str(device))
    decay, no_decay = [], []
    for parameter_name, parameter in model.named_parameters():
        if parameter_name.endswith("bias") or "LayerNorm.weight" in parameter_name:
            no_decay.append(parameter)
        else:
            decay.append(parameter)
    optimizer = torch.optim.AdamW([{"params": decay, "weight_decay": 0.01},
                                   {"params": no_decay, "weight_decay": 0.0}],
                                  lr=learning_rate, eps=1e-6)
    scaler = torch.amp.GradScaler(device.type, enabled=device.type == "cuda")
    updates_per_epoch = math.ceil(math.ceil(len(examples)/batch_size)/2)
    scheduler = get_linear_schedule_with_warmup(optimizer, int(0.1*updates_per_epoch*epochs), updates_per_epoch*epochs)
    best_key, best_probabilities, best_epoch = (-1, -float("inf")), None, None
    rng = np.random.default_rng(seed)
    started = time.monotonic()
    history = []
    for epoch in range(1, epochs+1):
        model.train()
        optimizer.zero_grad(set_to_none=True)
        order = rng.permutation(len(examples))
        epoch_loss = 0.0
        batches = math.ceil(len(order)/batch_size)
        for step, start in enumerate(range(0, len(order), batch_size)):
            indices = order[start:start+batch_size]
            with torch.autocast(device.type, dtype=torch.float16, enabled=device.type == "cuda"):
                selected = [examples[index] for index in indices]
                if architecture == "shared_scorer":
                    logits = rank_logits(model, tokenizer, selected, device)
                else:
                    batch = padded_batch(tokenizer, selected, device)
                    logits = model(**batch).logits
                loss = torch.nn.functional.cross_entropy(logits.float(), torch.as_tensor(targets[indices], device=device))
            if not torch.isfinite(loss):
                raise FloatingPointError("Nonfinite Transformer training loss")
            epoch_loss += float(loss.detach()) * len(indices)
            # The final accumulation group can contain a single batch.
            accumulation = 1 if step == batches-1 and batches % 2 else 2
            scaler.scale(loss / accumulation).backward()
            if (step+1) % 2 == 0 or step+1 == batches:
                scaler.unscale_(optimizer)
                torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
                scaler.step(optimizer)
                scaler.update()
                scheduler.step()
                optimizer.zero_grad(set_to_none=True)
            if (step+1) % 200 == 0:
                record(directory, "training_progress", name=name, epoch=epoch, batch=step+1,
                       total_batches=batches, elapsed_seconds=time.monotonic()-started)
        predicted = probabilities(model, tokenizer, data.validation.features, architecture=architecture)
        scores = metrics(data.validation.labels, predicted)
        row = {"epoch": epoch, "loss": epoch_loss/len(examples), "validation_metrics": scores,
               "elapsed_seconds": time.monotonic()-started}
        history.append(row)
        record(directory, "epoch_finished", name=name, **row)
        np.save(candidate_directory / f"epoch_{epoch}_validation.npy", predicted)
        key = (scores["accuracy"], -scores["log_loss"])
        if key > best_key:
            best_key, best_probabilities, best_epoch = key, predicted, epoch
            model.save_pretrained(candidate_directory / "checkpoint")
            tokenizer.save_pretrained(candidate_directory / "checkpoint")
    configuration["best_epoch"] = best_epoch
    save_candidate(directory, name, data.validation.labels, best_probabilities, configuration,
                   epoch_history=history, runtime_seconds=time.monotonic()-started)
    del optimizer, model, scheduler
    gc.collect()
    if device.type == "cuda":
        torch.cuda.empty_cache()


def baseline(data, directory):
    directory = Path(directory)
    ensure_unfrozen(directory)
    folds = list(StratifiedKFold(3, shuffle=True, random_state=42).split(data.train.features, data.train.labels))
    results = []
    for analyzer in ["word", "both"]:
        for regularization in [0.1, 1.0, 10.0]:
            parameters = {"analyzer": analyzer, "max_ngram": 2, "min_df": 2, "C": regularization}
            scores = []
            for train_indices, valid_indices in folds:
                model = PairDifferenceClassifier(**parameters).fit(data.train.features.iloc[train_indices], data.train.labels[train_indices])
                scores.append(float(np.mean(model.predict(data.train.features.iloc[valid_indices]) == data.train.labels[valid_indices])))
            results.append((float(np.mean(scores)), parameters))
            record(directory, "tfidf_cv_finished", parameters=parameters, fold_scores=scores, cv_accuracy=float(np.mean(scores)))
    score, parameters = max(results, key=lambda row: row[0])
    model = PairDifferenceClassifier(**parameters).fit(data.train.features, data.train.labels)
    name = "tfidf_train_cv"
    (directory / name).mkdir(parents=True, exist_ok=True)
    joblib.dump(model, directory / name / "model.joblib")
    save_candidate(directory, name, data.validation.labels, model.predict_proba(data.validation.features),
                   {"family": "tfidf", "candidate": name, "parameters": parameters}, cv_accuracy=score)


def ensembles(data, directory):
    directory = Path(directory)
    ensure_unfrozen(directory)
    transformers = [row for row in candidates(directory) if row["configuration"]["family"] == "transformer"]
    if len(transformers) < 2:
        return
    groups = {"transformer_all": transformers}
    model_names = sorted({row["configuration"]["model_name"] for row in transformers})
    for model_name in model_names:
        selected = [row for row in transformers if row["configuration"]["model_name"] == model_name]
        if len(selected) > 1:
            groups[model_name.split('/')[-1] + "_seeds"] = selected
    for name, members in groups.items():
        values = [np.load(directory / row["name"] / "validation_probabilities.npy") for row in members]
        configurations = [row["configuration"] for row in members]
        save_candidate(directory, name, data.validation.labels, np.mean(values, axis=0),
                       {"family": "ensemble", "members": configurations, "weights": [1/len(members)]*len(members)})


class TextPredictor:
    def __init__(self, directory, configuration):
        self.directory = Path(directory)
        self.configuration = configuration

    def predict_proba(self, features):
        configuration = self.configuration
        if configuration["family"] == "ensemble":
            outputs = [TextPredictor(self.directory, member).predict_proba(features) for member in configuration["members"]]
            return np.average(outputs, axis=0, weights=configuration["weights"])
        candidate = self.directory / configuration["candidate"]
        if configuration["family"] == "tfidf":
            return joblib.load(candidate / "model.joblib").predict_proba(features)
        device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        tokenizer = AutoTokenizer.from_pretrained(candidate / "checkpoint", local_files_only=True)
        model = AutoModelForSequenceClassification.from_pretrained(candidate / "checkpoint", local_files_only=True).to(device)
        output = probabilities(model, tokenizer, features, max_length=configuration["max_length"],
                               architecture=configuration.get("architecture", "cross_encoder"))
        del model
        gc.collect()
        if device.type == "cuda":
            torch.cuda.empty_cache()
        return output


def main():
    import argparse
    from types import SimpleNamespace
    import pandas as pd
    parser = argparse.ArgumentParser()
    parser.add_argument("command", choices=["train", "finish", "all"])
    parser.add_argument("--model", default="roberta-base")
    parser.add_argument("--lr", type=float, default=2e-5)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--wait-pid", type=int)
    args = parser.parse_args()
    if args.wait_pid:
        import psutil
        try:
            psutil.Process(args.wait_pid).wait()
        except psutil.NoSuchProcess:
            pass
    base = Path(__file__).resolve().parent
    directory = base / "results/text"
    data_path = base.parent / "headlines_ctr_clean"
    def split(name):
        frame = pd.read_csv(data_path / f"{name}.csv")
        return SimpleNamespace(features=frame[["headline_A", "headline_B"]], labels=frame["label_pairwise"].to_numpy())
    data = SimpleNamespace(train=split("train"), validation=split("val"))
    if args.command in {"train", "all"}:
        train(data, directory, args.model, args.seed, 4, args.lr, 12)
        if args.command == "train":
            return
    destination = base / "results/text_final"
    destination.mkdir(exist_ok=True)
    if (destination / "summary.json").exists():
        print((destination / "summary.json").read_text())
        return
    successful = [row for row in candidates(directory) if row["configuration"]["family"] == "transformer"
                  and row["validation_metrics"]["accuracy"] >= 0.65]
    if len(successful) >= 2:
        probabilities = np.mean([np.load(directory / row["name"] / "validation_probabilities.npy") for row in successful], axis=0)
        save_candidate(directory, "transformer_average", data.validation.labels, probabilities,
                       {"family": "ensemble", "members": [row["configuration"] for row in successful],
                        "weights": [1/len(successful)]*len(successful)})
    winner = max(candidates(directory), key=lambda row: (row["validation_metrics"]["accuracy"],
                                                        -row["validation_metrics"]["log_loss"]))
    configuration = winner["configuration"]
    import shutil
    members = configuration.get("members", [configuration])
    for member in members:
        source = directory / member["candidate"]
        shutil.copytree(source, destination / member["candidate"], dirs_exist_ok=True)
    write_json(destination / "selected_model.json", configuration)
    predictor = TextPredictor(destination, configuration)
    probe = predictor.predict_proba(data.validation.features.iloc[:8])
    assert np.isfinite(probe).all() and np.allclose(probe.sum(axis=1), 1)
    with (destination / "test_evaluation_started.json").open("x", encoding="utf8") as stream:
        json.dump({"selected": winner["name"], "validation": winner["validation_metrics"]}, stream)
    test = split("test")
    probabilities = predictor.predict_proba(test.features)
    predictions = probabilities.argmax(axis=1)
    pd.DataFrame({"row_id": np.arange(len(predictions)), "prediction": predictions,
                  "probability_0": probabilities[:, 0], "probability_1": probabilities[:, 1]}).to_csv(destination / "test_predictions.csv", index=False)
    summary = {"selected": winner["name"], "validation_accuracy": winner["validation_metrics"]["accuracy"],
               "test_accuracy": float(np.mean(predictions == test.labels)), "correct": int(np.sum(predictions == test.labels)),
               "test_rows": len(predictions), "test_evaluations": 1, "refit": "best validation epoch retained",
               "prior_baseline_test_evaluations": int((directory / "summary.json").exists()),
               "selection_basis": "validation accuracy, then validation log loss"}
    write_json(destination / "summary.json", summary)
    print(summary, flush=True)


if __name__ == "__main__":
    main()
