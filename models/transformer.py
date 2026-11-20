"""Fine-tuned transformer encoder for text classification (Hugging Face).

One text column -> single sequence; two columns -> sentence pair;
more columns -> joined with a separator. With validation data, the weights of
the best epoch are kept and that epoch count is reported for refitting.
"""

from __future__ import annotations

import numpy as np
import pandas as pd
import torch

from models.torch_helpers import EpochTracker, bytes_to_state, seed_everything, state_to_bytes

EARLY_STOP_PATIENCE = 3  # epochs without a new best validation score before training stops


def _accuracy(labels, probabilities, classes):
    return float(np.mean(classes[probabilities.argmax(axis=1)] == labels))


class TransformerClassifier:
    def __init__(self, model_name="distilroberta-base", epochs=3, learning_rate=3e-5, batch_size=32,
                 max_length=128, pair_swap_augmentation=False, random_state=42, max_seconds=None,
                 device="auto", encoder_lr_scale=1.0, freeze_encoder_epochs=0):
        self.model_name = model_name
        self.epochs = epochs
        self.learning_rate = learning_rate
        self.batch_size = batch_size
        self.max_length = max_length
        self.pair_swap_augmentation = pair_swap_augmentation
        self.random_state = random_state
        self.max_seconds = max_seconds
        if device not in ("auto", "cpu", "cuda"):
            raise ValueError("device must be auto, cpu or cuda")
        if not 0 < encoder_lr_scale <= 1:
            raise ValueError("encoder_lr_scale must be in (0, 1]")
        if not isinstance(freeze_encoder_epochs, int) or not 0 <= freeze_encoder_epochs < epochs:
            raise ValueError("freeze_encoder_epochs must be nonnegative and less than epochs")
        self.device = device
        self.encoder_lr_scale = encoder_lr_scale
        self.freeze_encoder_epochs = freeze_encoder_epochs

    # ------------------------------------------------------------------ #
    def _texts(self, X: pd.DataFrame) -> tuple[list[str], list[str] | None]:
        X = pd.DataFrame(X).fillna("").astype(str)
        if X.shape[1] == 1:
            return X.iloc[:, 0].tolist(), None
        if X.shape[1] == 2:
            return X.iloc[:, 0].tolist(), X.iloc[:, 1].tolist()
        return X.agg(" | ".join, axis=1).tolist(), None

    def _encode(self, first, second):
        return self.tokenizer_(first, second, truncation=True, max_length=self.max_length,
                               padding=True, return_tensors="pt")

    def _uses_swap(self) -> bool:
        return bool(self.pair_swap_augmentation and self.pair_input_ and len(self.classes_) == 2)

    def fit(self, X, y, validation=None, scorer=None):
        from transformers import AutoModelForSequenceClassification, AutoTokenizer, get_linear_schedule_with_warmup

        seed_everything(self.random_state)
        device = self._runtime_device()
        self.device_ = device.type  # the device actually used; prediction runs there when it is available
        self.classes_ = np.unique(y)
        targets = np.searchsorted(self.classes_, y)
        first, second = self._texts(X)
        self.pair_input_ = second is not None
        if self._uses_swap():  # the swapped pair has the opposite label
            first, second = first + second, second + first
            targets = np.r_[targets, 1 - targets]

        self.tokenizer_ = AutoTokenizer.from_pretrained(self.model_name)
        model = AutoModelForSequenceClassification.from_pretrained(self.model_name, num_labels=len(self.classes_))
        self.config_ = model.config
        model.to(device)
        encoder = model.base_model
        encoder_ids = {id(parameter) for parameter in encoder.parameters()}
        head = [parameter for parameter in model.parameters() if id(parameter) not in encoder_ids]
        optimizer = torch.optim.AdamW([
            {"params": list(encoder.parameters()), "lr": self.learning_rate * self.encoder_lr_scale},
            {"params": head, "lr": self.learning_rate},
        ], weight_decay=0.01)
        steps_per_epoch = (len(first) + self.batch_size - 1) // self.batch_size
        total_steps = steps_per_epoch * self.epochs
        scheduler = get_linear_schedule_with_warmup(optimizer, int(0.06 * total_steps), total_steps)
        use_amp = device.type == "cuda"
        scaler = torch.amp.GradScaler(enabled=use_amp)
        scorer = scorer or _accuracy
        chance = None
        if validation is not None:  # score of always predicting the most frequent training class
            constant = np.zeros((len(validation[1]), len(self.classes_)))
            constant[:, np.bincount(np.searchsorted(self.classes_, y)).argmax()] = 1.0
            chance = scorer(validation[1], constant, self.classes_)
        tracker = EpochTracker(self.max_seconds, patience=EARLY_STOP_PATIENCE, chance_score=chance)
        rng = np.random.RandomState(self.random_state)
        epoch_diagnostics = []

        for epoch in range(1, self.epochs + 1):
            model.train()
            encoder_frozen = epoch <= self.freeze_encoder_epochs
            encoder.requires_grad_(not encoder_frozen)
            if encoder_frozen:
                encoder.eval()
            total_loss, examples_seen, gradient_norms, overflow_steps, steps = 0.0, 0, [], 0, 0
            order = rng.permutation(len(first))
            for start in range(0, len(order), self.batch_size):
                batch = order[start:start + self.batch_size]
                encoded = self._encode([first[i] for i in batch],
                                       None if second is None else [second[i] for i in batch]).to(device)
                with torch.autocast(device.type, dtype=torch.float16, enabled=use_amp):
                    logits = model(**encoded).logits
                loss = torch.nn.functional.cross_entropy(logits.float(), torch.as_tensor(targets[batch], device=device))
                if not torch.isfinite(loss):
                    raise FloatingPointError(f"Non-finite Transformer loss at epoch {epoch}")
                optimizer.zero_grad(set_to_none=True)
                scaler.scale(loss).backward()
                scaler.unscale_(optimizer)
                # With fp16 mixed precision an inf/NaN gradient norm is expected while GradScaler searches
                # for its loss scale: scaler.step() then skips the update and scaler.update() lowers the
                # scale. Raising here (error_if_nonfinite=True) would kill healthy GPU runs.
                norm = torch.nn.utils.clip_grad_norm_(model.parameters(), max_norm=1.0)
                steps += 1
                if torch.isfinite(norm):
                    gradient_norms.append(float(norm))
                else:
                    overflow_steps += 1
                scaler.step(optimizer)
                scaler.update()
                scheduler.step()
                total_loss += float(loss.detach()) * len(batch)
                examples_seen += len(batch)
                if tracker.out_of_time():
                    break
            if steps and overflow_steps == steps:
                raise FloatingPointError(f"Every gradient step of epoch {epoch} overflowed; no update was made")
            self.model_ = model
            score = None
            diagnostic = {
                "epoch": epoch, "training_loss": total_loss / max(1, examples_seen),
                "mean_gradient_norm_before_clip": float(np.mean(gradient_norms)) if gradient_norms else None,
                "skipped_overflow_steps": overflow_steps,
                "encoder_frozen": encoder_frozen,
                "learning_rates": [group["lr"] for group in optimizer.param_groups],
            }
            if validation is not None:
                probabilities = self.predict_proba(validation[0])
                score = scorer(validation[1], probabilities, self.classes_)
                predicted = self.classes_[probabilities.argmax(axis=1)]
                diagnostic["validation_prediction_counts"] = {
                    str(label): int(np.count_nonzero(predicted == label)) for label in self.classes_
                }
                diagnostic["validation_mean_confidence"] = float(probabilities.max(axis=1).mean())
                diagnostic["validation_score"] = float(score)
            epoch_diagnostics.append(diagnostic)
            tracker.end_epoch(epoch, model, score)
            if tracker.finished:
                break

        tracker.restore_best(model)
        self.model_ = model.to("cpu").eval()
        self.training_summary_ = tracker.summary()
        self.training_summary_.update(
            device=str(device), encoder_lr_scale=self.encoder_lr_scale,
            freeze_encoder_epochs=self.freeze_encoder_epochs, epoch_diagnostics=epoch_diagnostics,
            pair_swap_augmentation=self._uses_swap(),
        )
        if use_amp:
            torch.cuda.empty_cache()
        return self

    def _runtime_device(self) -> torch.device:
        """auto -> GPU when available; a model trained on GPU still predicts on a CPU-only machine."""
        wanted = getattr(self, "device_", None) or getattr(self, "device", "auto")
        if wanted in ("auto", "cuda"):
            return torch.device("cuda" if torch.cuda.is_available() else "cpu")
        return torch.device("cpu")

    @torch.inference_mode()
    def _probabilities(self, first, second) -> np.ndarray:
        device = self._runtime_device()
        model = self.model_.to(device).eval()
        outputs = []
        for start in range(0, len(first), 128):
            encoded = self._encode(first[start:start + 128],
                                   None if second is None else second[start:start + 128]).to(device)
            with torch.autocast(device.type, dtype=torch.float16, enabled=device.type == "cuda"):
                outputs.append(model(**encoded).logits.float().softmax(dim=-1).cpu().numpy())
        probabilities = np.concatenate(outputs) if outputs else np.zeros((0, len(self.classes_)))
        if not np.isfinite(probabilities).all():
            raise FloatingPointError("Non-finite Transformer prediction probabilities")
        return probabilities

    def predict_proba(self, X) -> np.ndarray:
        first, second = self._texts(X)
        probabilities = self._probabilities(first, second)
        if self._uses_swap():  # average both orders for a symmetric prediction
            swapped = self._probabilities(second, first)[:, ::-1]
            probabilities = (probabilities + swapped) / 2
        return probabilities

    def predict(self, X):
        return self.classes_[self.predict_proba(X).argmax(axis=1)]

    # Pickle the weights as bytes and rebuild the network from its config,
    # so loading never needs to download anything.
    def __getstate__(self):
        state = self.__dict__.copy()
        if "model_" in state:
            state["model_"] = state_to_bytes(self.model_)
        return state

    def __setstate__(self, state):
        self.__dict__.update(state)
        if isinstance(state.get("model_"), bytes):
            from transformers import AutoModelForSequenceClassification

            model = AutoModelForSequenceClassification.from_config(self.config_)
            model.load_state_dict(bytes_to_state(state["model_"]))
            self.model_ = model.eval()


def build_transformer_model(params: dict, seed: int, max_seconds: float | None) -> TransformerClassifier:
    return TransformerClassifier(params["model_name"], params["epochs"], params["learning_rate"],
                                 params["batch_size"], params["max_length"], params["pair_swap_augmentation"],
                                 seed, max_seconds, params["device"], params["encoder_lr_scale"],
                                 params["freeze_encoder_epochs"])
