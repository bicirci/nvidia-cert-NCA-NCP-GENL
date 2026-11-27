---
id: d05-fine-tuning
domain_code: D05
title: Domain 5 — Fine-Tuning（微调）
exam_weight: 13%
tier: P0
category: domain-card
domains: [D05]
verified_at: 2026-11-27
tags: [fine-tuning, peft, lora, qlora, p-tuning, adapters, sft, rlhf, dpo, grpo, contrastive-loss, early-stopping]
---

# Domain 5: Fine-Tuning（考试权重 13%）

> **官方定位**：Customizing pretrained LLMs for downstream tasks or domains using parameter-efficient methods, human feedback, contrastive learning, and robust evaluation.

## 一、官方考点（Objectives 5.1 – 5.4）

- **5.1** Align models with intent via supervised fine-tuning or reinforcement learning from human feedback, including methods like direct preference optimization (DPO) or group relative policy optimization (GRPO).（通过 SFT、RLHF、DPO、GRPO 实现模型意图对齐）
- **5.2** Apply contrastive loss for embeddings and use parameter-efficient techniques (LoRA, adapters, P-tuning).（对嵌入应用对比损失，并使用 LoRA/Adapters/P-tuning 等 PEFT 技术）
- **5.3** Implement early stopping to prevent overfitting and select performance metrics for all phases.（实施早停防过拟合，并为各阶段选择性能指标）
- **5.4** Mitigate hallucinations, assess fine-tuning impact, and perform parameter-efficient updates for LLMs.（缓解幻觉、评估微调影响并执行参数高效更新）

---

## 二、高频核心知识速查

### 1. PEFT 方法对比（Objective 5.2 — 高频必考）
| 方法 | 机制 | 显存占用 | 推理额外延迟 | 适用场景 |
| :--- | :--- | :---: | :---: | :--- |
| **Full Fine-Tuning** | 更新全部权重 | 极高 | 无 | 数据充足、算力充裕、追求极致领域迁移 |
| **LoRA** | 冻结 $W_0$，学习低秩分解 $\Delta W = B A$，$h = W_0 x + \frac{\alpha}{r} B A x$ | 中 | **无**（可合并回 $W_0$）或支持 **Multi-LoRA** 动态切换 | 生产微调首选，兼顾效果与效率 |
| **QLoRA** | 基座权重量化为 **4-bit NF4** + **Double Quantization**（量化缩放因子）+ **Paged Optimizers**，在 BF16/FP16 下训练 LoRA | 极低 | 略有反量化开销 | 显存受限（单卡微调大模型） |
| **Adapters** | 在 Transformer 子层间插入小型瓶颈前馈模块 | 低 | **有**（串行层增加延迟） | 模块化多任务切换 |
| **P-Tuning / Prompt Tuning** | 在输入层（或每层）拼接可训练连续虚拟 token（Virtual Tokens） | 极低 | 极低（占少量序列长度） | 极小数据集、多任务共用冻结基座 |

- **LoRA 关键超参陷阱**：
  - `r`（Rank，常见 4/8/16/32/64）：**并非越大越好**；小数据集上过高的 `r` 容易过拟合且显存增加。
  - `alpha`（缩放因子，常设为 $r$ 或 $2r$）：控制更新幅度 $\alpha / r$。
  - `target_modules`：至少覆盖 `q_proj, v_proj`，扩展到全部线性层（`q/k/v/o/gate/up/down`）效果通常更接近全参微调。

### 2. 对齐方法对比：SFT vs. RLHF (PPO) vs. DPO vs. GRPO（Objective 5.1）
| 方法 | 核心特点 | 优势与局限 |
| :--- | :--- | :--- |
| **SFT** | 用高质量 (Instruction, Response) 对做监督微调 | 简单稳定，是所有对齐的基础；但仅模仿正例，缺乏负例区分能力 |
| **RLHF (PPO)** | 先训练独立 **Reward Model (RM)**，再用 PPO + KL 惩罚优化策略模型 | 表达能力强，但需同时维护 Policy/Ref/Reward/Critic 四个模型，显存大、调参难 |
| **DPO (Direct Preference Optimization)** | 利用偏好对 $(y_w, y_l)$ 直接优化闭式损失，**无需单独训练 Reward Model 和 RL 采样** | 实现简单、显存低、训练稳定，工业界常用 |
| **GRPO (Group Relative Policy Optimization)** | 对同一 prompt 采样一组输出，用组内相对奖励标准化作为优势函数，**省去 Critic（Value）模型** | 显存显著低于 PPO，非常适合结合可验证奖励（数学/代码）训练推理模型 |

### 3. 嵌入对比学习与防过拟合（Objectives 5.2 & 5.3）
- **Contrastive Loss（对比损失，如 InfoNCE / MultipleNegativesRankingLoss）**：拉近正样本对（Query 与相关文档）的余弦相似度，推远负样本对（含 Hard Negatives），是提升 RAG 检索嵌入质量的核心手段。
- **Early Stopping**：监控验证集 Loss/指标，当连续 `patience` 步无改善时停止并回滚最优 checkpoint，防止灾难性遗忘与过拟合；同时应监控通用基准防止能力退化。
- **幻觉缓解**：RAG 接地 + 受限解码 + Cleanlab TLM 可信度评分 + NeMo Guardrails 回退 + DPO/SFT 拒答训练。

---

## 三、官方推荐课程与阅读资料（P0 权威）

### 推荐 DLI 课程
- [Adding New Knowledge to LLMs](https://learn.nvidia.com/courses/course-detail?course_id=course-v1:DLI+C-FX-26+V1)

### 官方 Suggested Readings
- [Selecting Large Language Model Customization Techniques | NVIDIA Technical Blog](https://developer.nvidia.com/blog/selecting-large-language-model-customization-techniques/)
- [Deploy Diverse AI Apps With Multi-LoRA Support on NVIDIA RTX AI PCs and Workstations | NVIDIA Blog](https://developer.nvidia.com/blog/deploy-diverse-ai-apps-with-multi-lora-support-on-rtx-ai-pcs-and-workstations/)
- [LoRA: Low-Rank Adaptation of Large Language Models | arXiv:2106.09685](https://arxiv.org/abs/2106.09685)
- [Prevent LLM Hallucinations With the Cleanlab Trustworthy Language Model in NVIDIA NeMo Guardrails | NVIDIA Technical Blog](https://developer.nvidia.com/blog/prevent-llm-hallucinations-with-the-cleanlab-trustworthy-language-model-in-nvidia-nemo-guardrails/)
- [Chapter 7: Regularization for Deep Learning — Deep Learning Book (Goodfellow et al.)](https://www.deeplearningbook.org/)
- [LLM Evaluation Metrics: BLEU, ROUGE, and METEOR Explained | Medium](https://avinashselvam.medium.com/llm-evaluation-metrics-bleu-rogue-and-meteor-explained-a5d2b129e87f)
