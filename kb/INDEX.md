---
id: kb-index
title: NVIDIA NCP-GENL 备考知识库总索引（Antigravity 检索入口）
tier: meta
category: index
domains: [D01, D02, D03, D04, D05, D06, D07, D08, D09, D10]
gdrive_folder_url: https://drive.google.com/drive/folders/12eoC0jaSqFAtIVWvFnRjmxOO2QDH0Lyc
verified_at: 2026-11-27
tags: [index, ncp-genl, nca-genl, knowledge-base, antigravity]
---

# NVIDIA NCP-GENL 备考知识库总索引

> **给 Antigravity 与备考者的统一入口**：本知识库按 NVIDIA 官方 `NCP-GENL` 最新考纲（10 大 Domain，版本 `4281050. SEP25` / `zhCN-4581460`）构建，所有内容均经过来源核验、去重与分级。
> - **12 章全链路学习课程表（NCA 2 章 + NCP 10 章）**：[`kb/CURRICULUM.md`](CURRICULUM.md)
> - **Antigravity 检索与溯源规范**：[`kb/ANTIGRAVITY_GUIDE.md`](ANTIGRAVITY_GUIDE.md)
> - **全部提交资料核验与取舍报告**：[`kb/00-curation/resource-audit.md`](00-curation/resource-audit.md)
> - **Google Drive 大文件目录（>1MB）**：[NVIDIA-NCP-GENL-Study-Materials](https://drive.google.com/drive/folders/12eoC0jaSqFAtIVWvFnRjmxOO2QDH0Lyc)

---

## 一、10 大考试领域路由表（按官方 Blueprint 权重）

| Domain | 领域名称 | 官方权重 | 优先级 | 知识卡（点击直达） | 核心关键词 |
| :---: | :--- | :---: | :---: | :--- | :--- |
| **D04** | **Model Optimization（模型优化）** | **17%** | ★★★ | [`d04-model-optimization.md`](02-domains/d04-model-optimization.md) | PTQ/QAT, FP8/INT8/AWQ/GPTQ, 2:4 稀疏, 剪枝, 蒸馏, TensorRT-LLM, KV Cache, Speculative Decoding |
| **D07** | **GPU Acceleration & Optimization（GPU 加速和优化）** | **14%** | ★★★ | [`d07-gpu-acceleration-optimization.md`](02-domains/d07-gpu-acceleration-optimization.md) | DDP/FSDP/TP/PP/SP/EP, Tensor Core, BF16/TF32, GEMM, 梯度累积, Nsight Systems/Compute |
| **D02** | **Prompt Engineering（提示工程）** | **13%** | ★★☆ | [`d02-prompt-engineering.md`](02-domains/d02-prompt-engineering.md) | CoT, Zero/One/Few-shot, Prompt Learning, CLM, Constrained Decoding, RAG, Test-Time Scaling |
| **D05** | **Fine-Tuning（微调）** | **13%** | ★★☆ | [`d05-fine-tuning.md`](02-domains/d05-fine-tuning.md) | SFT, RLHF/PPO, DPO, GRPO, LoRA/QLoRA/P-Tuning/Adapters, Contrastive Loss, Early Stopping |
| **D03** | **Data Preparation（数据准备）** | **9%** | ★★☆ | [`d03-data-preparation.md`](02-domains/d03-data-preparation.md) | NeMo Curator, RAPIDS cuDF/cuML, Exact/Fuzzy 去重, PII 脱敏, BPE/WordPiece/SentencePiece |
| **D08** | **Model Deployment（模型部署）** | **9%** | ★★☆ | [`d08-model-deployment.md`](02-domains/d08-model-deployment.md) | Dynamo-Triton (`config.pbtxt`), Dynamic/Sequence Batching, Ensemble/BLS, NIM, Docker/K8s |
| **D06** | **Evaluation（评估）** | **7%** | ★☆☆ | [`d06-evaluation.md`](02-domains/d06-evaluation.md) | BLEU/ROUGE/METEOR/Perplexity, LLM-as-a-Judge, Ragas NVIDIA Metrics, NeMo Evaluator, Error Analysis |
| **D09** | **Production Monitoring & Reliability（生产监测和可靠性）** | **7%** | ★☆☆ | [`d09-production-monitoring-reliability.md`](02-domains/d09-production-monitoring-reliability.md) | DCGM, Triton `/metrics`, TTFT/ITL/P99, Drift, Shadow/Canary 发布, 自动重训练与版本回滚 |
| **D01** | **LLM Architecture（LLM 模型架构）** | **6%** | ★☆☆ | [`d01-llm-architecture.md`](02-domains/d01-llm-architecture.md) | Encoder/Decoder/Enc-Dec, Self-Attention ($\sqrt{d_k}$), RoPE, GQA, Embeddings 提取, Top-k/Top-p/Beam |
| **D10** | **Safety, Ethics & Compliance（安全、道德与合规）** | **5%** | ★☆☆ | [`d10-safety-ethics-compliance.md`](02-domains/d10-safety-ethics-compliance.md) | NeMo Guardrails (Colang), 5 类 Rails, 越狱检测 (PPL/NIM/Self-check), 偏见审计, Model Card |

---

## 二、核心专题文档导航

| 模块 | 文件路径 | 内容说明 |
| :--- | :--- | :--- |
| **官方考纲主线** | [`01-official-blueprint/ncp-genl-study-guide-official.md`](01-official-blueprint/ncp-genl-study-guide-official.md) | 官方 EN/ZH Study Guide 完整转化版（考试规格、10 域权重、42 条考点、DLI 课程） |
| **官方 PDF 原件 (<=1MB)** | [`01-official-blueprint/pdfs/`](01-official-blueprint/pdfs/) | `ncp-genl-study-guide-en.pdf` (352 KB) & `ncp-genl-study-guide-zhCN.pdf` (738 KB) |
| **大文件索引 (>1MB)** | [`01-official-blueprint/nca-genl-study-guide-zh.md`](01-official-blueprint/nca-genl-study-guide-zh.md) | NCA-GENL 中文指南 PDF（**1.9 MB**，原件存 [Google Drive](https://drive.google.com/file/d/1H4Me8eglLp9Vn1lQ3fArsK0F_biPv9E_/view)） |
| **NCA vs. NCP 对比** | [`01-official-blueprint/nca-vs-ncp-diff.md`](01-official-blueprint/nca-vs-ncp-diff.md) | 难度、题型、权重与备考侧重点差异 |
| **NVIDIA 技术栈映射** | [`03-nvidia-stack/nvidia-tech-stack-map.md`](03-nvidia-stack/nvidia-tech-stack-map.md) | TensorRT-LLM / NeMo 全家桶 / Dynamo-Triton / NIM / RAPIDS / Nsight 职责边界与官方入口 |
| **模考题库指南** | [`04-practice-and-experience/practice-tests-guide.md`](04-practice-and-experience/practice-tests-guide.md) | Preporato / Coding N Concepts / OpenExamPrep / OpenpassAI / Whizlabs / CertArea 筛选与用法 |
| **实考复盘与 8 周计划** | [`04-practice-and-experience/exam-experience-and-strategy.md`](04-practice-and-experience/exam-experience-and-strategy.md) | CSDN 北京实考 + Zenn 日本实考得分表 + Reddit 经验 + 8 周备考路线图 |
| **资料核验与取舍审计** | [`00-curation/resource-audit.md`](00-curation/resource-audit.md) | 全部收集链接的去重、404 替换、第三方纠偏与分级依据 |

---

## 三、Google Drive 大文件登记表（> 1MB 专用）

| 文件名 | 大小 | Google Drive 链接 | 原始来源链接 | 仓库对应 Markdown |
| :--- | :---: | :--- | :--- | :--- |
| `nca-genl-study-guide-zhCN.pdf` | 1.9 MB | [Drive 链接](https://drive.google.com/file/d/1H4Me8eglLp9Vn1lQ3fArsK0F_biPv9E_/view) | [NVIDIA CN PDF](https://images.nvidia.cn/aem-dam/zh_cn/Solutions/training/certification/8-dli-china-certification-exam-study-guide-genl-a4-web-zhCN-3802950-R2.pdf) | [`nca-genl-study-guide-zh.md`](01-official-blueprint/nca-genl-study-guide-zh.md) |

---

## 四、备查扩展外链（P2 低优先级 / 按需人工浏览）

- 报名与最新价格确认：[NVIDIA EN 认证页](https://www.nvidia.com/en-us/learn/certification/generative-ai-llm-professional/) ｜ [NVIDIA CN 认证页](https://www.nvidia.cn/training/certification/generative-ai-llm-professional/) ｜ [NVIDIA CN 认证总览](https://www.nvidia.cn/training/certification/)
- 第三方补充笔记/指南（以官方文档为准）：
  - [NCP-GENL 繁体中文笔记 (fantasybz)](https://fantasybz.github.io/adding-new-knowledge-to-llms/ncp-genl/)
  - [junze-xu NVIDIA 认证笔记（注：覆盖 NCA-GENL 与 NCP-AII/AIO/AAI，不含 NCP-GENL）](https://github.com/junze-xu/NVIDIA-AI-Certification-Notes)
  - [CSDN DevPress 汇总](https://devpress.csdn.net/amd/6a55d12d662f9a54cb8f2925.html) ｜ [知乎官方路径介绍](https://zhuanlan.zhihu.com/p/1976715969989714097)
  - [passgenai.com](https://passgenai.com/) ｜ [lzwjava.com](https://lzwjava.com/) ｜ [synabreu.github.io](https://synabreu.github.io/) ｜ [certcompanion.com](https://certcompanion.com/)
