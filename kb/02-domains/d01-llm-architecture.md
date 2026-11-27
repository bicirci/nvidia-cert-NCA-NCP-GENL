---
id: d01-llm-architecture
domain_code: D01
title: Domain 1 — LLM Architecture（LLM 模型架构）
exam_weight: 6%
tier: P0
category: domain-card
domains: [D01]
verified_at: 2026-11-27
tags: [transformer, self-attention, encoder-decoder, embeddings, sampling, rope, kv-cache]
---

# Domain 1: LLM Architecture（考试权重 6%）

> **官方定位**：Understanding and applying foundational LLM structures and mechanisms.（理解并掌握基础的 LLM 架构与机制，并灵活应用。）

## 一、官方考点（Objectives 1.1 – 1.6）

- **1.1** Analyze encoder-decoder structures and their applications.（分析编码器-解码器结构及其应用）
- **1.2** Describe transformer architectures including self-attention mechanisms.（描述 Transformer 架构及自注意力机制）
- **1.3** Develop code to extract embeddings from both encoder and decoder models.（编写代码从编码器与解码器模型中提取嵌入向量）
- **1.4** Implement advanced sampling techniques for text generation.（实现用于文本生成的高级采样技术）
- **1.5** Understand output sampling techniques used in decoder-based language models.（理解解码器语言模型的输出采样技术）
- **1.6** Understand the concept of embeddings.（理解嵌入概念）

---

## 二、高频核心知识速查

### 1. 三大 Transformer 架构选型
| 架构类型 | 代表模型 | 注意力掩码 | 典型适用场景 |
| :--- | :--- | :--- | :--- |
| **Encoder-only** | BERT, RoBERTa, DeBERTa | 双向自注意力（Bidirectional） | 文本分类、NER、语义相似度、密集向量检索（Embedding） |
| **Decoder-only** | GPT, Llama, Nemotron, Mistral | 因果掩码自注意力（Causal / Unidirectional） | 开放式文本生成、对话、代码生成、通用指令遵循 |
| **Encoder-Decoder** | T5, BART, Flan-T5 | 编码器双向 + 解码器因果 + 交叉注意力（Cross-Attention） | 机器翻译、摘要、Seq2Seq 结构化转换 |

### 2. Self-Attention 与核心组件
- **Scaled Dot-Product Attention**：
  $$\text{Attention}(Q, K, V) = \text{softmax}\!\left(\frac{QK^T}{\sqrt{d_k}}\right)V$$
  - **为什么除以 $\sqrt{d_k}$**：当维度 $d_k$ 较大时，点积方差增大，会使 softmax 落入饱和区导致梯度消失。
  - **复杂度**：标准自注意力时间与显存复杂度为 $O(n^2)$（$n$ 为序列长度），因此长上下文常采用滑动窗口注意力（Sliding Window）、FlashAttention、GQA/MQA 等优化。
- **位置编码**：绝对位置编码（Sinusoidal/Learned）vs. 相对位置编码 vs. **RoPE（Rotary Position Embedding）**（支持更好的长度外推）。
- **LayerNorm**：Pre-Norm（现代 LLM 主流，训练更稳定、梯度流更好）vs. Post-Norm（原始 Transformer）。
- **GQA / MQA**：减少 KV Head 数量以大幅压缩推理时的 KV Cache 显存。

### 3. 提取 Embeddings 的关键差异（Objective 1.3）
- **Encoder 模型**：通常取 `[CLS]` token 隐状态，或对所有非 padding token 的最后一层 hidden states 做 **Mean Pooling**（RAG/检索常用 Mean Pooling + L2 归一化）。
- **Decoder 模型**：因因果掩码，只有**最后一个有效 token**看到了完整上下文，提取嵌入时通常取最后一个非 padding token 的 hidden state（或经过专门对比学习微调的 decoder embedding 模型）。

### 4. 解码器输出采样策略（Objectives 1.4 & 1.5）
| 策略 | 原理 | 特点与适用场景 |
| :--- | :--- | :--- |
| **Greedy Decoding** | 每步选概率最大 token | 确定性强、易重复，适合事实性/代码补全 |
| **Beam Search** | 维护 top-$k$ 条候选序列 | 适合翻译/摘要等有明确参考目标的 Seq2Seq 任务，开放对话易显单调 |
| **Temperature ($T$)** | $p_i \propto \exp(z_i / T)$ | $T \to 0$ 趋近贪心更保守；$T > 1$ 分布更平坦更有创造性 |
| **Top-$k$ Sampling** | 仅从概率最高的 $k$ 个词中重归一化采样 | 简单，但无法自适应概率分布的尖锐/平坦程度 |
| **Top-$p$ (Nucleus) Sampling** | 取累积概率达到 $p$ 的最小词集合采样 | 动态调整候选集大小，生产最常用 |
| **Repetition Penalty** | 降低已出现 token 的 logits | 缓解长文本复读循环 |

---

## 三、官方推荐课程与阅读资料（P0 权威）

### 推荐 DLI 课程
- [Rapid Application Development With LLMs](https://learn.nvidia.com/courses/course-detail?course_id=course-v1:DLI+S-FX-26+V1)
- [Building Transformer-Based NLP Applications](https://learn.nvidia.com/courses/course-detail?course_id=course-v1:DLI+C-FX-03+V3)

### 官方 Suggested Readings
- [Mastering LLM Techniques: Training | NVIDIA Blog](https://developer.nvidia.com/blog/mastering-llm-techniques-training/)
- [Attention Is All You Need | arXiv:1706.03762](https://arxiv.org/abs/1706.03762)
