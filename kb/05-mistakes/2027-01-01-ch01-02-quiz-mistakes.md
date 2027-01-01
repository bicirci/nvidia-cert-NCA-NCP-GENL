# Ch 1.2 Quiz Grading Mistakes & Corrected Slips (2027-01-01)

- **Source**: Linear [`GEM-4`](https://linear.app/gemini-auto/issue/GEM-4/quiz-gradech12-ch-12-模型验证与评估指标批改结果) (inline graded by Web Gemini)
- **Related Records**: [`LR-0001`](../../learning-records/0001-ml-preprocessing-regularization.md) · [`LR-0002`](../../learning-records/0002-model-validation-metrics.md)
- **Exam Alignment**: NCA-GENL 1.5, 2.2 · NCP-GENL 3.1, 5.3, 6.1, 10.5

## 1. [Q2 · WRONG] L1 (Lasso) vs. L2 (Ridge) for Noise-Feature Zeroing
- **User Answer**: `C` (`RobustScaler` + `L2` + `RMSE`)
- **Correct Answer**: `B` (`RobustScaler` + `L1` + `RMSE`)
- **What went right**: Correctly selected `RobustScaler` for the 500N spike and `RMSE` to penalize large gripping-force overshoots.
- **Root-cause gap**: Selected **L2 (Ridge)** instead of **L1 (Lasso)** to zero out noisy features among 150 features.
- **Correction (Delta Anchor)**:
  - **L1 (Lasso)**: Penalty $\lambda \sum |w_i|$ has sharp corners on the coordinate axes → drives irrelevant weights to **exactly `0`** (**Sparsity / Feature Selection**).
  - **L2 (Ridge / `weight_decay`)**: Penalty $\lambda \sum w_i^2$ shrinks large weights smoothly toward zero but almost never sets them to exact zero.
- **Review Trigger**: Include in Ch 1.3 spaced-review quiz & Chapter 1 wrap-up.

## 2. [Q3 · Slip #1] Swapped Positive vs. Negative Class Labels
- **Slip**: Treated normal frames (98%) as Positive and collision frames (2%) as Negative.
- **Correction**: In detection tasks, the **rare event you want to catch** (collision 2%, defect, jailbreak) is always **Positive (`1`)**; normal baseline frames (98%) are **Negative (`0`)**. Swapping them inverts `TP / FP / TN / FN` and breaks `Recall` (`TP / (TP + FN)`).

## 3. [Q3 · Slip #2] Misapplied $R^2$ to Binary Classification
- **Slip**: Referenced $R^2$ in the binary collision-classification explanation.
- **Correction**: **$R^2 = 1 - \frac{SS_{\text{res}}}{SS_{\text{tot}}}$（决定系数 / 解释方差比例）** is strictly for **regression** (continuous targets, comparing against predicting the mean). Use **Recall / Precision / F1 / PR-AUC** for imbalanced binary classification.

## 4. [Q3 · Slip #3] Reversed RMSE Spike Behavior
- **Slip**: Described RMSE as compressing large single-frame spikes.
- **Correction**: **RMSE squares each residual before averaging and taking the square root**, so it **amplifies and heavily penalizes** large single-frame spikes/overshoots compared with MAE.
  - Concrete check: Error `[1, 1, 1, 1]` → `MAE = 1 N`, `RMSE = 1 N`; Error `[0, 0, 0, 4]` → `MAE = 1 N`, `RMSE = √(16/4) = 2 N`.
