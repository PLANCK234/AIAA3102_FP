"""CPU training checks using a randomly initialized local tiny BERT, without downloads."""

import pickle

import numpy as np
import pandas as pd
import pytest
import torch

from models.transformer import TransformerClassifier
from runtime.schemas import ExperimentConfig
from tools.algorithm_catalog import ALGORITHMS
from tools.data_loading import load_development_data
from tools.training import load_classifier, run_experiment


@pytest.fixture
def local_bert(tmp_path):
    from transformers import BertConfig, BertForSequenceClassification, BertTokenizerFast

    folder = tmp_path / "tiny-bert"
    folder.mkdir()
    vocabulary = ["[PAD]", "[UNK]", "[CLS]", "[SEP]", "[MASK]", "great", "dull",
                  "story", "news", "a", "today", "fun", "slow"]
    (folder / "vocab.txt").write_text("\n".join(vocabulary) + "\n", encoding="utf-8")
    tokenizer = BertTokenizerFast(vocab_file=str(folder / "vocab.txt"))
    tokenizer.save_pretrained(folder)
    config = BertConfig(vocab_size=len(tokenizer), hidden_size=16, num_hidden_layers=1,
                        num_attention_heads=2, intermediate_size=32, max_position_embeddings=64)
    BertForSequenceClassification(config).save_pretrained(folder)
    return folder


def test_cpu_freezing_diagnostics_and_probability_persistence(local_bert, monkeypatch):
    from transformers import AutoModelForSequenceClassification

    # CUDA being reported available must not override an explicit CPU choice.
    monkeypatch.setattr(torch.cuda, "is_available", lambda: True)
    original_loader = AutoModelForSequenceClassification.from_pretrained
    captured = {}

    def load(*args, **kwargs):
        network = original_loader(*args, **kwargs)
        captured["network"] = network
        captured["initial_encoder"] = {name: value.clone() for name, value in network.base_model.state_dict().items()}
        return network

    monkeypatch.setattr(AutoModelForSequenceClassification, "from_pretrained", load)
    data = pd.DataFrame({"first": ["great story", "dull story"] * 4,
                         "second": ["dull story", "great story"] * 4})
    labels = np.array([1, 0] * 4)
    model = TransformerClassifier(str(local_bert), epochs=2, freeze_encoder_epochs=1, device="cpu",
                                  encoder_lr_scale=0.1, learning_rate=1e-3, batch_size=4, max_length=16)
    snapshots = []

    def scorer(y, probabilities, classes):
        snapshots.append({name: value.clone() for name, value in captured["network"].base_model.state_dict().items()})
        return float((classes[probabilities.argmax(1)] == y).mean())

    model.fit(data, labels, validation=(data, labels), scorer=scorer)
    assert model.training_summary_["device"] == "cpu"
    assert model.training_summary_["pair_swap_augmentation"] is False
    epochs = model.training_summary_["epoch_diagnostics"]
    assert [epoch["encoder_frozen"] for epoch in epochs] == [True, False]
    assert all(np.isfinite(epoch["training_loss"]) for epoch in epochs)
    assert all(sum(epoch["validation_prediction_counts"].values()) == len(data) for epoch in epochs)
    # The first scorer call computes the majority-class baseline, before the encoder exists.
    assert all(torch.equal(snapshots[1][key], value) for key, value in captured["initial_encoder"].items())
    assert any(not torch.equal(snapshots[2][key], value) for key, value in snapshots[1].items())
    restored = pickle.loads(pickle.dumps(model))
    np.testing.assert_allclose(restored.predict_proba(data), model.predict_proba(data), atol=1e-7)


def test_transformer_diagnostics_reach_experiment_result(local_bert, text_pair_task, tmp_path, monkeypatch):
    # Only allow the local checkpoint in this synthetic integration test.
    monkeypatch.setitem(ALGORITHMS["transformer_finetune"]["parameters"]["model_name"],
                        "choices", [str(local_bert)])
    data = load_development_data(text_pair_task)
    config = ExperimentConfig("transformer_finetune", {
        "model_name": str(local_bert), "epochs": 1, "batch_size": 16, "max_length": 16,
        "pair_swap_augmentation": True, "device": "cpu",
    })
    result = run_experiment(text_pair_task, config, data, tmp_path / "experiment", 1)
    assert result.status == "success"
    optimization = result.diagnostics["optimization"]
    assert optimization["device"] == "cpu"
    assert optimization["pair_swap_augmentation"]
    restored = load_classifier(result.model_path)
    frame = data.validation.features
    swapped = frame.rename(columns={"first": "second", "second": "first"})
    np.testing.assert_allclose(
        restored.predict_proba(frame)[:, 1], restored.predict_proba(swapped)[:, 0], atol=1e-6
    )


def test_invalid_freeze_configuration_fails_before_loading():
    with pytest.raises(ValueError, match="less than epochs"):
        TransformerClassifier(epochs=1, freeze_encoder_epochs=1)


def test_nonfinite_loss_is_an_explicit_failure(local_bert, monkeypatch):
    original = torch.nn.functional.cross_entropy
    monkeypatch.setattr(torch.nn.functional, "cross_entropy",
                        lambda *args, **kwargs: original(*args, **kwargs) * float("nan"))
    with pytest.raises(FloatingPointError, match="Non-finite Transformer loss"):
        TransformerClassifier(str(local_bert), epochs=1).fit(
            pd.DataFrame({"text": ["great", "dull"]}), np.array([1, 0])
        )


def _with_gradient_norms(monkeypatch, norms):
    """Make clip_grad_norm_ report the given norms in turn, as fp16 loss scaling does on overflow."""
    original = torch.nn.utils.clip_grad_norm_
    values = iter(norms)

    def clip(parameters, *args, **kwargs):
        original(parameters, *args, **kwargs)
        return torch.tensor(next(values, 1.0))

    monkeypatch.setattr(torch.nn.utils, "clip_grad_norm_", clip)


def test_mixed_precision_overflow_steps_are_skipped_not_fatal(local_bert, monkeypatch):
    _with_gradient_norms(monkeypatch, [float("inf"), float("nan"), 0.5, 0.7])
    data = pd.DataFrame({"text": ["great", "dull", "fine", "bad"] * 2})
    model = TransformerClassifier(str(local_bert), epochs=1, batch_size=2, max_length=8, device="cpu")
    model.fit(data, np.array([1, 0, 1, 0] * 2))
    epoch = model.training_summary_["epoch_diagnostics"][0]
    assert epoch["skipped_overflow_steps"] == 2
    assert epoch["mean_gradient_norm_before_clip"] == pytest.approx(0.6)


def test_an_epoch_in_which_every_step_overflows_fails(local_bert, monkeypatch):
    _with_gradient_norms(monkeypatch, [float("inf")] * 10)
    with pytest.raises(FloatingPointError, match="overflowed"):
        TransformerClassifier(str(local_bert), epochs=1, batch_size=2, max_length=8, device="cpu").fit(
            pd.DataFrame({"text": ["great", "dull"] * 2}), np.array([1, 0] * 2))


def test_auto_device_follows_cuda_availability(monkeypatch):
    model = TransformerClassifier()
    assert model.device == "auto"
    monkeypatch.setattr(torch.cuda, "is_available", lambda: False)
    assert model._runtime_device().type == "cpu"
    monkeypatch.setattr(torch.cuda, "is_available", lambda: True)
    assert model._runtime_device().type == "cuda"
    assert TransformerClassifier(device="cpu")._runtime_device().type == "cpu"
