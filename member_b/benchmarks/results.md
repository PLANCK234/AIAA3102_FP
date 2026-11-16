# 成员 B · 公开数据性能验收

三个数据集均按标签分层划分 80% 训练、20% 留出测试，随机种子为 42。每个候选模型用相同训练数据拟合一次，保存并重新加载后对留出集预测。超参数在评分前固定。多数类基线始终预测训练集中样本最多的类别。

| 数据集 | 算法 | 训练数 | 测试数 | 答对 | Accuracy | Macro-F1 | 最低类别召回率 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | --- |
| Wisconsin Breast Cancer | `majority` | 455 | 114 | 72/114 | 63.16% | 38.71% | malignant (0.00%) |
| Wisconsin Breast Cancer | `logistic_regression` | 455 | 114 | 110/114 | 96.49% | 96.19% | malignant (92.86%) |
| Wisconsin Breast Cancer | `random_forest` | 455 | 114 | 110/114 | 96.49% | 96.15% | malignant (90.48%) |
| SMS Spam Collection | `majority` | 4127 | 1032 | 904/1032 | 87.60% | 46.69% | spam (0.00%) |
| SMS Spam Collection | `tfidf_svm` | 4127 | 1032 | 1022/1032 | 99.03% | 97.69% | spam (92.19%) |
| Optical Digits | `majority` | 1437 | 360 | 36/360 | 10.00% | 1.82% | 0 (0.00%) |
| Optical Digits | `cnn` | 1437 | 360 | 343/360 | 95.28% | 95.24% | 8 (91.43%) |
| Optical Digits | `resnet18_transfer` | 1437 | 360 | 338/360 | 93.89% | 93.84% | 9 (83.33%) |

- 表格使用 30 个原始特征，标签为 benign 或 malignant。[Wisconsin Breast Cancer](https://scikit-learn.org/stable/modules/generated/sklearn.datasets.load_breast_cancer.html)
- 文本在划分前按大小写与空白归一后的文本去重，并移除同文异标样本。措辞相似但不完全相同的短信仍可能跨分区。[SMS Spam Collection](https://archive.ics.uci.edu/dataset/228/sms+spam+collection)
- 图像使用 8×8 灰度手写数字，转换成 PNG 后走项目图像接口。CNN 输入 32×32，ResNet-18 输入 64×64。图像模型各训练 8 个 epoch。[Optical Digits](https://scikit-learn.org/stable/modules/generated/sklearn.datasets.load_digits.html)
- 每个模态测一个公开数据集和一次固定划分。课程正式分数应由提交版 SuperAgent 根据课程指定划分和指标自主运行后产生。

从项目根目录复现。若省略 `--resnet-weights`，脚本会跳过迁移学习。

```bash
conda run -n pyproject python -m benchmarks.evaluate --resnet-weights /path/to/resnet18.pth
```
