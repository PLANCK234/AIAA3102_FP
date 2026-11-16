"""Small helpers shared by the PyTorch models (text transformer and image CNNs)."""

from __future__ import annotations

import copy
import io
import random
import time

import numpy as np
import torch


def pick_device() -> torch.device:
    return torch.device("cuda" if torch.cuda.is_available() else "cpu")


def seed_everything(seed: int) -> None:
    random.seed(seed)
    np.random.seed(seed % (2**32))
    torch.manual_seed(seed)


def state_to_bytes(module: torch.nn.Module) -> bytes:
    buffer = io.BytesIO()
    torch.save({k: v.detach().cpu() for k, v in module.state_dict().items()}, buffer)
    return buffer.getvalue()


def bytes_to_state(data: bytes) -> dict:
    return torch.load(io.BytesIO(data), map_location="cpu", weights_only=True)


class EpochTracker:
    """Keeps the weights of the best epoch (by a validation score) and enforces a
    soft time limit: training stops after the batch in which the limit passed.

    Optional early exits (they only save time; the best weights are kept either way):
    * patience: stop after this many epochs without a new best validation score;
    * chance_score: the score of always predicting the majority class. If the best score is
      still within 0.02 of it after three epochs, training has collapsed and is stopped."""

    COLLAPSE_CHECK_EPOCH = 3
    COLLAPSE_MARGIN = 0.02

    def __init__(self, max_seconds: float | None, patience: int | None = None, chance_score: float | None = None):
        self.started = time.perf_counter()
        self.max_seconds = max_seconds
        self.patience = patience
        self.chance_score = chance_score
        self.collapsed = False
        self.stopped_without_improvement = False
        self.best_score = -np.inf
        self.best_epoch = 0
        self.best_state = None
        self.epoch_scores: list[float] = []
        self.stopped_early = False

    def out_of_time(self) -> bool:
        if self.max_seconds is not None and time.perf_counter() - self.started > self.max_seconds:
            self.stopped_early = True
        return self.stopped_early

    def end_epoch(self, epoch: int, model: torch.nn.Module, score: float | None) -> None:
        """score=None means no validation data: always keep the latest weights."""
        if score is None:
            self.best_epoch, self.best_state = epoch, copy.deepcopy(model.state_dict())
            return
        self.epoch_scores.append(round(float(score), 5))
        if score > self.best_score:
            self.best_score, self.best_epoch = score, epoch
            self.best_state = {k: v.detach().cpu().clone() for k, v in model.state_dict().items()}
        if (self.chance_score is not None and epoch >= self.COLLAPSE_CHECK_EPOCH
                and self.best_score <= self.chance_score + self.COLLAPSE_MARGIN):
            self.collapsed = True
        if self.patience is not None and epoch - self.best_epoch >= self.patience:
            self.stopped_without_improvement = True

    @property
    def finished(self) -> bool:
        return self.stopped_early or self.collapsed or self.stopped_without_improvement

    def restore_best(self, model: torch.nn.Module) -> None:
        if self.best_state is not None:
            model.load_state_dict(self.best_state)

    def summary(self) -> dict:
        summary = {"best_epoch": self.best_epoch, "epoch_validation_scores": self.epoch_scores,
                   "stopped_at_time_limit": self.stopped_early}
        if self.collapsed:
            summary["collapsed"] = True
            summary["chance_score"] = round(float(self.chance_score), 5)
        if self.stopped_without_improvement:
            summary["stopped_without_improvement"] = True
        return summary
