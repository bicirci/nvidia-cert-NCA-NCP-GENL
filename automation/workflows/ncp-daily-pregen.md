# Fixed Workflow SOP — `ncp-daily-pregen`（每日晨间 06:30 预生成）

> 本文件是定时任务 `ncp-daily-pregen`（每日北京时间 `06:30`）的**唯一固定流程定义（Single Source of Truth）**。所有时间戳一律使用 **`Asia/Shanghai` (UTC+8)**。

---

## Step 1：同步仓库与记忆加载
1. 确认已在 `main` 最新提交（`git checkout main && git pull --rebase origin main`）。
2. 读取 [`automation/MEMORY.md`](../MEMORY.md) 及其中索引的进度文件（`GEMINI.md`、`MISSION.md`、`NOTES.md`、`kb/CURRICULUM.md`、`kb/GLOSSARY.md`、`learning-records/`、`automation/state.json`）。
3. 校验 `gdrive auth status`（若需上传 `.pptx` 备份或同步 Google Doc，未登录时立即报错退出）。

## Step 2：按 `current_chapter_passed` 分流执行

### 分支 A：`current_chapter_passed == false`（前一天尚未过关）
- **严禁跳跃新章节**。
- 仅刷新 `automation/NCP_STATUS_HUB.md` 中的 `last_updated`（北京时间）与温和复习提示（极简学习看板，≤ 2,000 非 URL 字符，不含 `INBOX_ACK`）。

### 分支 B：`current_chapter_passed == true`（前一天已过关，解锁 `next_chapter`）
1. **专业长文教程**：按 `GEMINI.md` 6 段式专业教程规范 + 具身智能主线 + 全双语考试术语 + 零悬空术语，生成 `tutorials/chXX-XX-*.md`。
2. **术语同步**：将新引入的双语考试术语同步至 `kb/GLOSSARY.md`。
3. **多媒体套件**：更新 `scripts/build_site.py` 与 `scripts/build_pptx.py`，生成当日滑动 HTML PPT、翻页 5 闪卡与离线 `.pptx` 备份；用 `gdrive mutate upload` 上传 `.pptx` 至 Google Drive 目录 `12eoC0jaSqFAtIVWvFnRjmxOO2QDH0Lyc`，并把链接写入 `automation/state.json` 的 `pptx_backup_links`。
4. **状态与题库更新**：
   - 更新 `automation/state.json`（推进 `current_chapter` / `next_chapter`、重置 `current_chapter_passed: false`、更新 `completion_pct` 与 `pptx_backup_links`）。
   - 更新 `automation/NCP_STATUS_HUB.md`（极简学习看板，严格 **≤ 2,000 非 URL 字符**；仅含 `METADATA`、`TODAY_LINKS`、`FLASHCARDS_TODAY`、`ACTIVE_QUIZ`（反泄题等长新章测验 + 历史 `learning-records/` 间隔抽查）与底部 `ANSWER_KEY`，不含 `INBOX_ACK`；北京时间时间戳）。
5. **站点重建**：运行 `uv run --offline python scripts/build_site.py`。

## Step 3：执行 `automation/EXTRA_TASKS.md` 本轮额外任务（如有）
- 检查 [`automation/EXTRA_TASKS.md`](../EXTRA_TASKS.md) 中 `## Pending` 下标记为 `[ncp-daily-pregen]` 或 `[all]` 的条目；
- 逐项执行后移入 `## Completed`，标注北京时间与结果摘要。

## Step 4：单命令发布与 3 门禁同步（严禁 `git push origin main`）
> `automation/MEMORY.md` 冷区仅在长期边界/规范变更时顺手原地替换，常规晨间任务无需手改；热区 `AUTO-ACTIVE-CONTEXT` 会在发布前由 `publish_auto_pr.py` 自动刷新。

调用 `scripts/publish_auto_pr.py`（遵守 `GEMINI.md` 第四节）：
```bash
uv run --offline python scripts/publish_auto_pr.py \
  --slug daily-<YYYYMMDD-or-chapter> \
  --message "<commit & PR title>" \
  [--verify-url <PAGES_URL> --expect-marker "<MARKER>"] \
  --allow-api-blob-fallback
```
- 自动完成本地预检 → 推 `auto/ncp-*` 分支开 PR → 等待 Actions 自动合并（Gate 1）→ 等待 Pages 部署 `success`（Gate 2）→ 核验 URL/标记（Gate 3）→ 同步 Zone A Google Doc (`1o8UFjcPGUKugd7vRvMXckqn8Py8_wv8Y0-EU_eQWhbw`) → 切回 `main`。

## Step 5：结果汇报
简洁汇报：本轮是「复习提醒刷新」还是「新章节预生成」、执行的额外任务、PR 编号与合并后 `main` SHA、新增文件与 Drive 备份链接，以及 Gate 1–3 同步结果。
