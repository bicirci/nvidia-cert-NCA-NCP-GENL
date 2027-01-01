# NCP_STATUS_HUB（Zone A · 极简学习看板 / 单向覆写）

> 极简只读学习看板（由 Antigravity 单向覆写）；异步指令与执行回执已切换至 Linear（`GEM` / `NCP-GENL Sync` / `ncp-cmd`）。

## METADATA
- `last_updated`: 2027-01-01 11:52 (Asia/Shanghai)
- `current_chapter`: 1.3（已预生成，待答题过关解锁 1.4）
- `completion_pct`: 12%（已过 1.1/1.2 · 进行中 1.3）
- `week_milestone_target / actual`: W1 ≥50% / 第1章后摸底
- `latest_preporato_score`: 待第1章完结首测
- `weak_topics`: L1归零vsL2；正负类定义；R²仅回归；RMSE放大极值
- `review_note`: 今日解锁 Ch 1.3（神经网络/激活/反传/AdamW/迁移学习）。请在 Linear 提交 Q1–Q3 作答与费曼复述；过关解锁 1.4。
- `command_channel`: Linear `GEM` / `NCP-GENL Sync`

## TODAY_LINKS
- 首页：https://bicirci.github.io/nvidia-cert-NCA-NCP-GENL/
- 教程 HTML：https://bicirci.github.io/nvidia-cert-NCA-NCP-GENL/tutorials/ch01-03-neural-networks-backprop.html
- 滑动 PPT：https://bicirci.github.io/nvidia-cert-NCA-NCP-GENL/slides/ch01-03.html
- 3卡纯SVG图解：https://bicirci.github.io/nvidia-cert-NCA-NCP-GENL/lessons/0001-roc-auc-vs-pr-auc.html
- 翻页闪卡：https://bicirci.github.io/nvidia-cert-NCA-NCP-GENL/flashcards/ch01-03.html
- Drive PPTX：https://drive.google.com/file/d/1EArZVYsZjryjaNoV1YCF8X57u26Dw-Kq/view
- Linear 看板：https://linear.app/gemini-auto/project/ncp-genl-sync-9aecb77a5637

## FLASHCARDS_TODAY
1. **ReLU / GELU / SiLU**：Sigmoid饱和(导数≤0.25)→ReLU(易死神经元)→GELU(BERT/GPT)/SiLU(Llama SwiGLU)。
2. **稳定 Softmax**：exp(z-max(z))/sum，把 Logits 转概率并防 exp 上溢变 NaN；勿在 CrossEntropyLoss 前重复套。
3. **反向传播与梯度病症**：链式法则复用前向激活(占显存)。10层Sigmoid仅9.54e-7；因子1.5炸至57.67。
4. **AdamW 解耦衰减**：Adam+L2被√v扭曲→AdamW独立缩(1-ηλ)w；FP32状态m/v占 8 B/param。
5. **迁移学习**：小样本冻结底座(特征提取)防过拟合；充足再小学习率微调防灾难性遗忘。

## ACTIVE_QUIZ（反泄题等长 · 待作答）
**Q1（1.3 主测）**：1,500 张真机抓取图适配预训练视觉骨干做 3 类动作识别，初版从零训深层 Sigmoid 配普通 Adam，梯度停滞、偶发 NaN 且过拟合。最优改进？
- A. 改用全量解冻与更大初始学习率，保留深层 Sigmoid 激活函数，并改用普通随机梯度下降法。
- B. 去掉中间非线性激活函数改为纯线性堆叠，输出层改接 Sigmoid，并取消全部权重衰减项。
- C. 冻结预训练底座并替换 3 类输出头，输出层接入未经稳定化的指数概率，并关闭梯度裁剪。
- D. 冻结预训练底座并仅训输出头，配合平滑激活与梯度裁剪，并改用解耦权重衰减的 AdamW。

**Q2（LR-0001/0002 抽查）**：150 特征含噪音需归零，且撞障仅占 2%。哪项诊断与方案正确？
- A. 撞障标正类 1；加 L1 归零噪音；力控用 RMSE 罚过冲且 R² 仅评回归。
- B. 撞障标正类 1；加 L2 归零噪音；力控用 MAE 罚过冲且 R² 仅评回归。
- C. 撞障标负类 0；加 L1 归零噪音；分类用 R² 评估且 RMSE 压平极值。
- D. 撞障标负类 0；加 L2 归零噪音；分类用 R² 评估且 RMSE 罚过冲。

**Q3（费曼）**：增量法答：① 无非线性激活为何等价单层？GELU/SiLU 补了 ReLU 啥短板？② 撞障任务正负类怎么定？为何 R² 不评分类？

---
## ANSWER_KEY（答题前勿剧透）
- **Q1: D**（小样本冻结底座+平滑激活/裁剪+AdamW）
- **Q2: A**（罕见撞障=正类1；L1稀疏归零；RMSE放大极值；R²仅回归）
- **Q3**：① W2(W1x)=(W2W1)x，平滑激活负区非零防 Dying ReLU；② 撞障=1/正常=0，R²比均值基线仅回归。
