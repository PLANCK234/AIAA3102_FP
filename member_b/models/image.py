"""Image classification with trainable CNNs or a frozen ResNet-18 backbone."""

import numpy as np
import torch
from PIL import Image, ImageOps
from sklearn.preprocessing import LabelEncoder
from torch import nn
from torch.utils.data import DataLoader, Dataset
from torchvision import transforms
from torchvision.models import resnet18

ALGORITHMS = ("cnn", "cnn_batchnorm", "resnet18_transfer")


class ImageDataset(Dataset):
    def __init__(self, paths, transform, labels=None):
        self.paths = paths
        self.transform = transform
        self.labels = labels

    def __len__(self):
        return len(self.paths)

    def __getitem__(self, index):
        path = self.paths[index]
        try:
            with Image.open(path) as source:
                image = self.transform(ImageOps.exif_transpose(source).convert("RGB"))
        except (OSError, ValueError) as error:
            raise ValueError(f"Cannot read image {path}: {error}") from error
        if self.labels is None:
            return image
        return image, self.labels[index]


def small_cnn(n_classes):
    return nn.Sequential(
        nn.Conv2d(3, 16, kernel_size=3, padding=1),
        nn.ReLU(),
        nn.MaxPool2d(2),
        nn.Conv2d(16, 32, kernel_size=3, padding=1),
        nn.ReLU(),
        nn.MaxPool2d(2),
        nn.Conv2d(32, 64, kernel_size=3, padding=1),
        nn.ReLU(),
        nn.AdaptiveAvgPool2d((2, 2)),
        nn.Flatten(),
        nn.Linear(64 * 4, n_classes),
    )


def batchnorm_cnn(n_classes):
    layers = []
    for in_channels, out_channels in ((3, 16), (16, 32), (32, 64)):
        layers.extend([
            nn.Conv2d(in_channels, out_channels, kernel_size=3, padding=1, bias=False),
            nn.BatchNorm2d(out_channels),
            nn.ReLU(),
        ])
        if out_channels != 64:
            layers.append(nn.MaxPool2d(2))
    return nn.Sequential(
        *layers,
        nn.AdaptiveAvgPool2d((4, 4)),
        nn.Flatten(),
        nn.Linear(64 * 16, n_classes),
    )


class ImageClassifier:
    def __init__(self, algorithm, seed, *, epochs=8, batch_size=32, lr=0.001,
                 image_size=None, device="cpu", weights_path=None):
        if algorithm not in ALGORITHMS:
            raise ValueError(f"Unknown image algorithm {algorithm!r}. Expected {ALGORITHMS}.")
        transfer = algorithm == "resnet18_transfer"
        if transfer and weights_path is None:
            raise ValueError("resnet18_transfer requires a local ResNet-18 weights_path.")
        if not transfer and weights_path is not None:
            raise ValueError("weights_path applies to resnet18_transfer.")
        image_size = (224 if transfer else 64) if image_size is None else image_size
        if not all(isinstance(value, int) and value > 0 for value in (epochs, batch_size)):
            raise ValueError("epochs and batch_size must be positive integers.")
        if not isinstance(image_size, int) or image_size < 16 or not np.isfinite(lr) or lr <= 0:
            raise ValueError("Use an integer image_size >= 16 and a finite lr > 0.")

        self.algorithm = algorithm
        self.seed = seed
        self.epochs = epochs
        self.batch_size = batch_size
        self.lr = lr
        self.device = device
        self.weights_path = weights_path
        operations = [
            transforms.Resize((image_size, image_size)),
            transforms.ToTensor(),
        ]
        if transfer:
            operations.append(transforms.Normalize(
                mean=(0.485, 0.456, 0.406), std=(0.229, 0.224, 0.225)
            ))
        self.transform = transforms.Compose(operations)

    def _new_model(self, n_classes):
        # Construct the network on CPU without changing the caller's RNG state.
        with torch.random.fork_rng(devices=[]):
            torch.random.default_generator.manual_seed(self.seed)
            if self.algorithm == "cnn":
                return small_cnn(n_classes)
            if self.algorithm == "cnn_batchnorm":
                return batchnorm_cnn(n_classes)
            network = resnet18(weights=None)
            weights = torch.load(self.weights_path, map_location="cpu", weights_only=True)
            network.load_state_dict(weights)
            network.requires_grad_(False)
            network.fc = nn.Linear(network.fc.in_features, n_classes)
            return network

    def fit(self, paths, labels):
        encoder = LabelEncoder()
        encoded = encoder.fit_transform(labels)
        model = self._new_model(len(encoder.classes_)).to(self.device)
        # Freeze ResNet's batch-normalization statistics along with its weights.
        model.train(self.algorithm != "resnet18_transfer")
        loader = DataLoader(
            ImageDataset(paths, self.transform, encoded),
            batch_size=self.batch_size,
            shuffle=True,
            generator=torch.Generator().manual_seed(self.seed),
        )
        optimizer = torch.optim.Adam(
            [parameter for parameter in model.parameters() if parameter.requires_grad],
            lr=self.lr,
        )
        loss_fn = nn.CrossEntropyLoss()
        for _ in range(self.epochs):
            for images, targets in loader:
                optimizer.zero_grad(set_to_none=True)
                loss = loss_fn(model(images.to(self.device)), targets.to(self.device))
                loss.backward()
                optimizer.step()

        self.classes_ = encoder.classes_
        self.model_ = model.to("cpu").eval()
        return self

    @torch.inference_mode()
    def predict_proba(self, paths):
        loader = DataLoader(
            ImageDataset(paths, self.transform), batch_size=self.batch_size,
            generator=torch.Generator().manual_seed(self.seed),
        )
        probabilities = [self.model_(images).softmax(dim=1).numpy() for images in loader]
        return np.concatenate(probabilities)

    def predict(self, paths):
        return self.classes_[self.predict_proba(paths).argmax(axis=1)]


def build_model(algorithm, seed, params):
    return ImageClassifier(algorithm, seed, **params)
