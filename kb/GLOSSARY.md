---
id: kb-glossary
title: NCA/NCP-GENL 权威术语表（Canonical Glossary）
tier: reference
category: glossary
domains: [NCA, D01, D02, D03, D04, D05, D06, D07, D08, D09, D10]
verified_at: 2026-12-28
tags: [glossary, terminology, reference, nca-genl, ncp-genl]
---

# NCA/NCP-GENL 权威术语表（Canonical Glossary）

> **规则（源自 `/teach` 技能）**：术语一旦收录进本表，所有后续 Tutorial、图解与测验**必须严格保持同一中英文定义与口径**，随章节推进持续增补。

## 第 1 章（已引入术语）
- **Supervised / Unsupervised / Self-Supervised / Reinforcement Learning（监督/无监督/自监督/强化学习）**：按监督信号来源划分的四大学习范式；LLM 预训练属于**自监督学习**（CLM/MLM），SFT 属于监督学习，RLHF/GRPO 属于强化学习。
- **Standardization (Z-score) vs. Normalization (Min-Max)**：Z-score 将特征转为均值 0、标准差 1；Min-Max 线性压缩至 $[0, 1]$，对极端离群值极度敏感。
- **Data Leakage（数据泄露）**：验证/测试集的分布信息提前渗透进训练或预处理阶段（如先对全量数据 `.fit_transform()` 再切分，或语料未去重导致测试基准污染），造成线下虚高、线上崩盘。
- **Bias-Variance Tradeoff（偏差-方差权衡）**：期望误差 $= \text{Bias}^2 + \text{Variance} + \sigma_\epsilon^2$；高偏差 = 欠拟合（训练/验证误差均高），高方差 = 过拟合（训练误差低、验证误差高）。
- **L1 (Lasso) vs. L2 (Ridge / Weight Decay)**：L1 惩罚 $\lambda \sum |w_i|$ 产生**稀疏权重**（可做特征选择）；L2 惩罚 $\lambda \sum w_i^2$ 重罚极端大权重但不易归零（对应 `AdamW` 的 `weight_decay`）。

## 核心 NVIDIA 生态与 NCP 高频术语（随章节持续细化）
- **TTFT / ITL (TPOT)**：Time To First Token（首字延迟，由 Compute-bound 的 Prefill 决定）/ Inter-Token Latency（生成阶段每 token 延迟，由 Memory-bandwidth-bound 的 Decode 决定）。
- **PTQ / QAT**：Post-Training Quantization（训练后量化，仅需校准数据）/ Quantization-Aware Training（量化感知训练，插入伪量化节点微调）。
- **In-Flight Batching（连续批处理）**：迭代级调度，单条请求生成 EOS 立即释放槽位并插入新请求，消除静态批处理 padding 气泡。
- **TP / PP / DP / FSDP / SP / EP**：张量并行（单机 NVLink）/ 流水线并行（跨节点 + 1F1B 降气泡）/ 数据并行 / 全分片数据并行 / 序列并行 / 专家并行（MoE）。
- **Nsight Systems (`nsys`) vs. Nsight Compute (`ncu`)**：`nsys` 查系统级时间线（CPU/GPU 空闲、I/O、NCCL 通信）；`ncu` 查单个 CUDA Kernel 微架构（Roofline、Occupancy、Warp Stall）。
