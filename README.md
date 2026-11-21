# General Algorithm SuperAgent（AIAA3102 期末项目）

一个通用分类 Agent：给定一个**未知**的表格、文本或图像二/多分类任务，它自己分析数据、选算法、跑实验、根据验证结果决定下一步，最后交付一个可加载的模型和测试集预测。课程要求见 [docs/assignment_requirements.md](docs/assignment_requirements.md)（原文为根目录 PDF）。

```text
任务 YAML ──► 读 train/val ──► 数据画像 ──► ┌──────────── 实验循环 ─────────────┐
                                          │ Agent(LLM) 选算法和参数 → 训练 → 验证 │
                                          │      ▲                         │      │
                                          │      └──── 结果、耗时、错误 ◄───┘      │
                                          └──────────────────────────────────────┘
          ──► 按验证分数选最优 ──► 在 train+val 上重训 ──► 只评估一次 test ──► 报告与日志
```

## 快速开始

```powershell
conda activate coursework                # Python 3.11
pip install -r requirements.txt
python -m pytest -q                      # 43 个离线测试，约 20 秒
python main.py smoke                     # 合成数据跑一遍完整流程
```

## 运行任务

| 命令 | 作用 |
| --- | --- |
| `python main.py run --task configs/tasks/coupon.yaml` | 开发运行：规则规划器（不调用 LLM），不读 test |
| `python main.py run --task configs/tasks/coupon.yaml --planner llm` | 开发运行：LLM 决定每一步，计费 |
| `python main.py run --task configs/tasks/coupon.yaml --mode formal` | **正式运行**：LLM 规划 + 选模后评估 test，用于课程结果（默认最多 5 个实验、240 分钟；每个实验前 LLM 做 1 份研究复盘再决策，可编写特征工程代码，可让经典模型在实验内用 Optuna 在训练集交叉验证上调参；LLM 花费软上限 18 元、硬上限 20 元） |
| `python main.py predict --model outputs/<run>/final_model.joblib --data <文件> --output pred.csv` | 用保存的模型预测（CSV/TSV/NPY/图片目录） |
| `python main.py llm-test` | 发一次真实 LLM 请求，检查连接和计费 |
| `python main.py replay outputs/<运行目录> ... --flagged-only` | 离线单步重放：用当前提示词重新做历史运行中的单步决策，对比是否还犯换种子重跑等错误（计费，只调用决策，不训练；见 docs/design.md 3.7） |

LLM 相关运行需要先在环境变量中设置密钥（项目不读取 `.env` 文件）：

```powershell
$env:SUPERAGENT_API_KEY = "<你的 key>"
$env:SUPERAGENT_MODEL = "DeepSeek-V4-Pro"     # 可选，默认见 configs/settings.yaml
```

常用参数：`--max-experiments N`、`--max-minutes M`、`--evaluate-test`（开发运行也评估 test）、`--no-refit`（不在 train+val 上重训）。

### 新任务

复制 [configs/tasks/TEMPLATE.yaml](configs/tasks/TEMPLATE.yaml)，按任务公告填写模态、类别类型、指标、标签列和各划分路径。支持：

- CSV/TSV（标签列在文件里）
- 特征 NPY + 标签 NPY（`feature_names` 给列名）
- 图片目录 `root/<类别>/<图片>`，或列出图片路径的 CSV

Agent 不会看到任务名、文件路径或 `description`，只看到数据统计和实验结果。

## 每次运行的产物 `outputs/<run id>/`

| 文件 | 内容 |
| --- | --- |
| `events.jsonl` | 审计日志：每个决策及理由、每次实验的配置/结果、每次 LLM 调用的 Token、单价和费用 |
| `experiments/NN-<算法>/` | 每个候选的模型和验证集概率 |
| `final_model.joblib` | 交付模型（含预处理），`main.py predict` 可直接加载 |
| `test_predictions.csv` | test 预测（按输入行序，含各类概率） |
| `summary.json`、`report.md` | 本次运行的汇总（实验表、选中模型、test 指标、LLM 费用），可直接用于报告 |

## 候选算法

| 模态 | 算法 |
| --- | --- |
| 表格 | `logistic_regression`、`random_forest`、`extra_trees`、`hist_gradient_boosting`（原生类别特征）、`mlp` |
| 文本 | `tfidf_logistic_regression`、`tfidf_linear_svm`、`tfidf_pair_difference`（两段文本比较，反对称）、`transformer_finetune`（distilroberta / roberta / 多语 BERT） |
| 图像 | `simple_cnn`、`pretrained_resnet`（ResNet-18/50 微调） |
| 任意 | `soft_voting_ensemble`（对已有实验的概率取平均） |

每个算法的参数范围在 [tools/algorithm_catalog.py](tools/algorithm_catalog.py)，Agent 的输出超出范围会被拒绝并带着错误信息重试。经典模型（表格和 TF-IDF）还可以带一个搜索空间，由 Optuna 在训练集交叉验证上调参（[tools/tuning.py](tools/tuning.py)）。

## 代码结构

```text
main.py            命令行入口
agent/             Agent：LLM 客户端、提示词、规划器（研究复盘 → 代码检查 → 决策）、实验回顾、控制循环（不导入 tools/models）
tools/             ML 工具：数据读取、数据画像、预处理、算法目录、训练/验证/保存/预测、Optuna 调参、指标、实验诊断、特征代码检查
models/            分类器实现：表格、TF-IDF 文本、Transformer、图像 CNN、集成
runtime/           共享契约 schemas、特征代码安全检查、配置、预算、日志、Runner（唯一把 agent 和 tools 组合起来的地方）、报告
configs/           settings.yaml、model_prices.yaml、tasks/*.yaml
tests/             pytest，全部用合成数据，不联网
docs/              设计说明、开发记录、背景知识、课程要求
```

设计细节见 [docs/design.md](docs/design.md)，当前进度见 [STATUS.md](STATUS.md)。

## 规则与约束（课程要求在代码中的落实）

- **test 隔离**：只有 `runtime/runner.py` 的最终评估步骤调用 `load_test_split`，且在选定模型之后；开发运行默认不读 test。`TaskSpec` 拒绝 test 文件与 train/val 文件相同。测试用例验证了开发运行从不读取 test。
- **无任务特解**：Agent 只收到模态、类别数、指标、数据统计、算法目录和实验历史；不收到任务名、目录名或描述。
- **LLM 限制**：只允许 2026-10-21 前发布的 Qwen / DeepSeek；每次调用前按“输入字节数上界 + 最大输出 Token”预留最坏费用，超出剩余预算就不发送；调用后按服务端返回的真实 Token 记账；用量缺失时该客户端停止使用、记为 unresolved，绝不按 0 计费。每任务预算上限 20 元。
- **价格**：[configs/model_prices.yaml](configs/model_prices.yaml) 为官方标准价（美元，按 2026-10-21 人民银行中间价 1 美元 = 6.7192 元折算；DeepSeek 取高峰价、Qwen 取新加坡价，保证记录的费用不低于实际标准费用），团队已于 2026-11-16 核对（`verified: true`）。每百万 Token：DeepSeek-V4-Pro $1.32 / $3.96，DeepSeek-V4.1-Flash $0.30 / $1.20，Qwen3.8-27B $0.50 / $3.00（输入 / 输出）。

### Transformer 与特征诊断的 B 模块更新

Transformer 默认使用 CPU。Agent 可以在算法目录范围内选择
`encoder_lr_scale`（编码器学习率相对分类头的比例）与
`freeze_encoder_epochs`（先只训练分类头的 epoch 数，须小于总 epoch 数）。
例如 `learning_rate=2e-5, encoder_lr_scale=0.1, freeze_encoder_epochs=1, epochs=3`
表示先训练分类头，再用更低的学习率更新编码器。效果需由 train/val 实验决定。

`pair_swap_augmentation` 默认 false。仅当任务明确规定交换两个输入会翻转标签时启用。
每个 epoch 的损失、梯度、学习率和验证预测分布通过实验诊断返回 Agent，
保存的模型也保留这些记录。

特征检查对原始文本和高基数字符串返回空的互信息值与原因，
以避免唯一 ID 被误认为可泛化特征。其他互信息值仅表示训练关联，
新特征的效果应通过训练内部交叉验证和指定验证集确认。
