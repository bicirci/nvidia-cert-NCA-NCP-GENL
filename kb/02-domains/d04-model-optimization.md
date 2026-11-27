---
id: d04-model-optimization
domain_code: D04
title: Domain 4 — Model Optimization（模型优化 ★最高权重）
exam_weight: 17%
tier: P0
category: domain-card
domains: [D04]
verified_at: 2026-11-27
tags: [model-optimization, quantization, ptq, qat, fp8, int8, int4, awq, gptq, pruning, sparsity, distillation, tensorrt-llm, kv-cache, speculative-decoding]
---

# Domain 4: Model Optimization（考试权重 17% ★全考最高权重）

> **官方定位**：Using model optimization strategies for large language models, such as pruning, quantization, and knowledge distillation, to reduce memory, accelerate inference, make models compatible with GPU acceleration, and deploy them efficiently.

## 一、官方考点（Objectives 4.1 – 4.7）

- **4.1** Apply pruning, sparsity, and weight/activation quantization to reduce memory footprint and optimize model inference for hardware acceleration.（应用剪枝、稀疏化与权重/激活量化降低显存并加速推理）
- **4.2** Choose and implement quantization strategies (post-training, quantization-aware, activation quantization) tailored for hardware and tasks (e.g., NVIDIA A100/H100 Tensor Core GPUs, FP16, INT8), and measure any accuracy trade-offs.（针对 A100/H100 选择并实施 PTQ/QAT/激活量化策略并评估精度权衡）
- **4.3** Implement knowledge distillation to create smaller, efficient models based on larger pretrained ones.（实施知识蒸馏，基于大模型构建更小更高效的模型）
- **4.4** Conduct systematic hyperparameter tuning and distributed parameter search, including learning rate schedules and batch size adjustments.（系统化超参调优与分布式参数搜索，含学习率调度与 batch size 调整）
- **4.5** Use advanced sampling (beam search, temperature scaling) and systematic ablation studies to evaluate model optimization impact.（使用高级采样与系统化消融实验评估优化效果）
- **4.6** Select and apply optimization methods (NVIDIA TensorRT, sliding-window/streaming attention, key-value caching) based on architecture, task, and available resources.（按架构与资源选择 TensorRT、滑动窗口注意力、KV Cache 等优化）
- **4.7** Train encoder-based foundation LLMs with masked language modeling (MLM) and/or next sentence prediction, and understand quantization, distillation, and model pruning concepts.（使用 MLM/NSP 训练编码器基础模型，并掌握量化、蒸馏、剪枝概念）

---

## 二、高频核心知识速查

### 1. 量化策略对比（Objectives 4.1 & 4.2 — 核心必考）
| 方法 | 原理 | 是否需重训练 | 精度保持 | 适用场景 |
| :--- | :--- | :---: | :---: | :--- |
| **PTQ (Post-Training Quantization)** | 用少量代表性校准数据集（Calibration Data）统计激活/权重动态范围 | 否 | 较高（需校准） | 快速部署、无训练预算；若精度下降再转 QAT |
| **QAT (Quantization-Aware Training)** | 在前向传播插入伪量化节点（Fake Quantization / Q/DQ），让模型在训练中适应量化误差 | 是（微调） | 极高（接近 FP16） | PTQ 精度不可接受时（尤其低比特/敏感任务） |
| **FP8 (E4M3 / E5M2)** | H100/Ada/Blackwell 原生 Tensor Core 支持；动态范围远大于 INT8 | PTQ/训练皆可 | ~99.5% | **H100/Hopper 及以上首选**，兼顾吞吐与极低精度损失 |
| **INT8 SmoothQuant (W8A8)** | 将激活中的异常值（Outliers）平滑迁移到权重，使权重和激活均可 INT8 量化 | 仅校准 | ~99% | A100/H100 计算密集型（高 batch）推理加速 |
| **INT4 AWQ (Activation-Aware Weight Quant)** | 保护与大激活值对应的关键 1% 显著权重通道，对权重做 4-bit 量化 | 仅校准 | ~97% | 显存带宽受限（Memory-bound，中小 batch）部署 |
| **INT4 GPTQ** | 基于二阶海森矩阵信息逐层近似最优量化误差补偿 | 仅校准 | ~96% | 权重量化压缩显存占用（约为 FP16 的 1/4） |

- **数据类型速记**：
  - **FP16**：1 符号 + 5 指数 + 10 尾数，动态范围较小，训练时需 Loss Scaling 防下溢。
  - **BF16**：1 符号 + 8 指数 + 7 尾数，与 FP32 同动态范围，**LLM 训练首选**（不易溢出，无需复杂 Loss Scaling）。
  - **TF32**：Ampere (A100) 及以上 Tensor Core 默认加速 FP32 矩阵乘的 19-bit 内部格式。

### 2. 剪枝（Pruning）与稀疏化（Sparsity）
- **2:4 结构化稀疏（Structured Sparsity）**：每 4 个连续权重中恰好有 2 个为 0，Ampere/Hopper Tensor Core 原生支持最高 **2× 理论数学吞吐加速**。
- **NVIDIA ASP (`apex.contrib.sparsity.ASP`)**：对训练好的模型施加 2:4 稀疏掩码后，**必须重新微调（Retrain / Fine-tune）**以恢复精度。
- **结构化剪枝（宽度/深度剪枝，如 Minitron）**：裁剪注意力头、FFN 隐层维度或 Transformer 层，通常结合**知识蒸馏**恢复性能。

### 3. 知识蒸馏（Knowledge Distillation, Objective 4.3）
- 让小模型（Student）学习大模型（Teacher）的**软标签概率分布（Soft Targets / Logits with Temperature $T$）**（KL 散度损失）+ 真实硬标签交叉熵损失；经典代表如 **DistilBERT**（保留 ~97% BERT 性能，体积缩小 40%，推理快 60%）。

### 4. TensorRT-LLM 核心推理加速手段（Objective 4.6）
1. **Kernel / Layer Fusion（算子融合）**：减少 kernel 启动开销与 HBM 读写。
2. **In-Flight Batching（连续批处理）**：请求完成即释放槽位并插入新请求，消除静态批处理的 padding 浪费。
3. **Paged KV Cache**：分页管理 KV Cache 显存，大幅减少显存碎片。
4. **KV Cache 量化（FP8/INT8）**：进一步压缩长上下文下的显存瓶颈。
5. **Speculative Decoding（推测解码）**：小草稿模型快速生成多 token，目标大模型单次前向并行验证，**无损加速**低 batch 解码延迟。
6. **CUDA Graphs & 多 CUDA Stream 异步执行**：降低 CPU 发射 kernel 的调度开销。

---

## 三、官方推荐课程与阅读资料（P0 权威）

### 推荐 DLI 课程
- [Building Transformer-Based NLP Applications](https://learn.nvidia.com/courses/course-detail?course_id=course-v1:DLI+C-FX-03+V3)
- [Adding New Knowledge to LLMs](https://learn.nvidia.com/courses/course-detail?course_id=course-v1:DLI+C-FX-26+V1)
- [Deploying RAG Pipelines for Production at Scale](https://learn.nvidia.com/courses/course-detail?course_id=course-v1:DLI+C-FX-18+V1)
- [Model Parallelism: Building and Deploying Large Neural Networks](https://www.nvidia.com/en-eu/training/instructor-led-workshops/model-parallelism-build-deploy-large-neural-networks/)

### 官方 Suggested Readings
- [Best Practices for TensorRT Performance | NVIDIA Docs](https://docs.nvidia.com/deeplearning/tensorrt/latest/performance/best-practices.html)
- [Quantization | NVIDIA NeMo User Guide](https://docs.nvidia.com/nemo-framework/user-guide/latest/nemotoolkit/nlp/quantization.html)
- [Sparsity in INT8: Training Workflow and Best Practices for NVIDIA TensorRT Acceleration | NVIDIA Blog](https://developer.nvidia.com/blog/sparsity-in-int8-training-workflow-and-best-practices-for-tensorrt-acceleration/)
- [Quantization and Calibration (Working with Quantized Types) | TensorRT Docs](https://docs.nvidia.com/deeplearning/tensorrt/latest/inference-library/work-quantized-types.html)
- [Capabilities | NVIDIA TensorRT Docs](https://docs.nvidia.com/deeplearning/tensorrt/latest/architecture/capabilities.html)
- [DistilBERT | arXiv:1910.01108](https://arxiv.org/abs/1910.01108)
- [What Is Knowledge Distillation? | IBM](https://www.ibm.com/think/topics/knowledge-distillation)
- [GPTQ: Accurate Post-Training Quantization | arXiv:2210.17323](https://arxiv.org/abs/2210.17323)
- [LoRA: Low-Rank Adaptation | OpenReview](https://openreview.net/forum?id=nZeVKeeFYf9)
- [The Illustrated Transformer | Jay Alammar](https://jalammar.github.io/illustrated-transformer/)
- [Understanding Data Types in AI and HPC (INT8/FP8/FP16/BF16/TF32)](https://itsabout.ai/understanding-data-types-in-ai-and-hpc-int8-fp8-fp16-bf16-bf32-fp32-tf32-fp64-and-hardware-accelerators/)
- [PTQ vs QAT | Fiveable](https://library.fiveable.me/edge-ai-and-computing/unit-6/post-training-quantization-vs-quantization-aware-training/study-guide/MvXKnMtRCdos9XsJ) / [Better ML (Medium)](https://medium.com/better-ml/quantization-aware-training-qat-vs-post-training-quantization-ptq-cd3244f43d9a)
