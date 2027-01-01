---
name: ncp-daily-pregen
description: Index-style skill for executing the NVIDIA NCA/NCP-GENL daily chapter pre-generation and review nudge workflow defined in automation/AUTOMATION_RUNBOOK.md.
---

# `ncp-daily-pregen` — 每日教程预生成与复习刷新索引技能

> **设计原则（Index / Thin Pointer）**：本文件仅作为**索引与路由入口**，不重复拷贝长篇操作细节。每次调用时**必须实时读取下方指针指向的最新版权威规范**，以仓库内最新提交为准。

---

## 1. 权威文档与脚本指针（Source of Truth）

执行前按顺序实时读取以下权威文件（相对仓库根目录 `/home/antigravity/bicirci/nvidia-cert-NCA-NCP-GENL`）：

| 角色 | 文件指针 | 重点定位 |
| :--- | :--- | :--- |
| **标准操作手册（核心 SOP）** | [`automation/AUTOMATION_RUNBOOK.md`](../../../automation/AUTOMATION_RUNBOOK.md) | **第三节 → 任务 2：`ncp-daily-pregen`** 及第一节物理隔离/目录 ID |
| **最高准则与发布硬协议** | [`GEMINI.md`](../../../GEMINI.md) | 三大学习准则、6 段式教程结构、反泄题铁律、**第四节发布硬协议** |
| **课程与状态上下文** | [`MISSION.md`](../../../MISSION.md)、[`NOTES.md`](../../../NOTES.md)、[`kb/CURRICULUM.md`](../../../kb/CURRICULUM.md)、[`kb/GLOSSARY.md`](../../../kb/GLOSSARY.md)、[`automation/state.json`](../../../automation/state.json) | `current_chapter_passed`、`next_chapter`、统一术语口径与教学偏好 |
| **教学与图解规范** | [`.agents/skills/teach-ncp-genl/SKILL.md`](../teach-ncp-genl/SKILL.md) | ZPD 定位、间隔抽查、按需 6 卡交互图解规范 |
| **核心执行脚本** | [`scripts/build_site.py`](../../../scripts/build_site.py)、[`scripts/build_pptx.py`](../../../scripts/build_pptx.py)、[`scripts/publish_auto_pr.py`](../../../scripts/publish_auto_pr.py)、[`scripts/sync_status_hub.py`](../../../scripts/sync_status_hub.py) | 构建静态站/HTML PPT/闪卡、生成 `.pptx` 备份、一键 `auto/ncp-*` 发布 |

---

## 2. 标准流程（Standard Flow）

默认情况下，严格执行以下索引步骤：

1. **前置对齐**：在仓库根目录执行 `git pull --rebase origin main`，随后读取上表指针文件。
2. **严格按 Runbook 分支执行**：根据 [`automation/state.json`](../../../automation/state.json) 中的 `current_chapter_passed`，逐条执行 [`automation/AUTOMATION_RUNBOOK.md`](../../../automation/AUTOMATION_RUNBOOK.md) 中 **「任务 2：`ncp-daily-pregen`」** 的最新完整逻辑：
   - **`current_chapter_passed == false`（尚未过关分支）**：不跳跃新章节；仅刷新 [`automation/NCP_STATUS_HUB.md`](../../../automation/NCP_STATUS_HUB.md) 的北京时间 `last_updated` 与温和复习提示，通过 `scripts/publish_auto_pr.py --slug daily-nudge-<YYYYMMDD>` 走 `auto/ncp-*` 自动合并与 3 门禁同步 Google Doc。
   - **`current_chapter_passed == true`（已过关推进分支）**：按 [`GEMINI.md`](../../../GEMINI.md) 6 段式专业教程规范 + 具身智能主线 + 全双语考试术语 + 零悬空术语，生成 `next_chapter` 教程（`tutorials/chXX-XX-*.md`）、更新 [`kb/GLOSSARY.md`](../../../kb/GLOSSARY.md)、更新站点与 PPTX 构建脚本生成当日滑动 HTML PPT / 5 张翻页闪卡 / `.pptx` 并上传至 Runbook 指定的 Google Drive 目录、更新 `automation/state.json` 与 `automation/NCP_STATUS_HUB.md`（1,500–2,000 非 URL 字符，含反泄题等长新题 + 历史间隔抽查 + 底部 `ANSWER_KEY`）。
3. **构建与一键发布**：运行 `uv run --offline python scripts/build_site.py` 后，统一通过 `uv run --offline python scripts/publish_auto_pr.py`（带 `--verify-url`、`--expect-marker`、`--allow-api-blob-fallback`）自动合入 `main`、部署 GitHub Pages 并过 3 门禁同步 Zone A Google Doc。
4. **结构化汇报**：汇报本轮走的是 `nudge` 分支还是 `next_chapter` 预生成分支、产出文件/URL/Drive 备份链接、PR 号与合并后 `main` SHA 及 Gate 1–3 状态。

---

## 3. 扩展流程（Extra / Optional Flows）

仅当用户在调用本 Skill 时**显式提出对应需求**时触发，不改变默认标准流程的守门机制：

- **Extra A — 前置先同步指令（Pre-Sync Gmail First）**：
  - 触发词示例：“先收一下邮件看看我过没过关，再决定要不要预生成下一章”。
  - 行为：先调用 [`ncp-cmd-sync`](../ncp-cmd-sync/SKILL.md) Skill 完成 `[NCP-CMD]` 批改与状态落盘，再读取更新后的 `automation/state.json` 执行本 Skill 标准流程。
- **Extra B — 显式指定章节 / 覆盖过关门禁（Explicit Chapter Override）**：
  - 触发词示例：“跳过检查，直接预生成第 X.Y 章”。
  - 行为：仅在用户明确授权时忽略 `current_chapter_passed == false` 限制，按 `true` 分支生成指定章节，并在汇报及 `automation/state.json` 备注中显式标明系人工覆盖推进。
- **Extra C — 单项产物定向重跑（Partial Deliverable Regen）**：
  - 触发词示例：“只重生成今日 `.pptx` 并上传 Drive”或“只刷新今日 5 张闪卡和 `NCP_STATUS_HUB.md`”。
  - 行为：复用现有 `tutorials/` 教程内容，仅重跑指定产物（PPTX / 闪卡 / HTML 站 / Status Hub），最终仍须通过 `scripts/build_site.py` 与 `scripts/publish_auto_pr.py` 完成校验与发布。
- **Extra D — 附带 6 卡交互图解（Optional Visual Lab Bundle）**：
  - 触发词示例：“生成下一章的同时，顺便给核心难点做个 6 卡交互图解”。
  - 行为：联合读取 [`.agents/skills/teach-ncp-genl/SKILL.md`](../teach-ncp-genl/SKILL.md)，按 6 卡纯 SVG 标准在 `lessons/NNNN-*.html` 生成交互课，并在 `NCP_STATUS_HUB.md` 的 `TODAY_LINKS` 与 Pages 首页一并挂载。

---

## 4. 不可违背红线（Guardrail Anchors）

详细约束以 [`GEMINI.md`](../../../GEMINI.md) 与 [`automation/AUTOMATION_RUNBOOK.md`](../../../automation/AUTOMATION_RUNBOOK.md) 为准，以下四项为快速防呆核对：

1. **时区与字数预算**：所有时间戳用北京时间（`Asia/Shanghai`, UTC+8）；`automation/NCP_STATUS_HUB.md` 严格控制 ≤ 2,000 非 URL 字符。
2. **离线与大文件约束**：Python 脚本一律 `uv run --offline python ...`；> 1MB 文件（如 `.pptx`/PDF）严禁入 Git，必须上传 Google Drive 并在 Markdown 中留存链接。
3. **严禁直推 `main`**：绝不执行 `git push origin main`，必须经 `scripts/publish_auto_pr.py` 走 `auto/ncp-*` 自动合并。
4. **反假 `DONE`**：Gate 1–3 任一门禁未通过时，严禁将 Zone A Google Doc 更新为最终完成态，必须如实上报精确错误。
