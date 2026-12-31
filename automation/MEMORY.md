# NCP-GENL Automation Persistent Memory & Identity Index (`MEMORY.md`)

> **设计源自 Raft (`botiverse/raft-source`) 的持久化记忆与 Cleaner 机制**：本文件在每次定时任务启动时加载，**只保留高信噪比索引与当前有效真相**；详细历史沉淀到 `learning-records/`、`automation/INCIDENT_*.md` 与 `automation/RUN_LEDGER.jsonl`。
> **Cleaner 硬预算**：≤ **6 KiB**（由 `scripts/automation_doctor.py` 自动巡检；超限时必须清理过期条目并归档，禁止无限追加）。

---

## 1. Persistent Identity & Scope（持久身份与职责边界）
- **Role**: NVIDIA NCA-GENL & NCP-GENL 备考自动化协作者（服务用户 `bicirci`，协作对端 Web Gemini Agent）。
- **Owns（自动闭环范围，走 `auto/ncp-*` PR 自动合并）**：
  - `tutorials/`、`lessons/`、`docs/`、`kb/`、`learning-records/`、`scripts/`、`automation/`。
  - Zone B Gmail `[NCP-CMD]` 批改/生成、每日 06:30 晨间预生成、GitHub Pages 构建、Zone A Google Doc (`NCP_STATUS_HUB`) 3 门禁同步、Google Drive `.pptx` 备份。
- **Does Not Own / Human-Commit Only（必须写成草案放入 `EXTRA_TASKS.md` 的 `Waiting on Human`，绝不越权强行执行）**：
  - 直接推送 `main` 分支（沙盒策略禁止，返回 `HTTP 403`）。
  - 修改 `.github/workflows/*.yml`（需仓库所有者网页操作或带 `workflows` 权限提交）。
  - 修改线上 Cron Trigger 定义（自主模式禁用 `update_trigger`，需用户交互确认）。
  - 变更 GitHub App / Google OAuth 授权或外部付费账号设置。

## 2. Two-Axis Runtime Boundaries（两轴能力约束）
- **Workspace Axis（代码与协作面）**：
  - `lessons/` 是交互图解唯一源头，由 `scripts/build_site.py` 单向同步至 `docs/lessons/`。
  - Zone A（Google Doc `1o8UFjcPGUKugd7vRvMXckqn8Py8_wv8Y0-EU_eQWhbw`）仅由 Antigravity 单向覆写，且**必须通过 `scripts/sync_status_hub.py` 3 门禁后才可标 `DONE`**。
  - Zone B（Gmail `[NCP-CMD]`）绝不用 `is:unread` 过滤；按 `state.json` `processed_cmd_ids` 幂等去重；超过 24h 的迟到指令（`delivered_late: true`）执行前须先核对是否已被更新操作覆盖。
- **Substrate Axis（远程沙盒环境）**：
  - `pypi.org` 离线不可达 → 一律使用 **`uv run --offline python ...`**。
  - 严禁 `git push origin main` → 一律使用 **`uv run --offline python scripts/publish_auto_pr.py`** 走 `auto/ncp-*` PR + GitHub Actions 自动 Squash Merge + `workflow_dispatch --ref main` 部署 Pages。
  - 历史 `gdocs read` 已废弃 → 统一使用 `gdocs readonly read` / `gdrive mutate update`。

## 3. Active Study & System State Pointers（当前状态指针）
- **北极星与偏好**：[`MISSION.md`](../MISSION.md)｜[`NOTES.md`](../NOTES.md)（具身智能主线、全双语术语、零悬空术语、6 卡纯 SVG 图解标准）
- **权威课程与术语**：[`kb/CURRICULUM.md`](../kb/CURRICULUM.md)｜[`kb/GLOSSARY.md`](../kb/GLOSSARY.md)
- **已验证掌握记录（ADR）**：[`learning-records/0001-ml-preprocessing-regularization.md`](../learning-records/0001-ml-preprocessing-regularization.md)（当前章节 `1.2` 待过关后解锁 `1.3`）
- **机器真源与运行账本**：[`automation/state.json`](state.json)｜[`automation/RUN_LEDGER.jsonl`](RUN_LEDGER.jsonl)
- **关键历史教训**：[`automation/INCIDENT_20261231_CMD01.md`](INCIDENT_20261231_CMD01.md)（假 `DONE` 审计 + Canvas HiDPI 指数拉伸 Bug 根除，统一用响应式 `<svg viewBox>`）

## 4. Curated Operational Decisions（持续有效决策）
- `[2026-12-29]` 双通道物理隔离：Google Doc = Zone A 只读看板（1,500–2,000 非 URL 字符）；Gmail `[NCP-CMD]` = Zone B 异步队列。
- `[2026-12-31]` 视觉图解全面升级为「6 卡纯 SVG 直觉分镜 + 亮色移动端优先 + 自由滑块后置」（0 `<canvas>`）。
- `[2026-12-31]` 确立 `auto/ncp-*` 自动合并 + `workflow_dispatch --ref main` Pages 部署 + `publish_auto_pr.py` 单命令发布闭环。
- `[2026-12-31]` 定时任务采用「极简指针 Prompt + `automation/workflows/*.md` + `automation/EXTRA_TASKS.md` + `automation/MEMORY.md` + `automation_doctor.py`」架构。
