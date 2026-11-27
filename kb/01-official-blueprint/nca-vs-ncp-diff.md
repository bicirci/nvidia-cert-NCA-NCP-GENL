---
id: nca-vs-ncp-diff
title: NCA-GENL 与 NCP-GENL 考试差异对比与备考侧重点
tier: P1
category: official-blueprint
domains: [D01, D02, D03, D04, D05, D06, D07, D08, D09, D10]
verified_at: 2026-11-27
tags: [comparison, nca-genl, ncp-genl, strategy]
---

# NCA-GENL vs. NCP-GENL 差异对比

| 维度 | NCA-GENL（Associate 初级） | NCP-GENL（Professional 专业级） |
| :--- | :--- | :--- |
| **定位** | LLM 助理开发者（基础概念与应用入门） | LLM 工程/算法从业者（训练、微调、优化、规模化部署与运维） |
| **题量 / 时长** | 50–60 题 / 60 分钟 | 60–70 题 / 120 分钟（情景题长、阅读与推理量大） |
| **官网定价** | $125 USD（中国区约 ¥960 RMB） | $200 USD（中国区约 ¥1,580 RMB） |
| **领域结构** | 5 大领域（核心 ML 30%、软件开发 24%、实验 22%、数据分析 14%、可信 AI 10%） | 10 大领域（**模型优化 17%、GPU 加速 14%、提示工程 13%、微调 13%** 四项合计 57%） |
| **核心技术深度** | 传统 ML + NLP 基础 + 简单 RAG/Prompt/cuDF | 分布式并行（TP/PP/DP/SP/EP/FSDP）、TensorRT-LLM 量化/剪枝/蒸馏/KV Cache、PEFT/DPO/GRPO、Dynamo-Triton & NIM 容器编排、Nsight 剖析、生产监控与 NeMo Guardrails |
| **NVIDIA 工具栈占比** | 轻度涉及（RAPIDS、基础 NeMo/Triton 概念） | **极高**（NeMo Framework/Curator/Evaluator/Guardrails、TensorRT-LLM、Dynamo-Triton、NIM、RAPIDS、Nsight、DGX/NGC） |

## 备考 NCP-GENL 时的策略建议
- **不要停留在 NCA 深度**：NCP-GENL 几乎不考简单概念定义，而是给出**显存/延迟/吞吐/精度/安全约束下的架构选型与排障情景题**。
- **重点突破增量领域**：D04 模型优化（17%）+ D07 GPU 加速（14%）+ D05 微调（13%）+ D08/D09 部署与生产运维（16%）是 NCP 真正拉开分差的核心。
