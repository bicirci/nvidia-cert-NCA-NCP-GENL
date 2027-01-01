---
name: ncp-cmd-sync
description: Index-style skill for executing the NVIDIA NCA/NCP-GENL Zone B Gmail [NCP-CMD] command sync, grading, and deployment workflow defined in automation/AUTOMATION_RUNBOOK.md.
---

# `ncp-cmd-sync` — Zone B 指令同步与批改索引技能

> **设计原则（Index / Thin Pointer）**：本文件仅作为**索引与路由入口**，不重复拷贝长篇操作细节。每次调用时**必须实时读取下方指针指向的最新版权威规范**，以仓库内最新提交为准。

---

## 1. 权威文档与脚本指针（Source of Truth）

执行前按顺序实时读取以下权威文件（相对仓库根目录 `/home/antigravity/bicirci/nvidia-cert-NCA-NCP-GENL`）：

| 角色 | 文件指针 | 重点定位 |
| :--- | :--- | :--- |
| **标准操作手册（核心 SOP）** | [`automation/AUTOMATION_RUNBOOK.md`](../../../automation/AUTOMATION_RUNBOOK.md) | **第三节 → 任务 1：`ncp-cmd-sync`（完整 6 步模板）** 及第二节 `[NCP-CMD]` 协议 |
| **最高准则与发布硬协议** | [`GEMINI.md`](../../../GEMINI.md) | 三大学习准则、反泄题铁律、**第四节 GitHub 自动化推送与发布硬协议** |
| **状态与上下文** | [`automation/state.json`](../../../automation/state.json)、[`automation/NCP_STATUS_HUB.md`](../../../automation/NCP_STATUS_HUB.md)、[`NOTES.md`](../../../NOTES.md) | `processed_cmd_ids` 幂等去重、当前章节与 `ANSWER_KEY` |
| **教学与 6 卡图解规范** | [`.agents/skills/teach-ncp-genl/SKILL.md`](../teach-ncp-genl/SKILL.md) | 仅当指令涉及 `request_visual_lab` / 教学批改证据门槛时联合读取 |
| **核心执行脚本** | [`scripts/fetch_ncp_cmds.py`](../../../scripts/fetch_ncp_cmds.py)、[`scripts/build_site.py`](../../../scripts/build_site.py)、[`scripts/publish_auto_pr.py`](../../../scripts/publish_auto_pr.py)、[`scripts/sync_status_hub.py`](../../../scripts/sync_status_hub.py) | 拉取去重、构建 Pages、一键 `auto/ncp-*` PR + 3 门禁同步 |

---

## 2. 标准流程（Standard Flow）

默认情况下，严格执行以下索引步骤：

1. **前置对齐**：在仓库根目录执行 `git pull --rebase origin main`，随后读取上表指针文件。
2. **严格按 Runbook 执行**：逐条执行 [`automation/AUTOMATION_RUNBOOK.md`](../../../automation/AUTOMATION_RUNBOOK.md) 中 **「任务 1：`ncp-cmd-sync`」** 的最新完整流程：
   - 认证前置核验（`gmail auth status` / `gdrive auth status`）与 `uv run --offline python scripts/fetch_ncp_cmds.py` 拉取去重（严禁 `is:unread` 过滤）。
   - 无待处理指令（`pending_count == 0`）时汇报 `total_found` 并干净退出，不修改文件。
   - 有待处理指令时按时间顺序分派处理所有 `type`（大小写不敏感：`submit_quiz`、`request_visual_lab` / `GENERATE_INTERACTIVE_LESSON` / `UPGRADE_SKILL_AND_REGENERATE_LESSON`、`log_preporato`、`request_tutorial`、`update_plan`、`BUGFIX_AUDIT_AND_REDEPLOY` 等）。
3. **构建与一键发布**：按 [`GEMINI.md`](../../../GEMINI.md) 第四节，运行 `uv run --offline python scripts/build_site.py` 后，统一通过 `uv run --offline python scripts/publish_auto_pr.py` 走 `auto/ncp-*` 分支自动合并与 Gate 1–3 核验，全部通过后覆写 Zone A Google Doc。
4. **结构化汇报**：按 Runbook 第 6 步输出精简汇总（认证状态、`total_found` vs `pending_count`、已处理 `cmd_id`、PR 号与合并后 `main` SHA、产出链接及 Gate 1–3 状态）。

---

## 3. 扩展流程（Extra / Optional Flows）

仅当用户在调用本 Skill 时**显式提出对应需求**时触发，不改变默认标准流程的幂等性：

- **Extra A — 只查不改（Dry-Run / Inspect Only）**：
  - 触发词示例：“只检查有没有新 `[NCP-CMD]` 邮件 / dry-run”。
  - 行为：仅执行认证检查与 `scripts/fetch_ncp_cmds.py`，列出待处理指令摘要后立即停止，不修改任何文件、不创建 PR、不更新 Google Doc。
- **Extra B — 过关后串行触发每日预生成（Chain to `ncp-daily-pregen`）**：
  - 触发词示例：“同步邮件，如果过关直接生成下一章”。
  - 行为：先完整走完本 Skill 的标准流程（含 `publish_auto_pr.py` 过门禁）；若本轮 `submit_quiz` 将 `automation/state.json` 中的 `current_chapter_passed` 更新为 `true`，立即调用 [`ncp-daily-pregen`](../ncp-daily-pregen/SKILL.md) Skill 继续预生成下一章。
- **Extra C — 指定 `cmd_id` 补跑或定向修复（Targeted Replay / Hotfix）**：
  - 触发词示例：“重跑 `CMD-xxxxxxxx-xx`”或“修复上次失败的部署门禁”。
  - 行为：按用户指定的 `cmd_id` 或修复范围执行，并在 `automation/state.json` 的 `inbox_ack_recent` 中如实记录补跑结果；发布仍须严格走 `scripts/publish_auto_pr.py` 全量 3 门禁。
- **Extra D — 视觉交互课联合委派（Visual Lab Delegation）**：
  - 触发条件：待处理指令包含 `request_visual_lab`、`GENERATE_INTERACTIVE_LESSON` 或 `UPGRADE_SKILL_AND_REGENERATE_LESSON`。
  - 行为：加载 [`.agents/skills/teach-ncp-genl/SKILL.md`](../teach-ncp-genl/SKILL.md) 的 6 卡纯 SVG 交互图解规范（0 `<canvas>`、移动端友好、双语术语、`<meta name="ncp-cmd-id" ...>` 标记），在 `lessons/` 生成并通过 `build_site.py` 同步至 `docs/lessons/`。

---

## 4. 不可违背红线（Guardrail Anchors）

详细约束以 [`GEMINI.md`](../../../GEMINI.md) 与 [`automation/AUTOMATION_RUNBOOK.md`](../../../automation/AUTOMATION_RUNBOOK.md) 为准，以下四项为快速防呆核对：

1. **时区统一**：所有时间戳一律使用北京时间（`Asia/Shanghai`, UTC+8）。
2. **离线执行**：仓库 Python 脚本一律使用 `uv run --offline python ...`。
3. **严禁直推 `main`**：绝不执行 `git push origin main`，必须经 `scripts/publish_auto_pr.py` 走 `auto/ncp-*` 自动合并。
4. **反假 `DONE`**：Gate 1–3 任一门禁未通过时，严禁在 Zone A Google Doc 中标记 `DONE`，必须如实上报精确错误。
