---
id: d02-prompt-engineering
domain_code: D02
title: Domain 2 — Prompt Engineering（提示工程）
exam_weight: 13%
tier: P0
category: domain-card
domains: [D02]
verified_at: 2026-11-27
tags: [prompt-engineering, cot, few-shot, constrained-decoding, clm, rag, test-time-scaling]
---

# Domain 2: Prompt Engineering（考试权重 13%）

> **官方定位**：Adapting LLMs to new domains, tasks, or data distributions via prompt engineering, chain-of-thought (CoT), domain adaptation, zero/one/few-shot learning, and output control.

## 一、官方考点（Objectives 2.1 – 2.4）

- **2.1** Engineer effective prompts and templates, including chain-of-thought and prompt learning for small datasets or specialized domains.（设计高效提示词与模板，含 CoT 及小数据集/专有领域的 Prompt Learning）
- **2.2** Employ zero-shot, one-shot, and few-shot techniques to expand model adaptability.（采用 zero-shot、one-shot、few-shot 扩展模型适应性）
- **2.3** Train decoder-based LLMs with causal language modeling as needed.（按需使用因果语言建模 CLM 训练解码器 LLM）
- **2.4** Design specialized LLM-wrapping modules with built-in validation and constrained decoding for improved consistency, reduced hallucinations, and better user experience.（设计带内置验证与受限解码的 LLM 封装模块以提升一致性、减少幻觉）

---

## 二、高频核心知识速查

### 1. 提示技术选型矩阵
| 技术 | 核心机制 | 适用场景 | Token 成本 |
| :--- | :--- | :--- | :---: |
| **Zero-shot** | 仅任务指令，无示例 | 简单明确任务、基座能力强 | 低 |
| **One-shot** | 1 个示例 | 明确输出格式/结构 | 中 |
| **Few-shot (In-Context Learning)** | 3–5 个代表性示例 | 领域分类、特定风格/格式对齐、小样本快速适配 | 高 |
| **Chain-of-Thought (CoT)** | 引导输出中间推理步骤 | 数学、多跳逻辑推理、复杂决策 | 高 |
| **Self-Consistency** | 多次采样 CoT 路径并多数投票 | 对准确率要求极高、允许额外延迟与成本（Test-Time Scaling 思路之一） | 极高 |
| **Prompt Learning (P-Tuning / Prompt Tuning)** | 冻结模型权重，仅训练连续 soft prompt 向量 | 小数据集/特定领域适配，显存开销极低 | 推理极低 |

### 2. 受限解码与封装验证（Objective 2.4 — 高频考点）
- **Constrained Decoding（受限解码 / Structured Outputs）**：在采样前对不符合 JSON Schema、正则或 CFG 语法的 token logits 置为 $-\infty$，**从解码层保证 100% 合法结构输出**，优于事后正则解析或反复重试。
- **LLM-Wrapping Modules**：结合 Prompt Template + Pydantic/JSON Schema 校验 + 重试/回退机制（Fallback） + RAG 检索上下文接地（Grounding），降低幻觉并保障系统一致性。

### 3. Causal Language Modeling (CLM) 与 Test-Time Scaling
- **CLM**：自回归预测下一 token（Next-Token Prediction），使用因果下三角掩码（防止看到未来 token），是 Decoder-only LLM 的预训练与领域续训目标。
- **Test-Time Scaling（测试时扩展）**：通过在推理阶段分配更多计算（长思考链 CoT、Best-of-N、过程奖励校验、搜索）提升复杂推理准确率。

### 4. 常见考试陷阱
- **陷阱 1**：问“何时用 Prompt Engineering/RAG vs. Fine-Tuning”——需要注入**高频变化的外部事实知识**优先用 **RAG**；需要改变**输出格式/语气/特定领域推理模式**优先用 **Few-shot / SFT / LoRA**。
- **陷阱 2**：Few-shot 示例并非越多越好——过多示例会挤占上下文窗口、增加延迟和成本，且可能引入顺序偏差（Recency Bias）。

---

## 三、官方推荐课程与阅读资料（P0 权威）

### 推荐 DLI 课程
- [Building LLM Applications With Prompt Engineering](https://learn.nvidia.com/courses/course-detail?course_id=course-v1:DLI+S-FX-12+V2)
- [Building RAG Agents With LLMs](https://www.nvidia.com/en-eu/training/instructor-led-workshops/building-rag-agents-with-llms/)

### 官方 Suggested Readings
- [Mastering LLM Techniques: Inference Optimization | NVIDIA Technical Blog](https://developer.nvidia.com/blog/mastering-llm-techniques-inference-optimization/)
- [An Easy Introduction to LLM Reasoning, AI Agents, and Test-Time Scaling | NVIDIA Technical Blog](https://developer.nvidia.com/blog/an-easy-introduction-to-llm-reasoning-ai-agents-and-test-time-scaling/)
- [Train a Reasoning-Capable LLM in One Weekend With NVIDIA NeMo | NVIDIA Technical Blog](https://developer.nvidia.com/blog/train-a-reasoning-capable-llm-in-one-weekend-with-nvidia-nemo/)
- [Multi-Turn Conversational Chat Bot | NVIDIA Generative AI Examples 0.5.0](https://nvidia.github.io/GenerativeAIExamples/0.5.0/multi-turn.html)
