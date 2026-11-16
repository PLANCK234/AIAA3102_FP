"""Compare the original and new candidates on public text and image datasets."""

import argparse
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.request import urlopen
from zipfile import ZipFile

import numpy as np
import pandas as pd
import torch
from sklearn.metrics import accuracy_score, f1_score, recall_score
from sklearn.model_selection import train_test_split
from torchvision.datasets import USPS

from benchmarks.evaluate import SEED, SMS_URL, digit_images, read_sms
from tools.training import load_model, predict, save_model, train

SENTIMENT_URL = "https://archive.ics.uci.edu/static/public/331/sentiment+labelled+sentences.zip"
SENTIMENT_SOURCE = "https://archive.ics.uci.edu/dataset/331/sentiment+labelled+sentences"
USPS_SOURCE = "https://docs.pytorch.org/vision/stable/generated/torchvision.datasets.USPS.html"
DEVELOPMENT_SEEDS = (17, 29, 42)
IMAGE_PARAMS = {"image_size": 32, "epochs": 8}
TEXT_CANDIDATES = [
    ("tfidf_svm", {}),
    ("tfidf_svm", {"class_weight": "balanced"}),
    ("tfidf_word_char_svm", {}),
    ("tfidf_word_char_svm", {"class_weight": "balanced"}),
]


def read_archive(url, local_path, workdir, name):
    if local_path is not None:
        return local_path
    path = workdir / name
    with urlopen(url, timeout=45) as response:
        path.write_bytes(response.read())
    return path


def read_sentiment_sources(path, sources):
    with ZipFile(path) as archive:
        return [
            pd.read_csv(archive.open(f"sentiment labelled sentences/{source}_labelled.txt"),
                        names=["text", "label"], sep="\t", quoting=3).dropna().drop_duplicates()
            for source in sources
        ]


def read_sentiment(path):
    amazon, yelp, holdout = read_sentiment_sources(path, ("amazon_cells", "yelp", "imdb"))
    development = pd.concat([amazon, yelp], ignore_index=True).drop_duplicates()
    key = development.text.str.casefold().str.split().str.join(" ")
    holdout_key = holdout.text.str.casefold().str.split().str.join(" ")
    return development, holdout.loc[~holdout_key.isin(key)]


def usps_images(workdir, train_split):
    dataset = USPS(workdir, train=train_split, download=True)
    indices = np.arange(len(dataset))
    if train_split:
        indices, _ = train_test_split(indices, train_size=2500, stratify=dataset.targets,
                                      random_state=SEED)
    rows = []
    for index in indices:
        image, label = dataset[int(index)]
        path = workdir / f"usps-{train_split}-{index}.png"
        image.save(path)
        rows.append((path, label))
    return pd.DataFrame(rows, columns=["image", "label"])


def compare_development(name, frame, candidates):
    rows = []
    for algorithm, params in candidates:
        scores = []
        for seed in DEVELOPMENT_SEEDS:
            trial = train(frame, seed=seed, algorithm=algorithm, params=params)
            scores.append((trial.validation_metrics["accuracy"], trial.validation_metrics["f1_macro"]))
        accuracy, f1 = np.mean(scores, axis=0)
        row = f"| {name} | {candidate_name(algorithm, params)} | {accuracy:.2%} | {f1:.2%} |"
        rows.append(row)
        print(row, flush=True)
    return rows


def candidate_name(algorithm, params):
    return f"`{algorithm}`" + (" + balanced" if params.get("class_weight") else "")


def compare_holdout(name, dev, holdout, candidates, workdir):
    rows = []
    target = holdout["label"].to_numpy()
    inputs = holdout.drop(columns="label")
    for algorithm, params in candidates:
        print(f"{name}: {candidate_name(algorithm, params)}", flush=True)
        model = train(dev, validation_size=None, seed=SEED, algorithm=algorithm, params=params).model
        path = save_model(model, workdir / f"{algorithm}.joblib")
        predictions = predict(load_model(path), inputs)
        np.testing.assert_array_equal(predictions, predict(model, inputs))
        correct = int(np.count_nonzero(target == predictions))
        accuracy = accuracy_score(target, predictions)
        f1 = f1_score(target, predictions, average="macro")
        worst_recall = recall_score(target, predictions, average=None).min()
        row = (f"| {name} | {candidate_name(algorithm, params)} | {len(dev)} | {correct}/{len(target)} | "
               f"{accuracy:.2%} | {f1:.2%} | {worst_recall:.2%} |")
        rows.append(row)
        print(row, flush=True)
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sms-zip", type=Path)
    parser.add_argument("--sentiment-zip", type=Path)
    parser.add_argument("--usps-cache", type=Path)
    parser.add_argument("--output", type=Path, default=Path("benchmarks/upgrade_results.md"))
    args = parser.parse_args()
    torch.set_num_threads(4)
    image_candidates = [(algorithm, IMAGE_PARAMS) for algorithm in ("cnn", "cnn_batchnorm")]
    with TemporaryDirectory() as directory:
        workdir = Path(directory)
        sms = read_sms(read_archive(SMS_URL, args.sms_zip, workdir, "sms.zip"))
        sentiment = read_archive(SENTIMENT_URL, args.sentiment_zip, workdir, "sentiment.zip")
        comparison_sets = [
            ("SMS Spam", sms, TEXT_CANDIDATES),
            ("Optical Digits", digit_images(workdir), image_candidates),
        ]
        development_rows = []
        holdout_rows = []
        for name, frame, candidates in comparison_sets:
            dev, holdout = train_test_split(frame, test_size=0.2, stratify=frame.label,
                                            random_state=SEED)
            development_rows += compare_development(name, dev, candidates)
            holdout_rows += compare_holdout(name, dev, holdout, candidates, workdir)

        sentiment_dev, sentiment_holdout = read_sentiment(sentiment)
        holdout_rows += compare_holdout(
            "Sentiment (IMDb)", sentiment_dev, sentiment_holdout, TEXT_CANDIDATES, workdir
        )
        usps_dir = args.usps_cache or workdir
        holdout_rows += compare_holdout(
            "USPS", usps_images(usps_dir, True), usps_images(usps_dir, False), image_candidates, workdir
        )

    args.output.write_text(
        "# 文本与图像模型改进对比\n\n"
        "## 开发集内部验证\n\n"
        "沿用首轮随机种子 42 的 80/20 划分。在 80% 开发数据内部，"
        "用种子 17、29、42 分别重新分层划分训练集与 20% 验证集。表格记录三次均值。\n\n"
        "| 数据 | 模型 | Accuracy | Macro-F1 |\n"
        "| --- | --- | ---: | ---: |\n" + "\n".join(development_rows) + "\n\n"
        "## 留出集复测与其他公开数据验证\n\n"
        "每个模型先保存、再加载后预测，并核对预测与保存前一致。"
        "原 SMS 和 Optical Digits 留出集用于与首轮结果对照，其分数在改进前已知。"
        "两种 CNN 均输入 32×32 图片，在 CPU 上训练 8 个 epoch。\n\n"
        "| 数据 | 模型 | 训练数 | 答对 / 测试数 | Accuracy | Macro-F1 | 最低类别召回率 |\n"
        "| --- | --- | ---: | ---: | ---: | ---: | ---: |\n"
        + "\n".join(holdout_rows) + "\n\n"
        f"- Sentiment 使用 Amazon 与 Yelp 训练、IMDb 测试，移除与训练重复的测试文本。[UCI]({SENTIMENT_SOURCE})\n"
        f"- USPS 从官方训练集分层抽取 2500 张，使用完整官方测试集。[Torchvision USPS]({USPS_SOURCE})\n"
        "- 这些结果属于成员 B 的开发评估。正式成绩由最终版 SuperAgent 在课程指定数据上自主运行产生。\n\n"
        "在项目根目录运行 `conda run -n pyproject python -m benchmarks.compare_upgrades` 可复现。\n",
        encoding="utf-8",
    )


if __name__ == "__main__":
    main()
