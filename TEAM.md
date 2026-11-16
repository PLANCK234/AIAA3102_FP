# 团队分工与协作约定

| 角色 | 负责目录 | 职责 | 验收标准 |
| --- | --- | --- | --- |
| Agent 核心 | `agent/` | LLM 客户端、提示词、规划器、实验回顾、控制循环 | 根据数据画像和真实实验反馈自主决定下一步；非法输出被拒绝并重试；每次调用的 Token 和费用可审计 |
| ML 引擎 | `tools/`、`models/` | 数据读取与画像、预处理、算法目录、训练/验证/保存/预测、指标 | 不依赖 LLM；每个算法可训练、保存、重载、预测；预处理只在训练数据上拟合；不读 test |
| 运行与集成 | `runtime/`、`main.py`、`configs/`、`tests/` | 共享契约、Runner、预算、日志、报告、CLI、测试、交付 | 统一入口完整运行；预算和用量异常时失败关闭；测试和日志可复现 |

## 模块边界

- `runtime/schemas.py` 是唯一的跨模块契约。改动契约时同步更新 `tests/test_schemas.py` 和相关模块。
- `agent/` 与 `tools/`、`models/` 互不导入；只有 `runtime/runner.py` 把两边组合起来。
- 新增算法：在 `tools/algorithm_catalog.py` 登记参数范围，在 `models/` 实现 `fit` / `predict_proba` / `classes_`，在 `tools/training.py::build_estimator` 接上，并加测试。Agent 端无需改代码。

## 协作规则

1. 优先修改自己负责的目录；跨目录改动在 `TASKS.md` 写清接口和依赖。
2. 每个功能附最小可运行测试和失败路径；未完成的功能明确抛出 `NotImplementedError`，不返回假结果。
3. 不修改、移动或删除原始数据目录和课程 PDF；任务逻辑只能依赖声明的模态、字段、统计和实验反馈。
4. 课程正式结果只能来自同一冻结版本的 `--mode formal` 完整自主运行。

## 报告与展示

三人共同撰写 report.pdf、展示材料和 AI 工具使用声明。Agent 核心负责自主决策与资源约束部分，ML 引擎负责方法、实验与指标，运行与集成负责日志、复现、提交一致性和排期。
