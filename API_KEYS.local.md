# HKUST(GZ) AIGC API Key 与可用模型（团队内部）

> github仓库已经私有。课程邮件要求 key **不得出现在公开仓库或提交的代码中**，所以私有仓库可以提交。
> 平台目前不能实时查余额，需要发邮件给助教查询。

## 1. 成员 API Key

| 成员 | 学号 | API Key | 额度上限 | 备注 |
| --- | --- | --- | --- | --- |
| 唐国富（Guofu TANG） | 50027527 | `dca003c17be744de828999b509c8d0bb0ff2518005b04e58b12646be55c2b2cb` | RMB 105 | 主用 |
| 陈泳如 (Yongru CHEN) | 50027199 | `d6f836f4360b487f9537ceda22d90876df75352a1956456db263a9d8669d47d0` |  | 备用 |
| 侯伯咏 |  | `485040a242604319869f0279bc6135c8d837b01f2df747faaa79fe2add4c0fe6` |  | 备用 |

已用额度记录（每次助教邮件更新后填写）：

| 日期 | 成员 | 剩余额度 | 来源 |
| --- | --- | --- | --- |
|  |  |  |  |

## 2. 在本项目中使用

项目只从环境变量读取 key（不会读这个文件）：

```powershell
$env:SUPERAGENT_API_KEY = "<上表中的 key>"
$env:SUPERAGENT_MODEL = "DeepSeek-V4-Pro"   # 可选，默认就是它
python main.py llm-test                      # 发一次请求检查连接
```

换成备用 key 只需改 `SUPERAGENT_API_KEY`。

## 3. 接口信息

来源：[API 使用说明](https://docs.hpc.hkust-gz.edu.cn/docs/aigc/api-usage/)（2026-11-16 查阅）

- Base URL（OpenAI 兼容）：`https://aigc-api.hkust-gz.edu.cn/api/v2`
  - 对话：`POST /api/v2/chat/completions`
  - 向量：`POST /api/v2/embeddings`
  - 旧版 V1（`https://aigc-api.hkust-gz.edu.cn/v1/...`）自 2026-09-04 起自动转发到 V2
- 认证：`Authorization: Bearer <API Key>`，`Content-Type: application/json`
- 网关为 LiteLLM Proxy；文档未写明速率限制，也没有查询模型列表或余额的接口
- 在 Windows 上需要绕过系统代理直连（项目代码已处理）

## 4. 可用模型

来源：[模型列表](https://docs.hpc.hkust-gz.edu.cn/docs/aigc/api-model-list/)（2026-11-16 查阅）。价格为**平台计费价**（每百万 Token，页面未注明币种，应为人民币），决定的是额度消耗速度。

> **课程限制**：本项目的 Agent 只能用 2026-10-21 前发布的 **Qwen / DeepSeek** 模型，且课程费用要按这些模型的**官方标准价**计算（见下方“课程计费用的官方价”和 `configs/model_prices.yaml`），不是下表的平台价。GLM、Kimi、GPT 等模型不能用于 Agent。

### 课程计费用的官方价（项目实际使用）

2026-11-16 对照官方价格页核对（`verified: true`），不含缓存折扣。美元按 **2026-10-21 人民银行中间价 1 美元 = 6.7192 元**折算。为保证记录的费用不低于实际标准费用，DeepSeek 统一按**高峰价**、Qwen 按**新加坡价**记账。

| 模型 | 发布日期 | 官方价（美元 / 百万 Token，输入 / 输出） | 项目记账价（元 / 百万 Token，输入 / 输出） | 来源 |
| --- | --- | --- | --- | --- |
| DeepSeek-V4-Pro（DSP） | 2026-08-13 | 高峰 1.32 / 3.96；闲时 0.66 / 1.98 | 8.8693 / 26.6080 | [DeepSeek Pricing](https://api-docs.deepseek.com/quick_start/pricing/) |
| DeepSeek-V4.1-Flash（DSF） | 2026-09-10 | 高峰 0.30 / 1.20；闲时 0.15 / 0.60 | 2.0158 / 8.0630 | [DeepSeek Pricing](https://api-docs.deepseek.com/quick_start/pricing/) |
| Qwen3.8-27B | 2026-08-17 | 新加坡 0.50 / 3.00；北京 0.424 / 1.696 | 3.3596 / 20.1576 | [Alibaba Model Studio Pricing](https://www.alibabacloud.com/help/en/model-studio/model-pricing) |

- DeepSeek 高峰时段：北京时间周一至周五 09:00–12:00、14:00–18:00（法定节假日除外），其余为闲时。
- 官方页面显示的是当前价格，无法直接证明 2026-10-21 当天的历史价格完全相同，报告中应注明。
- 按课程价，DeepSeek-V4-Pro 一次规划调用实际约 0.04 元（最坏约 0.19 元），一次任务远低于 20 元上限。

### 平台计费价（决定 105 元额度的消耗）

#### 校内本地模型

| API 模型名 | 别名 | 实际后端 | 输入价 | 输出价 | 上下文 | 说明 | 项目可用 |
| --- | --- | --- | ---: | ---: | --- | --- | --- |
| `DeepSeek-V4-Pro` | `DSP` | DeepSeek-V4-Pro | 2.25 | 6.75 | 64K | 推理模型，擅长代码与数学 | ✅（项目默认） |
| `DeepSeek-V4.1-Flash` | `DSF` | DeepSeek-V4.1-Flash-1017 | 0.50 | 2.00 | 1M | 速度快，轻量对话 | ✅ |
| `Qwen3.8-27B` | `Qwen` | Qwen3.8-27B-w8a8 | 0.10 | 0.34 | 256K | 轻量高效，会输出思维链 | ✅ |
| `GLM-5.3-Flash` | `GLM` | GLM-5.3-Flash | 0.40 | 1.40 | 256K | 中英双语对话 | ❌ 课程不允许 |
| `Kimi-K3` | `Kimi` | Kimi-K3 | 10.00 | 50.00 | 128K | 长文本、文档分析 | ❌ 课程不允许 |

#### 校外服务

| API 模型名 | 实际后端 | 输入价 | 输出价 | 上下文 | 说明 | 项目可用 |
| --- | --- | ---: | ---: | --- | --- | --- |
| `gpt-6-luna` | gpt-6-luna | 0.73 | 3.67 | 1M | 性价比通用对话 | ❌ |
| `gpt-6.1-sol` | gpt-6.1-sol | 14.66 | 73.31 | 1M | 高性能复杂推理 | ❌ |
| `gpt-5.6-luna` | gpt-5.6-luna | 1.4662 | 8.7996 | 1M | 性价比通用对话 | ❌ |
| `gpt-5.6-terra` | gpt-5.6-terra | 14.662 | 87.996 | 1M | 高性能复杂推理 | ❌ |
| `gpt-4o` | gpt-4o-2024-08-06 | 18.328 | 73.310 | 128K | 多模态（图文） | ❌ |
| `gpt-4o-mini` | gpt-4o-mini | 1.110 | 4.399 | 128K | 轻量快速 | ❌ |
| `text-embedding-3-large` | text-embedding-3-large | 0.95310 | / | 8K | 高精度文本向量 | ❌ |
| `text-embedding-3-small` | text-embedding-3-small | 0.14663 | / | 8K | 轻量文本向量 | ❌ |

### 额度估算

课程费用（按上面的官方价）和额度消耗（按平台价）是两回事。按平台价，DeepSeek-V4-Pro 一次规划调用（约 6k 输入 + 1k 输出 Token）约 0.02 元，一次完整任务运行（≤60 次调用）通常不超过 1 元。105 元额度足够多次开发运行和正式运行。
