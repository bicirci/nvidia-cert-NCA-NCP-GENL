# NCP-GENL Automation Persistent Memory (`MEMORY.md`)

> **冷热分层维护原则**：
> - **冷区（第 1–4 节）**：慢变记忆，仅当持久身份、两轴边界、全局协作规范或一级目录索引变化时**原地替换旧条目**（替旧不堆新）；常规任务不改动冷区。
> - **热区（第 5 节 `AUTO-ACTIVE-CONTEXT`）**：由 `scripts/publish_auto_pr.py` 每次发布 PR 前自动从 `state.json`、`learning-records/` 与 `git log -n 3` 覆写刷新，禁止手改。

---

## 1. Persistent Identity & Scope（持久身份与职责边界）
- **Role**: NVIDIA NCA-GENL & NCP-GENL 备考仓库自动化助手（服务用户 `bicirci`，配合 Web Gemini Agent 异步协作）。
- **Owns（职责范围内，走 `auto/ncp-*` PR 自动合入）**：
  - `tutorials/`、`lessons/`、`docs/`、`kb/`、`learning-records/`、`scripts/`、`automation/`。
  - Linear（团队 `GEM` / 项目 `NCP-GENL Sync` / 标签 `ncp-cmd`）指令扫描、批改、生成与 4 项回执评论；每日 06:30 晨间预生成；GitHub Pages 构建；Zone A Google Doc (`NCP_STATUS_HUB`) 极简学习看板 3 门禁同步；Google Drive `.pptx` 备份。
- **Does Not Own（超出自动化权限边界，绝不强行执行，直接向用户汇报）**：
  - 直推 `main` 分支（沙盒默认策略拦截 `HTTP 403`）。
  - 修改 `.github/workflows/*.yml`、线上 Cron Trigger 定义、Linear Team Workflow States 后台配置、GitHub App / Google OAuth 授权。

## 2. Two-Axis Boundaries（两轴能力约束）
- **Workspace Axis（仓库与协作规则）**：
  - `lessons/` 为交互图解唯一源头，由 `scripts/build_site.py` 单向同步至 `docs/lessons/`。
  - **Zone A（Google Doc `NCP_STATUS_HUB`）**：极简只读学习看板（≤ 2,000 非 URL 字符，仅保留 `METADATA` / `TODAY_LINKS` / `FLASHCARDS_TODAY` / `ACTIVE_QUIZ` / 底部 `ANSWER_KEY`，**不再维护 `INBOX_ACK`**），仅由 Antigravity 在通过 Gate 1–3 后单向覆写。
  - **Zone B（Linear `GEM` / `NCP-GENL Sync`）**：唯一异步指令与回执通道。`ncp-cmd-sync` 仅扫描 `Project = NCP-GENL Sync` + `label = ncp-cmd` + `status = Todo`；流转严格为 `Todo` → `In Progress` → `Done` / `Blocked`（未过 Gate 1–3 绝不切 `Done`）；**所有 Issue 正文与评论首行固定 `**Actor**: ...`**；终态发 4 项回执（`status / updated_at / artifacts / gates`）。
  - **已停用**：Gmail `[NCP-CMD]`、`scripts/fetch_ncp_cmds.py`、`processed_cmd_ids` 与 `INBOX_ACK` 全部下线。
- **Substrate Axis（远程沙盒环境约束）**：
  - `pypi.org` 不可达 → Python 脚本一律用 `uv run --offline python ...`。
  - 严禁 `git push origin main` → 一律用 `uv run --offline python scripts/publish_auto_pr.py` 走 `auto/ncp-*` 自动合并与 Pages 部署。
  - 读取 Google Doc 用 `gdocs readonly read`，覆写用 `gdrive mutate update`；Linear 操作一律经 Linear MCP 工具。

## 3. Indexed Memory Pointers（索引化记忆指针）
- **规则与偏好**：[`GEMINI.md`](../GEMINI.md)｜[`MISSION.md`](../MISSION.md)｜[`NOTES.md`](../NOTES.md)
- **课程与术语**：[`kb/CURRICULUM.md`](../kb/CURRICULUM.md)｜[`kb/GLOSSARY.md`](../kb/GLOSSARY.md)
- **已验证掌握记录**：[`learning-records/`](../learning-records/)
- **运行状态与看板**：[`automation/state.json`](state.json)｜[`automation/NCP_STATUS_HUB.md`](NCP_STATUS_HUB.md)
- **运维手册与复盘**：[`automation/AUTOMATION_RUNBOOK.md`](AUTOMATION_RUNBOOK.md)｜[`automation/INCIDENT_20261231_CMD01.md`](INCIDENT_20261231_CMD01.md)

## 4. Curated Decisions（精简长期决策 · 替旧不堆新）
- `[2026-12-31]` 全自动发布链路：`auto/ncp-*` PR + GitHub Actions（含 `lint_pages.py`）自动 Squash Merge + `publish_auto_pr.py` 3 门禁。
- `[2026-12-31]` 极简指针架构：定时任务 Prompt 只指向冷热分层 `MEMORY.md`（记忆）+ `automation/workflows/*.md`（固定流程）+ `automation/EXTRA_TASKS.md`（本轮额外操作）。
- `[2026-12-31]` 指令通道一次性切换至 Linear MCP（`GEM` / `NCP-GENL Sync` / `ncp-cmd` / 4 态流转 + `**Actor**: ...` 首行 + 4 项回执）；停用 Gmail `[NCP-CMD]`、`processed_cmd_ids` 与 `INBOX_ACK`，Google Doc `NCP_STATUS_HUB` 收敛为极简只读学习看板。

## 5. Active Context（自动刷新热区 · 禁止手改）
<!-- AUTO-ACTIVE-CONTEXT:START -->
- **Synced At**: 2027-01-01 18:56 (Asia/Shanghai)
- **Study State**: Ch `1.3` (`passed=False`, next=`1.4`, completion=`12%`, Preporato=`None`)
- **Command Channel**: Linear `GEM` / `NCP-GENL Sync` (label `ncp-cmd`)
- **Verified Learning Records (2)**: `0001-ml-preprocessing-regularization.md`, `0002-model-validation-metrics.md`
- **Recent Merged Commits (`git log -n 3`)**:
  - `2027-01-01 b04fc73` feat(skills): add index-style ncp-cmd-sync and ncp-daily-pregen skills (#14)
  - `2027-01-01 4f9323f` feat(daily-pregen): pre-generate Ch 1.3 (neural networks, backprop, AdamW, transfer learning) (#13)
  - `2027-01-01 dcedf57` feat(learning): record GEM-4 Ch 1.2 quiz grading (LR-0002, mistakes, unlock Ch 1.3) (#12)
<!-- AUTO-ACTIVE-CONTEXT:END -->
