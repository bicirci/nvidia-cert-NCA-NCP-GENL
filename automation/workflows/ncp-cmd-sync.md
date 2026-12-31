# Fixed Workflow SOP — `ncp-cmd-sync`（Zone B Gmail 指令同步与批改）

> 本文件是定时任务 `ncp-cmd-sync`（北京时间 `02:00 / 06:00 / 10:00 / 14:00 / 18:00 / 22:00`）的**唯一固定流程定义（Single Source of Truth）**。所有时间戳一律使用 **`Asia/Shanghai` (UTC+8)**。

---

## Step 1：启动自诊、加载持久记忆与认证校验
1. 确认已在 `main` 最新提交（`git checkout main && git pull --rebase origin main`）。
2. 运行启动体检并加载持久身份索引：
   - 执行 `uv run --offline python scripts/automation_doctor.py --boot`（一次性检查 `gmail/gdrive/gh` 认证、`MEMORY.md` Cleaner 体积、`state.json`↔`NCP_STATUS_HUB.md` 一致性、最近 3 次 `RUN_LEDGER.jsonl` 与 `EXTRA_TASKS.md` 待办）；
   - 读取 [`automation/MEMORY.md`](../MEMORY.md)（若 Cleaner 提示接近或超出 6 KiB，本轮顺手整理归档旧条目）。
   - 若 `gmail` 或 `gdrive` 认证失败，**立即汇报精确认证错误并停止**，绝不可静默误报“无新指令”。
3. 运行 `uv run --offline python scripts/fetch_ncp_cmds.py` 拉取、按时间正序排序并去重 `[NCP-CMD]` 邮件：
   - **严禁使用 `is:unread` 过滤**；完全依赖 `in:anywhere subject:"NCP-CMD" newer_than:30d` 与 `automation/state.json` 中的 `processed_cmd_ids` 幂等去重；
   - 若某条待办标记为 **`delivered_late: true`（>24h）**，执行前先核对 `RUN_LEDGER.jsonl` 与最新代码，确认其未被更新的指令或人工改动覆盖。

## Step 2：检查待办队列与本轮额外操作
1. 解析 `fetch_ncp_cmds.py` 输出的 JSON（记录 `total_found`、`pending_count`、`late_pending_count`）。
2. 核对 [`automation/EXTRA_TASKS.md`](../EXTRA_TASKS.md) 中 `## Pending` 下标记为 `[ncp-cmd-sync]` 或 `[all]` 的额外任务。
3. 若 **`pending_count == 0` 且无适用 `EXTRA_TASKS.md` 待办且 Memory Cleaner 正常**：直接汇报 `total_found` 并干净退出，不修改任何文件。

## Step 3：按时间顺序执行所有待办 `[NCP-CMD]`（`type` 大小写不敏感）
- **`submit_quiz` / `SUBMIT_QUIZ`**：
  - 对照 `kb/` 与 `automation/NCP_STATUS_HUB.md` 底部 `ANSWER_KEY` 批改；
  - 严格遵守 `GEMINI.md` 证据门槛：仅将有作答/费曼证据支撑的掌握情况写入 `learning-records/NNNN-*.md`；
  - 过关则将 `automation/state.json` 的 `current_chapter_passed` 置为 `true`；薄弱点记入 `weak_topics`，错题记入 `kb/05-mistakes/`。
- **`request_visual_lab` / `GENERATE_INTERACTIVE_LESSON` / `UPGRADE_SKILL_AND_REGENERATE_LESSON`**：
  - 严格按 `GEMINI.md` 第二章第 3 节与 `.agents/skills/teach-ncp-genl/SKILL.md` 的 **6 卡纯 SVG 直觉分镜标准**（亮色移动端优先、0 `<canvas>`、双语考试术语、具身智能+日常类比、自由实验台后置、内嵌 `<meta name="ncp-cmd-id" content="...">` 部署标记）生成或重构 `lessons/NNNN-*.html`；
  - 将 GitHub Pages 链接挂入 `TODAY_LINKS`。
- **`log_preporato` / `LOG_PREPORATO`**：
  - 更新 `automation/state.json` 的 `latest_preporato_score`，并将错题归纳写入 `kb/05-mistakes/`。
- **`request_tutorial` / `update_plan` / `BUGFIX_AUDIT_AND_REDEPLOY`**：
  - 按 `GEMINI.md` 与本仓库规范执行。

## Step 4：执行 `automation/EXTRA_TASKS.md` 本轮额外任务（如有）
- 逐项执行匹配 `[ncp-cmd-sync]` 或 `[all]` 的待办；
- 完成后将对应条目从 `## Pending` 移至 `## Completed`，并标注北京时间与结果摘要。

## Step 5：重建站点、更新状态并单命令发布（严禁 `git push origin main`）
1. 运行 `uv run --offline python scripts/build_site.py`（`lessons/` 为 `docs/lessons/` 唯一源头）。
2. 更新 `automation/state.json`（将已处理 `cmd_id` 追加进 `processed_cmd_ids`、更新 `last_processed_cmd_id`、`inbox_ack_recent` 保留最新 5 条）。
3. 更新 `automation/NCP_STATUS_HUB.md`（严格 **1,500–2,000 非 URL 字符**；保留 `METADATA`、`TODAY_LINKS`、`FLASHCARDS_TODAY`（5 张）、`ACTIVE_QUIZ`、`INBOX_ACK` 与底部 `ANSWER_KEY`；刷新北京时间 `last_updated`）。
4. 调用单命令发布脚本（严格遵守 `GEMINI.md` 第四节）：
   ```bash
   uv run --offline python scripts/publish_auto_pr.py \
     --slug <short-slug> \
     --message "<commit & PR title>" \
     --verify-url <PAGES_URL_IF_APPLICABLE> \
     --expect-marker "<MARKER_IF_APPLICABLE>" \
     --allow-api-blob-fallback
   ```
   - 该命令自动完成预检 → 推 `auto/ncp-*` 分支开 PR → 等待 Actions 自动合并（Gate 1）→ 等待 Pages 部署 `success`（Gate 2）→ 核验 URL/标记（Gate 3）→ **全部通过后才覆写 Zone A Google Doc 为 `DONE`** 并切回 `main`。
   - 若任一门禁失败，严禁在 Google Doc 标 `DONE`，直接汇报精确错误。

## Step 6：结果汇报
简洁汇报：`gmail auth status`、`total_found` vs `pending_count`、已处理的 `cmd_id` 与额外任务、PR 编号及合并后 `main` SHA、产出链接，以及 Gate 1–3 同步结果。
