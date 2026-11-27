---
id: d08-model-deployment
domain_code: D08
title: Domain 8 — Model Deployment（模型部署）
exam_weight: 9%
tier: P0
category: domain-card
domains: [D08]
verified_at: 2026-11-27
tags: [model-deployment, triton, dynamo-triton, nim, docker, kubernetes, dynamic-batching, ensemble, bls, tensorrt-llm]
---

# Domain 8: Model Deployment（考试权重 9%）

> **官方定位**：Deploying LLMs in production via containerized pipelines, scalable orchestration, efficient batch and model serving, and real-time monitoring.

## 一、官方考点（Objectives 8.1 – 8.3）

- **8.1** Analyze computational tradeoffs for model types (encoder, decoder, encoder-decoder) and optimize for memory and latency.（分析编码器/解码器/编解码器模型的计算权衡，并针对显存与延迟优化）
- **8.2** Build containerized inference pipelines, use dynamic batching, and deploy with NVIDIA Dynamo-Triton.（构建容器化推理管道，使用动态批处理并通过 NVIDIA Dynamo-Triton 部署）
- **8.3** Configure and manage serving (Kubernetes, ensemble workflows), implement live monitoring, and run models in Docker.（配置和管理推理服务：K8s、Ensemble 工作流、实时监控与 Docker 运行）

---

## 二、高频核心知识速查

### 1. NVIDIA 推理部署栈层级关系（极易混淆！）
- **TensorRT-LLM**：底层推理引擎编译与优化 SDK（算子融合、量化、In-flight Batching、Paged KV Cache、TP）。
- **NVIDIA Dynamo-Triton（原 Triton Inference Server）**：企业级高性能模型服务服务器，支持多后端（TensorRT-LLM、vLLM、ONNX、PyTorch、Python Backend）、多模型并发、Ensemble 流水线与标准化 HTTP/gRPC 接口。
- **NVIDIA NIM（NVIDIA Inference Microservices）**：更高层级的**开箱即用容器化微服务**（从 NGC 拉取镜像，内置自动适配 GPU 架构的最优推理引擎如 TensorRT-LLM/vLLM + 标准 OpenAI 兼容 API），适合快速在 Docker / Kubernetes 上线生产服务。

### 2. Dynamo-Triton 核心配置考点（Objectives 8.2 & 8.3）
| 配置项 (`config.pbtxt`) | 作用 | 考点与调优要点 |
| :--- | :--- | :--- |
| **`max_batch_size`** | 单次推理允许的最大并发批大小 | 过大导致 OOM 或尾延迟飙升；设为 `0` 表示禁用批处理 |
| **`dynamic_batching`** | 将并发无状态请求动态聚合成批次送入 GPU | 核心参数：`preferred_batch_size`、`max_queue_delay_microseconds`（吞吐 vs. 延迟权衡） |
| **`sequence_batching`** | 面向有状态/流式序列请求（将同一序列的连续请求路由至同一模型实例） | 区分 **Direct** 与 **Oldest** 调度策略 |
| **`instance_group`** | 指定模型部署在 CPU/GPU 及每张 GPU 上的实例副本数（`count`） | 单卡多实例可提升小模型并发利用率；大模型通常 1 实例占 1 张或多张 GPU |
| **`ensemble` / `BLS`** | **Ensemble**：在 `config.pbtxt` 声明静态有向无环图流水线（如 Tokenizer → TRT-LLM → Detokenizer），消除中间数据跨网络回传；**BLS (Business Logic Scripting)**：在 Python 后端动态控制条件分支与循环 | 需动态条件逻辑选 BLS，固定流水线选 Ensemble |
| **`response_cache`** | 缓存相同输入的推理结果 | 适合高重复查询场景 |

### 3. 扩容决策框架（Scale Out vs. Scale Up）
- **Scale Out（水平扩展，增加 K8s 副本数）**：请求排队深度（Queue Depth）上升、单实例已达最优吞吐、需要高可用/多区域容灾。
- **Scale Up（垂直扩展，换更大显存/算力 GPU 或多卡 TP）**：单模型权重或长上下文 KV Cache 导致 OOM、需要极低单请求延迟（TP 切分降延迟）。

### 4. 模型架构推理特征（Objective 8.1）
- **Prefill 阶段（处理输入 Prompt）**：高度并行，**Compute-bound（计算受限）**，决定 **TTFT**。
- **Decode 阶段（逐 token 自回归生成）**：每步仅处理 1 个 token 但需读取全部权重与 KV Cache，**Memory-bandwidth-bound（显存带宽受限）**，决定 **ITL/TPOT**。

---

## 三、官方推荐课程与阅读资料（P0 权威）

### 推荐 DLI 课程
- [Deploying RAG Pipelines in Production at Scale](https://learn.nvidia.com/courses/course-detail?course_id=course-v1:DLI+C-FX-18+V1)
- [Building RAG Agents With LLMs](https://www.nvidia.com/en-eu/training/instructor-led-workshops/building-rag-agents-with-llms/)

### 官方 Suggested Readings
- [Deploy NeMo Models by Exporting TensorRT-LLM | NeMo User Guide](https://docs.nvidia.com/nemo-framework/user-guide/24.09/deployment/llm/optimized/tensorrt_llm.html)
- [NVIDIA NIM Microservices for Accelerated AI Inference](https://www.nvidia.com/en-us/ai-data-science/products/nim-microservices/)
- [Overview of NVIDIA NIM for Large Language Models (LLMs)](https://docs.nvidia.com/nim/large-language-models/latest/introduction.html)
- [Power Your AI Projects With New NVIDIA NIMs for Mistral and Mixtral Models | NVIDIA Blog](https://developer.nvidia.com/blog/power-your-ai-projects-with-new-nvidia-nims-for-mistral-and-mixtral-models/)
- [Concurrent Model Execution — Dynamo-Triton User Guide](https://docs.nvidia.com/deeplearning/triton-inference-server/user-guide/docs/user_guide/model_execution.html)
- [Model Configuration — Dynamo-Triton User Guide](https://docs.nvidia.com/deeplearning/triton-inference-server/user-guide/docs/user_guide/model_configuration.html)
- [Schedulers — Dynamo-Triton User Guide](https://docs.nvidia.com/deeplearning/triton-inference-server/user-guide/docs/user_guide/scheduler.html)
- [Batchers — Dynamo-Triton User Guide](https://docs.nvidia.com/deeplearning/triton-inference-server/user-guide/docs/user_guide/batcher.html)
