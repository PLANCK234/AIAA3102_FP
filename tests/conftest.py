"""Shared fixtures. All data is synthetic; no test touches the real task data or the network."""

import json
from io import BytesIO
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from runtime.config import RunSettings
from runtime.schemas import TaskSpec

# Fictional prices used only to check the arithmetic; they are not real prices.
FIXTURE_PRICES = """\
models:
  Qwen-fixture:
    release_date: "2026-01-01"
    input_rmb_per_million_tokens: 1
    output_rmb_per_million_tokens: 2
    verified: false
    source: fixture
"""


@pytest.fixture
def price_file(tmp_path) -> Path:
    path = tmp_path / "prices.yaml"
    path.write_text(FIXTURE_PRICES, encoding="utf-8")
    return path


def make_tabular_frame(rows: int = 240, seed: int = 0) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    x = rng.normal(size=rows)
    color = np.where(rng.random(rows) < 0.5, "red", "blue")
    label = ((x > 0) ^ (color == "red")).astype(int)
    frame = pd.DataFrame({"x": x, "noise": rng.normal(size=rows), "color": color, "label": label})
    frame.loc[::17, "color"] = None
    return frame


@pytest.fixture
def tabular_task(tmp_path) -> TaskSpec:
    frame = make_tabular_frame()
    paths = {}
    for name, rows in (("train", slice(0, 160)), ("val", slice(160, 200)), ("test", slice(200, 240))):
        paths[name] = tmp_path / f"{name}.csv"
        frame.iloc[rows].to_csv(paths[name], index=False)
    return TaskSpec("tabular", "binary", "accuracy", "label", paths["train"], paths["val"], paths["test"])


@pytest.fixture
def text_pair_task(tmp_path) -> TaskSpec:
    """Label 1 when the first text is the positive one."""
    rng = np.random.default_rng(1)
    good = ["a great story", "great news today", "truly great result", "great and fun"]
    bad = ["a dull story", "boring news today", "plain result", "slow and dull"]
    rows = []
    for _ in range(160):
        a, b = rng.choice(good), rng.choice(bad)
        rows.append((a, b, 1) if rng.random() < 0.5 else (b, a, 0))
    frame = pd.DataFrame(rows, columns=["first", "second", "target"])
    frame.iloc[:120].to_csv(tmp_path / "train.csv", index=False)
    frame.iloc[120:].to_csv(tmp_path / "val.csv", index=False)
    return TaskSpec("text", "binary", "accuracy", "target", tmp_path / "train.csv", tmp_path / "val.csv")


@pytest.fixture
def settings(tmp_path, price_file) -> RunSettings:
    return RunSettings(max_experiments=3, max_run_minutes=10, output_dir=tmp_path / "runs", price_file=price_file)


def fake_provider(replies, usage=(100, 50), model="Qwen-fixture"):
    """A transport that answers chat requests with the given texts and records each request body."""
    replies = iter(replies)
    sent = []

    def transport(request, timeout):
        sent.append(json.loads(request.data))
        payload = {"model": model, "usage": {"prompt_tokens": usage[0], "completion_tokens": usage[1]},
                   "choices": [{"message": {"content": next(replies)}, "finish_reason": "stop"}]}
        return BytesIO(json.dumps(payload).encode())

    transport.sent = sent
    return transport
