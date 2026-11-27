---
id: ncp-genl-official-study-guide
title: NVIDIA NCP-GENL 官方考试大纲与学习指南（EN/ZH 双语完整转化版）
tier: P0
category: official-blueprint
domains: [D01, D02, D03, D04, D05, D06, D07, D08, D09, D10]
exam_weight: 100%
source_url: https://dam-cdn.nvd.orangelogic.com/AssetLink/a38r3688v26wf6u414c64805b8i6awa3.pdf
source_url_zh: https://images.nvidia.cn/aem-dam/zh_cn/Solutions/training/certification/nvt-certification-study-guide-gen-ai-llm-professional-certification-zhCN-4581460.pdf
official_page_en: https://www.nvidia.com/en-us/learn/certification/generative-ai-llm-professional/
official_page_zh: https://www.nvidia.cn/training/certification/generative-ai-llm-professional/
local_pdf_en: kb/01-official-blueprint/pdfs/ncp-genl-study-guide-en.pdf
local_pdf_zh: kb/01-official-blueprint/pdfs/ncp-genl-study-guide-zhCN.pdf
file_size: "EN 352 KB / ZH 738 KB (均 <= 1MB)"
verified_at: 2026-11-27
tags: [official, blueprint, study-guide, ncp-genl, weights, objectives, dli]
---

# NVIDIA-Certified Professional: Generative AI LLMs (NCP-GENL) 官方学习指南

> **文档版本**：EN `4281050. SEP25`（352 KB）/ ZH-CN `4581460`（738 KB）。两个 PDF 均小于 1MB，原件保存于 `kb/01-official-blueprint/pdfs/`，本文件为完整结构化 Markdown 转化版，便于 Antigravity 精确检索与引用。

---

## 一、考试基本信息（以 NVIDIA 官网为准）

| 项目 | 官方规格 |
| :--- | :--- |
| **认证全称** | NVIDIA-Certified Professional: Generative AI LLMs (NCP-GENL) |
| **级别** | Professional（中级/专业级） |
| **题量与时长** | 60–70 道题，120 分钟 |
| **考试形式** | 在线远程监考（Certiverse 平台）；中国区亦可关注 NVIDIA DLI 线下考点场次 |
| **考试语言** | 英文（中国区可选中英文对照，但实考反馈强烈建议直接阅读英文题干） |
| **官方定价** | **$200 USD**（中国区约 ¥1,580 RMB，报名时请以 [中国官网](https://www.nvidia.cn/training/certification/generative-ai-llm-professional/) 最新价格为准） |
| **有效期** | 2 年（到期需重考续证） |
| **前置建议** | 2–3 年 LLM 方向 AI/ML 实战经验；熟悉 Transformer、Prompt Engineering、分布式并行、PEFT、RAG、幻觉缓解、评估指标、性能剖析、Python/Docker/K8s 及 NVIDIA 生态（NGC、DGX、NeMo、TensorRT-LLM、Triton、NIM） |

---

## 二、官方 10 大考试领域与权重（Exam Blueprint）

| 编号 | 领域（English） | 领域（中文） | 官方权重 | 对应知识卡 |
| :--- | :--- | :--- | :---: | :--- |
| **D01** | LLM Architecture | LLM 模型架构 | **6%** | [`d01-llm-architecture.md`](../02-domains/d01-llm-architecture.md) |
| **D02** | Prompt Engineering | 提示工程 | **13%** | [`d02-prompt-engineering.md`](../02-domains/d02-prompt-engineering.md) |
| **D03** | Data Preparation | 数据准备 | **9%** | [`d03-data-preparation.md`](../02-domains/d03-data-preparation.md) |
| **D04** | **Model Optimization** | **模型优化** | **17%** | [`d04-model-optimization.md`](../02-domains/d04-model-optimization.md) |
| **D05** | **Fine-Tuning** | **微调** | **13%** | [`d05-fine-tuning.md`](../02-domains/d05-fine-tuning.md) |
| **D06** | Evaluation | 评估 | **7%** | [`d06-evaluation.md`](../02-domains/d06-evaluation.md) |
| **D07** | **GPU Acceleration and Optimization** | **GPU 加速和优化** | **14%** | [`d07-gpu-acceleration-optimization.md`](../02-domains/d07-gpu-acceleration-optimization.md) |
| **D08** | Model Deployment | 模型部署 | **9%** | [`d08-model-deployment.md`](../02-domains/d08-model-deployment.md) |
| **D09** | Production Monitoring and Reliability | 生产监测和可靠性 | **7%** | [`d09-production-monitoring-reliability.md`](../02-domains/d09-production-monitoring-reliability.md) |
| **D10** | Safety, Ethics, and Compliance | 安全、道德与合规 | **5%** | [`d10-safety-ethics-compliance.md`](../02-domains/d10-safety-ethics-compliance.md) |
| **合计** | **10 Domains / 42 Objectives** | — | **100%** | Top 4 领域合计占 **57%**（D04 17% + D07 14% + D02 13% + D05 13%） |

> [!NOTE]
> 官方英文网页的 Exam Blueprint 表格中曾出现复制粘贴错行（如把 OpenUSD 描述误放进 Fine-Tuning 栏），**请一律以官方 Study Guide PDF（本文件）的 42 条考点为准**。

---

## 三、官方 42 条考点清单（Objectives 1.1 – 10.5）

### D01. LLM Architecture（6%）
- **1.1** Analyze encoder-decoder structures and their applications.（分析编码器-解码器结构及其应用）
- **1.2** Describe transformer architectures including self-attention mechanisms.（描述 Transformer 架构及自注意力机制）
- **1.3** Develop code to extract embeddings from both encoder and decoder models.（编写代码从编码器/解码器模型提取嵌入向量）
- **1.4** Implement advanced sampling techniques for text generation.（实现用于文本生成的高级采样技术）
- **1.5** Understand output sampling techniques used in decoder-based language models.（理解解码器语言模型的输出采样技术）
- **1.6** Understand the concept of embeddings.（理解嵌入概念）

### D02. Prompt Engineering（13%）
- **2.1** Engineer effective prompts and templates, including chain-of-thought and prompt learning for small datasets or specialized domains.（设计高效提示词与模板，含 CoT 及小数据集/专有领域 Prompt Learning）
- **2.2** Employ zero-shot, one-shot, and few-shot techniques to expand model adaptability.（采用 zero/one/few-shot 扩展模型适应性）
- **2.3** Train decoder-based LLMs with causal language modeling as needed.（按需使用因果语言建模 CLM 训练解码器 LLM）
- **2.4** Design specialized LLM-wrapping modules with built-in validation and constrained decoding for improved consistency, reduced hallucinations, and better user experience.（设计带验证与受限解码的 LLM 封装模块以提升一致性、降低幻觉）

### D03. Data Preparation（9%）
- **3.1** Clean and curate data (handle missing, normalize, scale), and analyze class imbalances and feature distributions.（清洗整理数据、分析类别不平衡与特征分布）
- **3.2** Organize datasets, ensure correct formats, and prepare data for modeling.（组织数据集并确保建模格式正确）
- **3.3** Select and train tokenizers and optimize tokenization strategies and vocabulary size (BPE and WordPiece) to fit tasks and resources.（选择与训练分词器，优化 BPE/WordPiece 策略与词表大小）

### D04. Model Optimization（17%）
- **4.1** Apply pruning, sparsity, and weight/activation quantization to reduce memory footprint and optimize model inference for hardware acceleration.（应用剪枝、稀疏化与权重/激活量化降低显存并加速推理）
- **4.2** Choose and implement quantization strategies (post-training, quantization-aware, activation quantization) tailored for hardware and tasks (e.g., NVIDIA A100/H100 Tensor Core GPUs, FP16, INT8), and measure any accuracy trade-offs.（针对 A100/H100 选择并实施 PTQ/QAT/激活量化策略并评估精度权衡）
- **4.3** Implement knowledge distillation to create smaller, efficient models based on larger pretrained ones.（实施知识蒸馏构建更小更高效模型）
- **4.4** Conduct systematic hyperparameter tuning and distributed parameter search, including learning rate schedules and batch size adjustments.（系统化超参调优与分布式参数搜索，含学习率调度与 batch size 调整）
- **4.5** Use advanced sampling (beam search, temperature scaling) and systematic ablation studies to evaluate model optimization impact.（使用高级采样与系统化消融实验评估优化效果）
- **4.6** Select and apply optimization methods (NVIDIA TensorRT, sliding-window/streaming attention, key-value caching) based on architecture, task, and available resources.（按架构与资源选择 TensorRT、滑动窗口注意力、KV Cache 等优化）
- **4.7** Train encoder-based foundation LLMs with masked language modeling (MLM) and/or next sentence prediction, and understand quantization, distillation, and model pruning concepts.（使用 MLM/NSP 训练编码器基础模型，并理解量化、蒸馏与剪枝）

### D05. Fine-Tuning（13%）
- **5.1** Align models with intent via supervised fine-tuning or reinforcement learning from human feedback, including methods like direct preference optimization (DPO) or group relative policy optimization (GRPO).（通过 SFT、RLHF、DPO、GRPO 实现模型对齐）
- **5.2** Apply contrastive loss for embeddings and use parameter-efficient techniques (LoRA, adapters, P-tuning).（对嵌入应用对比损失，并使用 LoRA/Adapters/P-tuning 等 PEFT 技术）
- **5.3** Implement early stopping to prevent overfitting and select performance metrics for all phases.（实施早停防过拟合，并为各阶段选择性能指标）
- **5.4** Mitigate hallucinations, assess fine-tuning impact, and perform parameter-efficient updates for LLMs.（缓解幻觉、评估微调影响并执行参数高效更新）

### D06. Evaluation（7%）
- **6.1** Analyze benchmark results, conduct human-in-the-loop and LLM-as-a-judge evaluations, and assess model quality using key metrics (BLEU, ROUGE, Perplexity).（分析基准结果、开展人工评审与 LLM-as-a-Judge 评估，掌握 BLEU/ROUGE/Perplexity）
- **6.2** Diagnose LLM failure modes and perform systematic error analysis to identify common behavioral and output patterns.（诊断 LLM 失败模式并执行系统化错误分析）
- **6.3** Benchmark and compare LLM deployments across various platforms (on-prem DGX, cloud GPUs) using standardized evaluation metrics.（在本地 DGX 与云端 GPU 等平台间进行标准化基准对比）
- **6.4** Design and implement comprehensive evaluation frameworks integrating all the above practices for robust and scalable model assessment.（设计并实现可扩展的综合评估框架）

### D07. GPU Acceleration and Optimization（14%）
- **7.1** Configure multi-GPU and distributed training setups (DDP, FSDP, model, pipeline, tensor, data, sequence, and expert parallelism).（配置多 GPU 与分布式训练：DDP、FSDP、模型/流水线/张量/数据/序列/专家并行）
- **7.2** Apply Tensor Core and mixed-precision optimizations and batch/memory management for efficient throughput.（应用 Tensor Core、混合精度与批处理/显存管理提升吞吐）
- **7.3** Distribute and optimize self-attention head general matrix multiplication (GEMM) operations and implement gradient accumulation for large models or limited GPU memory.（优化自注意力头 GEMM 分布与计算，在显存受限时实施梯度累积）
- **7.4** Identify and address bottlenecks using CUDA profiling and troubleshoot memory and kernel efficiency issues.（使用 CUDA 剖析工具识别瓶颈并排查显存与内核效率问题）

### D08. Model Deployment（9%）
- **8.1** Analyze computational tradeoffs for model types (encoder, decoder, encoder-decoder) and optimize for memory and latency.（分析不同架构计算权衡并针对显存与延迟优化）
- **8.2** Build containerized inference pipelines, use dynamic batching, and deploy with NVIDIA Dynamo-Triton.（构建容器化推理管道，使用动态批处理并通过 NVIDIA Dynamo-Triton 部署）
- **8.3** Configure and manage serving (Kubernetes, ensemble workflows), implement live monitoring, and run models in Docker.（配置管理 K8s、Ensemble 工作流、实时监控与 Docker 运行）

### D09. Production Monitoring and Reliability（7%）
- **9.1** Define monitoring dashboards and reliability metrics.（定义监控仪表盘与可靠性指标）
- **9.2** Track logs, errors, and anomalies for root-cause diagnosis.（追踪日志、错误与异常以进行根因定位）
- **9.3** Continuously benchmark deployed agents against prior versions.（持续将线上 Agent/模型与历史版本基准对比）
- **9.4** Implement automated tuning, retraining, and versioning in production.（实现生产环境的自动调优、重训练与版本管理）
- **9.5** Ensure continuous uptime, transparency, and trust in live deployments.（保障线上部署的持续可用性、透明度与可信度）

### D10. Safety, Ethics, and Compliance（5%）
- **10.1** Apply responsible AI practices to model deployment.（在模型部署中落实负责任 AI 实践）
- **10.2** Audit LLMs for bias and fairness.（审计 LLM 的偏见与公平性）
- **10.3** Configure monitoring systems for production LLMs.（配置生产环境 LLM 监控系统）
- **10.4** Implement bias detection and mitigation strategies.（实施偏见检测与缓解策略）
- **10.5** Implement guardrails to restrict undesired LLM responses.（实施护栏限制不当 LLM 输出）

---

## 四、官方推荐 DLI 课程汇总

| 课程名称 | 形式 | 时长/参考价 | 覆盖核心领域 | 官方入口 |
| :--- | :--- | :--- | :--- | :--- |
| **Building RAG Agents With LLMs** | Self-Paced / Workshop | 8h / $90 | D02, D08, D10 | [NVIDIA DLI](https://www.nvidia.com/en-eu/training/instructor-led-workshops/building-rag-agents-with-llms/) |
| **Adding New Knowledge to LLMs** | Instructor-Led | 8h / $500 | D03, D04, D05 | [DLI+C-FX-26](https://learn.nvidia.com/courses/course-detail?course_id=course-v1:DLI+C-FX-26+V1) |
| **Model Parallelism: Building and Deploying Large Neural Networks** | Instructor-Led | 8h / $500 | D04, D07 | [NVIDIA DLI](https://www.nvidia.com/en-eu/training/instructor-led-workshops/model-parallelism-build-deploy-large-neural-networks/) |
| **Deploying RAG Pipelines for Production at Scale** | Self-Paced / Workshop | 8h / $500 | D04, D06, D08, D09, D10 | [DLI+C-FX-18](https://learn.nvidia.com/courses/course-detail?course_id=course-v1:DLI+C-FX-18+V1) |
| **Optimizing CUDA ML Codes With NVIDIA Nsight's Profiling Tools** | Self-Paced | 4h / $30 | D07 | [DLI+S-AC-03](https://learn.nvidia.com/courses/course-detail?course_id=course-v1:DLI+S-AC-03+V2) |
| **Building Transformer-Based NLP Applications** | Instructor-Led | 8h | D01, D03, D04 | [DLI+C-FX-03](https://learn.nvidia.com/courses/course-detail?course_id=course-v1:DLI+C-FX-03+V3) |
| **Building LLM Applications With Prompt Engineering** | Self-Paced / Workshop | 8h | D02, D10 | [DLI+S-FX-12](https://learn.nvidia.com/courses/course-detail?course_id=course-v1:DLI+S-FX-12+V2) |
| **Rapid Application Development With LLMs** | Self-Paced | 8h | D01 | [DLI+S-FX-26](https://learn.nvidia.com/courses/course-detail?course_id=course-v1:DLI+S-FX-26+V1) |
| **中国区生成式 AI 认证学习路径汇总** | 中文导航页 | 免费查看 | 全领域 | [NVIDIA CN Learning Path](https://www.nvidia.cn/training/certification/generative-ai-llm-learning-path/) |

> 提示：官方每个 Domain 的完整 Suggested Readings 链接已分别拆解并收录于 `kb/02-domains/d01-*.md` 至 `d10-*.md` 中。
