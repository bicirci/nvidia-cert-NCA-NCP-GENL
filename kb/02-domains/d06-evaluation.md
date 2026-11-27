---
id: d06-evaluation
domain_code: D06
title: Domain 6 — Evaluation（评估）
exam_weight: 7%
tier: P0
category: domain-card
domains: [D06]
verified_at: 2026-11-27
tags: [evaluation, bleu, rouge, meteor, perplexity, llm-as-a-judge, ragas, nemo-evaluator, error-analysis, benchmarks]
---

# Domain 6: Evaluation（考试权重 7%）

> **官方定位**：Assessing LLMs via quantitative and qualitative metrics, framework design, benchmarking, error analysis, and scalable evaluation.

## 一、官方考点（Objectives 6.1 – 6.4）

- **6.1** Analyze benchmark results, conduct human-in-the-loop and LLM-as-a-judge evaluations, and assess model quality using key metrics (BLEU, ROUGE, Perplexity).（分析基准结果、开展人工评审与 LLM-as-a-Judge 评估，掌握 BLEU/ROUGE/Perplexity 等核心指标）
- **6.2** Diagnose LLM failure modes and perform systematic error analysis to identify common behavioral and output patterns.（诊断 LLM 失败模式并执行系统化错误分析）
- **6.3** Benchmark and compare LLM deployments across various platforms (on-prem DGX, cloud GPUs) using standardized evaluation metrics.（在本地 DGX 与云端 GPU 等平台间进行标准化基准对比）
- **6.4** Design and implement comprehensive evaluation frameworks integrating all the above practices for robust and scalable model assessment.（设计并实现可扩展的综合评估框架）

---

## 二、高频核心知识速查

### 1. 定量评估指标对比（Objective 6.1 — 常考区分！）
| 指标 | 计算焦点 | 典型任务 | 局限性 |
| :--- | :--- | :--- | :--- |
| **Perplexity (PPL)** | $\exp(\text{Cross-Entropy Loss})$，衡量语言模型预测不确定性（越低越好） | 预训练/领域续训/量化前后退化对比 | 依赖词表；不同 tokenizer 间不可直接横向比较；与人类指令偏好相关性弱 |
| **BLEU** | 侧重 **Precision（精确率）** 的 n-gram 重叠 + 简短惩罚（Brevity Penalty） | 机器翻译 | 忽略同义词与语义等价，不适合开放生成 |
| **ROUGE (ROUGE-1/2/L)** | 侧重 **Recall（召回率）** 与 F1 的 n-gram / 最长公共子序列重叠 | 文本摘要 | 仅看字面词面重叠，无法衡量事实一致性 |
| **METEOR** | 加权 F 值（Precision:Recall = 1:9，即 $F = \frac{10 P R}{R + 9 P}$）× $(1 - \text{碎片惩罚})$，支持词干与同义词 | 翻译/生成 | 比 BLEU 更贴近人类判断，但仍弱于语义模型 |
| **BERTScore** | 基于预训练编码器 token 嵌入的余弦相似度 | 改写/生成语义评估 | 计算成本高于 n-gram |
| **LLM-as-a-Judge** | 用强模型依据 Rubric 打分或 Pairwise 比较（Win Rate） | 开放对话、Agent、RAG 端到端质量 | 需防范位置偏见（Position Bias）、长度偏见（Verbosity Bias）与自我偏好 |

### 2. RAG 评估与 NVIDIA 生态工具
- **Ragas + NVIDIA Metrics**：
  - 检索侧：Context Precision（上下文精确度）、Context Recall（上下文召回率）、Context Relevance。
  - 生成侧：Answer Groundedness / Faithfulness（忠实度，是否基于检索上下文、无幻觉）、Answer Relevance（回答相关性）。
  - **NVIDIA Ragas Metrics 特点**：侧重直接输出数值化指标（如 AnswerAccuracy、ContextRelevance、ResponseGroundedness），适合大规模自动化评测流水线。
- **NVIDIA NeMo Evaluator**：NVIDIA 官方微服务化 LLM 评估框架，支持学术基准（MMLU、GSM8K、HumanEval、MT-Bench、TruthfulQA）、自定义数据集与 LLM-as-a-Judge 规模化评测。

### 3. 系统化错误分析流程（Objective 6.2）
1. **人工抽检真实交互轨迹（Traces）**（冷启动可用合成数据），在编写自动化评估前先看真实数据。
2. **开放编码（Open Coding）**：领域专家逐条记录 LLM 在何处、为何出错。
3. **轴向编码（Axial Coding / Taxonomy）**：归纳为可管理的高频错误类别（如检索漏召回、工具调用参数错、格式违规、幻觉）。
4. **数据驱动的自动化评估**：针对高频痛点编写精准的回归测试与评测集，持续追踪迭代。

### 4. 跨平台部署性能基准指标（Objective 6.3）
- **TTFT（Time To First Token）**：首 token 延迟（交互体验核心，受 Prefill 与排队延迟影响）。
- **ITL / TPOT（Inter-Token Latency / Time Per Output Token）**：生成阶段每 token 延迟（受显存带宽与 Decode batch size 影响）。
- **Throughput（Tokens/sec, Requests/sec）**、**P95/P99 End-to-End Latency**、**GPU 利用率与成本效益（Tokens/sec/GPU）**。

---

## 三、官方推荐课程与阅读资料（P0 权威）

### 推荐 DLI 课程
- [Deploying RAG Pipelines in Production at Scale](https://learn.nvidia.com/courses/course-detail?course_id=course-v1:DLI+C-FX-18+V1)

### 官方 Suggested Readings
- [NVIDIA Metrics | Ragas](https://docs.ragas.io/en/stable/concepts/metrics/available_metrics/nvidia_metrics/)
- [Integrations | Ragas](https://docs.ragas.io/en/stable/howtos/integrations/)
- [Evaluating Medical RAG With NVIDIA AI Endpoints and Ragas | NVIDIA Technical Blog](https://developer.nvidia.com/blog/evaluating-medical-rag-with-nvidia-ai-endpoints-and-ragas/)
- [NeMo Evaluator | NVIDIA Developer](https://developer.nvidia.com/nemo-evaluator)
- [NVIDIA-AI-Blueprints/RAG | GitHub](https://github.com/NVIDIA-AI-Blueprints/rag)
- [Retrieval-Augmented Generation (RAG) Pipeline | NVIDIA Morpheus Docs](https://docs.nvidia.com/morpheus/examples/llm/rag/README.html)
- [Performance Analysis Tools | NVIDIA Developer](https://developer.nvidia.com/performance-analysis-tools)
- [Troubleshoot NVIDIA NIM for LLMs](https://docs.nvidia.com/nim/large-language-models/latest/troubleshoot.html)
- [Deployment Best Practices — NVIDIA RTX vWS Sizing Guide](https://docs.nvidia.com/vgpu/sizing/virtual-workstation/latest/best-practices.html)
- [How the DGX H100 Accelerates AI Workloads | CUDO Compute](https://www.cudocompute.com/blog/how-the-dgx-h100-accelerates-ai-workloads)
- [Masked Language Model Scoring | arXiv:1910.14659](https://arxiv.org/abs/1910.14659)
- [Perplexity of Fixed-Length Models | Hugging Face](https://huggingface.co/docs/transformers/en/perplexity)
