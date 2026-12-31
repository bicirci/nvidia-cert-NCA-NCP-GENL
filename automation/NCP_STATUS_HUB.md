# NCP_STATUS_HUB（Zone A · Antigravity 覆写 / Web Gemini 只读）

> 物理隔离：仅存 Zone A 状态；新指令/答题发 Gmail `[NCP-CMD]`。

## METADATA
- `last_updated`: 2026-12-31 16:30 (Asia/Shanghai)
- `current_chapter`: 1.2（交叉验证与评估指标）
- `completion_pct`: 4%（已过 1.1 / `LR-0001`）
- `week_milestone_target / actual`: W1 ≥50% / 第1章后摸底
- `latest_preporato_score`: 待第1章完结首测
- `weak_topics`: 缩放防泄露；ROC vs PR（已上线6卡SVG图解）
- `last_processed_cmd_id`: CMD-20261231-02

## TODAY_LINKS
- 首页：https://bicirci.github.io/nvidia-cert-NCA-NCP-GENL/
- 教程 HTML：https://bicirci.github.io/nvidia-cert-NCA-NCP-GENL/tutorials/ch01-02-model-validation-metrics.html
- 滑动 PPT：https://bicirci.github.io/nvidia-cert-NCA-NCP-GENL/slides/ch01-02.html
- 6 卡直觉图解（ROC vs PR）：https://bicirci.github.io/nvidia-cert-NCA-NCP-GENL/lessons/0001-roc-auc-vs-pr-auc.html
- 翻页闪卡：https://bicirci.github.io/nvidia-cert-NCA-NCP-GENL/flashcards/ch01-02.html
- Drive PPTX：https://drive.google.com/file/d/14sy5Gy-uhno0LPKO8PpppKu9ac0Tb3LU/view

## FLASHCARDS_TODAY
1. **分层K折（Stratified K-Fold）**：留出+[少数漏折]→分层保比。场景：2%碰撞。陷阱：切折前缩放泄露。
2. **召回/精确率（Recall/Precision）**：Acc+[98:2失灵]→拆控漏/误报。场景：防撞怕漏。陷阱：降阈值升R降P。
3. **F1（F1-Score）**：算术平均+[掩短板]→调和2PR/(P+R)。场景：平衡漏误报。陷阱：ROUGE同源F1。
4. **PR-AUC vs ROC-AUC**：单阈值+[TN稀释ROC]→用PR-AUC。场景：0.3%故障。陷阱：勿单看ROC。
5. **RMSE与R²**：MAE+[掩盖过冲]→RMSE重罚，R²比均值。场景：4N碎玻璃。陷阱：测试R²可负。

## ACTIVE_QUIZ
**Q1（1.2 主测）**：碰撞预警 2,000 样本（97%正常、3%碰撞），禁漏报且需稳比较超参。最优？
- A. 单次留出法切验证集，以准确率为主指标筛选模型。
- B. 随机 K 折交叉验证，以精确率为主指标降低误报。
- C. 分层 K 折并流水线隔离，以召回率与 F1 防漏报。
- D. 分层 K 折先全量缩放，以均方误差与 R² 作指标。

**Q2（1.1+1.2 抽查）**：含 500N 尖峰，需从 150 特征归零噪音并严控夹持力大过冲。最优？
- A. Min-Max 缩放，加 L1 选特征，用 MAE 衡量。
- B. RobustScaler 抗峰，加 L1 选特征，用 RMSE。
- C. RobustScaler 抗峰，加 L2 选特征，用 RMSE。
- D. Min-Max 缩放，加 L2 选特征，用 MAE 衡量。

**Q3（费曼）**：增量法答：① 98% 准确率为何撞毁？② 同 MAE=1N，RMSE 为何救易碎件？

## INBOX_ACK
| cmd_id | status | output |
| :--- | :---: | :--- |
| CMD-20261231-02 | DONE | 审计+3门禁+auto/ncp-*自动合并已上线(PR#1 `f67dba0`/Actions `ff585d2`) |
| CMD-20261231-01 | DONE | 升级6卡规范并重构ROC/PR(纯SVG)：https://bicirci.github.io/nvidia-cert-NCA-NCP-GENL/lessons/0001-roc-auc-vs-pr-auc.html |
| CMD-20261229-01 | DONE | 初版ROC/PR（已升级）：https://bicirci.github.io/nvidia-cert-NCA-NCP-GENL/lessons/0001-roc-auc-vs-pr-auc.html |
| CMD-INIT-20261229-00 | DONE | Pages与Ch1.2：https://bicirci.github.io/nvidia-cert-NCA-NCP-GENL/ |

---
## ANSWER_KEY（答题前勿剧透）
- **Q1: C**（97:3 Stratified K-Fold+Pipeline；防漏报保 Recall/F1）
- **Q2: B**（500N用RobustScaler；归零L1；重罚过冲RMSE）
- **Q3**：① 大TN掩FN(R=0%)；② RMSE平方放大单帧极值。
