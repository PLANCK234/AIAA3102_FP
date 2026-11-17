"""Image classifiers: a small CNN trained from scratch and a pretrained ResNet.

Inputs are DataFrames with one column of absolute image paths. Images are
decoded and resized once; small datasets are cached in memory as uint8.
"""

from __future__ import annotations

import numpy as np
import pandas as pd
import torch
from PIL import Image, ImageOps
from torch import nn

from models.torch_helpers import EpochTracker, bytes_to_state, pick_device, seed_everything, state_to_bytes

IMAGENET_MEAN = torch.tensor([0.485, 0.456, 0.406]).view(1, 3, 1, 1)
IMAGENET_STD = torch.tensor([0.229, 0.224, 0.225]).view(1, 3, 1, 1)
MEMORY_CACHE_LIMIT_BYTES = 2 * 1024**3


def load_images(paths: list[str], size: int) -> torch.Tensor:
    """Decode, fix EXIF rotation, convert to RGB and resize -> uint8 tensor (N, 3, size, size)."""
    if len(paths) * 3 * size * size > MEMORY_CACHE_LIMIT_BYTES:
        raise MemoryError("Image set too large for the in-memory cache; choose a smaller image_size")
    array = np.empty((len(paths), size, size, 3), dtype=np.uint8)
    for i, path in enumerate(paths):
        try:
            with Image.open(path) as image:
                image = ImageOps.exif_transpose(image).convert("RGB").resize((size, size), Image.BILINEAR)
                array[i] = np.asarray(image)
        except OSError as error:
            raise ValueError(f"Cannot read image {path}: {error}") from error
    return torch.from_numpy(array).permute(0, 3, 1, 2).contiguous()


def augment(batch: torch.Tensor, mode: str) -> torch.Tensor:
    """Random shift (pad + crop) and optional horizontal flip on a float batch."""
    if mode == "none":
        return batch
    size = batch.shape[-1]
    pad = max(2, size // 8)
    padded = nn.functional.pad(batch, (pad, pad, pad, pad), mode="reflect")
    x, y = np.random.randint(0, 2 * pad + 1, size=2)
    batch = padded[:, :, y:y + size, x:x + size]
    if mode == "crop_flip":
        flip = torch.rand(batch.shape[0], device=batch.device) < 0.5
        batch = torch.where(flip.view(-1, 1, 1, 1), batch.flip(-1), batch)
    return batch


def small_cnn(n_classes: int) -> nn.Module:
    layers, channels = [], 3
    for width in (32, 64, 128):
        layers += [nn.Conv2d(channels, width, 3, padding=1, bias=False), nn.BatchNorm2d(width), nn.ReLU(),
                   nn.Conv2d(width, width, 3, padding=1, bias=False), nn.BatchNorm2d(width), nn.ReLU(),
                   nn.MaxPool2d(2)]
        channels = width
    head = [nn.AdaptiveAvgPool2d(1), nn.Flatten(), nn.Dropout(0.3), nn.Linear(channels, n_classes)]
    return nn.Sequential(*layers, *head)


def pretrained_resnet(n_classes: int, depth: int, freeze_backbone: bool) -> nn.Module:
    from torchvision import models

    factory = {18: models.resnet18, 50: models.resnet50}[depth]
    network = factory(weights="DEFAULT")  # downloaded once into the torch cache
    if freeze_backbone:
        network.requires_grad_(False)
    network.fc = nn.Linear(network.fc.in_features, n_classes)
    return network


class ImageClassifier:
    def __init__(self, architecture="simple_cnn", epochs=15, learning_rate=1e-3, batch_size=64, image_size=64,
                 augmentation="crop_flip", depth=18, freeze_backbone=False, random_state=42, max_seconds=None):
        self.architecture = architecture
        self.epochs = epochs
        self.learning_rate = learning_rate
        self.batch_size = batch_size
        self.image_size = image_size
        self.augmentation = augmentation
        self.depth = depth
        self.freeze_backbone = freeze_backbone
        self.random_state = random_state
        self.max_seconds = max_seconds

    def _new_network(self, n_classes: int) -> nn.Module:
        if self.architecture == "simple_cnn":
            return small_cnn(n_classes)
        return pretrained_resnet(n_classes, self.depth, self.freeze_backbone)

    def _normalize(self, batch: torch.Tensor) -> torch.Tensor:
        batch = batch.float() / 255.0
        return (batch - IMAGENET_MEAN.to(batch.device)) / IMAGENET_STD.to(batch.device)

    @staticmethod
    def _paths(X) -> list[str]:
        return pd.DataFrame(X).iloc[:, 0].astype(str).tolist()

    def fit(self, X, y, validation=None, scorer=None):
        seed_everything(self.random_state)
        device = pick_device()
        self.classes_ = np.unique(y)
        targets = torch.as_tensor(np.searchsorted(self.classes_, y))
        images = load_images(self._paths(X), self.image_size)
        validation_images = None if validation is None else load_images(self._paths(validation[0]), self.image_size)

        model = self._new_network(len(self.classes_)).to(device)
        trainable = [p for p in model.parameters() if p.requires_grad]
        optimizer = torch.optim.AdamW(trainable, lr=self.learning_rate, weight_decay=1e-4)
        steps = self.epochs * ((len(images) + self.batch_size - 1) // self.batch_size)
        scheduler = torch.optim.lr_scheduler.OneCycleLR(optimizer, max_lr=self.learning_rate, total_steps=max(1, steps))
        use_amp = device.type == "cuda"
        scaler = torch.amp.GradScaler(enabled=use_amp)
        tracker = EpochTracker(self.max_seconds)
        generator = torch.Generator().manual_seed(self.random_state)

        for epoch in range(1, self.epochs + 1):
            model.train()
            for batch in torch.randperm(len(images), generator=generator).split(self.batch_size):
                inputs = augment(self._normalize(images[batch].to(device)), self.augmentation)
                with torch.autocast(device.type, dtype=torch.float16, enabled=use_amp):
                    loss = nn.functional.cross_entropy(model(inputs).float(), targets[batch].to(device))
                optimizer.zero_grad(set_to_none=True)
                scaler.scale(loss).backward()
                scaler.unscale_(optimizer)
                torch.nn.utils.clip_grad_norm_(model.parameters(), max_norm=1.0)
                scaler.step(optimizer)
                scaler.update()
                scheduler.step()
                if tracker.out_of_time():
                    break
            self.model_ = model
            score = None
            if validation is not None:
                probabilities = self._predict_tensor(validation_images)
                score = (scorer(validation[1], probabilities, self.classes_) if scorer
                         else float(np.mean(self.classes_[probabilities.argmax(1)] == validation[1])))
            tracker.end_epoch(epoch, model, score)
            if tracker.stopped_early:
                break

        tracker.restore_best(model)
        self.model_ = model.to("cpu").eval()
        self.training_summary_ = tracker.summary()
        return self

    @torch.inference_mode()
    def _predict_tensor(self, images: torch.Tensor) -> np.ndarray:
        device = pick_device()
        model = self.model_.to(device).eval()
        outputs = []
        for batch in images.split(256):
            with torch.autocast(device.type, dtype=torch.float16, enabled=device.type == "cuda"):
                outputs.append(model(self._normalize(batch.to(device))).float().softmax(dim=1).cpu().numpy())
        return np.concatenate(outputs) if outputs else np.zeros((0, len(self.classes_)))

    def predict_proba(self, X) -> np.ndarray:
        return self._predict_tensor(load_images(self._paths(X), self.image_size))

    def predict(self, X):
        return self.classes_[self.predict_proba(X).argmax(axis=1)]

    def __getstate__(self):
        state = self.__dict__.copy()
        if "model_" in state:
            state["model_"] = state_to_bytes(self.model_)
        return state

    def __setstate__(self, state):
        self.__dict__.update(state)
        if isinstance(state.get("model_"), bytes):
            if self.architecture == "simple_cnn":
                network = small_cnn(len(self.classes_))
            else:
                from torchvision import models

                network = {18: models.resnet18, 50: models.resnet50}[self.depth](weights=None)
                network.fc = nn.Linear(network.fc.in_features, len(self.classes_))
            network.load_state_dict(bytes_to_state(state["model_"]))
            self.model_ = network.eval()


def build_image_model(algorithm: str, params: dict, seed: int, max_seconds: float | None) -> ImageClassifier:
    if algorithm == "simple_cnn":
        return ImageClassifier("simple_cnn", params["epochs"], params["learning_rate"], params["batch_size"],
                               params["image_size"], params["augmentation"], random_state=seed,
                               max_seconds=max_seconds)
    if algorithm == "pretrained_resnet":
        return ImageClassifier("pretrained_resnet", params["epochs"], params["learning_rate"], params["batch_size"],
                               params["image_size"], params["augmentation"], params["depth"],
                               params["freeze_backbone"], seed, max_seconds)
    raise ValueError(f"Unknown image algorithm {algorithm!r}")
