# AIAA3102 · ML Pipeline

从项目根目录运行。已在 `pyproject` 的 Python 3.10 环境验证。

```bash
conda activate pyproject
python -m pip install -r requirements.txt
```

## 统一 Python API

```python
import pandas as pd

from tools.data_analyzer import analyze_data
from tools.training import load_model, predict, save_model, train, validate

data = pd.DataFrame({
    "length": [2, 3, None, 4, 12, 13, 14, 15],
    "material": ["wood", "wood", "wood", None, "metal", "metal", "metal", "metal"],
    "label": ["short"] * 4 + ["long"] * 4,
})
print(analyze_data(data))

trial = train(data, algorithm="logistic_regression", seed=42)
print(trial.validation_metrics)
print(trial.n_train, trial.n_validation)

path = save_model(trial.model, "artifacts/classifier.joblib")
model = load_model(path)
print(predict(model, pd.DataFrame({"length": [3, 14], "material": ["wood", "metal"]})))
```

### 数据和候选算法

| 模态 | 输入 | `algorithm` |
| --- | --- | --- |
| `tabular` | DataFrame、CSV 或 TSV。数值列填补缺失值，分类列填补缺失值并做独热编码。 | `logistic_regression`（默认）、`random_forest` |
| `text` | DataFrame、CSV 或 TSV，指定一个文本列。默认用字符级 TF-IDF，支持中文和英文。 | `tfidf_svm`（默认）、`tfidf_word_char_svm`、`tfidf_word_char_binary_svm` |
| `image` | DataFrame、CSV 或 TSV 中的图片路径列，或按类别分目录的图片文件。 | `cnn_batchnorm`（默认）、`cnn`、`resnet18_transfer` |

- `analyze_data` 返回模态、列名与类型、缺失值计数和类别分布。`analyze_data` 和 `train` 都可传 `target`、`modality`、`feature_column` 和 `drop_columns`。标签列会从 `label`、`target` 等常见名称推断。有歧义或课程使用自定义列名时，显式传入列名。表格 ID 等不用于训练的列通过 `drop_columns` 指定。
- 图片路径可以是绝对路径。CSV/TSV 的相对路径默认相对于清单所在目录，DataFrame 默认相对于当前工作目录，两者都可以用 `image_root` 覆盖。验证集有独立的图片根目录时，传 `validation_image_root`。
- 图片目录训练和验证使用 `根目录/类别名/图片文件`，类别由子目录名给出。用目录训练的模型可以直接对平铺的无标签图片目录预测，返回值按文件名排序。对清单预测时，保持训练时的图片列名。
- 用 `params` 传算法参数，例如随机森林的 `{"n_estimators": 200}`、文本的 `{"C": 2.0, "tfidf": {"ngram_range": [2, 4]}}`、图像的 `{"epochs": 5, "image_size": 64, "batch_size": 16}`。
- `tfidf_word_char_svm` 拼接字符级与词级 TF-IDF 特征。`tfidf_word_char_binary_svm` 用是否出现作为原始词频，并提取 2–5 字符 n-gram。文本候选都支持 `params={"class_weight": "balanced"}`，由训练集的类别频率计算权重。
- `cnn_batchnorm` 在卷积后加入 BatchNorm，并在分类前保留 4×4 的池化特征图。和 `cnn` 一样可以用随机初始化训练。
- `resnet18_transfer` 读取本地 ResNet-18 权重，冻结主干并训练分类头。通过 `params={"weights_path": "/path/to/resnet18.pth"}` 启用，预测时权重已随模型保存。正式运行前按课程对预训练权重的要求确认来源。[Torchvision ResNet-18](https://docs.pytorch.org/vision/stable/models/generated/torchvision.models.resnet18.html) · [官方权重文件](https://download.pytorch.org/models/resnet18-f37072fd.pth)

### 验证、预测与复现

- 优先使用课程给定的划分。`train(..., validation_data=dev)` 使用指定验证集。自行划分时默认按标签分层保留 20%，使用同一个 `seed` 和数据顺序比较候选方案。样本量不足以分层时，调整 `validation_size` 或提供验证集。若课程对时间或样本分组有要求，预先按要求划分并传入 `validation_data`。
- 数据驱动的预处理和模型只在训练分区拟合。向 Agent 提供数据摘要时，对实际的训练分区调用 `analyze_data`。测试集留到最终方案确定后调用 `predict` 或 `validate`。如需在合并后的训练与验证数据上重训，使用 `validation_size=None` 且省略 `validation_data`。[scikit-learn 数据泄漏说明](https://scikit-learn.org/stable/common_pitfalls.html#data-leakage)
- 默认返回 `accuracy` 和 `f1_macro`。也支持 `balanced_accuracy`、`mcc`、F1/precision/recall 的 `macro`、`micro` 和 `weighted` 平均，以及算法适用时的 `roc_auc` 和 `log_loss`。其他课程指标可由调用方根据预测结果计算。
- `predict` 默认返回原始标签。`output="probabilities"` 适用于表格和图像模型，列顺序是 `model.classes`。`output="decision"` 适用于文本的线性 SVM，返回各类分数，二分类时返回正类 `model.classes[1]` 的一维分数。
- 预测按输入行顺序返回，调用方可按此顺序与原始 ID 拼接，生成课程要求的结果文件。保存的 Joblib 文件包含模型和预处理。使用同版代码和依赖加载可信来源的文件。

公开数据对比和复现命令见 [模型改进实验](benchmarks/upgrade_results.md) 和 [情感分类评测](benchmarks/sentiment_results.md)。
