# LR-0001: ML Feature Scaling, Data Leakage, and L1 vs. L2 Regularization

**Status**: active  
**Date**: 2026-12-28  
**Exam Alignment**: NCA-GENL 1.5, 2.2; NCP-GENL 3.1, 5.3

## What was established
The learner correctly identified that extreme right-skewed outliers invalidate Min-Max Normalization and that L1 (Lasso) regularization is required to drive noisy feature weights to exactly zero (selecting option B on Formative Check 1.1).

## Evidence & Nuances Clarified
- **Evidence**: Answered Formative Check 1.1 with correct reasoning on outlier sensitivity and L1 sparsity.
- **Nuance 1 (Causal precision)**: Clarified that skipping scaling causes ill-conditioned gradient valleys, whereas Min-Max under extreme outliers specifically crushes normal samples into a tiny interval (destroying feature resolution).
- **Nuance 2 (Data Leakage check)**: Reinforced always checking split-before-fit ordering as a primary distractor filter in exam questions.

## Implications for Future Sessions
- Ch 1.1 is cleared; ZPD advances to **Ch 1.2 (Model Validation & Statistical Evaluation Metrics)**.
- In the Ch 1 daily wrap-up (spaced/interleaved review), include one callback testing Data Leakage inside K-Fold Cross-Validation (`Pipeline`).
