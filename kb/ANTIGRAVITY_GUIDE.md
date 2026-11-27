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
