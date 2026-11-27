---
id: d09-production-monitoring-reliability
domain_code: D09
title: Domain 9 — Production Monitoring and Reliability（生产监测和可靠性）
exam_weight: 7%
tier: P0
category: domain-card
domains: [D09]
verified_at: 2026-11-27
tags: [monitoring, observability, reliability, dcgm, prometheus, grafana, canary, drift, versioning, retraining]
---

# Domain 9: Production Monitoring and Reliability（考试权重 7%）

> **官方定位**：Establishing monitoring dashboards and reliability metrics while tracking logs and anomalies for root-cause analysis. Evaluating benchmarking agents against prior versions. Implementing automated tuning, retraining, and versioning to ensure continuous uptime, transparency, and trust in production deployments.

## 一、官方考点（Objectives 9.1 – 9.5）

- **9.1** Define monitoring dashboards and reliability metrics.（定义监控仪表盘与可靠性指标）
- **9.2** Track logs, errors, and anomalies for root-cause diagnosis.（追踪日志、错误与异常以进行根因定位）
- **9.3** Continuously benchmark deployed agents against prior versions.（持续将已部署 Agent/模型与历史版本进行基准对比）
- **9.4** Implement automated tuning, retraining, and versioning in production.（在生产环境中实现自动调优、重训练与版本管理）
- **9.5** Ensure continuous uptime, transparency, and trust in live deployments.（保障线上部署的持续可用性、透明度与可信度）

---

## 二、高频核心知识速查

### 1. 四层可观测性指标体系（Objective 9.1）
| 监控层级 | 核心指标 | 常用工具（NVIDIA & 云原生） |
| :--- | :--- | :--- |
| **GPU 硬件层** | GPU 利用率（SM Util）、显存占用与 KV Cache 使用率、温度/功耗、ECC 显存错误、NVLink 带宽 | **NVIDIA DCGM Exporter** + Prometheus + Grafana |
| **推理服务层** | TTFT、ITL/TPOT、P50/P95/P99 端到端延迟、Throughput (tok/s)、请求排队深度（Queue Depth）、HTTP 5xx/超时错误率 | **Triton `/metrics` (port 8002)**、NIM Metrics、OpenTelemetry、Dynatrace |
| **模型与质量层** | 数据漂移（Input Distribution Drift）、概念漂移、幻觉率、拒答率、护栏触发率、用户反馈（赞/踩） | NeMo Evaluator、Langfuse / Phoenix / Arize、Ragas |
| **业务与成本层** | 单次请求 Token 消耗（Prompt/Completion）、每次成功任务成本、SLA/SLO 达标率 | 自定义业务遥测 |

### 2. 故障排查与根因定位速查（Objective 9.2）
- **现象：P99 延迟升高但 GPU 利用率 < 50%** → 检查排队等待时间、CPU 前后处理瓶颈、网络/检索器慢查询，或适当增大 `dynamic_batching` 批大小。
- **现象：GPU 显存 > 95% 伴随偶发 OOM** → 降低 `max_batch_size` / `max_model_len`、开启 Paged KV Cache 或 FP8/INT8 KV Cache 量化、Scale Up。
- **现象：线上回答质量突然下降但延迟正常** → 检查 Prompt 模板变更、RAG 向量索引更新/分块错误、上游数据分布漂移或新模型版本退化。

### 3. 持续评估、灰度发布与版本管理（Objectives 9.3 – 9.5）
- **版本回溯与注册**：模型权重、LoRA Adapter、Prompt 模板、Embedding 模型与向量索引均需版本化（Model Registry / GitOps），支持一键回滚（Rollback）。
- **发布策略**：
  - **Shadow Deployment（影子部署）**：复制线上流量到新版本，不影响真实用户，用于验证延迟与离线质量对比。
  - **Canary Release（金丝雀发布）**：切分 5%→20%→100% 流量，结合自动回归基准（对比历史版本）与告警阈值决定放量或回滚。
  - **A/B Testing**：按用户分组验证新版本在真实业务指标上的统计显著提升。
- **数据飞轮（Data Flywheel）与自动重训练**：线上日志脱敏 → 人工/LLM-as-a-Judge 筛选失败案例 → 构造新 SFT/DPO 数据 → 离线回归验证达标后自动触发版本升级。

---

## 三、官方推荐课程与阅读资料（P0 权威）

### 推荐 DLI 课程
- [Deploying RAG Pipelines in Production at Scale](https://learn.nvidia.com/courses/course-detail?course_id=course-v1:DLI+C-FX-18+V1)

### 官方 Suggested Readings（注：官方 PDF 第 10 页列出的基础论文与 HF 指南）
- [Attention Is All You Need | arXiv:1706.03762](https://doi.org/10.48550/arXiv.1706.03762)
- [BERT: Pretraining of Deep Bidirectional Transformers | arXiv:1810.04805](https://arxiv.org/abs/1810.04805)
- [Improving Language Understanding by Generative Pretraining (GPT-1) | OpenAI](https://cdn.openai.com/research-covers/language-unsupervised/language_understanding_paper.pdf)
- [Masked Language Modeling Guide | Hugging Face](https://huggingface.co/docs/transformers/tasks/masked_language_modeling)
- [Causal Language Modeling Guide | Hugging Face](https://huggingface.co/docs/transformers/tasks/language_modeling)
- **延伸运维必读（关联 D10 官方阅读）**：[Observability Tool — NVIDIA Generative AI Examples 0.5.0](https://nvidia.github.io/GenerativeAIExamples/0.5.0/observability.html) / [Full-Stack Observability for NVIDIA Blackwell and NIM | Dynatrace](https://www.dynatrace.com/news/blog/full-stack-observability-for-nvidia-blackwell-and-nim-based-ai/)
