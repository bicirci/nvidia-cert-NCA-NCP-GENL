---
id: antigravity-guide
title: Antigravity 备考资料库检索与问答溯源规范
tier: meta
category: kb-protocol
domains: [D01, D02, D03, D04, D05, D06, D07, D08, D09, D10]
verified_at: 2026-11-27
tags: [antigravity, rag, retrieval, citation, convention]
---

# Antigravity 备考资料库检索与问答溯源规范

> **最高准则继承**：本规范完全服从仓库根目录 [`GEMINI.md`](../GEMINI.md) 中确立的**三大最高学习准则（加速度原则 / 增量描述原则 / 热点倒挖原则）**与 6 段式专业教程工作流。

本仓库的 `kb/` 目录面向 **NVIDIA NCP-GENL（兼顾 NCA-GENL 差异）** 备考，并专门针对 **Antigravity** 的代码/文档检索与问答溯源机制设计。

## 1. 检索优先级（Source of Truth 层级）

当用户就 NCP-GENL 考点、概念、工具选型或错题向 Antigravity 提问时，应按以下可信度顺序检索并作答：

1. **P0 官方权威（最高优先级）**：
   - `kb/01-official-blueprint/ncp-genl-study-guide-official.md`（官方 Blueprint、10 大 Domain 权重、42 条考点与官方 Suggested Readings）
   - `kb/02-domains/d01-*.md` ~ `d10-*.md`（按官方考纲拆解的各 Domain 知识卡）
   - `kb/03-nvidia-stack/nvidia-tech-stack-map.md`（NVIDIA 官方技术栈映射）
2. **P1 高质量实战与经验校验**：
   - `kb/04-practice-and-experience/exam-experience-and-strategy.md`（实考复盘与避坑）
   - `kb/04-practice-and-experience/practice-tests-guide.md`（模考使用策略与常见陷阱）
3. **P2 补充参考（若与 P0 冲突，一律以 P0 官方文档为准）**：
   - 第三方博客、非官方笔记、模拟题解析。

## 2. 快速检索路径

- **按 Domain 定位**：先查阅 `kb/INDEX.md` 的「10 大考试领域路由表」，直接打开对应 `kb/02-domains/dXX-*.md`。
- **按关键词/术语定位**：对 `kb/` 执行文本搜索（`rg`），可按 YAML Frontmatter 字段（`domains:`、`tags:`、`tier:`）精准过滤。
- **按工具名定位**（如 `TensorRT-LLM`、`NeMo Curator`、`Dynamo-Triton`、`NIM`、`NeMo Guardrails`、`RAPIDS`、`Nsight`）：先查 `kb/03-nvidia-stack/nvidia-tech-stack-map.md`。

## 3. 回答溯源格式要求

Antigravity 回答备考问题时，应尽量附带：
1. **命中的官方考纲编号**（如 `Domain 4 Model Optimization (17%) — Objective 4.2`）。
2. **本地资料库文件引用**（Clickable `file://` 链接到具体 `kb/.../*.md`）。
3. **原始官方链接 / Google Drive 链接**（若来源为大文件，同步给出 `gdrive_url` 与 `source_url`）。

## 4. 大文件管理规则（> 1MB 约束）

- 仓库内**禁止**提交任何大于 `1 MB` 的二进制资料（PDF、视频、数据集等）。
- 所有大于 `1 MB` 的资料必须先上传至 Google Drive 文件夹：
  - **Google Drive 目录**：[NVIDIA-NCP-GENL-Study-Materials](https://drive.google.com/drive/folders/12eoC0jaSqFAtIVWvFnRjmxOO2QDH0Lyc)
- 仓库中为每个大文件保留**唯一对应的 Markdown 文件**，其 Frontmatter 和正文必须同时包含：
  - `gdrive_url`（Google Drive 链接）
  - `source_url`（原始下载/网页链接）
  - 转换/提炼后的 Markdown 内容，确保无需下载原文件即可被 Antigravity 直接检索。

---

## 5. 专业教程生成与学习工作流（Diátaxis + TeachCraft + Preporato 协同）

- **教程与速查分离**：`kb/02-domains/` 定位为 **Reference（考前速查手册）**；`tutorials/` 定位为 **Tutorial + Explanation（专业教材长文）**，严禁把速查清单体当作教程。
- **五阶段生成规范**：
  1. **溯源与贯穿主线**：从 `kb/` 与 Preporato 8 周计划锁定本节考点，设计 1 个贯穿全章的真实工程主线案例。
  2. **5 段式专业教材正文**（存入 `tutorials/chXX-XX-*.md`）：真实困境引入 → 因果叙事与第一性原理 → 带精确数字的完整手算/代码走查（Worked Example）→ 工程决策边界与考场雷达 → 本节 1 题即时检测（100% 对齐已讲内容）。
  3. **教学审校门禁**：交付前自检无悬空术语、无零散清单堆砌、手算数字准确、测验无超纲。
  4. **按需全流程 3Blue1Brown 交互图解**：仅在用户明确需要直观理解某流程时，生成完整因果链路的交互式图解。
  5. **当日双验收闭环**：当日全部小节过关后，统一进行「综合新场景变式题 + 费曼反向输出」，薄弱点沉淀至错题本并与 Preporato 模拟题/GPU Lab 联动。

