"""Measure the Member B pipeline on fixed public-data holdouts."""

import argparse
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.request import urlopen
from zipfile import ZipFile

import numpy as np
import pandas as pd
import torch
from PIL import Image
from sklearn.datasets import load_breast_cancer, load_digits
from sklearn.metrics import accuracy_score, f1_score, recall_score
from sklearn.model_selection import train_test_split

from tools.training import load_model, predict, save_model, train

SEED = 42
SMS_URL = "https://archive.ics.uci.edu/static/public/228/sms+spam+collection.zip"
CANCER_SOURCE = "https://scikit-learn.org/stable/modules/generated/sklearn.datasets.load_breast_cancer.html"
SMS_SOURCE = "https://archive.ics.uci.edu/dataset/228/sms+spam+collection"
DIGITS_SOURCE = "https://scikit-learn.org/stable/modules/generated/sklearn.datasets.load_digits.html"


def read_sms(archive_path):
    with ZipFile(archive_path) as archive:
        lines = archive.read("SMSSpamCollection").decode("utf-8").split("\n")
    frame = pd.DataFrame(
        [line.rstrip("\r").split("\t", 1) for line in lines if line.strip()],
        columns=["label", "text"],
    )
    # Keep exact duplicates after normalization out of opposite sides of the split.
    key = frame["text"].str.casefold().str.split().str.join(" ")
    conflicting = frame.groupby(key)["label"].transform("nunique").gt(1)
    return frame.loc[~(conflicting | key.duplicated() | key.eq(""))]


def digit_images(workdir):
    dataset = load_digits()
    paths = []
    for index, pixels in enumerate(dataset.images):
        path = workdir / f"digit-{index:04}.png"
        Image.fromarray(np.rint(pixels * (255 / 16)).astype(np.uint8)).save(path)
        paths.append(path)
    return pd.DataFrame({"image": paths, "label": dataset.target})


def run_task(name, data, candidates, workdir):
    development, holdout = train_test_split(
        data, test_size=0.2, stratify=data["label"], random_state=SEED
    )
    actual = holdout["label"].to_numpy()
    majority = development["label"].mode().iloc[0]
    rows = []
    for algorithm, params in candidates:
        print(f"Training {name}: {algorithm}", flush=True)
        if algorithm == "majority":
            predictions = np.repeat(majority, len(holdout))
        else:
            result = train(development, validation_size=None, algorithm=algorithm,
                           params=params, seed=SEED)
            artifact = save_model(result.model, workdir / f"{algorithm}.joblib")
            predictions = predict(load_model(artifact), holdout.drop(columns="label"))
        correct = int(np.count_nonzero(actual == predictions))
        accuracy = accuracy_score(actual, predictions)
        macro_f1 = f1_score(actual, predictions, average="macro", zero_division=0)
        labels = np.unique(actual)
        recalls = recall_score(actual, predictions, labels=labels, average=None, zero_division=0)
        weakest = int(np.argmin(recalls))
        rows.append(
            f"| {name} | `{algorithm}` | {len(development)} | {len(holdout)} | "
            f"{correct}/{len(holdout)} | {accuracy:.2%} | {macro_f1:.2%} | "
            f"{labels[weakest]} ({recalls[weakest]:.2%}) |"
        )
        print(f"Accuracy {accuracy:.2%}, macro-F1 {macro_f1:.2%}", flush=True)
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sms-zip", type=Path, help="Local UCI archive; download if omitted.")
    parser.add_argument("--resnet-weights", type=Path, help="Local official ResNet-18 weights.")
    parser.add_argument("--output", type=Path, default=Path("benchmarks/results.md"))
    args = parser.parse_args()
    torch.set_num_threads(4)
    with TemporaryDirectory() as directory:
        workdir = Path(directory)
        sms_path = args.sms_zip
        if sms_path is None:
            sms_path = workdir / "sms.zip"
            with urlopen(SMS_URL, timeout=30) as response:
                sms_path.write_bytes(response.read())
        cancer = load_breast_cancer(as_frame=True).frame.rename(columns={"target": "label"})
        cancer["label"] = cancer["label"].map({0: "malignant", 1: "benign"})
        image_candidates = [("majority", {}), ("cnn", {"image_size": 32})]
        if args.resnet_weights is not None:
            image_candidates.append(
                ("resnet18_transfer", {"weights_path": str(args.resnet_weights), "image_size": 64})
            )
        rows = run_task("Wisconsin Breast Cancer", cancer, [
            ("majority", {}), ("logistic_regression", {}), ("random_forest", {}),
        ], workdir)
        rows += run_task("SMS Spam Collection", read_sms(sms_path), [
            ("majority", {}), ("tfidf_svm", {}),
        ], workdir)
        rows += run_task("Optical Digits", digit_images(workdir), image_candidates, workdir)

    args.output.write_text(
        "# 成员 B · 公开数据性能验收\n\n"
        "三个数据集均按标签分层划分 80% 训练、20% 留出测试，随机种子为 42。"
        "每个候选模型用相同训练数据拟合一次，保存并重新加载后对留出集预测。"
        "超参数在评分前固定。多数类基线始终预测训练集中样本最多的类别。\n\n"
        "| 数据集 | 算法 | 训练数 | 测试数 | 答对 | Accuracy | Macro-F1 | 最低类别召回率 |\n"
        "| --- | --- | ---: | ---: | ---: | ---: | ---: | --- |\n"
        + "\n".join(rows) + "\n\n"
        f"- 表格使用 30 个原始特征，标签为 benign 或 malignant。[Wisconsin Breast Cancer]({CANCER_SOURCE})\n"
        f"- 文本在划分前按大小写与空白归一后的文本去重，并移除同文异标样本。"
        f"措辞相似但不完全相同的短信仍可能跨分区。[SMS Spam Collection]({SMS_SOURCE})\n"
        f"- 图像使用 8×8 灰度手写数字，转换成 PNG 后走项目图像接口。"
        f"CNN 输入 32×32，ResNet-18 输入 64×64。图像模型各训练 8 个 epoch。[Optical Digits]({DIGITS_SOURCE})\n"
        "- 每个模态测一个公开数据集和一次固定划分。课程正式分数应由提交版 SuperAgent "
        "根据课程指定划分和指标自主运行后产生。\n\n"
        "从项目根目录复现。若省略 `--resnet-weights`，脚本会跳过迁移学习。\n\n"
        "```bash\n"
        "conda run -n pyproject python -m benchmarks.evaluate --resnet-weights /path/to/resnet18.pth\n"
        "```\n",
        encoding="utf-8",
    )
    print(f"Results saved to {args.output}", flush=True)


if __name__ == "__main__":
    main()
