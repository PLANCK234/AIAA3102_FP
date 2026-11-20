# 系统设计

本文说明 SuperAgent 的模块划分、一次运行的完整流程、Agent 如何做决定，以及课程约束在代码里的落实位置。使用方法见 [README](../README.md)。

## 1. 模块与依赖方向

```text
                 runtime/schemas.py  (共享数据契约：TaskSpec、ExperimentConfig、ExperimentResult、
                        ▲            AgentDecision、PlanningContext、UsageRecord、validate_parameters)
          ┌─────────────┼──────────────┐
       agent/        runtime/        tools/ + models/
   (决策，不训练)   (组合、预算、日志)   (训练，不决策)
          ▲             │                ▲
          └──── runtime/runner.py ───────┘   唯一同时导入两边的模块
```

- `agent/` 不导入 `tools/`、`models/`。Runner 把数据画像和算法目录作为普通字典传给 Agent。
- `tools/`、`models/` 不导入 `agent/`，不调用 LLM，可以单独测试和复用。
- 参数校验函数 `validate_parameters` 放在 `runtime/schemas.py`，Agent（拒绝非法 LLM 输出）和工具（保护训练器）共用同一份规则。

| 角色 | 目录 | 主要文件 |
| --- | --- | --- |
| Agent 核心 | `agent/` | `llm_client.py` 计费客户端；`prompts.py` 提示词；`planner.py` LLM/规则规划器（复盘 → 代码检查 → 决策）与解析；`reflection.py` 实验回顾；`controller.py` 控制循环 |
| ML 引擎 | `tools/`、`models/` | `data_loading.py`、`data_profiler.py`、`algorithm_catalog.py`、`training.py`、`evaluation.py`、`diagnostics.py` 诊断、`feature_engineering.py` 特征代码检查；`models/` 下各分类器 |
| 运行与集成 | `runtime/`、`main.py`、`configs/`、`tests/` | `runner.py` 主流程；`budget.py` 计费；`logger.py` 审计日志；`config.py`；`report.py`；`feature_code.py` 特征代码的静态检查与受限执行（Agent 和工具共用） |

## 2. 一次运行的流程（`runtime/runner.py::run_task`）

1. **读数据**：`load_development_data` 只读 train 和 validation。没有验证文件时按 `validation_fraction` 分层划分（固定种子，所有候选用同一划分）。
2. **数据画像**：`profile_data` 只看训练行，输出行数、类别分布、不平衡比、每列类型/缺失/基数（表格）、文本长度和非 ASCII 比例（文本）、图片尺寸（图像），以及表格/文本任务的 4 行训练样例（只含特征，不含标签），便于 LLM 了解取值格式。
3. **算法目录**：`catalog_for_task` 按模态、二/多分类、文本列数和是否有 GPU 过滤出可用算法及参数范围。
4. **实验循环**：每轮构造 `PlanningContext`（任务元信息、画像、目录、全部历史、剩余实验数/时间/预算、硬件），由 `AgentController.next_decision` 给出动作：
   - `experiment` → `run_experiment`（训练 + 验证集概率 + 指标 + 保存）或 `run_ensemble`（对已有实验的验证概率取平均，不重训）；
   - 训练抛异常时记录为 `failed`，错误信息（去掉本地路径）作为反馈给下一轮，运行不中断；
   - `stop` → 退出循环。
5. **选模**（`AgentController.select_final`，一个标准误差规则）：先取任务指标上验证分数最高者（平分时保留更早的实验）。如果它是集成，而某个单模型的分数在它的一个标准误差之内（标准误差 = √(p(1−p)/验证行数)），就交付分数最高的那个单模型。理由：在同一个验证集上比较多个实验后取最大值会偏乐观，成员也按验证分数挑选的集成偏得最多。两次标题任务运行都是验证约 0.79、test 约 0.76。
6. **最终模型**：sklearn 类模型用选中配置在 train+val 上重训；深度模型（Transformer、CNN）**不重训**，直接交付验证过的权重，因为它们对随机种子敏感，没有验证集的重训可能悄悄塌缩（实测 roberta-base 同配置两次分别为 0.76 和 0.56）。集成按成员逐个套用这条规则。重训失败时退回已验证的模型。
7. **test 评估**：正式模式或 `--evaluate-test` 时才执行，且只执行一次：`load_test_split` → 预测 → `test_predictions.csv` 与指标。
8. **报告**：`summary.json`、`report.md`；`events.jsonl` 记录全过程。

## 3. Agent 如何决定

### 3.1 LLM 规划器（正式模式使用）

设计原则：**实验少而精，LLM 预算花在思考上**。每个任务最多 7 个实验（集成也算一个）；经典模型的调参不靠多跑实验，而是在一个实验内部用 Optuna 搜索（见 3.6）。每个实验之前按以下步骤决策：

1. **研究复盘**（`REVIEW_SYSTEM_PROMPT`，默认 2 份独立复盘，`llm.review_samples`）：LLM 读取完整状态，写出证据分析、主要瓶颈（容量 / 正则 / 特征表示 / 噪声 / 种子方差）、已验证或被推翻的假设，并提出 2–3 个候选实验（每个都写明预期效果和风险，可以附带特征工程代码）。
2. **代码检查**：候选里的特征代码由运行器在开发数据上检查（见 3.5），检查结果附在决策提示词里，包括能否运行、生成了哪些列、每个新列与标签的互信息（只用训练行），以及原始列中最强的几列作为参照。
3. **决策**（`SYSTEM_PROMPT`）：LLM 看到状态、各份复盘和代码检查结果，批判地比较候选、修正错误，最后只选定一个实验。如果它选的代码没通过检查，错误信息会退回给它修复（每轮最多 4 次尝试）。
4. **研究笔记**：每一步的复盘要点和决策理由都存入 `planner.notes`，并作为 `earlier_research_notes` 写进后续提示词（保留最近 3 条），同时进入 `report.md` 的“Agent research notes”一节。

借鉴 ML-Agent（arXiv 2505.23723）中不需要训练模型的两个做法：

- **按类别探索**（对应论文的 exploration-enriched 思路播种）：探索类别分为数据表示（data）、模型（model）、训练方法（training）。每份复盘随机分到 1–3 个类别，顺序打乱；同一次决策的几份复盘拿到的类别组合互不相同（`planner.exploration_focuses`，可复现）。运行器给历史中的每个实验标注 `change_type`（baseline / data / model / training / seed / ensemble），判断依据是它和之前同算法实验的差别。提示词规定：最近 3 个实验属于同一类别、分数又没有超过一个标准误差的提升时，下一个实验必须换类别。用一次旧运行回放检验：标题任务 14 个实验里，5 次换种子重跑都被标成了 `seed`。
- **事实核对**（对应论文的 Reflection / Fact Check 结构）：每份复盘必须给出 `fact_check` 列表（结论 + 证据）。`planner.verify_facts` 检查证据中引用的实验 id 是否存在，以及小数和百分数是否按所引精度出现在该实验、数据画像或噪声估计中。核对不通过的结论标为 `"verified": false` 并附原因；决策提示词要求不得依据这些结论。

每个实验之后，`tools/diagnostics.py` 生成**诊断**并反馈给 LLM：

- 训练集抽样分数与验证分数的差距（判断过拟合还是欠拟合）；
- 每类召回率、混淆矩阵、预测正确和错误时的平均置信度；
- 表格任务：置换重要性（打乱某一列后验证分数下降多少，计算在特征代码之后），以及准确率最低的类别取值切片；
- 文本任务：置信度最高的若干个错例（验证集原文）；
- `versus_best`：与当前最优模型的预测分歧率，以及两者平均后的验证分数，用来判断集成是否值得占用一个实验名额。

其他细节：

- 用户提示词是当前状态的 JSON：任务元信息、数据画像（含 4 行训练样例和取值不超过 30 个的类别列的全部取值，便于编写特征代码）、硬件、算法目录、每个实验的参数/种子/特征代码/验证指标/耗时/备注/诊断/错误，以及 `reflection.py` 生成的回顾。
- 回复解析（`planner.py::parse_decision`）：允许 ```json 代码块或前后带文字；拒绝重复键、NaN、未知字段、未知算法、越界参数、静态检查不通过的特征代码、与历史完全相同的实验（算法、参数、种子、特征代码都相同）、无效的集成成员。被拒绝时把错误原因附在提示词后重试，仍失败则该步由规则规划器代为决定，并写 `planner_fallback` 日志。复盘回复无效时跳过该份复盘，不影响决策。

### 3.2 规则规划器（离线开发 / 兜底）

按模态跑固定组合（例如表格：梯度提升、随机森林、ExtraTrees、逻辑回归、调参后的梯度提升、MLP），再对前三名做软投票集成，然后停止。它不调用 LLM，用于离线开发、测试和 LLM 出错时的兜底，**不能作为课程正式结果**。

### 3.3 预算的使用

默认每个任务最多 7 个实验、240 分钟、200 次 LLM 调用，单次输出上限 32768 Token（DeepSeek-V4-Pro 先推理再回答；16384 时约三分之一的复盘被截断）。每次决策约 3 次调用（2 份复盘 + 1 次决策，代码修复另计），单次最坏约 0.9 元、实际约 0.3 元。当花费超过软上限 18 元，或者剩余预算已付不起 2 次最坏情况的调用（收尾决策 + 一次重试；按本次运行中最贵的一次预留估计）时，提示词中的 `llm_budget_before_wrap_up_rmb` 变为非正数，规划器跳过复盘，最多再做一次集成就停止。后一个条件是在一次正式运行后补上的：那次运行花到 18.87 元时，剩余 1.13 元已不够预留 1.57 元，Agent 在收尾决策之前就被硬停。20 元硬上限由每次调用前的最坏费用预留保证。

提示词还会给出验证集的标准误差（`noise`），并写明统计纪律：低于一个标准误差的差距视为噪声；不要靠换种子重跑同一配置去碰运气；深度模型塌缩后不要原样重复同一学习率。这些规则针对一次标题任务运行中观察到的问题：14 个实验中有 7 个是 roberta 换种子重跑，其中一次还原样重复了刚塌缩的配置。

Transformer 训练有两个提前退出条件（`models/torch_helpers.py::EpochTracker`）：连续 3 个 epoch 验证分数没有新高就停止；3 个 epoch 后最好分数仍不超过“总预测多数类”的分数 + 0.02，判定为塌缩并停止。两种情况都保留最好那个 epoch 的权重，塌缩会在实验备注中标出。

对照与演进：旧版（每步一次调用，最多 50 个实验）在优惠券任务上 test 0.7828，在标题任务上验证 0.7957 但 test 只有 0.7645——同一验证集上比较几十个实验会把验证分数刷高。只做 5 个实验的版本（无搜索）没有调参空间，优惠券 test 0.7765。当前版本：最多 7 个实验 + 实验内 Optuna 搜索（只用训练集交叉验证），结果见 `STATUS.md`。

### 3.5 LLM 编写的特征代码（`runtime/feature_code.py`、`tools/feature_engineering.py`）

实验可以带 `feature_code`：一段定义 `transform(df)` 的 Python 代码。`df` 只包含输入特征列，不含标签。代码保存在模型文件里，train、val、test 都经过同一个变换。适用于表格任务；文本任务也可用，但输出列必须是字符串。三层防护（针对模型的失误，不是针对蓄意攻击，进程内 Python 无法做到完全沙箱）：

1. **静态 AST 检查**：禁止 import、类定义、with、以 `_` 开头的名字和属性、eval/exec/open/getattr 等内置函数、读写文件和序列化 API（`read_*`、除 `to_numeric` 等少数之外的 `to_*`、`load`/`save` 等）、`.query`/`.eval`/`.format`/`.agg`/`.pipe`；代码长度不超过 8000 字符。
2. **隔离子进程试运行**：用 `python -I` 在至多 2000 行开发数据上运行，限时 120 秒。同时检查**行独立性**：把数据分成两半分别变换，结果必须和整体变换完全一致。这样可以拒绝 `df["x"].mean()` 这类跨行统计，因为 test 行之间不能互相影响，也不能泄漏批次信息。
3. **受限执行**：只提供 `pd`、`np`、`re`、`math` 和少量安全内置函数；输出必须是行数不变的 DataFrame，列为数值、布尔或字符串。

### 3.6 实验内超参数搜索（`tools/tuning.py`）

实验可以带 `search`：LLM 给出要搜索的参数和范围（数值参数 `low`/`high`/`log`，类别参数 `choices`），以及 `trials`（4–100，默认 30）、`folds`（2–5，默认 3）、`max_minutes`（1–30，默认 10）。范围必须落在算法目录的范围内，由 `runtime/schemas.py::validate_search` 在规划器和工具两侧校验。只有目录中标记 `supports_search` 的经典模型（表格 5 种、TF-IDF 文本 3 种）可以搜索；Transformer、图像模型和集成不行（单次训练太贵且对种子敏感）。

- Optuna TPE 采样器（种子 = 实验种子）+ 中位数剪枝（每折之后与前面 trial 的中位数比较）；
- **只在训练集上做分层 k 折交叉验证**，验证集在搜索中完全不出现；搜索结束后用最佳参数在整个训练集上训练，再在验证集上打一次分。这样验证集仍然是各实验之间公平的裁判；
- 实验给出的固定参数作为第一个 trial（落在范围外时截断到范围内），未搜索的参数保持固定值；
- 结果 `diagnostics.search` 反馈给 LLM：固定参数和最佳 trial 的交叉验证分数、各折分数、前 5 名 trial、参数重要性（fANOVA）、完成/剪枝/失败数和耗时。被选中的参数写入模型，最终 train+val 重训直接沿用，不再搜索。

在优惠券数据上，梯度提升 4 个参数、30 trial、3 折约 1 分钟（17 个被剪枝）。

### 3.4 控制器的硬性规则（`agent/controller.py`）

不论规划器说什么，控制器保证：

- 实验数或时间用完时停止；
- 还没有任何成功实验时不接受停止，改由规则规划器选一个实验；
- LLM 预算或调用次数用完时停止并保留最优模型；
- LLM 回复连续无效（一轮 3 次）时，先再问一轮 LLM，仍无效才由规则规划器决定这一步；
- LLM 调用超时或未返回用量时，按发送前预留的最坏费用记账（只多记不少记）并允许重试；同一次运行累计 3 次后不再调用 LLM，有模型就停止，没有就用规则规划器继续。

## 4. 候选算法要点

| 模态 | 设计 |
| --- | --- |
| 表格 | 预处理都在 sklearn Pipeline 里，只在训练行上拟合。梯度提升用序号编码 + 原生类别分裂（基数 ≤250），其余模型用 one-hot（`min_frequency=3`）和中位数填补。 |
| 文本 | TF-IDF 对每个文本列单独建词表（词 n-gram、字符 n-gram 或两者）。两段文本比较任务可用 `tfidf_pair_difference`：共享词表，特征为两段向量之差，无截距并用交换顺序+翻转标签的数据训练，保证交换输入时概率正好翻转。`transformer_finetune` 把两列作为句对输入，可选同样的交换增强，预测时对两种顺序取平均；每个 epoch 在验证集上评分并保留最佳权重。 |
| 图像 | 图片一次性解码缩放并缓存为 uint8 张量。`simple_cnn` 从头训练；`pretrained_resnet` 用 ImageNet 预训练权重微调。增强可选平移/翻转（翻转对数字、文字类图片不合适，由 Agent 选择）。同样保留最佳 epoch。 |
| 集成 | 使用已保存的验证集概率直接评分，几秒完成，不重训。 |

深度模型的 `max_seconds` 是软限制：超时后在当前 batch 结束时停止，并在实验备注里注明。sklearn 模型不会被中断，但真实耗时会记录并反馈给 Agent，整次运行另有 `max_run_minutes` 上限。

## 5. LLM 计费与审计

`agent/llm_client.py::ChatCompletionClient`（OpenAI 兼容 `/chat/completions`，直连不走系统代理）：

1. 输入 Token 上界 = 系统和用户提示词的 UTF-8 字节数 + 模板余量（字节级 BPE 每个 Token 至少 1 字节，所以这是安全上界）。
2. 发送前 `BudgetManager.ensure_capacity` 用上界和 `max_output_tokens` 计算最坏费用，超过剩余预算则不发送（`LLMBudgetExhausted`）。
3. 发送前写 `llm_call_started`；收到响应后按返回的 `prompt_tokens`/`completion_tokens` 记账，写 `llm_call_usage`（Token、单价、费用、累计花费）。
4. 请求异常（如超时）或无用量时写 `llm_call_unresolved`，并按预留的最坏费用记一笔 `usage_basis=upper_bound_estimate` 的账，然后允许重试；累计 3 次后客户端停止使用。返回非 Qwen/DeepSeek 模型时直接停止使用。
5. 价格来自 `configs/model_prices.yaml`，只接受 Qwen/DeepSeek 且发布日期不晚于 2026-10-21 的模型。价格可用人民币或美元填写，美元按文件中的汇率（2026-10-21 人民银行中间价 6.7192）折算，日志中的费用统一为人民币；每个条目带 `verified` 标志，报告中会注明。

## 6. 已知局限

- 官方价格页显示的是当前价格，不能直接证明 2026-10-21 当天的历史价格；DeepSeek 统一按高峰价记账，会略高估闲时调用的费用。
- sklearn 训练没有硬超时；超大数据集上随机森林等可能较慢。
- Transformer 微调需要能下载预训练权重（Hugging Face），并且在 CPU 上很慢；没有 GPU 时目录会提示 Agent。
- 图片缓存在内存中，超过约 2 GB 时需要 Agent 选更小的 `image_size`。
- 同一验证集上反复比较会让最优验证分数偏乐观；test 只评估一次，报告应以 test 分数为准。
