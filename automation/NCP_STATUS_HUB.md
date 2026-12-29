# NCP_STATUS_HUB（Zone A · Antigravity 单向覆写 / Web Gemini 只读）

> 物理隔离：本文档仅含 Zone A 状态；新指令与答题一律发 Gmail `[NCP-CMD]`（Zone B）。

## METADATA
- `last_updated`: 2026-12-29 19:20 (Asia/Shanghai)
- `current_chapter`: 1.2（交叉验证与统计评估指标）
- `completion_pct`: 4%（已过 1.1 / `LR-0001`）
- `week_milestone_target / actual`: W1 ≥50% / 第1章后摸底
- `latest_preporato_score`: 待第1章完结后首测
- `weak_topics`: 缩放与数据泄露精准区分；ROC-AUC vs PR-AUC（已配3B1B图解）
- `last_processed_cmd_id`: CMD-20261229-01

## TODAY_LINKS
- 首页：https://bicirci.github.io/nvidia-cert-NCA-NCP-GENL/
- 教程 HTML：https://bicirci.github.io/nvidia-cert-NCA-NCP-GENL/tutorials/ch01-02-model-validation-metrics.html
- 滑动 PPT：https://bicirci.github.io/nvidia-cert-NCA-NCP-GENL/slides/ch01-02.html
- 3B1B 交互图解（ROC vs PR）：https://bicirci.github.io/nvidia-cert-NCA-NCP-GENL/lessons/0001-roc-auc-vs-pr-auc.html
- 翻页闪卡：https://bicirci.github.io/nvidia-cert-NCA-NCP-GENL/flashcards/ch01-02.html
- Drive PPTX：https://drive.google.com/file/d/14sy5Gy-uhno0LPKO8PpppKu9ac0Tb3LU/view

## FLASHCARDS_TODAY
1. **分层K折（Stratified K-Fold）**：留出法+[少数类易漏折]→分层保比例。场景：2千轨迹2%碰撞。陷阱：切折前全量缩放致泄露。
2. **召回/精确率（Recall/Precision）**：Accuracy+[98:2猜安全也98%]→拆控漏/误报。场景：防撞漏报撞毁。陷阱：降阈值升Recall降Precision。
3. **F1（F1-Score）**：算术平均+[掩盖短板]→调和平均2PR/(P+R)。场景：平衡撞机与误停。陷阱：ROUGE/METEOR同源F1。
4. **PR-AUC vs ROC-AUC**：单阈值+[TN大令ROC虚高]→用PR-AUC。场景：0.3%故障预警排序。陷阱：极不平衡勿单看ROC。
5. **RMSE与R²（Explained Variance）**：MAE+[不罚单帧过冲]→RMSE平方重罚，R²比均值。场景：4N过冲碎玻璃。陷阱：测试集R²可负。

## ACTIVE_QUIZ
**Q1（Ch 1.2 主测）**：具身机械臂碰撞预警有 2,000 条样本（97% 正常、3% 碰撞），严禁漏报碰撞，需可靠比较超参数泛化表现。最优方案是？
- A. 单次留出法切分验证集，以整体准确率为主指标，筛选最高准确率模型。
- B. 随机 K 折交叉验证评估，以精确率为主指标，调高阈值尽量减少误报率。
- C. 分层 K 折并流水线隔离，以召回率与 F1 为主指标，优先防漏报碰撞。
- D. 分层 K 折先对全量缩放，以均方误差与 R² 为主指标，评估泛化误差。

**Q2（1.1+1.2 间隔抽查）**：机械臂力矩传感器含 500N 撞桌尖峰，需在 150 个特征中自动归零噪音，并严控夹持力回归的大过冲。最优组合是？
- A. 用 Min-Max 缩放尖峰，加 L1 筛选特征，并用 MAE 衡量过冲。
- B. 用 RobustScaler 抗尖峰，加 L1 筛选特征，并用 RMSE 衡量过冲。
- C. 用 RobustScaler 抗尖峰，加 L2 筛选特征，并用 RMSE 衡量过冲。
- D. 用 Min-Max 缩放尖峰，加 L2 筛选特征，并用 MAE 衡量过冲。

**Q3（费曼反向输出）**：请用「老知识+旧瓶颈+新变化」口述：① 98% 准确率碰撞模型为何会撞毁？② MAE 均为 1N 时，RMSE 为何能救下易碎件？

## INBOX_ACK
| cmd_id | status | output |
| :--- | :---: | :--- |
| CMD-20261229-01 | DONE | 3B1B ROC vs PR 图解：https://bicirci.github.io/nvidia-cert-NCA-NCP-GENL/lessons/0001-roc-auc-vs-pr-auc.html |
| CMD-INIT-20261229-00 | DONE | 上线 Pages 与 Ch 1.2 套装：https://bicirci.github.io/nvidia-cert-NCA-NCP-GENL/ |

---
## ANSWER_KEY（仅供 Web Gemini 核对，答题前切勿剧透）
- **Q1: C**。97:3 须 Stratified K-Fold + Pipeline 防泄露；漏报致命保 Recall/F1（排除 A 准确率、B 控误报、D 泄露+回归指标）。
- **Q2: B**。500N 尖峰用 RobustScaler（中位数/IQR）；自动归零选 L1；重罚大过冲选 RMSE。
- **Q3 锚点**：① 庞大 TN 掩盖 FN（Recall=0%）；② RMSE 平方放大单帧极值而 MAE 线性平均会掩盖。
