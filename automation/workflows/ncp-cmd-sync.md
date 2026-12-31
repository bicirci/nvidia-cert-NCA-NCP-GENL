# Fixed Workflow SOP — `ncp-cmd-sync`（Linear 指令同步、执行与回执）

> 本文件是定时任务 `ncp-cmd-sync`（北京时间 `02:00 / 06:00 / 10:00 / 14:00 / 18:00 / 22:00`）的**唯一固定流程定义（Single Source of Truth）**。所有时间戳一律使用 **`Asia/Shanghai` (UTC+8)**。
>
> **通道声明**：自 `2026-12-31` 起全面采用 **Linear MCP**（团队 `GEM` / 项目 `NCP-GENL Sync` / 标签 `ncp-cmd` / 状态 `Todo`）作为唯一指令与回执通道；**Gmail `[NCP-CMD]`、`scripts/fetch_ncp_cmds.py`、`processed_cmd_ids` 与 `INBOX_ACK` 均已停用**。

---

## Step 1：同步仓库、加载记忆与通道校验
1. 确认已在 `main` 最新提交：`git checkout main && git pull --rebase origin main`。
2. 读取 [`automation/MEMORY.md`](../MEMORY.md) 与 [`automation/state.json`](../state.json)（获取 `linear` 团队/项目/标签/状态 ID）。
3. 校验通道连通性：
   - 调用 Linear MCP `GetCurrentUser` 验证已登录；
   - 若本轮涉及同步 Zone A Google Doc，校验 `gdrive auth status`；
   - 任一认证失败立即汇报精确错误并停止，绝不可静默误报“无待办”。

## Step 2：扫描 Linear 待办 Issue 与 `EXTRA_TASKS.md`
1. 调用 Linear MCP `ListIssues` 扫描待办指令：
   - `view`: `{ "type": "Project", "projectId": "3d09eef9-39a3-460f-94cb-e37957573f5d" }`（团队 `GEM` · 项目 `NCP-GENL Sync`）
   - `filter`: `{ "status": { "$is": "Todo" }, "labels": { "$any": "ncp-cmd" } }`
   - `orderBy`: `"createdAt"`, `orderDirection`: `"ASC"`
   - `select`: `id`, `identifier`, `title`, `description`, `status`, `labels`, `createdAt`, `url`
2. 检查 [`automation/EXTRA_TASKS.md`](../EXTRA_TASKS.md) 中 `## Pending` 下标记为 `[ncp-cmd-sync]` 或 `[all]` 的额外任务。
3. 若 **Linear `Todo` + `ncp-cmd` 数量为 `0` 且无适用 `EXTRA_TASKS.md` 待办**：直接汇报 `pending_issues: 0` 并干净退出，不修改任何文件。

## Step 3：接单流转与身份留痕铁律（`Todo` → `In Progress`）
> **身份首行铁律**：所有新建/更新的 Issue 正文与每一条评论，**第一行必须固定写明 `**Actor**: ...`**（发起方：`**Actor**: Web Gemini (Main Agent)` / `**Actor**: User`；定时任务：`**Actor**: Antigravity (ncp-cmd-sync)` / `**Actor**: Antigravity (ncp-daily-pregen)`；交互会话：`**Actor**: Antigravity (interactive)`）。

按 `createdAt ASC` 顺序逐条认领每条待办 Issue：
1. 调用 `UpdateIssue` 将状态从 `Todo` 置为 `In Progress`（`8ba5c71d-bd1a-4af1-913d-11f883ec14dc`）。
2. 调用 `PostComment` 留下接单记录：
   ```markdown
   **Actor**: Antigravity (ncp-cmd-sync)

   已接单（`Todo` → `In Progress`），开始执行。
   - `accepted_at`: YYYY-MM-DD HH:MM (Asia/Shanghai)
   ```

## Step 4：按标签与正文要求执行任务
结合 Issue 标签（`quiz-grade` / `lesson` / `ci-fix` 等）与正文需求逐项执行：
- **`quiz-grade`（答题批改与费曼验收）**：
  - 对照 `kb/` 与 `automation/NCP_STATUS_HUB.md` 底部 `ANSWER_KEY` 批改；
  - 严格遵守 `GEMINI.md` 证据门槛：仅将有作答/费曼证据支撑的掌握情况写入 `learning-records/NNNN-*.md`；
  - 过关则将 `automation/state.json` 的 `current_chapter_passed` 置为 `true`；错题与薄弱点写入 `kb/05-mistakes/` 并刷新 `NCP_STATUS_HUB.md` 的 `weak_topics`。
- **`lesson`（交互图解或专业教程）**：
  - 交互图解严格遵循 `GEMINI.md` 第二章第 3 节与 `.agents/skills/teach-ncp-genl/SKILL.md` 的 **≤ 3 卡纯 SVG 直觉图解标准**（先讲人话再画图、0 `<canvas>`、无缺字 Unicode、全站统一顶栏 `data-ncp-nav="v1"`、内嵌 `<meta name="ncp-cmd-id" content="<ISSUE_IDENTIFIER>">` 部署标记）；
  - 专业教程遵循 6 段式规范写入 `tutorials/chXX-XX-*.md`，并挂入 `TODAY_LINKS`。
- **`ci-fix`（CI / 构建 / Lint / Pages 修复）**：
  - 定位根因并修复，确保 `uv run --offline python scripts/lint_pages.py` 与 `scripts/build_site.py` 全通过。
- **其他类型（如 `log_preporato`、`update_plan`、通用研究/文档任务）**：
  - 按 `GEMINI.md` 与本仓库规范执行。
- **阻塞处理（信息不足 / 需人工决策 / 超出权限边界）**：
  - 不强行猜测；调用 `UpdateIssue` 追加 `needs-input` 标签，并将状态切至 `Blocked`（若 `GEM` 尚未在 Linear 界面新增 `Blocked` 状态，则暂保持 `In Progress` 并在回执中注明）；发送 `status: BLOCKED` 的 4 项回执评论。
- **本轮额外任务**：
  - 执行 `automation/EXTRA_TASKS.md` 中匹配的 `[ncp-cmd-sync]` / `[all]` 条目，完成后移至 `## Completed` 并标注北京时间与结果摘要。

## Step 5：重建站点、刷新极简看板并单命令发布（严禁 `git push origin main`）
若本轮修改了仓库文件：
1. 运行 `uv run --offline python scripts/build_site.py`（`lessons/` 为 `docs/lessons/` 唯一源头）。
2. 按需更新 `automation/state.json` 与极简学习看板 `automation/NCP_STATUS_HUB.md`（严格 **≤ 2,000 非 URL 字符**；仅保留 `METADATA`、`TODAY_LINKS`、`FLASHCARDS_TODAY`、`ACTIVE_QUIZ` 与底部 `ANSWER_KEY`，**不写入 `INBOX_ACK`**；刷新北京时间 `last_updated`）。
3. **`automation/MEMORY.md` 维护原则**：仅当本轮改变了长期身份、两轴边界或全局协作规范时，顺手**原地替换**冷区旧条目；常规任务不改动冷区，热区 `AUTO-ACTIVE-CONTEXT` 由 `publish_auto_pr.py` 自动刷新。
4. 调用单命令发布脚本（严格遵守 `GEMINI.md` 第四节）：
   ```bash
   uv run --offline python scripts/publish_auto_pr.py \
     --slug <short-slug> \
     --message "<commit & PR title>" \
     [--verify-url <PAGES_URL> --expect-marker "<MARKER>"] \
     --allow-api-blob-fallback
   ```
   - 自动完成本地预检（含 `lint_pages.py`）→ 推 `auto/ncp-*` 分支开 PR → 等待 Actions 自动合并（Gate 1）→ 等待 Pages 部署 `success`（Gate 2）→ 核验 URL/标记（Gate 3）→ 覆写 Zone A 极简学习看板 Google Doc → 切回 `main`。
   - **反假 `Done` 铁律**：凡涉及仓库/Pages 发布的 Issue，未全部通过 Gate 1–3 之前**严禁**将 Linear Issue 标为 `Done`。

## Step 6：Linear 终态更新与 4 项回执评论（`In Progress` → `Done` / `Blocked`）
1. 全部验证/门禁通过后：
   - 调用 `UpdateIssue` 将状态置为 `Done`（`3a7d8066-c4ef-4b78-9b5b-7e27d35f13c0`）；
   - 调用 `PostComment` 发送固定 4 项回执（首行固定 `**Actor**: Antigravity (ncp-cmd-sync)`）：
     ```markdown
     **Actor**: Antigravity (ncp-cmd-sync)

     - `status`: DONE
     - `updated_at`: YYYY-MM-DD HH:MM (Asia/Shanghai)
     - `artifacts`: <PR URL / main SHA / Pages URL / 变更文件路径>
     - `gates`: <lint_pages.py + Gate 1–3 核验结果>
     ```
2. 若任一门禁失败或执行受阻：
   - 严禁切至 `Done`；保留 `In Progress` 或切至 `Blocked` 并挂 `needs-input` 标签；
   - 发送 `status: FAILED` 或 `status: BLOCKED` 的 4 项回执评论，写明精确报错与下一步所需输入。

## Step 7：结果汇报
简洁汇报：Linear MCP 连通状态、扫描到的待办 Issue 数量与处理明细（Issue 编号 + 终态）、执行的额外任务、PR 编号与合并后 `main` SHA、产出链接，以及 Gate 1–3 核验结果。
