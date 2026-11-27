---
id: learning-curriculum
title: NCA-GENL + NCP-GENL 全链路学习路线图（按训练→微调→优化→推理→部署→运维逻辑编排）
tier: meta
category: curriculum
domains: [NCA, D01, D02, D03, D04, D05, D06, D07, D08, D09, D10]
verified_at: 2026-11-27
tags: [curriculum, roadmap, nca-genl, ncp-genl, lifecycle, study-plan]
---

# NCA-GENL + NCP-GENL 全链路学习主题规划（12 章）

本课程表按照**真实工业界 LLM 工程生命周期（基础 → 数据 → 架构与预训练 → 分布式加速 → 微调对齐 → 提示与 RAG → 压缩与推理优化 → 评估 → 部署 → 监控运维 → 安全合规）**编排：
- **第 1–2 章（NCA 基础篇）**：夯实 `NCA-GENL` 所需的机器学习、数据分析、实验设计与 LLM 应用开发基线。
- **第 3–12 章（NCP 专业篇）**：完整覆盖 `NCP-GENL` 官方 10 大 Domain、42 条考点（1.1–10.5），每章标注**官方权重、对应知识卡、3Blue1Brown 图解主题与微实验建议**。

---

## 第一阶段：NCA-GENL 基础夯实篇（第 1–2 章）

### [ ] 第 1 章：机器学习、深度学习与数据科学基石（NCA 基础①）
- **对应考纲**：NCA 核心 ML 与 AI 知识（30%）、NCA 数据分析（14%）
- **核心学习主题**：
  1. 传统 ML 基石：特征工程、训练集/验证集/测试集划分、K-Fold 交叉验证、过拟合与正则化、统计评估指标（损失函数、$R^2$/解释方差比例、分类 F1/AUC）。
  2. 深度学习核心：前向传播、激活函数（ReLU/GELU/SiLU/Softmax）、反向传播（Backpropagation）与梯度下降/Adam 优化器、迁移学习。
  3. 文本预处理与 GPU 数据分析入门：词干提取（Stemming）与词形还原（Lemmatization）、TF-IDF/BoW vs. 密集向量、Python NLP 工具（NumPy/spaCy）、**NVIDIA RAPIDS（cuDF/cuML）** 加速数据探索与可视化。
- **推荐图解/微实验**：梯度下降与反向传播链式法则图解；用本地 `uv` 环境跑 `scikit-learn` 交叉验证与特征对比。
- **资料来源**：[`nca-genl-study-guide-zh.md`](01-official-blueprint/nca-genl-study-guide-zh.md)

### [ ] 第 2 章：生成式 AI 应用、实验设计与可信 AI 入门（NCA 基础②）
- **对应考纲**：NCA 软件开发（24%）、NCA 实验（22%）、NCA 值得信赖的 AI（10%）
- **核心学习主题**：
  1. 生成式 AI 与基础模型全景：判别式 vs. 生成式、自回归语言模型直觉、Text Embeddings 与向量数据库（FAISS）检索原理。
  2. LLM 最小应用闭环：RAG（检索增强生成）、聊天机器人、摘要器的端到端数据流；Hugging Face `transformers` 与 `LangChain` 编排入门。
  3. 科学实验与评估思维：A/B 测试与统计显著性、控制变量法、GLUE 等基础基准、人工标注与 RLHF 概念、大模型幻觉（Hallucination）成因。
  4. 软件工程与可信 AI 基础：软硬件组件选型、实验/数据流水线监控、数据隐私（PII）、偏见与公平性基础概念。
- **推荐图解/微实验**：RAG 端到端数据流图解；用本地 `faiss-cpu` 跑一个 20 行向量检索微实验。
- **资料来源**：[`nca-genl-study-guide-zh.md`](01-official-blueprint/nca-genl-study-guide-zh.md) ｜ [`nca-vs-ncp-diff.md`](01-official-blueprint/nca-vs-ncp-diff.md)

---

## 第二阶段：NCP-GENL 训练与模型构建篇（第 3–6 章）

### [ ] 第 3 章：数据工程与分词器设计（训练起点）
- **对应考纲**：**D03 Data Preparation（9%）** — Objectives 3.1–3.3
- **核心学习主题**：
  1. 数据清洗、归一化、类别不平衡分析与数据集格式标准化（JSONL / ChatML / Pretraining corpus）。
  2. **NVIDIA NeMo Curator** 数据策展流水线：语言过滤、质量打分、精确去重（Exact Dedup）、模糊去重（MinHash LSH）、语义去重与 PII 脱敏。
  3. **NVIDIA RAPIDS（cuDF/cuML）** 在大规模数据探索、时间序列与因果推断中的加速作用。
  4. 分词器与词表管理：BPE、WordPiece、Unigram/SentencePiece 原理对比；**词表大小（Vocab Size）对 Embedding 显存、序列长度与推理速度的权衡**。
- **推荐 3Blue1Brown 图解**：BPE 合并动画 + 词表大小 vs. 序列长度/显存权衡交互滑块。
- **资料来源**：[`d03-data-preparation.md`](02-domains/d03-data-preparation.md)

### [ ] 第 4 章：Transformer 架构、嵌入提取与预训练目标
- **对应考纲**：**D01 LLM Architecture（6%）** — Objectives 1.1–1.3, 1.6；兼顾 D02 2.3（CLM）与 D04 4.7（MLM/NSP）
- **核心学习主题**：
  1. 三大架构对比与选型：Encoder-only（BERT）、Decoder-only（GPT/Llama/Nemotron）、Encoder-Decoder（T5/BART）。
  2. Transformer 核心机制：Scaled Dot-Product Self-Attention（为什么除以 $\sqrt{d_k}$、$O(n^2)$ 复杂度）、Multi-Head Attention、GQA/MQA、RoPE 旋转位置编码、Pre-Norm vs. Post-Norm、残差连接。
  3. 预训练范式：因果语言建模（CLM / Next-Token Prediction）vs. 掩码语言建模（MLM）与 NSP。
  4. 工程实操考点：如何分别从 **Encoder 模型**（`[CLS]` / Mean Pooling）与 **Decoder 模型**（Last valid token）中正确提取 Embeddings。
- **推荐 3Blue1Brown 图解**：Q/K/V 矩阵乘法与 $\sqrt{d_k}$ 缩放对 Softmax 梯度的动态影响交互图解。
- **资料来源**：[`d01-llm-architecture.md`](02-domains/d01-llm-architecture.md)

### [ ] 第 5 章：多 GPU 分布式训练与底层 GPU 加速 ★第二高权重
- **对应考纲**：**D07 GPU Acceleration and Optimization（14%）** — Objectives 7.1–7.4；兼顾 D04 4.4（分布式超参调优）
- **核心学习主题**：
  1. 显存账本与单卡优化：参数/梯度/优化器/激活显存拆解、混合精度（FP16+Loss Scaling vs. BF16 vs. TF32）、Tensor Core 矩阵维度对齐（8/16 倍数）、**Gradient Accumulation（梯度累积）**、**Activation Checkpointing（重计算）**。
  2. 六大分布式并行全景：**DDP**、**FSDP / ZeRO-1/2/3**、**Tensor Parallelism (TP，单机 NVLink)**、**Pipeline Parallelism (PP，跨节点 + 1F1B 降 Bubble)**、**Sequence/Context Parallelism (SP/CP)**、**Expert Parallelism (EP for MoE)** 及 3D 并行组合策略。
  3. 注意力头 GEMM 分布与超参缩放（Learning Rate Schedule、Global Batch Size 公式）。
  4. **CUDA 性能剖析与 APOD 方法论**：**Nsight Systems (`nsys`)** 系统时间线排障 vs. **Nsight Compute (`ncu`)** 单 Kernel Roofline（Compute-bound vs. Memory-bound）分析。
- **推荐 3Blue1Brown 图解**：8 卡 GPU 上 DP / FSDP / TP / PP / EP 权重与通信动画模拟器 + Pipeline Bubble 可视化。
- **资料来源**：[`d07-gpu-acceleration-optimization.md`](02-domains/d07-gpu-acceleration-optimization.md) ｜ [`nvidia-tech-stack-map.md`](03-nvidia-stack/nvidia-tech-stack-map.md)

### [ ] 第 6 章：模型微调、参数高效适配与人类偏好对齐
- **对应考纲**：**D05 Fine-Tuning（13%）** — Objectives 5.1–5.4
- **核心学习主题**：
  1. 定制化技术选型：Prompting vs. RAG vs. PEFT vs. Full Fine-Tuning vs. Continued Pretraining（何时选谁）。
  2. PEFT 深度对比：**LoRA**（$h = W_0 x + \frac{\alpha}{r} B A x$、`r`/`alpha`/`target_modules` 调优与过拟合陷阱、Multi-LoRA）、**QLoRA**（NF4 + Double Quantization + Paged Optimizers）、Adapters、P-Tuning / Prompt Tuning。
  3. 嵌入模型微调：**Contrastive Loss（对比损失 / InfoNCE）** 与 Hard Negatives。
  4. 对齐算法演进：**SFT → RLHF (PPO) → DPO（无 RM/RL）→ GRPO（无 Critic，适合推理模型）**。
  5. 防过拟合与防幻觉：Early Stopping、灾难性遗忘检测、微调前后回归评估。
- **推荐 3Blue1Brown 图解**：LoRA 低秩分解矩阵动画（调 `r` 看参数量与显存变化）+ PPO vs. DPO vs. GRPO 架构对比图。
- **资料来源**：[`d05-fine-tuning.md`](02-domains/d05-fine-tuning.md)

---

## 第三阶段：NCP-GENL 应用适配与推理优化篇（第 7–8 章）

### [ ] 第 7 章：提示工程、受限解码与 RAG 智能体
- **对应考纲**：**D02 Prompt Engineering（13%）** — Objectives 2.1, 2.2, 2.4；兼顾 D01 1.4–1.5（文本生成采样）
- **核心学习主题**：
  1. 高级提示策略：Zero-shot / One-shot / Few-shot 权衡、Chain-of-Thought (CoT)、Self-Consistency、Prompt Learning、**Test-Time Scaling（测试时计算扩展）**。
  2. 解码器输出采样控制：Greedy、Beam Search、Temperature、Top-$k$、Top-$p$ (Nucleus)、Repetition Penalty。
  3. **受限解码与 LLM 封装模块（高频！）**：JSON Schema / Grammar Constrained Decoding（logits masking）、输出校验与回退机制。
  4. 企业级 RAG 与多轮对话架构：分块、检索、重排、上下文接地（Grounding）与 NVIDIA GenerativeAIExamples / RAG Blueprint。
- **推荐 3Blue1Brown 图解**：`Temperature + Top-k + Top-p` 实时交互概率分布图 + Constrained Decoding 掩码过程。
- **资料来源**：[`d02-prompt-engineering.md`](02-domains/d02-prompt-engineering.md) ｜ [`d01-llm-architecture.md`](02-domains/d01-llm-architecture.md)

### [ ] 第 8 章：模型压缩与推理极致优化 ★全考最高权重
- **对应考纲**：**D04 Model Optimization（17%）** — Objectives 4.1–4.3, 4.5–4.6
- **核心学习主题**：
  1. **量化全栈（核心必考）**：PTQ（校准数据）vs. QAT（伪量化节点）；数据类型与算法对比：**FP8（H100 首选）**、**INT8 SmoothQuant (W8A8)**、**INT4 AWQ（保护显著激活通道）**、**INT4 GPTQ**、权重与激活量化精度/速度权衡。
  2. **剪枝与稀疏化**：非结构化 vs. **2:4 结构化稀疏**（Ampere/Hopper Tensor Core 2× 加速、NVIDIA ASP 剪枝后必须重训练）、结构化宽度/深度剪枝。
  3. **知识蒸馏（Knowledge Distillation）**：Teacher Soft Targets（带温度 $T$ 的 KL 散度）+ Student 训练（如 DistilBERT）。
  4. **NVIDIA TensorRT-LLM 推理加速核心**：算子融合（Kernel Fusion）、**Paged KV Cache & KV Cache 量化**、**In-Flight Batching（连续批处理）**、Sliding-Window/Streaming Attention、**Speculative Decoding（推测解码）**、CUDA Graphs、消融实验设计。
- **推荐 3Blue1Brown 图解**：FP16→INT8→INT4 量化阶梯与误差交互演示 + Static Batching vs. In-Flight Batching GPU 时间线动画 + Speculative Decoding 流程图。
- **资料来源**：[`d04-model-optimization.md`](02-domains/d04-model-optimization.md) ｜ [`nvidia-tech-stack-map.md`](03-nvidia-stack/nvidia-tech-stack-map.md)

---

## 第四阶段：NCP-GENL 评估、生产部署与治理闭环篇（第 9–12 章）

### [ ] 第 9 章：系统化评估、错误分析与跨平台基准测试
- **对应考纲**：**D06 Evaluation（7%）** — Objectives 6.1–6.4
- **核心学习主题**：
  1. 定量指标精准区分：**Perplexity**、**BLEU（偏 Precision）**、**ROUGE（偏 Recall/F1）**、**METEOR（加权 F + 碎片惩罚）**、**BERTScore**。
  2. 定性与自动化评估：Human-in-the-Loop、**LLM-as-a-Judge**（防范位置/长度偏见）、学术基准（MMLU/GSM8K/HumanEval/TruthfulQA/MT-Bench）。
  3. RAG 与 NVIDIA 评估工具：**Ragas + NVIDIA Metrics**（Context Relevance / Response Groundedness / Answer Accuracy）、**NVIDIA NeMo Evaluator**。
  4. **系统化错误分析**（Trace 审查 → 开放编码 → 轴向编码分类法 → 针对性回归测试）与跨平台（本地 DGX vs. 云 GPU）性能基准（TTFT / ITL / Throughput / P99）。
- **推荐 3Blue1Brown 图解**：BLEU vs. ROUGE vs. METEOR 片段对齐与惩罚对比图；TTFT vs. ITL 延迟拆解图。
- **资料来源**：[`d06-evaluation.md`](02-domains/d06-evaluation.md)

### [ ] 第 10 章：生产级模型部署与推理服务编排
- **对应考纲**：**D08 Model Deployment（9%）** — Objectives 8.1–8.3
- **核心学习主题**：
  1. 推理计算特征分析：**Prefill（Compute-bound，决定 TTFT）** vs. **Decode（Memory-bandwidth-bound，决定 ITL）**，以及 Encoder/Decoder/Enc-Dec 部署权衡。
  2. **NVIDIA Dynamo-Triton（原 Triton Inference Server）核心配置**：`config.pbtxt`、`max_batch_size`、`dynamic_batching`（`max_queue_delay_microseconds`）、`sequence_batching`、`instance_group`、**Ensemble vs. BLS**、`response_cache`、NeMo → TensorRT-LLM → Triton 导出部署流程。
  3. **NVIDIA NIM 微服务**：NGC 容器拉取、自动硬件最优后端匹配、OpenAI 兼容 API、Docker 与 Kubernetes 编排。
  4. 扩缩容决策框架：**Scale Out（加副本）vs. Scale Up（换大卡/多卡 TP）**。
- **推荐 3Blue1Brown 图解**：Prefill vs. Decode 屋顶线（Roofline）与 Triton Dynamic Batching / Ensemble 流水线交互图。
- **资料来源**：[`d08-model-deployment.md`](02-domains/d08-model-deployment.md) ｜ [`nvidia-tech-stack-map.md`](03-nvidia-stack/nvidia-tech-stack-map.md)

### [ ] 第 11 章：生产可观测性、故障排障与持续演进
- **对应考纲**：**D09 Production Monitoring and Reliability（7%）** — Objectives 9.1–9.5
- **核心学习主题**：
  1. 四层监控指标体系：GPU 硬件层（**DCGM Exporter** + Prometheus/Grafana）、推理服务层（**Triton `/metrics`**、Queue Depth、P99、错误率）、模型质量层（数据/概念漂移、幻觉率、护栏触发率）、业务成本层。
  2. 典型生产故障根因定位（高延迟低 GPU 利用率、显存 OOM 尖峰、质量静默退化）。
  3. 持续基准对比与安全发布：**Shadow Deployment（影子部署）**、**Canary Release（金丝雀灰度）**、A/B 测试、版本管理与一键回滚。
  4. 数据飞轮（Data Flywheel）：线上日志脱敏 → 失败样本挖掘 → 自动重训练与回归门禁。
- **推荐 3Blue1Brown 图解**：生产故障诊断决策树（从监控告警一步步定位根因）。
- **资料来源**：[`d09-production-monitoring-reliability.md`](02-domains/d09-production-monitoring-reliability.md)

### [ ] 第 12 章：安全护栏、偏见审计与负责任 AI 合规
- **对应考纲**：**D10 Safety, Ethics, and Compliance（5%）** — Objectives 10.1–10.5
- **核心学习主题**：
  1. **NVIDIA NeMo Guardrails（Colang + YAML）五类护栏**：Input / Dialog / Retrieval / Execution / Output Rails。
  2. **三种越狱检测机制**：困惑度阈值检测（`length_per_perplexity_threshold`）、专用分类器（**NemoGuard JailbreakDetect NIM**）、LLM 自我审查（Self-Check Meta-Prompt）。
  3. 幻觉实时防护（Cleanlab TLM 可信度评分 + Guardrails Fallback）。
  4. 全生命周期偏见审计、公平性缓解、红队测试（Red Teaming）、**Model Card** 与护栏延迟/合规率权衡。
- **推荐 3Blue1Brown 图解**：请求穿过 NeMo Guardrails 五道防线的端到端拦截流程图。
- **资料来源**：[`d10-safety-ethics-compliance.md`](02-domains/d10-safety-ethics-compliance.md)

---

## 附：全书考纲权重覆盖核对表

| 章节 | 阶段 | 对应考试领域 | 权重 |
| :---: | :--- | :--- | :---: |
| 第 1–2 章 | NCA 基础篇 | NCA-GENL 全 5 域（ML/数据/实验/软件/可信 AI） | NCA 100% |
| 第 3 章 | NCP 训练篇 | D03 Data Preparation | 9% |
| 第 4 章 | NCP 训练篇 | D01 LLM Architecture | 6% |
| 第 5 章 | NCP 训练篇 | D07 GPU Acceleration & Optimization ★ | 14% |
| 第 6 章 | NCP 训练篇 | D05 Fine-Tuning | 13% |
| 第 7 章 | NCP 应用篇 | D02 Prompt Engineering | 13% |
| 第 8 章 | NCP 优化篇 | D04 Model Optimization ★ | 17% |
| 第 9 章 | NCP 评估篇 | D06 Evaluation | 7% |
| 第 10 章 | NCP 部署篇 | D08 Model Deployment | 9% |
| 第 11 章 | NCP 运维篇 | D09 Production Monitoring & Reliability | 7% |
| 第 12 章 | NCP 治理篇 | D10 Safety, Ethics & Compliance | 5% |
| **合计** | **12 章全链路** | **NCA 100% + NCP 100%（全部 42 条考点）** | **100%** |
