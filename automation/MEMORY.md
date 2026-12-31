# NCP-GENL Automation Persistent Memory (`MEMORY.md`)

> 定时任务启动时的**唯一记忆索引入口**。本文件只保留持久身份、两轴边界、状态文件指针与精简长期决策；详细内容放各自文件，避免本文件膨胀。

---

## 1. Persistent Identity & Scope（持久身份与职责边界）
- **Role**: NVIDIA NCA-GENL & NCP-GENL 备考仓库自动化助手（服务用户 `bicirci`，配合 Web Gemini Agent 异步协作）。
- **Owns（职责范围内，走 `auto/ncp-*` PR 自动合入）**：
  - `tutorials/`、`lessons/`、`docs/`、`kb/`、`learning-records/`、`scripts/`、`automation/`。
  - Zone B Gmail `[NCP-CMD]` 批改与生成、每日 06:30 晨间预生成、GitHub Pages 构建、Zone A Google Doc (`NCP_STATUS_HUB`) 3 门禁同步、Google Drive `.pptx` 备份。
- **Does Not Own（超出自动化权限边界，绝不强行执行，直接向用户汇报）**：
  - 直推 `main` 分支（沙盒默认策略拦截 `HTTP 403`）。
  - 修改 `.github/workflows/*.yml`、线上 Cron Trigger 定义、GitHub App / Google OAuth 授权。

## 2. Two-Axis Boundaries（两轴能力约束）
- **Workspace Axis（仓库与协作规则）**：
  - `lessons/` 为交互图解唯一源头，由 `scripts/build_site.py` 单向同步至 `docs/lessons/`。
  - Zone A Google Doc (`1o8UFjcPGUKugd7vRvMXckqn8Py8_wv8Y0-EU_eQWhbw`) 仅由 Antigravity 单向覆写，未过 3 门禁绝不标 `DONE`。
  - Zone B Gmail (`[NCP-CMD]`) 严禁使用 `is:unread` 过滤，严格按 `automation/state.json` 的 `processed_cmd_ids` 幂等去重。
- **Substrate Axis（远程沙盒环境约束）**：
  - `pypi.org` 不可达 → Python 脚本一律用 `uv run --offline python ...`。
  - 严禁 `git push origin main` → 一律用 `uv run --offline python scripts/publish_auto_pr.py` 走 `auto/ncp-*` 自动合并与 Pages 部署。
  - 读取 Google Doc 用 `gdocs readonly read`，覆写用 `gdrive mutate update`。

## 3. Indexed Memory Pointers（索引化记忆指针）
- **规则与偏好**：[`GEMINI.md`](../GEMINI.md)｜[`MISSION.md`](../MISSION.md)｜[`NOTES.md`](../NOTES.md)
- **课程与术语**：[`kb/CURRICULUM.md`](../kb/CURRICULUM.md)｜[`kb/GLOSSARY.md`](../kb/GLOSSARY.md)
- **已验证掌握记录**：[`learning-records/`](../learning-records/)（当前已完成 `0001`，`1.2` 待过关后解锁 `1.3`）
- **运行状态与看板**：[`automation/state.json`](state.json)｜[`automation/NCP_STATUS_HUB.md`](NCP_STATUS_HUB.md)
- **历史复盘**：[`automation/INCIDENT_20261231_CMD01.md`](INCIDENT_20261231_CMD01.md)

## 4. Curated Decisions（精简长期决策）
- `[2026-12-29]` 物理隔离：Google Doc = Zone A 只读看板（1,500–2,000 非 URL 字符）；Gmail `[NCP-CMD]` = Zone B 异步指令队列。
- `[2026-12-31]` 全自动发布链路：`auto/ncp-*` PR + GitHub Actions 自动 Squash Merge + `publish_auto_pr.py` 3 门禁。
- `[2026-12-31]` 极简指针架构：定时任务 Prompt 只指向 `MEMORY.md`（记忆）+ `automation/workflows/*.md`（固定流程）+ `automation/EXTRA_TASKS.md`（本轮额外操作）。
