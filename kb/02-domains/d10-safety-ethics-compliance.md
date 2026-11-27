---
id: d10-safety-ethics-compliance
domain_code: D10
title: Domain 10 — Safety, Ethics, and Compliance（安全、道德与合规）
exam_weight: 5%
tier: P0
category: domain-card
domains: [D10]
verified_at: 2026-11-27
tags: [safety, ethics, compliance, nemo-guardrails, colang, jailbreak, pii, bias, fairness, responsible-ai, hallucination]
---

# Domain 10: Safety, Ethics, and Compliance（考试权重 5%）

> **官方定位**：Practicing responsible AI practices throughout the LLM lifecycle. Includes auditing for bias and fairness, implementing guardrails, configuring monitoring for ethical compliance, and applying bias detection and mitigation strategies to ensure responsible deployment and use of LLMs.
>
> **实考提醒**：虽然权重仅 5%（约 3–4 题），但在日本实考复盘中该领域得分率极低（37%），属于**极易因忽视而失分、但花半天就能稳拿满分**的高性价比模块！

## 一、官方考点（Objectives 10.1 – 10.5）

- **10.1** Apply responsible AI practices to model deployment.（在模型部署中落实负责任 AI 实践）
- **10.2** Audit LLMs for bias and fairness.（审计 LLM 的偏见与公平性）
- **10.3** Configure monitoring systems for production LLMs.（配置生产环境 LLM 监控系统）
- **10.4** Implement bias detection and mitigation strategies.（实施偏见检测与缓解策略）
- **10.5** Implement guardrails to restrict undesired LLM responses.（实施护栏限制不当 LLM 输出）

---

## 二、高频核心知识速查

### 1. NVIDIA NeMo Guardrails 核心架构（Objective 10.5 — 核心必考！）
NeMo Guardrails 是 NVIDIA 开源的可编程对话护栏框架（使用 **Colang** 语言 + YAML 配置），支持五类护栏：
1. **Input Rails（输入护栏）**：在请求进入主 LLM 前拦截越狱（Jailbreak）、Prompt Injection、敏感/违规话题、PII 泄露。
2. **Dialog Rails（对话流护栏）**：约束对话只能停留在允许的业务主题（Topical Rails）并按预定义流程执行。
3. **Retrieval Rails（检索护栏）**：在 RAG 检索阶段过滤不相关或含敏感/有毒内容的文档块。
4. **Execution Rails（工具执行护栏）**：在 Agent 调用外部工具/API 前校验权限、参数与安全性。
5. **Output Rails（输出护栏）**：在返回给用户前检查事实一致性（Fact-Checking / Hallucination）、内容安全（Content Safety）与品牌合规。

### 2. 三种典型越狱检测（Jailbreak Detection）实现原理
1. **基于困惑度（Perplexity）的异常检测**：对抗性越狱后缀通常语法怪诞、困惑度显著高于正常文本（配置 `length_per_perplexity_threshold`）。
2. **专用分类器模型检测**：调用 **NVIDIA NemoGuard JailbreakDetect NIM** / Content Safety NIM，对用户输入输出明确的二分类判定（低延迟、高精度）。
3. **LLM 自我检查（Self-Check Input/Output）**：通过安全元提示（Meta-prompt）让对话模型或裁判模型按安全策略（如暴力、仇恨、PII、自残等分类）审查输入/输出。

### 3. 偏见审计、公平性与合规实践（Objectives 10.1 – 10.4）
- **全生命周期治理**：
  - 数据阶段：使用 **NeMo Curator** 过滤有毒语料与 PII 脱敏、平衡人口统计学分布。
  - 评估阶段：在公平性与幻觉基准（如 TruthfulQA、BBQ、RealToxicityPrompts）上审计，开展 **Red Teaming（红队对抗测试）**。
  - 部署阶段：编写 **Model Card**（披露训练数据来源、适用边界、已知局限与偏见）、记录审计日志（Audit Trail）、建立人工升级通道（Human-in-the-Loop Escalation）。
- **护栏性能权衡**：衡量护栏不仅要看**策略合规率（Policy Compliance / Recall / False Positive Rate）**，还要监控引入的**额外延迟（Latency Overhead）与 Token 成本**。

---

## 三、官方推荐课程与阅读资料（P0 权威）

### 推荐 DLI 课程
- [Building RAG Agents With LLMs](https://www.nvidia.com/en-eu/training/instructor-led-workshops/building-rag-agents-with-llms/)
- [Building LLM Applications With Prompt Engineering](https://learn.nvidia.com/courses/course-detail?course_id=course-v1:DLI+C-FX-11+V1)
- [Deploying RAG Pipelines in Production at Scale](https://learn.nvidia.com/courses/course-detail?course_id=course-v1%3ADLI+X-FX-46+V1)

### 官方 Suggested Readings & 技术文档
- [NVIDIA NeMo Guardrails Developer Guide](https://docs.nvidia.com/nemo/guardrails/about-nemo-guardrails-library/overview)
- [Measuring the Effectiveness and Performance of AI Guardrails in Generative AI Applications | NVIDIA Blog](https://developer.nvidia.com/blog/measuring-the-effectiveness-and-performance-of-ai-guardrails-in-generative-ai-applications/)
- [Build an Enterprise RAG Pipeline Blueprint | build.nvidia.com](https://build.nvidia.com/nvidia/build-an-enterprise-rag-pipeline)
- [RAG 101: Demystifying Retrieval-Augmented Generation Pipelines | NVIDIA Blog](https://developer.nvidia.com/blog/rag-101-demystifying-retrieval-augmented-generation-pipelines/)
- [Full-Stack Observability for NVIDIA Blackwell and NIM-Based AI | Dynatrace](https://www.dynatrace.com/news/blog/full-stack-observability-for-nvidia-blackwell-and-nim-based-ai/)
- [Observability Tool | NVIDIA Generative AI Examples 0.5.0](https://nvidia.github.io/GenerativeAIExamples/0.5.0/observability.html)
- [NVIDIA-AI-Blueprints/RAG | GitHub](https://github.com/NVIDIA-AI-Blueprints/rag)
