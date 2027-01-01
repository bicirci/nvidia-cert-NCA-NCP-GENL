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
- **Standardization / Z-score（标准化）**：$x' = \frac{x - \mu}{\sigma}$，用均值 $\mu$ 和标准差 $\sigma$ 把特征转为均值 0、标准差 1 的分布，不设硬上下界，对温和离群值较稳健。
- **Normalization / Min-Max Scaling（归一化）**：$x' = \frac{x - x_{\min}}{x_{\max} - x_{\min}} \in [0, 1]$，线性压缩到固定区间，对极端离群值（Outliers）极度敏感。
- **Log Transformation (`log1p`, 对数变换)**：$x' = \ln(1 + x)$（加 1 是为了避免 $x=0$ 时 $\ln(0)$ 无定义），能把跨越多个数量级的**右偏长尾分布（Right-Skewed Distribution）**压缩成近似正态分布，常与 Z-score 联用。
- **RobustScaler（稳健缩放） & IQR（四分位距, Interquartile Range）**：$x' = \frac{x - \text{Median}}{\text{IQR}}$，其中 $\text{IQR} = Q_3 - Q_1$（第 75 百分位数减第 25 百分位数）。因为中位数和四分位距几乎不受极端离群值影响，非常适合含严重噪点/极端值的传感器或长尾数据。
- **Data Leakage（数据泄露）**：验证/测试集的分布信息提前渗透进训练或预处理阶段（如先对全量数据 `.fit_transform()` 再切分，或语料未去重导致测试基准污染 Benchmark Contamination），造成线下虚高、线上崩盘。
- **Bias-Variance Tradeoff（偏差-方差权衡）**：期望误差 $= \text{Bias}^2 + \text{Variance} + \sigma_\epsilon^2$；高偏差（High Bias）= 欠拟合（Underfitting），高方差（High Variance）= 过拟合（Overfitting）。
- **L1 (Lasso) vs. L2 (Ridge / Weight Decay)**：L1 惩罚 $\lambda \sum |w_i|$ 产生**稀疏权重（Sparsity）**（可做特征选择 Feature Selection）；L2 惩罚 $\lambda \sum w_i^2$ 重罚极端大权重但不易归零（对应 `AdamW` 的 `weight_decay`）。
- **Parameters vs. Hyperparameters（参数 vs. 超参数）**：Parameters 是训练中学出的权重；Hyperparameters 是训练前人为设定的旋钮（如学习率、正则化强度 $\lambda$），须用验证集/交叉验证调优，绝不能用测试集调优。
- **Hold-out Validation vs. K-Fold / Stratified K-Fold Cross-Validation（留出法 vs. K 折 / 分层 K 折交叉验证）**：K-Fold 轮流把 $K$ 份中的 1 份当验证集降低小样本评估方差；Stratified K-Fold 强制每折保持与原数据集一致的类别比例，专治**类别不平衡（Class Imbalance）**。
- **Confusion Matrix（混淆矩阵：TP / FP / TN / FN）**：真正例（TP）、假正例/误报（FP）、真负例（TN）、假负例/漏报（FN）。
- **Accuracy / Precision / Recall / F1-Score（准确率 / 精确率 / 召回率 / F1 分数）**：Precision $= \frac{TP}{TP+FP}$（控误报）；Recall / TPR $= \frac{TP}{TP+FN}$（控漏报）；F1 为两者**调和平均数（Harmonic Mean）** $\frac{2PR}{P+R}$，向短板倾斜。
- **ROC-AUC vs. PR-AUC（Average Precision, AP）**：ROC 横轴 FPR $= \frac{FP}{FP+TN}$、纵轴 TPR，数学上等价于“随机抽 1 个正例和 1 个负例时模型把正例排在前面的概率”；PR 横轴 Recall、纵轴 Precision（随机基线等于正类占比 $\pi$，并非 0.5）。极端类别不平衡时 $TN$ 庞大易令 ROC-AUC 虚高，须配合 **PR-AUC / AP**。
- **Ranking vs. Probability Calibration（排序能力 vs. 概率校准）**：AUC 仅衡量得分的先后排序（对所有预测分同时乘 0.1 或平移不会改变 AUC），不保证输出值等于真实发生概率；上线切分阈值 $\tau$ 前需结合业务误报/漏报代价校准阈值与概率。
- **MSE / RMSE / MAE / $R^2$（均方误差 / 均方根误差 / 平均绝对误差 / 决定系数·解释方差比例）**：MSE/RMSE 平方重罚大误差，MAE 对离群值稳健；$R^2 = 1 - \frac{SS_{\text{res}}}{SS_{\text{tot}}}$ 衡量模型相对“均值基线”解释的方差比例（测试集上可为负）。
- **Forward Propagation & MLP（前向传播与多层感知机）**：输入依次经权重矩阵 $W$、偏置 $b$ 与非线性激活函数 $\sigma(Wx+b)$ 流向输出层的过程；若无非线性激活，多层线性叠加仍等价于单层 $W_{\text{eff}}x$。
- **Logits & Softmax（未归一化原始得分与 Softmax 归一化）**：Logits 是输出层前的原始实数得分；$\text{Softmax}(z_i) = \frac{e^{z_i - m}}{\sum_j e^{z_j - m}}$（$m=\max_j z_j$）将其转为合法概率分布，减最大值 $m$ 防止 `exp` 上溢产生 `NaN`。
- **Sigmoid / Tanh / ReLU / Dying ReLU / GELU / SiLU (Swish)**：Sigmoid 导数上限仅 `0.25`，深层易梯度消失；ReLU $= \max(0, z)$ 缓解正区饱和但可能引发负区永久归零的 **Dying ReLU（神经元死亡）**；GELU $= z\Phi(z)$（BERT/GPT）与 SiLU $= z \cdot \text{Sigmoid}(z)$（Llama/Nemotron SwiGLU）平滑可导且负区微弱非零。
- **Backpropagation & Chain Rule（反向传播与链式法则）**：将损失函数梯度沿计算图从输出层反向逐层乘以局部导数分摊至各参数，前向缓存中间激活值供反向复用（训练显存大头）。
- **Vanishing / Exploding Gradients（梯度消失 / 梯度爆炸）**：反向连乘多项 `<1` 局部导数导致底层学不动（用 ReLU/GELU/SiLU、残差连接 Residual Connection、LayerNorm/RMSNorm 缓解）；连乘 `>1` 导致权重飞散与 `NaN`（用梯度裁剪 Gradient Clipping、降学习率缓解）。
- **Momentum / RMSProp / Adam / AdamW（动量 / 自适应均方根 / Adam / 解耦权重衰减 AdamW）**：Momentum 平滑一阶矩 $m_t$，RMSProp 用二阶矩 $v_t$ 自适应缩放步长，Adam 结合两者并做偏差修正；**AdamW** 将 L2 权重衰减解耦为 $(1 - \eta\lambda)w$，避免被二阶矩扭曲（FP32 优化器状态占 `8 bytes/param`）。
- **Transfer Learning / Feature Extraction / Fine-Tuning / Catastrophic Forgetting（迁移学习 / 特征提取 / 微调 / 灾难性遗忘）**：复用预训练底座表征；小样本时冻结底座只训输出头（Feature Extraction），样本较充足时以低学习率解冻微调（Fine-Tuning），需防范冲掉通用知识的灾难性遗忘。

## 核心 NVIDIA 生态与 NCP 高频术语（随章节持续细化）
- **TTFT / ITL (TPOT)**：Time To First Token（首字延迟，由 Compute-bound 的 Prefill 决定）/ Inter-Token Latency（生成阶段每 token 延迟，由 Memory-bandwidth-bound 的 Decode 决定）。
- **PTQ / QAT**：Post-Training Quantization（训练后量化，仅需校准数据）/ Quantization-Aware Training（量化感知训练，插入伪量化节点微调）。
- **In-Flight Batching（连续批处理）**：迭代级调度，单条请求生成 EOS 立即释放槽位并插入新请求，消除静态批处理 padding 气泡。
- **TP / PP / DP / FSDP / SP / EP**：张量并行（单机 NVLink）/ 流水线并行（跨节点 + 1F1B 降气泡）/ 数据并行 / 全分片数据并行 / 序列并行 / 专家并行（MoE）。
- **Nsight Systems (`nsys`) vs. Nsight Compute (`ncu`)**：`nsys` 查系统级时间线（CPU/GPU 空闲、I/O、NCCL 通信）；`ncu` 查单个 CUDA Kernel 微架构（Roofline、Occupancy、Warp Stall）。
