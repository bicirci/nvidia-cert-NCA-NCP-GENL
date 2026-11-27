---
id: nvidia-tech-stack-map
title: NVIDIA 核心技术栈官方文档映射表（NCP-GENL 必考工具速查）
tier: P0
category: nvidia-stack
domains: [D03, D04, D05, D06, D07, D08, D09, D10]
verified_at: 2026-11-27
tags: [tensorrt-llm, nemo, nemo-curator, nemo-guardrails, nemo-evaluator, triton, dynamo-triton, nim, rapids, nsight, dcgm]
---

# NVIDIA 核心技术栈官方文档映射表

> **实考核心洞察**：NCP-GENL 考试涉及软件工具选型时，几乎不考第三方框架专属参数（如 DeepSpeed/vLLM/Ray 的私有 CLI），而是**重度考察 NVIDIA 官方生态工具的职责边界、设计哲学与典型配置**。

## 一、工具定位与考纲映射总表

| NVIDIA 工具 | 一句话定位 | 对应考试领域 | 官方文档入口 |
| :--- | :--- | :---: | :--- |
| **NVIDIA NeMo Framework** | 端到端大规模 LLM 预训练、分布式并行（TP/PP/DP/SP/EP）、SFT/LoRA/DPO 微调、量化/剪枝/蒸馏框架 | D03, D04, D05, D07 | [NeMo Documentation Hub](https://docs.nvidia.com/nemo/index.html) / [NVIDIA/NeMo GitHub](https://github.com/NVIDIA/NeMo) |
| **NeMo Curator** | GPU 加速的大规模 LLM 数据清洗、去重（Exact/Fuzzy/Semantic）、质量过滤与 PII 脱敏工具 | D03, D10 | [NeMo Curator](https://developer.nvidia.com/nemo-curator) |
| **NeMo Customizer** | 企业级微服务化的 LLM 微调与对齐（LoRA/SFT/DPO）服务 | D05 | [NeMo Hub](https://docs.nvidia.com/nemo/index.html) |
| **NeMo Evaluator** | 企业级微服务化的 LLM 基准测试、RAG 评测与 LLM-as-a-Judge 评估平台 | D06, D09 | [NeMo Evaluator](https://developer.nvidia.com/nemo-evaluator) |
| **NeMo Guardrails** | 基于 Colang/YAML 的可编程对话安全护栏（Input/Dialog/Retrieval/Execution/Output Rails、越狱检测、幻觉核查） | D05, D10 | [NeMo Guardrails Developer Guide](https://docs.nvidia.com/nemo/guardrails/about-nemo-guardrails-library/overview) |
| **TensorRT-LLM** | 面向 NVIDIA GPU 的高性能 LLM 推理优化与编译 SDK（算子融合、FP8/INT8/INT4 量化、In-flight Batching、Paged KV Cache、TP、Speculative Decoding） | D04, D08 | [TensorRT-LLM Documentation](https://docs.nvidia.com/tensorrt-llm/index.html) / [TensorRT Best Practices](https://docs.nvidia.com/deeplearning/tensorrt/latest/performance/best-practices.html) |
| **Dynamo-Triton（原 Triton Inference Server）** | 生产级多后端模型推理服务服务器（Dynamic/Sequence Batching、Concurrent Execution、Ensemble/BLS、Prometheus `/metrics`） | D08, D09 | [Triton Model Config](https://docs.nvidia.com/deeplearning/triton-inference-server/user-guide/docs/user_guide/model_configuration.html) / [NeMo→TRT-LLM→Triton 部署](https://docs.nvidia.com/nemo-framework/user-guide/24.09/deployment/llm/optimized/tensorrt_llm.html) |
| **NVIDIA NIM** | 开箱即用的容器化推理微服务（NGC 镜像，自动匹配 GPU 最优后端，暴露 OpenAI 兼容 API，支持 Docker/K8s 快速上线） | D06, D08, D09 | [NIM for LLMs Docs](https://docs.nvidia.com/nim/large-language-models/latest/introduction.html) |
| **NVIDIA RAPIDS (cuDF / cuML)** | GPU 加速的数据分析（cuDF 替代 pandas）与传统机器学习（cuML 替代 scikit-learn）套件 | D03 | [RAPIDS](https://rapids.ai/) / [cuDF Blog](https://developer.nvidia.com/blog/accelerated-data-analytics-speed-up-data-exploration-with-rapids-cudf/) |
| **NVIDIA Nsight Systems / Compute** | `nsys` 系统级时间线剖析（CPU/GPU/NCCL 瓶颈）；`ncu` 单 CUDA Kernel 微架构剖析（Compute vs. Memory Bound） | D07 | [Performance Analysis Tools](https://developer.nvidia.com/performance-analysis-tools) |
| **NVIDIA DCGM** | 集群级 GPU 健康度、利用率、显存、功耗、ECC 错误监控（配合 Prometheus/Grafana） | D09 | [NVIDIA Observability Example](https://nvidia.github.io/GenerativeAIExamples/0.5.0/observability.html) |
| **NVIDIA GenerativeAIExamples / RAG Blueprint** | 官方开源端到端 RAG、多轮对话与可观测性参考代码 | D02, D03, D06, D10 | [GenerativeAIExamples](https://github.com/NVIDIA/GenerativeAIExamples) / [RAG Blueprint](https://github.com/NVIDIA-AI-Blueprints/rag) |

---

## 二、极易混淆工具边界速记（考场秒杀技巧）

1. **TensorRT-LLM vs. Dynamo-Triton vs. NIM**：
   - 需要**极致编译优化/自定义量化/底层引擎构建** → **TensorRT-LLM**。
   - 需要**多模型编排（Ensemble）、动态批处理、细粒度 `config.pbtxt` 调度** → **Dynamo-Triton**。
   - 需要**最快速度在 K8s/Docker 上线标准化生产微服务 API** → **NVIDIA NIM**。
2. **Nsight Systems (`nsys`) vs. Nsight Compute (`ncu`)**：
   - 排查**整体训练/推理卡顿、数据加载慢、GPU 空闲气泡、多卡通信重叠** → **`nsys`**。
   - 排查**单个慢 CUDA Kernel 的内存带宽/算力利用率/Occupancy/Warp Stall** → **`ncu`**。
3. **NeMo Curator vs. NeMo Customizer vs. NeMo Evaluator vs. NeMo Guardrails**：
   - 洗数据/去重/去 PII → **Curator**；
   - 微调/对齐 → **Customizer**；
   - 跑基准与打分 → **Evaluator**；
   - 线上拦截越狱/有害内容/跑题 → **Guardrails**。
