---
id: d03-data-preparation
domain_code: D03
title: Domain 3 — Data Preparation（数据准备）
exam_weight: 9%
tier: P0
category: domain-card
domains: [D03]
verified_at: 2026-11-27
tags: [data-preparation, nemo-curator, rapids, cudf, cuml, tokenization, bpe, wordpiece, deduplication]
---

# Domain 3: Data Preparation（考试权重 9%）

> **官方定位**：Preparing data for pretraining, fine-tuning, or inference by cleaning, curating, analyzing, and organizing datasets, tokenization, and vocabulary management.

## 一、官方考点（Objectives 3.1 – 3.3）

- **3.1** Clean and curate data (handle missing, normalize, scale), and analyze class imbalances and feature distributions.（清洗与整理数据：处理缺失值、归一化、缩放，分析类别不平衡与特征分布）
- **3.2** Organize datasets, ensure correct formats, and prepare data for modeling.（组织数据集，确保格式正确并为建模做好准备）
- **3.3** Select and train tokenizers and optimize tokenization strategies and vocabulary size (BPE and WordPiece) to fit tasks and resources.（选择与训练分词器，优化 BPE/WordPiece 策略及词表大小以适配任务与资源）

---

## 二、高频核心知识速查

### 1. NVIDIA 数据处理核心工具栈（高频考点！）
- **NVIDIA NeMo Curator**：专为大规模 LLM 预训练/微调数据设计的 GPU 加速数据策展框架（基于 RAPIDS/Dask）：
  - 支持文本清洗、语言识别、启发式质量过滤、分类器过滤。
  - 支持 **Exact Deduplication（精确去重）** 与 **Fuzzy Deduplication（模糊去重，如 MinHash LSH）**、语义去重（Semantic Dedup）。
  - 支持 **PII（个人隐私信息）检测与脱敏**、合成数据生成（SDG）。
- **NVIDIA RAPIDS**：
  - **cuDF**：GPU 加速的 DataFrame 库（兼容 pandas API，`cudf.pandas` 零代码加速），用于大规模数据探索与预处理。
  - **cuML**：GPU 加速传统机器学习库（兼容 scikit-learn API），可用于加速时间序列预测（如 skforecast）与因果推断（DoubleML）。

### 2. 分词器与词表权衡（Objective 3.3）
| 分词算法 | 核心原理 | 典型模型 |
| :--- | :--- | :--- |
| **BPE (Byte-Pair Encoding)** | 自底向上迭代合并最高频相邻字符/字节对（Byte-level BPE 无 OOV） | GPT 系列、Llama、RoBERTa |
| **WordPiece** | 合并最大化语料似然增益（Likelihood）的子词对 | BERT、DistilBERT |
| **Unigram / SentencePiece** | 自顶向下从大词表剪枝，支持直接对原始文本（含空格）分词，适合多语言 | T5、XLNet、Llama (SP-BPE) |

- **词表大小（Vocabulary Size）权衡**：
  - **词表过大**：Embedding 层与 LM Head 矩阵参数量和显存暴增（$V \times d_{\text{model}}$），softmax 计算变慢，低频词训练不充分。
  - **词表过小**：同一句话切分的 token 序列更长，导致自注意力 $O(n^2)$ 计算量飙升、上下文窗口有效信息减少、推理变慢。
  - **领域适配**：垂直领域（医疗/代码/多语言）若出现大量碎片化切分（fertility 高），应扩展/重训练 tokenizer。

### 3. 数据质量检查清单
- 去除精确与模糊重复样本（防止模型记忆与评估集数据泄露）。
- 过滤低质量、乱码、过短/过长样本与 PII 敏感信息。
- 检查类别不平衡（重采样、加权损失或合成数据）并严格划分 Train / Val / Test。
- 确保格式对齐（如 JSONL、Prompt-Completion、ChatML/ShareGPT 格式及正确 EOS token）。

---

## 三、官方推荐课程与阅读资料（P0 权威）

### 推荐 DLI 课程
- [Adding New Knowledge to LLMs](https://learn.nvidia.com/courses/course-detail?course_id=course-v1:DLI+C-FX-26+V1)
- [Building Transformer-Based NLP Applications](https://learn.nvidia.com/courses/course-detail?course_id=course-v1:DLI+C-FX-03+V3)

### 官方 Suggested Readings
- [NVIDIA/GenerativeAIExamples | GitHub](https://github.com/NVIDIA/GenerativeAIExamples)
- [NVIDIA AI Workbench Example Projects](https://docs.nvidia.com/ai-workbench/user-guide/latest/quickstart/example-projects.html)
- [Tokenizers | NVIDIA NeMo Framework User Guide](https://docs.nvidia.com/nemo-framework/user-guide/latest/nemo-2.0/migration/tokenizer.html)
- [NVIDIA/NeMo | GitHub](https://github.com/NVIDIA/NeMo)
- [Train Models Using a Distributed Training Workload | Run:ai Docs](https://run-ai-docs.nvidia.com/self-hosted/workloads-in-nvidia-run-ai/using-training/distributed-training/distributed-training-models)
- [Speed Up Data Exploration With NVIDIA RAPIDS cuDF | NVIDIA Technical Blog](https://developer.nvidia.com/blog/accelerated-data-analytics-speed-up-data-exploration-with-rapids-cudf/)
- [Accelerating Time-Series Forecasting With RAPIDS cuML | NVIDIA Technical Blog](https://developer.nvidia.com/blog/accelerating-time-series-forecasting-with-rapids-cuml/)
- [Model Fine-Tuning | NVIDIA NeMo Framework User Guide 24.07](https://docs.nvidia.com/nemo-framework/user-guide/24.07/llms/t5/finetuning.html)
- [NeMo Curator | NVIDIA Developer](https://developer.nvidia.com/nemo-curator)
- [Faster Causal Inference on Large Datasets With NVIDIA RAPIDS | NVIDIA Technical Blog](https://developer.nvidia.com/blog/faster-causal-inference-on-large-datasets-with-nvidia-rapids/)
- [Fine-Tuning (NeVA) | NVIDIA NeMo Framework User Guide 24.09](https://docs.nvidia.com/nemo-framework/user-guide/24.09/multimodalmodels/multimodallanguagemodel/neva/finetune.html)
