# LR-0002: Cross-Validation, Imbalanced Classification Metrics & Regression Loss Scale

**Status**: active  
**Date**: 2027-01-01 (Asia/Shanghai)  
**Source Evidence**: Linear [`GEM-4`](https://linear.app/gemini-auto/issue/GEM-4/quiz-gradech12-ch-12-模型验证与评估指标批改结果) (inline graded by Web Gemini)  
**Exam Alignment**: NCA-GENL 1.5, 2.2; NCP-GENL 3.1, 5.3, 6.1, 10.5

## What was established
Ch 1.2 (Cross-Validation & Statistical Evaluation Metrics) is **passed** (`current_chapter_passed: true`) with strong core intuition on imbalanced validation design, while exposing **1 regression mistake (Q2: L1 vs. L2 sparsity)** and **3 conceptual/terminology slips (Q3 Feynman)** to reinforce via spaced repetition.

## Evidence & Grading Breakdown (Q1–Q3)
- **Q1 — Ch 1.2 Main Check (`C` — CORRECT)**: On a 2,000-sample collision dataset (97% normal / 3% collision), the learner correctly selected **Stratified K-Fold** + **Pipeline isolation** (preventing Data Leakage) + **Recall / F1** instead of Accuracy.
- **Q2 — Ch 1.1+1.2 Interleaved Callback (`C` — WRONG; correct answer `B`)**: On a 500N sensor spike + 150-feature noise-zeroing + large-overshoot task, the learner correctly chose **`RobustScaler`** (outlier resistance) and **`RMSE`** (large-error penalty), **but chose L2 (Ridge) instead of L1 (Lasso)** for driving noisy feature weights to exactly zero (sparsity / feature selection). Logged in [`kb/05-mistakes/2027-01-01-ch01-02-quiz-mistakes.md`](../kb/05-mistakes/2027-01-01-ch01-02-quiz-mistakes.md).
- **Q3 — Feynman Reverse-Teaching (Core intuition good; 3 slips corrected)**:
  1. **Positive vs. Negative class convention**: The rare target event (collision, 2%) is the **Positive class (`1`)**, and the normal majority (safe, 98%) is the **Negative class (`0`)** — the learner swapped them.
  2. **Metric task scope (`R²`)**: **$R^2$ (Coefficient of Determination / 解释方差比例)** applies strictly to **regression**, never binary classification.
  3. **RMSE error behavior**: **RMSE** **amplifies/penalizes** large single-frame spikes rather than compressing them (e.g., error vectors `[1,1,1,1]` vs. `[0,0,0,4]` both give `MAE = 1 N`, while `RMSE` jumps from `1 N` to `2 N`).

## Implications for Future Sessions
- Ch 1.2 is cleared; ZPD unlocks **Ch 1.3 (Neural Networks, Activation Functions, Backpropagation & Optimizers)** for pre-generation at the next `06:30 (Asia/Shanghai)` `ncp-daily-pregen` run.
- In Ch 1.3 `ACTIVE_QUIZ` and the Chapter 1 wrap-up (spaced & interleaved review), explicitly include callbacks testing:
  1. **L1 (Lasso) sparsity** vs. **L2 (Ridge / weight decay)** shrinkage (`LR-0001` reinforcement);
  2. **Positive (`1`) vs. Negative (`0`)** labeling on imbalanced safety/jailbreak detection (bridges to Ch 12 NeMo Guardrails);
  3. **Regression-only scope of $R^2$** and **`RMSE` spike amplification vs. `MAE` linearity**.
