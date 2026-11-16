# 文本与图像模型改进对比

## 开发集内部验证

沿用首轮随机种子 42 的 80/20 划分。在 80% 开发数据内部，用种子 17、29、42 分别重新分层划分训练集与 20% 验证集。表格记录三次均值。

| 数据 | 模型 | Accuracy | Macro-F1 |
| --- | --- | ---: | ---: |
| SMS Spam | `tfidf_svm` | 99.11% | 97.90% |
| SMS Spam | `tfidf_svm` + balanced | 99.23% | 98.20% |
| SMS Spam | `tfidf_word_char_svm` | 99.27% | 98.29% |
| SMS Spam | `tfidf_word_char_svm` + balanced | 99.35% | 98.49% |
| Optical Digits | `cnn` | 92.48% | 92.26% |
| Optical Digits | `cnn_batchnorm` | 99.07% | 99.08% |

## 留出集复测与其他公开数据验证

每个模型先保存、再加载后预测，并核对预测与保存前一致。原 SMS 和 Optical Digits 留出集用于与首轮结果对照，其分数在改进前已知。两种 CNN 均输入 32×32 图片，在 CPU 上训练 8 个 epoch。

| 数据 | 模型 | 训练数 | 答对 / 测试数 | Accuracy | Macro-F1 | 最低类别召回率 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| SMS Spam | `tfidf_svm` | 4127 | 1022/1032 | 99.03% | 97.69% | 92.19% |
| SMS Spam | `tfidf_svm` + balanced | 4127 | 1024/1032 | 99.22% | 98.17% | 93.75% |
| SMS Spam | `tfidf_word_char_svm` | 4127 | 1023/1032 | 99.13% | 97.94% | 93.75% |
| SMS Spam | `tfidf_word_char_svm` + balanced | 4127 | 1023/1032 | 99.13% | 97.96% | 94.53% |
| Optical Digits | `cnn` | 1437 | 343/360 | 95.28% | 95.24% | 91.43% |
| Optical Digits | `cnn_batchnorm` | 1437 | 358/360 | 99.44% | 99.44% | 97.22% |
| Sentiment (IMDb) | `tfidf_svm` | 1986 | 719/996 | 72.19% | 71.88% | 61.65% |
| Sentiment (IMDb) | `tfidf_svm` + balanced | 1986 | 719/996 | 72.19% | 71.88% | 61.65% |
| Sentiment (IMDb) | `tfidf_word_char_svm` | 1986 | 740/996 | 74.30% | 74.14% | 66.47% |
| Sentiment (IMDb) | `tfidf_word_char_svm` + balanced | 1986 | 740/996 | 74.30% | 74.14% | 66.47% |
| USPS | `cnn` | 2500 | 1766/2007 | 87.99% | 86.91% | 69.88% |
| USPS | `cnn_batchnorm` | 2500 | 1920/2007 | 95.67% | 95.38% | 89.76% |

- Sentiment 使用 Amazon 与 Yelp 训练、IMDb 测试，移除与训练重复的测试文本。[UCI](https://archive.ics.uci.edu/dataset/331/sentiment+labelled+sentences)
- USPS 从官方训练集分层抽取 2500 张，使用完整官方测试集。[Torchvision USPS](https://docs.pytorch.org/vision/stable/generated/torchvision.datasets.USPS.html)
- 这些结果属于成员 B 的开发评估。正式成绩由最终版 SuperAgent 在课程指定数据上自主运行产生。

在项目根目录运行 `conda run -n pyproject python -m benchmarks.compare_upgrades` 可复现。
