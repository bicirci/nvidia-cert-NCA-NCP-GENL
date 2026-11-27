---
id: nca-genl-study-guide-zh
title: NVIDIA NCA-GENL 官方中文学习指南（大文件 >1MB 已上传 Google Drive）
tier: P1
category: official-blueprint-associate
domains: [D01, D02, D03, D06, D10]
source_url: https://images.nvidia.cn/aem-dam/zh_cn/Solutions/training/certification/8-dli-china-certification-exam-study-guide-genl-a4-web-zhCN-3802950-R2.pdf
official_page_en: https://www.nvidia.com/en-us/learn/certification/generative-ai-llm-associate/
official_page_zh: https://www.nvidia.cn/training/certification/generative-ai-llm-associate/
gdrive_url: https://drive.google.com/file/d/1H4Me8eglLp9Vn1lQ3fArsK0F_biPv9E_/view
gdrive_folder_url: https://drive.google.com/drive/folders/12eoC0jaSqFAtIVWvFnRjmxOO2QDH0Lyc
file_size: "1.9 MB (> 1MB，原件仅存 Google Drive，不入 Git 仓库)"
verified_at: 2026-11-27
tags: [nca-genl, associate, study-guide, gdrive, large-file, baseline]
---

# NVIDIA-Certified Associate: Generative AI LLMs (NCA-GENL) 官方中文学习指南

> **大文件存储说明**：原始 PDF 文件大小为 **1.9 MB（超过 1 MB 阈值）**，已按仓库规范上传至 Google Drive，仓库中仅保留本 Markdown 索引与内容转化版。
> - **Google Drive 原件链接**：[nca-genl-study-guide-zhCN.pdf](https://drive.google.com/file/d/1H4Me8eglLp9Vn1lQ3fArsK0F_biPv9E_/view)
> - **Google Drive 资料库目录**：[NVIDIA-NCP-GENL-Study-Materials](https://drive.google.com/drive/folders/12eoC0jaSqFAtIVWvFnRjmxOO2QDH0Lyc)
> - **NVIDIA 原始 PDF 链接**：[8-dli-china-certification-exam-study-guide-genl-a4-web-zhCN-3802950-R2.pdf](https://images.nvidia.cn/aem-dam/zh_cn/Solutions/training/certification/8-dli-china-certification-exam-study-guide-genl-a4-web-zhCN-3802950-R2.pdf)
> - **英文官网考纲页**：[NCA-GENL Official Page (EN)](https://www.nvidia.com/en-us/learn/certification/generative-ai-llm-associate/)

---

## 一、定位与用途（面向 NCP-GENL 备考者）

NCA-GENL 为 Associate（初级）认证，侧重**传统机器学习基础、数据分析可视化、实验设计、Python 软件开发与可信 AI 基础**。在备考 NCP-GENL 时，本指南主要用于：
1. **第 1 周补基线**：快速查漏补缺基础 ML/DL 概念（交叉验证、激活函数、反向传播、A/B 测试、RAPIDS cuDF/cuML 基础）。
2. **若计划先考 NCA 或双证联考**：核对 NCA 独有权重模块。

> [!WARNING]
> 中文 PDF 的“实验”章节条目存在官方排版复制错误（沿用了“数据分析”的 2.1–2.5 条目文本），备考 NCA 实验模块时请以 [NCA-GENL 英文官网](https://www.nvidia.com/en-us/learn/certification/generative-ai-llm-associate/) 为准。

---

## 二、NCA-GENL 5 大考试领域与权重

| 领域（中文） | 权重 | 核心考点摘要 |
| :--- | :---: | :--- |
| **1. 核心机器学习和 AI 知识** | **30%** | RAG/聊天机器人/摘要器构建、文本嵌入与向量库、特征工程/模型比较/交叉验证、spaCy/NumPy/Keras、Prompt Engineering、研究论文阅读 |
| **2. 软件开发** | **24%** | 协助部署与评估可扩展性/性能/可靠性、RAG 用例实现、Python NLP 包与向量数据库、系统软硬件组件选型、实验与数据流监控 |
| **3. 实验** | **22%** | 实验执行与解释、模型评估（GLUE、BLEU、RAGAS）、A/B 测试、交叉验证、RLHF 人工标注、幻觉识别 |
| **4. 数据分析** | **14%** | 数据挖掘与可视化、统计指标（损失函数、解释方差比例）、RAPIDS（cuDF/cuML）、词干提取与词形还原 |
| **5. 值得信赖的人工智能** | **10%** | 偏见与公平性、数据隐私、AI 安全与合规基础 |

---

## 三、指南中的高价值推荐阅读（对 NCP 亦有基础帮助）

- [Attention Is All You Need](https://arxiv.org/abs/1706.03762)
- [LoRA: Low-Rank Adaptation of Large Language Models](https://arxiv.org/abs/2106.09685)
- [Mastering LLM Techniques: Inference Optimization](https://developer.nvidia.com/blog/mastering-llm-techniques-inference-optimization/)
- [Mastering LLM Techniques: Customization](https://developer.nvidia.com/blog/mastering-llm-techniques-customization/)
- [RAPIDS & cuML Documentation](https://docs.rapids.ai/api/cuml/stable/)
- [Hallucinations in Large Language Models (arXiv:2311.05232)](https://arxiv.org/pdf/2311.05232)
- [Evaluating RAG Applications with RAGAS](https://towardsdatascience.com/evaluating-rag-applications-with-ragas-81d67b0ee31a)
- [NCCL: Accelerated Multi-GPU Collective Communications](https://developer.nvidia.com/nccl)
