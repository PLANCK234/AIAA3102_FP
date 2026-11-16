"""Select a generic text configuration on cross-source validation and score it on IMDb."""

import argparse
from itertools import product
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
from sklearn.metrics import accuracy_score, f1_score

from benchmarks.compare_upgrades import (
    SENTIMENT_SOURCE, SENTIMENT_URL, read_archive, read_sentiment, read_sentiment_sources,
)
from tools.training import load_model, predict, save_model, train

ALGORITHM = "tfidf_word_char_svm"


def options(config):
    ngrams, binary, c = config
    return {
        "tfidf": {"ngram_range": ngrams, "binary": binary},
        "word_tfidf": {"binary": binary},
        "C": c,
    }


def validate_sources(amazon, yelp, config):
    accuracies = []
    for development, validation in ((amazon, yelp), (yelp, amazon)):
        source_keys = development.text.str.casefold().str.split().str.join(" ")
        validation_keys = validation.text.str.casefold().str.split().str.join(" ")
        validation = validation.loc[~validation_keys.isin(source_keys)]
        trial = train(development, validation_data=validation,
                      algorithm=ALGORITHM, params=options(config))
        accuracies.append(trial.validation_metrics["accuracy"])
    return tuple(accuracies)


def measure_imdb(development, holdout, config, workdir):
    classifier = train(development, validation_size=None, algorithm=ALGORITHM,
                       params=options(config)).model
    path = save_model(classifier, workdir / "sentiment.joblib")
    inputs = holdout[["text"]]
    predictions = predict(load_model(path), inputs)
    np.testing.assert_array_equal(predictions, predict(classifier, inputs))
    labels = holdout.label.to_numpy()
    return (int(np.count_nonzero(predictions == labels)), accuracy_score(labels, predictions),
            f1_score(labels, predictions, average="macro"))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sentiment-zip", type=Path)
    parser.add_argument("--output", type=Path, default=Path("benchmarks/sentiment_results.md"))
    args = parser.parse_args()
    baseline = ((1, 4), False, 1.0)
    candidates = list(product(((1, 4), (2, 5), (3, 5)), (False, True), (0.1, 1.0, 4.0)))
    with TemporaryDirectory() as directory:
        workdir = Path(directory)
        archive = read_archive(SENTIMENT_URL, args.sentiment_zip, workdir, "sentiment.zip")
        amazon, yelp = read_sentiment_sources(archive, ("amazon_cells", "yelp"))
        scores = {config: validate_sources(amazon, yelp, config) for config in candidates}
        selected = max(candidates, key=lambda config: np.mean(scores[config]))

        development, holdout = read_sentiment(archive)
        baseline_result = measure_imdb(development, holdout, baseline, workdir)
        selected_result = measure_imdb(development, holdout, selected, workdir)

    ranked = sorted(candidates, key=lambda config: np.mean(scores[config]), reverse=True)
    validation_rows = [
        f"| {config[0][0]}–{config[0][1]} | {config[1]} | {config[2]:g} | "
        f"{scores[config][0]:.2%} | {scores[config][1]:.2%} | {np.mean(scores[config]):.2%} |"
        for config in ranked
    ]
    result_rows = [
        f"| {name} | {correct}/{len(holdout)} | {accuracy:.2%} | {f1:.2%} |"
        for name, (correct, accuracy, f1) in (
            ("上一版词级 + 字符级 TF-IDF", baseline_result),
            ("跨来源验证选出的配置", selected_result),
        )
    ]
    args.output.write_text(
        "# 情感分类开发评测\n\n"
        "用 Amazon 训练、Yelp 验证，再交换两者。跨来源重复文本从验证分区移除。"
        "按两个方向的平均准确率选配置，词级特征始终用 unigram 和 bigram。"
        f"数据来源为 [UCI Sentiment Labelled Sentences]({SENTIMENT_SOURCE})。\n\n"
        "| 字符 n-gram 阶数 | 二值词频 | SVM C | Amazon → Yelp | Yelp → Amazon | 平均 |\n"
        "| --- | --- | ---: | ---: | ---: | ---: |\n"
        + "\n".join(validation_rows) + "\n\n"
        f"选定配置为 `{options(selected)}`。在合并的 {len(development)} 条 Amazon 与 Yelp 评论上训练，"
        f"保存后重新加载，在 {len(holdout)} 条 IMDb 评论上复测。此前已知 IMDb 的基线成绩，"
        "本轮用 Amazon/Yelp 的验证指标选择配置。\n\n"
        "| 配置 | 答对 / 测试数 | Accuracy | Macro-F1 |\n"
        "| --- | ---: | ---: | ---: |\n"
        + "\n".join(result_rows) + "\n\n"
        "从模块根目录运行 `conda run -n pyproject python -m benchmarks.compare_sentiment` 可复现。\n",
        encoding="utf-8",
    )
    print(f"Selected {options(selected)}")
    print("\n".join(result_rows))
    print(f"Saved {args.output}")


if __name__ == "__main__":
    main()
