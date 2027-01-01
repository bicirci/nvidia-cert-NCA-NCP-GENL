---
id: tutorial-ch01-03
title: 第 1 章 · 第 3 节：为什么具身大模型微调会突然爆出 NaN？——前向传播、激活函数、反向传播与 AdamW 优化器
chapter: 1
section: 1.3
tier: tutorial
category: nca-foundation
domains: [NCA-ML, NCA-Data, D01, D05, D07]
preporato_alignment: "Prerequisites Check (DL Foundations) + Foundation for Week 3–4 (Training, Memory & LoRA)"
verified_at: 2027-01-01
tags: [tutorial, embodied-ai, neural-networks, forward-propagation, activation-functions, relu, gelu, silu, softmax, backpropagation, chain-rule, vanishing-gradient, exploding-gradient, sgd, momentum, adam, adamw, transfer-learning]
---

# 第 1 章 · 第 3 节：为什么具身大模型微调会突然爆出 `NaN`？
### —— 前向传播、激活函数（ReLU/GELU/SiLU/Softmax）、反向传播、AdamW 优化器与迁移学习

> **本节坐标与前置核对**
> - **官方考纲**：[`nca-genl-study-guide-zh.md`](../kb/01-official-blueprint/nca-genl-study-guide-zh.md)（核心 ML `1.4/1.5` 神经网络基础与模型训练，数据分析 `2.2` 损失函数）；直接铺垫 NCP-GENL `D01`（Transformer 内部激活与 Softmax 注意力）、`D05`（微调、迁移学习与 LoRA）与 `D07`（反向传播激活显存、BF16 防溢出与 AdamW 优化器状态账本）。
> - **已验证前置**：[`LR-0001`](../learning-records/0001-ml-preprocessing-regularization.md)（特征缩放防病态山谷、L1 稀疏 vs. L2 权重衰减）与 [`LR-0002`](../learning-records/0002-model-validation-metrics.md)（分层交叉验证、分类/回归指标边界）。
> - **术语口径**：严格同步至权威术语表 [`kb/GLOSSARY.md`](../kb/GLOSSARY.md)，关键考试术语均提供中英双语标注。
> - **Preporato 衔接**：夯实 Preporato 8 周计划的 **Prerequisites Check（深度学习核心）**，并提前点亮 Week 3（多卡训练显存与优化器）与 Week 4（PEFT / 迁移学习）的因果锚点。

---

## 一、热点切入与倒挖：微调具身大模型时，为什么 Loss 会“死掉”或直接炸成 `NaN`？

2025–2026 年，越来越多机器人团队开始在开源**视觉-语言-动作模型（Vision-Language-Action, VLA）**（如基于 Transformer 骨干的具身控制模型）上做真机微调：输入机械臂腕部摄像头画面与力矩传感器数值，直接输出下一帧夹爪动作。但在工程群里，最常见的两声惨叫永远是：
1. **“跑着跑着 Loss 突然变成 `NaN`，整张卡白烧三小时！”** —— 底层原因是**梯度爆炸（Exploding Gradients）**或指数运算上溢（`exp` Overflow）；
2. **“Loss 从第 1 轮卡死到第 20 轮纹丝不动，换了几批数据还是学不会！”** —— 底层原因是**梯度消失（Vanishing Gradients）**、**神经元死亡（Dying ReLU）**，或学习率与优化器选择失当；
3. **“我们只有 2,000 条真机抓取轨迹，为什么全量从零训练彻底过拟合，而冻结底座做迁移学习却一举跑通？”**

把这些让人头皮发麻的具身智能热点翻车现场往底层倒挖，你会发现它们全都在考同一套常青地基：**神经网络前向传播（Forward Propagation）、非线性激活函数（Activation Functions）、反向传播链式法则（Backpropagation & Chain Rule）、自适应优化器（AdamW）与迁移学习（Transfer Learning）**。今天吃透这五块基石，后面第 4 章读 Transformer（Softmax 注意力与 SwiGLU 里的 SiLU）、第 5 章算 8 卡显存账本（AdamW 状态与激活重计算）、第 6 章做 LoRA 迁移对齐，都会像顺水行舟一样加速。

---

## 二、增量定位（Delta Map）：把本节挂接到你的知识树

- **老知识（复用 1.1 / 1.2）**：
  - 1.1 中我们掌握了单层线性打分 $z = w \cdot x + b$、梯度下降为什么害怕未经缩放的狭长山谷，以及 **L2 正则化（Weight Decay）**如何均匀约束大权重；
  - 1.2 中我们掌握了 MSE / 交叉熵等损失函数、验证集与测试集严格隔离，以及用验证误差监控过拟合。
- **旧方案瓶颈**：
  1. **线性模型画不出弯曲边界**：工业机械臂要同时结合多路摄像头像素与关节力矩判断“先侧绕再轻抓玻璃”，单层线性函数根本无法表达这种复杂的非线性特征组合；
  2. **缺少多层自动追责与自适应步长**：一旦堆叠多层权重，怎么高效算出深层每一颗参数对最终误差的贡献？面对不同层尺度相差百倍的梯度，单一固定步长又极易震荡或龟速爬行；
  3. **小样本从零训练必崩**：几千条昂贵真机轨迹根本喂不饱数亿参数的随机初始化网络。
- **核心新变化（本节 Delta）**：
  $$\text{现代深度学习流水线} = \text{1.1/1.2 线性拟合与验证体系} + \Big[\text{多层堆叠 + 非线性激活} + \text{反向传播链式法则} + \text{AdamW 自适应更新} + \text{迁移学习}\Big]$$

---

## 三、前置夯实与因果叙事：给具身抓取机械臂换上“深度神经大脑”

我们继续沿用 1.2 的工业**具身抓取机械臂（Embodied Manipulation Robot）**主线：机械臂需要同时处理两个子任务——
- **动作决策（多分类任务）**：从 `3` 类动作 `{绕行, 轻抓, 急停}` 中选出最安全的一类；
- **目标夹持力控制（回归任务）**：输出抓稳易碎工件所需的连续力矩（单位：牛顿 N）。

### 3.1 前向传播（Forward Propagation）与为什么必须有非线性激活？

先从最微小的积木讲起：**人工神经元（Neuron）**就是一个“加权投票器”——把输入向量 $x$ 与**权重矩阵（Weight Matrix）** $W$ 相乘，再加上**偏置（Bias，决定触发门槛的平移常数）** $b$，得到线性得分 $z = Wx + b$；最后经过一个**激活函数（Activation Function）** $\sigma(\cdot)$，输出 $a = \sigma(z)$。把多层神经元首尾串联，就组成了**多层感知机（Multi-Layer Perceptron, MLP）**；数据从输入层一路流到输出层算出预测值的过程，就叫做**前向传播（Forward Propagation）**。

新手最容易问：**“既然一层不够强，我把 100 个线性层 $W_1, W_2, \dots, W_{100}$ 叠起来不就行了吗？”**
答案是**完全没用**。因为矩阵乘法满足结合律，两层没有激活函数的线性变换合起来是：
$$W_2(W_1 x) = (W_2 W_1) x = W_{\text{eff}} x$$
无论你堆 2 层还是 100 层，**只要没有非线性激活函数，整张网络在数学上依然等价于单层线性模型**，连最简单的异或（XOR）或“力矩大且视觉有障碍时急停”这类交叉规则都分不开。正是每一层之间夹入的**非线性激活函数**，让网络有能力不断“折弯”特征空间，拼接出任意复杂的决策边界。

### 3.2 五大核心激活函数与输出归一化（Sigmoid / Tanh / ReLU / GELU / SiLU / Softmax）

为了看懂现代大模型为什么抛弃老式激活函数，我们沿着一条清晰的**增量演化链**对比它们：

1. **老式饱和激活：`Sigmoid` 与 `Tanh`**
   - $\text{Sigmoid}(z) = \frac{1}{1 + e^{-z}}$，把任意实数压进 $(0, 1)$，常用于二分类输出概率；但它最大的硬伤是**导数峰值仅有 `0.25`**（且 $|z| > 4$ 的两端几乎完全水平，导数趋近 `0`）。
   - $\text{Tanh}(z) = \frac{e^z - e^{-z}}{e^z + e^{-z}}$，输出以 `0` 为中心的 $(-1, 1)$，虽比 Sigmoid 均值更好，但两端同样存在饱和区、导数趋近 `0` 的毛病。
2. **深度学习翻身仗：`ReLU（Rectified Linear Unit，修正线性单元）`**
   $$\text{ReLU}(z) = \max(0, z)$$
   > `ReLU = 经典激活 + [正半轴恒定斜率 1，消除正区饱和与昂贵指数运算]`

   只要输入 $z > 0$，斜率恒等于 `1`，计算极快且极大缓解了梯度消失！但它引入了一个著名副作用——**神经元死亡（Dying ReLU）**：如果某颗神经元在训练中总收到负数输入 $z \le 0$，它的输出与导数会永久卡死在 `0`，再也收不到任何更新信号。
3. **现代 LLM 主流双雄：`GELU` 与 `SiLU（Swish）`**
   为了既保留 ReLU 的通畅梯度，又避免在 $z=0$ 处的硬拐点和负区“死死归零”，现代大模型普遍改用**平滑可导、负区允许微小非零回流**的激活函数：
   - **GELU（Gaussian Error Linear Unit，高斯误差线性单元）**：$\text{GELU}(z) = z \cdot \Phi(z)$（其中 $\Phi(z)$ 是标准正态分布累积分布函数，直觉上是“按输入大小随机概率放行”）。它是 **BERT、GPT-2/3、ViT** 等经典模型的默认选择。
   - **SiLU（Sigmoid Linear Unit，又称 Swish）**：$\text{SiLU}(z) = z \cdot \text{Sigmoid}(z) = \frac{z}{1 + e^{-z}}$。公式更简洁高效，是 **Llama、Qwen、Nemotron** 等现代架构中 **SwiGLU** 前馈层的核心零件（第 4 章 Transformer 将重点拆解）。
4. **多分类与注意力专用输出：`Softmax`**
   在机械臂 3 类动作输出层（或 Transformer 的注意力权重行），模型前向算出的是一组**未归一化原始得分（Logits）**，例如 `[2.0, 1.0, 0.1]`，它们可能是负数、加起来也不等于 `1`。**Softmax** 把它们变成合法的概率分布（全部为正且总和等于 `1`）：
   $$\text{Softmax}(z_i) = \frac{e^{z_i - m}}{\sum_j e^{z_j - m}}, \quad m = \max_j(z_j)$$
   这里**减去最大值 $m$** 是一个必记的**数值稳定性（Numerical Stability）**工程技巧：数学上分子分母同乘 $e^{-m}$ 结果完全不变，但它保证了最大指数永远是 $e^0 = 1$，彻底杜绝了 `exp(1000) = inf` 引发的 `NaN` 崩盘！

### 3.3 反向传播（Backpropagation）与链式法则（Chain Rule）

前向传播算出预测夹持力 $\hat{y}$ 后，损失函数 $L(\hat{y}, y)$ 会亮起一个误差分数。现在的关键问题是：**这口“误差的锅”，该怎么公平地分摊给前面几十亿个权重参数？**

想象具身机械臂抓易碎玻璃杯结果捏碎了（末端误差很大）。工程师会**从末端倒着往回查**：先看夹爪电机指令差了多少 → 再查腕部力矩解算模块权重 → 再查视觉特征提取层权重。这种把总误差沿着计算图**从输出层逐层往回传递偏导数**的算法，就是**反向传播（Backpropagation）**，其数学引擎就是微积分里的**链式法则（Chain Rule）**：
$$\frac{\partial L}{\partial w_1} = \frac{\partial L}{\partial \hat{y}} \cdot \frac{\partial \hat{y}}{\partial a_1} \cdot \frac{\partial a_1}{\partial z_1} \cdot \frac{\partial z_1}{\partial w_1}$$
每一项代表相邻环节的“局部敏感度”。你不用手算 100 亿个式子——PyTorch 等框架在**前向传播时会把每一层的中间激活值 $a_l, z_l$ 缓存在显存里**，反向传播时再按链式法则从后往前复用它们（**这就是为什么第 5 章训练显存账本里“激活显存 Activation Memory”那么吃卡，也是 Activation Checkpointing 要用重计算换显存的根本原因！**）。

同时，一眼看穿链式法则里的连乘结构，你就彻底理解了深度学习两大梦魇：
- **梯度消失（Vanishing Gradients）**：若每层局部导数都 `< 1`（比如连用 10 层峰值导数仅 `0.25` 的 Sigmoid），连乘起来梯度迅速萎缩至近乎 `0`，靠近输入层的权重根本动不了！
- **梯度爆炸（Exploding Gradients）**：若某些层权重过大令连乘因子 `> 1`（如 `1.5` 连乘），梯度呈指数飙升，一步更新就把权重甩飞，直接产生 `NaN`！

现代大模型用来根治这两大梦魇的四件标准武器分别是：**① 非饱和激活（ReLU / GELU / SiLU）**、**② 残差连接（Residual Connection：$x + f(x)$，开辟恒等导数 `+1` 的梯度高速路）**、**③ 归一化层（LayerNorm / RMSNorm，把每层数值拉回稳定尺度）**、**④ 梯度裁剪（Gradient Clipping，当全局梯度范数超阈值时强制等比缩小）**。

### 3.4 优化器演化：从 SGD 到 Momentum、RMSProp、Adam 与 AdamW

拿到每颗参数的梯度 $g_t = \nabla_w L$ 后，**优化器（Optimizer）**决定到底怎么迈出这一步。先明确三个基础训练节拍词：
- **学习率（Learning Rate, $\eta$）**：每次顺着负梯度方向迈出的步长大小（太小龟速爬行，太大左右撞墙发散）；
- **批量大小（Batch Size）与小批量随机梯度下降（Mini-batch SGD）**：不每次看全量数据（太慢太吃显存），而是随机抽一小批（如 32 或 64 条）估算梯度并更新一次；
- **轮次（Epoch）**：模型把整个训练集所有样本完整看了一遍。

接下来沿着**增量公式**看清优化器怎么一路升级到现代大模型标配 **AdamW**：
1. **SGD + 动量（Momentum，一阶矩 $m_t$）**：
   > `SGD+Momentum = 普通 SGD + [给梯度加“惯性”滑动平均 m_t]`

   像一只沉重的铁球滚下 1.1 讲过的狭长山谷：垂直谷壁来回震荡的方向正负抵消，而顺着谷底前进的一致方向不断叠加加速。
2. **RMSProp（二阶矩 $v_t$）**：
   给每个参数单独记一份“历史梯度平方”的滑动平均 $v_t$，更新时**除以 $\sqrt{v_t} + \epsilon$**（$\epsilon$ 如 `1e-8` 防止除以零）。梯度常年剧烈波动的方向步长被自动压小，坡度平缓的冷门参数步长被自动放大——**给每颗参数配了独立的自适应步长！**
3. **Adam（Adaptive Moment Estimation）**：
   > `Adam = Momentum（一阶矩 m_t） + RMSProp（二阶矩 v_t） + 初期偏差修正（Bias Correction）`

   初期 $m_0=0, v_0=0$ 会把前几步均值拉偏向 0，因此用 $\hat{m}_t = m_t / (1-\beta_1^t)$、$\hat{v}_t = v_t / (1-\beta_2^t)$ 做偏差修正。它收敛快、省调参，成了深度学习默认王者。
4. **AdamW（LLM 与 VLA 训练的绝对标配）**：
   > `AdamW = Adam + [把 L2 权重衰减从梯度里拆出来，单独按比例衰减权重]`

   在老式 `Adam + L2` 中，工程师把 $\lambda w$ 直接塞进了梯度 $g_t$ 里，结果它在除以 $\sqrt{\hat{v}_t}$ 时被一起缩放了！**历史梯度大的权重反而少被惩罚，规律完全扭曲。** **AdamW（Decoupled Weight Decay）** 直接把更新写成两步分离动作：
   $$w_t = (1 - \eta \lambda) w_{t-1} - \eta \frac{\hat{m}_t}{\sqrt{\hat{v}_t} + \epsilon}$$
   这样每颗参数都稳定承受 $\eta \lambda$ 比例的权重衰减（完美衔接 1.1 的 L2 正则化）。**提前剧透第 5 章 D07 显存账本**：AdamW 要在显存里为**每一个可训练参数**额外保存一份 `m` 和一份 `v`（FP32 各占 `4 bytes`，共 **`8 bytes/param`**！），这就是为什么微调大模型时优化器状态比权重本身还吃显存。

### 3.5 迁移学习（Transfer Learning）：小样本具身任务为何不从零训练？

回到开篇第三个问题：工业现场只有 2,000 条真机抓取轨迹，随机初始化一个大型视觉-动作模型，绝对会严重过拟合（1.1 讲的高方差）。**迁移学习（Transfer Learning）**的增量思路极其直白：
> `迁移学习 = 海量数据预训练好的通用特征底座 + [替换任务专属输出头 + 用小样本低学习率适配]`

根据目标数据量与域差异大小，有两种典型做法：
- **特征提取（Feature Extraction，冻结底座）**：将预训练底座参数设为 `requires_grad = False`（冻结），只训练新接上的小输出头。参数极少、抗过拟合最强、算力最省，**最适合样本很少且新任务与预训练域接近的场景**。
- **全量/分层微调（Fine-Tuning，解冻）**：用**极小的学习率**（通常比从零训练小 `10–100` 倍，防止一把冲掉预训练学好的通用知识，即**灾难性遗忘 Catastrophic Forgetting**）微调顶层甚至全量参数。到了第 6 章 NCP-GENL `D05`，你会看到它再升级一步，长成大名鼎鼎的 **PEFT / LoRA**（冻结底座 + 在旁路插入可训练低秩矩阵）。

---

## 四、带真实数字的完整走查（Worked Example）

### 走查 1：手算 2 层微型网络 1 步前向 + 反向——亲眼看学习率太大怎么崩！
用单输入力矩特征 $x = 2.0$ 预测易碎玻璃杯目标夹持力 $y = 10.0\text{ N}$。设 2 层无偏置网络（隐藏层用 `ReLU`）：初始权重 $w_1 = 0.5, w_2 = 2.0$，损失取 $L = \frac{1}{2}(\hat{y} - y)^2$（系数 $\frac{1}{2}$ 仅为了求导时和平方的 `2` 抵消，使导数更干净）。

1. **前向传播**：
   - $z_1 = w_1 x = 0.5 \times 2.0 = \mathbf{1.0}$
   - $a_1 = \text{ReLU}(1.0) = \mathbf{1.0}$（正区激活，斜率 = `1`）
   - $\hat{y} = w_2 a_1 = 2.0 \times 1.0 = \mathbf{2.0\text{ N}}$（预测太轻了，差了 `8 N`！）
   - $L = \frac{1}{2}(2.0 - 10.0)^2 = \mathbf{32.0}$
2. **反向传播（逐层链式法则追责）**：
   - $\frac{\partial L}{\partial \hat{y}} = \hat{y} - y = 2.0 - 10.0 = \mathbf{-8.0}$
   - $\frac{\partial L}{\partial w_2} = (-8.0) \cdot a_1 = (-8.0) \times 1.0 = \mathbf{-8.0}$
   - $\frac{\partial L}{\partial a_1} = (-8.0) \cdot w_2 = (-8.0) \times 2.0 = \mathbf{-16.0}$
   - $\frac{\partial L}{\partial z_1} = (-16.0) \cdot \text{ReLU}'(1.0) = (-16.0) \times 1.0 = \mathbf{-16.0}$
   - $\frac{\partial L}{\partial w_1} = (-16.0) \cdot x = (-16.0) \times 2.0 = \mathbf{-32.0}$
3. **权重更新对比（错误大学习率 vs. 稳健小学习率）**：
   - **错误做法（$\eta = 0.1$ 过大）**：$w_1' = 0.5 - 0.1(-32) = \mathbf{3.70}$，$w_2' = 2.0 - 0.1(-8) = \mathbf{2.80}$。重新前向算一遍：$\hat{y}' = 2.80 \times (3.70 \times 2.0) = \mathbf{20.72\text{ N}}$，**损失从 `32.0` 暴涨到 `57.46`**——直接过冲翻车！
   - **正确做法（$\eta = 0.01$ 稳健）**：第 1 步 $w_1' = \mathbf{0.82}, w_2' = \mathbf{2.08}$，$\hat{y}' = \mathbf{3.41\text{ N}}$，损失降至 **`21.71`**；连跑 5 步后 $\hat{y}$ 稳步逼近 **`8.14 N`**，损失一路跌到 **`1.73`**！

### 走查 2：Softmax 数值稳定 + 10 层梯度连乘对照 + AdamW 解耦衰减
- **Softmax 数值稳定**：动作得分 `logits = [2.0, 1.0, 0.1]`，先减最大值 `m = 2.0` 得 `[0.0, -1.0, -1.9]`，取指数得 `[1.0000, 0.3679, 0.1496]`（和为 `1.5174`），归一化输出动作概率 **`[0.6590, 0.2424, 0.0986]`**。若真实 logits 是 `[2000.0, 1999.0, 1998.1]`，不减最大值 `exp(2000)` 直接上溢变 `inf/inf = NaN`；减去 `2000.0` 后结果丝毫不变！
- **激活值与梯度连乘对照**：
  - 在 $z=1.0$ 和 $z=-1.0$ 处：$\text{GELU}(1.0)=0.8413, \text{GELU}(-1.0)=-0.1587$；$\text{SiLU}(1.0)=0.7311, \text{SiLU}(-1.0)=-0.2689$（负区平滑非零，防止 Dying ReLU）；
  - 10 层网络梯度连乘：10 层 Sigmoid（单层最大导数 `0.25`）最乐观也缩成 $0.25^{10} \approx \mathbf{9.54 \times 10^{-7}}$（**梯度消失**）；若每层权重因子为 `1.5`，10 层后膨胀到 $1.5^{10} \approx \mathbf{57.67}$（**梯度爆炸**）；正区 ReLU 恒为 $1^{10} = \mathbf{1.0}$。
- **Adam+L2 vs. AdamW 解耦验证**：设某参数当前 $w = 1.0$、数据梯度 $g = 0$（纯测权重衰减）、$\eta = 0.1, \lambda = 0.1$。首步在 `Adam+L2` 里有效梯度 $g_{\text{eff}} = 0.1$，经偏差修正后 $\hat{m}_1 / \sqrt{\hat{v}_1} = 0.1 / 0.1 = 1.0$，权重骤降 `0.1000` 到 `0.9000`（原本想衰减 `0.01`，结果放大 10 倍！）；而 **AdamW** 把衰减项独立出来，严格执行 $1.0 \times (1 - 0.1 \times 0.1) = \mathbf{0.9900}$！

### 走查 3：迁移学习冻结底座 + `AdamW` + 梯度裁剪最小骨架
```python
import torch
import torch.nn as nn

# 1. 冻结预训练视觉底座，防止小样本过拟合与灾难性遗忘
for param in backbone.parameters():
    param.requires_grad = False

# 2. 仅训练新接入的 3 类动作分类头（输出 logits，不要提前套 Softmax！）
backbone.head = nn.Linear(in_features=768, out_features=3)
optimizer = torch.optim.AdamW(backbone.head.parameters(), lr=1e-3, weight_decay=0.01)
criterion = nn.CrossEntropyLoss()  # 内部已融合数值稳定的 Log-Softmax

# 3. 单步训练标准五件套（含梯度裁剪防爆炸）
optimizer.zero_grad()
logits = backbone(images)
loss = criterion(logits, labels)
loss.backward()
torch.nn.utils.clip_grad_norm_(backbone.head.parameters(), max_norm=1.0)
optimizer.step()
```

---

## 五、工程边界、Preporato 衔接与考场雷达

1. **四条考场高频判断雷达**：
   - 看到 **“深层网络无激活 / 堆再多层效果仍和线性一样”** → 多层线性等价于单层矩阵乘法，必须引入 **ReLU / GELU / SiLU** 等非线性激活。
   - 看到 **“Dying ReLU / 现代大模型 FFN 默认激活 / 多分类输出”** → 负区硬归零是 Dying ReLU；BERT/GPT 常用 **GELU**，Llama/Nemotron SwiGLU 用 **SiLU**；多分类与注意力得分转概率用 **Softmax**（且先减最大值保数值稳定）。
   - 看到 **“Loss 变成 `NaN` / 深层梯度卡死不动”** → 梯度爆炸用 **Gradient Clipping + 降学习率 + Normalization**；梯度消失用 **ReLU/GELU/SiLU + Residual Connection + LayerNorm/RMSNorm**。
   - 看到 **“大模型微调优化器选型 / 少量领域样本适配”** → 优化器锁定 **AdamW**（解耦权重衰减，注意 `m`/`v` 占额外显存）；小样本任务优先 **Transfer Learning 冻结底座**（特征提取），样本充足时再用**低学习率微调**并防**灾难性遗忘**。
2. **本节权威主读与延伸衔接**：[`kb/01-official-blueprint/nca-genl-study-guide-zh.md`](../kb/01-official-blueprint/nca-genl-study-guide-zh.md)（核心 ML `1.4/1.5`）｜论文参考 [`Attention Is All You Need`](https://arxiv.org/abs/1706.03762)（Softmax 注意力与残差）｜后续将在 [`kb/02-domains/d01-llm-architecture.md`](../kb/02-domains/d01-llm-architecture.md)、[`d05-fine-tuning.md`](../kb/02-domains/d05-fine-tuning.md) 与 [`d07-gpu-acceleration-optimization.md`](../kb/02-domains/d07-gpu-acceleration-optimization.md) 深度展开。
3. **Preporato 联动**：本节夯实 Preporato 8 周计划的 *Prerequisites Check（深度学习核心）*，是 Week 3（多卡训练显存/优化器）与 Week 4（LoRA 迁移微调）的前置跳板。

---

## 六、本节即时检测题（Formative Check · 严格反泄题等长设计）

> **【检测题 1.3】**
> 某具身智能团队仅收集到 1,500 条真机抓取图像，计划基于预训练视觉骨干微调一个 3 类动作识别模型（绕行、轻抓、急停）。初版方案从头随机初始化深层 Sigmoid 网络并搭配普通 Adam 与大 L2 惩罚，结果训练前期梯度停滞、后期偶发 `NaN` 且验证集严重过拟合。以下哪项改进方案最合理？
>
> - **A.** 改用全量解冻与更大初始学习率，保留深层 Sigmoid 激活函数，并改用普通随机梯度下降法。
> - **B.** 去掉中间非线性激活函数改为纯线性堆叠，输出层改接 Sigmoid，并取消全部权重衰减项。
> - **C.** 冻结预训练底座并替换 3 类输出头，输出层接入未经稳定化的指数概率，并关闭梯度裁剪。
> - **D.** 冻结预训练底座并仅训输出头，配合平滑激活与梯度裁剪，并改用解耦权重衰减的 AdamW。

> **互动提示**：请通过 Linear 或 Web Gemini 提交本节主测答案、历史 `LR-0001/0002` 间隔抽查与费曼复述（过关后记入 `learning-records/0003-*.md` 并解锁 **第 1 章 · 第 4 节：文本预处理、词向量与 NVIDIA RAPIDS 数据加速**）。如果觉得**反向传播链式法则或 AdamW 解耦衰减**抽象，随时在 Linear 新建带 `ncp-cmd` 的 Issue 点名要 **≤ 3 卡纯 SVG 交互图解**！
