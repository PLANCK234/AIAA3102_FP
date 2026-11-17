# 开发记录

按时间记录项目的主要变化和验证证据。当前状态见 [STATUS.md](../STATUS.md)。早期的逐文件说明（原 `AI_WORK.md`、`A_WORK.md`）已合并到本文，原文保留在 Git 历史中（提交 `338565e`）。

## 2026-11-09 初始化（MVP）

- 读取两份课程 PDF，以 Full Assignment Requirements 为准；检查两个已发布数据集的格式与 train/val 标签分布（未使用 test 标签）。
  - 优惠券：21 列对象型特征 NPY + 标签 NPY；train/val/test = 8,117 / 2,030 / 2,537 行；train 标签 0:3,503 / 1:4,614。
  - 标题 CTR：`headline_A`、`headline_B` 两列文本，`label_pairwise=1` 表示 A 的点击率更高；train/val/test = 8,301 / 940 / 3,232 行。
- 建立共享契约、固定 Mock 规划器、表格逻辑回归基线、预算模块和 JSONL 日志。优惠券验证 accuracy 0.6616（开发基线）。

## 2026-11-13 Agent 核心

- OpenAI 兼容 LLM 客户端、结构化 JSON 动作、校验与带错误反馈的重试、多轮实验和按验证分数选模。
- 校方接口：`https://aigc-api.hkust-gz.edu.cn/api/v2/chat/completions`，Bearer 认证，需绕过系统代理直连。
- 真实开发调用（未计价）：Qwen3.8-27B 与 DeepSeek 单次调用各 1 次；Qwen 多轮 4 次（一次无效 JSON 被纠正，最后一次输出被截断）；DeepSeek 多轮 2 次。合计 8 次调用，输入 5,895 / 输出 4,572 Token。当时只有逻辑回归可选，两轮验证 accuracy 均为 0.6616。
- 经验：Qwen 会输出思维链，消耗输出 Token，`max_tokens` 过小时正文可能为空；现在默认 4096，并把空回复当作无效回复重试。

## 2026-11-16 ML 引擎 PR 合并（PR #1）

- 加入多模态训练接口（表格逻辑回归/随机森林，文本 TF-IDF+SVM，图像 CNN/ResNet-18）和公开数据集基准（乳腺癌、SMS、手写数字、情感句子、USPS）。代码位于独立的 `member_b/` 目录，接口与共享契约不一致，尚未接入 Runner。

## 2026-11-16 重构与集成（本次）

目标：一个可以完整自主运行的版本，并把代码库整理成易读的结构。

- **结构**：去掉 `member_b/`、`test_the_api/`、`scripts/`，ML 引擎合并进 `tools/`、`models/`；文档集中到 `docs/`；配置改为 `configs/settings.yaml` + `configs/tasks/*.yaml`。
- **契约**：`TaskSpec` 支持 CSV/TSV、配对 NPY、图片目录和图片路径表，`input_columns` 可选；新增 `PlanningContext` 与通用参数校验 `validate_parameters`。
- **ML 引擎**：算法目录（14 个算法，含参数范围与适用条件）；新增 ExtraTrees、原生类别梯度提升、MLP、TF-IDF 句对差分（反对称）、Transformer 微调（句对输入、交换增强、最佳 epoch）、预训练 ResNet、软投票集成；所有模型保存为同一种 `TrainedClassifier`，可重载预测。
- **Agent**：LLM 规划器看到数据画像、算法目录、完整历史和回顾摘要；解析容错（代码块、前后文字）并拒绝重复实验；规则规划器作为离线基线和兜底；控制器统一执行硬性限制。
- **Runtime**：正式模式可用（LLM 规划 + 选模后 test 评估）；最终在 train+val 重训；每次运行输出 `report.md`。
- **计费**：价格表改为官方标准价（美元，按 2026-10-21 中间价 6.7192 折算为人民币；DeepSeek 取高峰价，Qwen 取新加坡价），`verified: true`；输入 Token 上界改为按字节数自动计算，不再需要手工配置。第一次正式运行在改价格前已开始，被中止，目录保留并标注 `ABORTED-price-update`（含 1 次已记账的真实调用）。
- **测试**：重写为 43 个离线测试（合成数据、模拟 LLM 服务），覆盖 test 隔离、计费与失败关闭、无效回复重试、兜底、各算法训练/保存/重载、句对反对称、集成与重训、图像 CNN。

### 算法选择依据（只用 train/val）

在真实数据上手工试验，用来决定候选目录里放哪些算法（不是正式结果）：

| 数据 | 方法 | 验证 accuracy |
| --- | --- | ---: |
| 优惠券 | 逻辑回归（原基线） | 0.664 |
| 优惠券 | 随机森林 / ExtraTrees | 0.751 / 0.752 |
| 优惠券 | 梯度提升（原生类别） | 0.744–0.760 |
| 标题 CTR | 两列 TF-IDF 拼接 + 逻辑回归 | 0.659 |
| 标题 CTR | TF-IDF 句对差分 + 交换增强 | 0.682–0.693 |
| 标题 CTR | distilroberta 句对微调 | 0.745 |
| 标题 CTR | roberta-base 句对微调 | 0.761–0.779（随种子和 epoch 波动） |
