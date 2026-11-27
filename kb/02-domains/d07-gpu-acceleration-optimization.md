---
id: d07-gpu-acceleration-optimization
domain_code: D07
title: Domain 7 — GPU Acceleration and Optimization（GPU 加速和优化 ★第二高权重）
exam_weight: 14%
tier: P0
category: domain-card
domains: [D07]
verified_at: 2026-11-27
tags: [gpu-acceleration, distributed-training, ddp, fsdp, tensor-parallelism, pipeline-parallelism, sequence-parallelism, expert-parallelism, tensor-cores, gemm, gradient-accumulation, nsight, cuda]
---

# Domain 7: GPU Acceleration and Optimization（考试权重 14% ★全考第二高权重）

> **官方定位**：Scaling and optimizing LLM training and inference on GPU hardware. Involves multi-GPU/distributed setups, parallelism techniques, troubleshooting, memory and batch optimization, and performance profiling.

## 一、官方考点（Objectives 7.1 – 7.4）

- **7.1** Configure multi-GPU and distributed training setups (DDP, FSDP, model, pipeline, tensor, data, sequence, and expert parallelism).（配置多 GPU 与分布式训练：DDP、FSDP、模型/流水线/张量/数据/序列/专家并行）
- **7.2** Apply Tensor Core and mixed-precision optimizations and batch/memory management for efficient throughput.（应用 Tensor Core、混合精度与批处理/显存管理提升吞吐）
- **7.3** Distribute and optimize self-attention head general matrix multiplication (GEMM) operations and implement gradient accumulation for large models or limited GPU memory.（优化自注意力头 GEMM 分布，并在显存受限时实施梯度累积）
- **7.4** Identify and address bottlenecks using CUDA profiling and troubleshoot memory and kernel efficiency issues.（使用 CUDA 剖析工具识别瓶颈并排查显存与内核效率问题）

---

## 二、高频核心知识速查

### 1. 分布式并行策略全景对比（Objective 7.1 — 高频必考！）
| 并行策略 | 切分对象 | 通信模式 | 硬件互连要求 | 核心适用场景 |
| :--- | :--- | :--- | :--- | :--- |
| **Data Parallelism (DP / DDP)** | Batch 数据 | 反向传播梯度 `All-Reduce` | 中（跨节点可用 IB/RoCE） | 单卡放得下完整模型，扩展训练吞吐 |
| **FSDP / ZeRO-1/2/3** | 分片存储优化器状态(Z1)、+梯度(Z2)、+参数(Z3) | `All-Gather` + `Reduce-Scatter` | 中高 | 显存不足以放完整模型/优化器状态，比纯 TP 更易跨节点扩展 |
| **Tensor Parallelism (TP)** | **单层内矩阵横向/纵向切分**（如 Attention Heads、MLP 列/行并行） | 每层前向/反向高频 `All-Reduce` | **极高（强依赖节点内 NVLink / NVSwitch）** | 单层极宽、单卡放不下；**通常限制在单机 8 卡以内** |
| **Pipeline Parallelism (PP)** | **按层纵向切分**到不同阶段（Stage） | 仅在阶段边界点对点传输激活值（P2P） | 较低（适合**跨节点**扩展） | 层数很深的超大模型；需用 Micro-batching（如 1F1B / Interleaved）减少 **Pipeline Bubble（流水线气泡）** |
| **Sequence Parallelism (SP) / Context Parallelism (CP)** | 沿序列长度维度切分激活（LayerNorm/Dropout/长上下文 Attention） | `All-Gather` / `Reduce-Scatter` / Ring Attention | 高（常与 TP 配合） | 超长上下文序列导致激活显存爆炸 |
| **Expert Parallelism (EP)** | 将 MoE（Mixture of Experts）的不同专家分布到不同 GPU | `All-to-All` token 路由通信 | 高（NVLink / InfiniBand） | 大规模稀疏 MoE 模型（如 Mixtral） |

### 2. Tensor Core、GEMM 与显存管理（Objectives 7.2 & 7.3）
- **Tensor Core 加速前提**：使用支持的数据类型（FP16/BF16/TF32/FP8/INT8），且矩阵维度（M, N, K，包括 batch size、hidden size、vocab size）最好为 **8（FP16/BF16）或 16（INT8/FP8）的倍数**，以实现最优 Tile 对齐与高 Tensor Core 利用率。
- **混合精度训练（AMP / BF16）**：前向/反向矩阵乘使用 BF16/FP16，主权重（Master Weights）与优化器状态保留 FP32；FP16 需配合 GradScaler（Loss Scaling），BF16 通常无需 Loss Scaling。
- **Activation Checkpointing（梯度检查点 / 重计算）**：前向不保存全部中间激活，反向时按需重新计算——**以约 20–30% 计算时间换取大幅激活显存节省**。
- **Gradient Accumulation（梯度累积）**：当单步显存放不下大 `global_batch_size` 时，连续跑 $K$ 个 `micro_batch` 累积梯度后再执行一次 `optimizer.step()`（注意在 DDP 中中间步使用 `no_sync()` 避免多余梯度通信）。
  $$\text{Global Batch Size} = \text{Micro Batch Size} \times \text{Gradient Accumulation Steps} \times \text{Data Parallel World Size}$$

### 3. CUDA 性能剖析工具链（Objective 7.4 — NVIDIA 必考工具区分！）
| 工具 | 定位与分析粒度 | 典型排障场景 |
| :--- | :--- | :--- |
| **NVIDIA Nsight Systems (`nsys`)** | **系统级时间线剖析（System-wide Timeline）** | 定位 CPU-GPU 同步停顿、数据加载 I/O 瓶颈、CUDA Kernel 间气泡（GPU Idle）、NCCL 通信重叠不足 |
| **NVIDIA Nsight Compute (`ncu`)** | **单个 CUDA Kernel 级深度微架构剖析** | 分析具体 kernel 是 **Compute-bound** 还是 **Memory-bandwidth-bound**（Roofline 模型）、Occupancy、Warp Stall、L1/L2 缓存命中率 |
| **PyTorch Profiler** | 框架级算子与显存快照 | 定位 Python/PyTorch 层算子耗时与 OOM 显存峰值 |

- **NVIDIA APOD 优化方法论**：**Assess（评估定位热点）→ Parallelize（并行化）→ Optimize（算子/显存/通信优化）→ Deploy（部署）**。

---

## 三、官方推荐课程与阅读资料（P0 权威）

### 推荐 DLI 课程
- [Optimizing CUDA Machine Learning Codes With NVIDIA Nsight Profiling Tools](https://learn.nvidia.com/courses/course-detail?course_id=course-v1:DLI+S-AC-03+V2)
- [Model Parallelism: Building and Deploying Large Neural Networks](https://www.nvidia.com/en-eu/training/instructor-led-workshops/model-parallelism-build-deploy-large-neural-networks/)

### 官方 Suggested Readings
- [Distributed Data Parallel in PyTorch](https://docs.pytorch.org/tutorials/beginner/ddp_series_intro.html)
- [CUDA C++ Best Practices Guide](https://docs.nvidia.com/cuda/cuda-c-best-practices-guide/)
- [Assess, Parallelize, Optimize, Deploy | NVIDIA Blog](https://developer.nvidia.com/blog/assess-parallelize-optimize-deploy/)
- [Parallelisms — NVIDIA NeMo User Guide](https://docs.nvidia.com/nemo-framework/user-guide/latest/nemotoolkit/features/parallelisms.html)
- [Batching — NVIDIA NeMo Developer Docs](https://docs.nvidia.com/nemo-framework/user-guide/24.09/nemotoolkit/nlp/nemo_megatron/batching.html)
- [PyTorch Lightning: Gradient Accumulation | GitHub](https://github.com/Lightning-AI/pytorch-lightning/blob/master/docs/source-pytorch/common/gradient_accumulation.rst)
- [Accelerate Usage Guides: Gradient Accumulation | Hugging Face](https://huggingface.co/docs/accelerate/en/usage_guides/gradient_accumulation)
