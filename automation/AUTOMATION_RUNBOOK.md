# NCP-GENL 双端自动化运维手册（Status Doc + Gmail 物理隔离）

本规范定义 **Antigravity Remote Project** 与 **Web Gemini Agent** 的异步双向协作协议。所有定时任务均严格以 **北京时间（`Asia/Shanghai`, UTC+8）** 为基准。

---

## 一、物理隔离架构

| 通道 | 角色 | 写入权限 | 读取权限 | 存放内容 |
| :--- | :--- | :--- | :--- | :--- |
| **Zone A：`NCP_STATUS_HUB`（Google Doc）** | 状态与分发看板 | **仅 Antigravity 单向覆写** | Web Gemini 只读 | `METADATA`、`TODAY_LINKS`、`FLASHCARDS_TODAY`（5张）、`ACTIVE_QUIZ`、`INBOX_ACK`、底部 `ANSWER_KEY`（严格 ≤ 2,000 字） |
| **Zone B：Gmail `[NCP-CMD]` 邮件** | 异步指令队列 | **用户 / Web Gemini 发送** | Antigravity `/automation` 扫描 | 结构化指令（`cmd_id`、`type`、`payload`），按 `automation/state.json` 的 `processed_cmd_ids` 幂等去重 |
| **交付站点：GitHub Pages** | 通勤阅读与交互前端 | Antigravity `scripts/build_site.py` 构建推送 | 用户手机免登录直开 | 教程 HTML（KaTeX + 暗黑模式）、滑动 HTML PPT、翻页闪卡、3B1B 交互图解、术语表 |
| **离线备份：Google Drive 目录** | 大文件与 PPTX 存档 | Antigravity `gdrive mutate upload` | 用户 / Web Gemini | >1MB PDF 资料、每日 `.pptx` 总结备份 |

- **Google Drive 目录**：`https://drive.google.com/drive/folders/12eoC0jaSqFAtIVWvFnRjmxOO2QDH0Lyc`
- **Zone A 状态文档 (`NCP_STATUS_HUB`)**：`https://docs.google.com/document/d/1o8UFjcPGUKugd7vRvMXckqn8Py8_wv8Y0-EU_eQWhbw/edit`
- **GitHub Pages 首页**：`https://bicirci.github.io/nvidia-cert-NCA-NCP-GENL/`

---

## 二、Zone B：`[NCP-CMD]` Gmail 指令标准格式

由用户或 Web Gemini 发送至同一 Gmail 账号，主题必须以 **`[NCP-CMD]`** 开头（如 `[NCP-CMD] CMD-20261229-01 submit_quiz`），正文采用以下结构化文本/YAML：

```yaml
cmd_id: CMD-20261229-01
sent_at: 2026-12-29 21:30 Asia/Shanghai
type: submit_quiz        # 可选: submit_quiz | request_tutorial | request_visual_lab | log_preporato | update_plan
chapter: "1.2"
payload:
  quiz_answers:
    Q1: "C - 理由：97:3不平衡需要分层K折+Pipeline防泄露，防撞优先保Recall和F1"
    Q2: "B - 理由：500N尖峰用RobustScaler，特征归零选L1，重罚过冲选RMSE"
  feynman_explanation: "用户口述的增量法复述原文..."
  followup_notes: "Web Gemini 追问后的补充回答或暴露的盲区..."
```

---

## 三、Antigravity `/automation` 双定时任务配置（北京时间 `Asia/Shanghai`）

> 前置条件：在 Antigravity 项目中连接 **Gmail** 插件，确保定时容器可读取 `[NCP-CMD]` 邮件。

### 任务 1：`ncp-cmd-sync`（指令同步与批改任务）
- **推荐频率**：每 4 小时运行一次，且**必须覆盖北京时间 06:00**（`Asia/Shanghai`：`02:00 / 06:00 / 10:00 / 14:00 / 18:00 / 22:00`，对应 UTC Cron：`0 18,22,2,6,10,14 * * *`）。
- **常见漏信根因（已彻底修复）**：发给自己的邮件（`From == To`）或被查看过的邮件在 Gmail 中默认已是 **已读（Read）**，因此**严禁使用 `is:unread` 过滤**！必须通过 `scripts/fetch_ncp_cmds.py` 拉取并先校验 `gmail auth status` / `gdrive auth status`，避免静默误报“无新指令”。
- **完整 6 步任务指令模板（直接复制到 `/automation`）**：

```text
Execute the NCP-GENL Zone B Gmail command sync and grading workflow for repository bicirci/nvidia-cert-NCA-NCP-GENL (/home/antigravity/bicirci/nvidia-cert-NCA-NCP-GENL). All timestamps must use Beijing Time (Asia/Shanghai, UTC+8).

Steps to execute now:
1. Run `git pull --rebase origin main` in /home/antigravity/bicirci/nvidia-cert-NCA-NCP-GENL, then read `GEMINI.md`, `NOTES.md`, `automation/AUTOMATION_RUNBOOK.md`, `automation/state.json`, and `automation/NCP_STATUS_HUB.md`.
2. First verify `gmail auth status` and `gdrive auth status` (if either is not logged in, report the exact auth failure immediately instead of claiming no commands were found). Then run `uv run python scripts/fetch_ncp_cmds.py` to fetch and deduplicate `[NCP-CMD]` emails. NEVER filter Gmail by `is:unread` (self-sent `From == To` emails are already marked Read); rely strictly on `in:anywhere subject:"NCP-CMD" newer_than:30d` and `automation/state.json`'s `processed_cmd_ids`.
3. Inspect the JSON output of `scripts/fetch_ncp_cmds.py`. If `pending_count == 0`, report `total_found` and exit cleanly without modifying files. Otherwise, parse each pending email's `cmd_id`, `type`, `chapter`, and `payload`.
4. Execute every pending command in chronological order (match `type` case-insensitively):
   - `submit_quiz` / `SUBMIT_QUIZ`: Grade against `kb/` and `ANSWER_KEY` in `automation/NCP_STATUS_HUB.md`. Following the evidence threshold in `GEMINI.md`, write verified mastery evidence into `learning-records/NNNN-*.md`. If passed, set `current_chapter_passed` to `true` in `automation/state.json`; record weak areas in `weak_topics` and mistakes in `kb/05-mistakes/`.
   - `request_visual_lab` / `GENERATE_INTERACTIVE_LESSON`: Generate a full-flow 3Blue1Brown-style interactive HTML visualization (with bilingual EN/ZH labels and `GEMINI.md` 3 principles) under `lessons/NNNN-*.html`, and surface its GitHub Pages link in `TODAY_LINKS`.
   - `log_preporato` / `LOG_PREPORATO`: Update `latest_preporato_score` in `automation/state.json` and update `kb/05-mistakes/`.
   - `request_tutorial` / `update_plan` (any case): Handle according to `GEMINI.md` and `automation/AUTOMATION_RUNBOOK.md`.
5. After all pending commands are processed (STRICT ORDER — see `.github/workflows/ncp-pages-automerge.yml` & `automation/INCIDENT_20261231_CMD01.md`):
   - Run `uv run --offline python scripts/build_site.py` (or `uv run --with markdown python scripts/build_site.py` when PyPI is reachable) to rebuild GitHub Pages (`lessons/` is the sole source of truth for `docs/lessons/`).
   - Update `automation/state.json` (append processed IDs to `processed_cmd_ids`, update `last_processed_cmd_id`, and retain the latest 5 entries in `inbox_ack_recent`) and `automation/NCP_STATUS_HUB.md` (1,500–2,000 non-URL chars; 5 main sections + bottom `ANSWER_KEY`; Asia/Shanghai timestamp).
   - **Ship via `auto/ncp-*` Branch + PR (GitHub Actions Auto-Merge + Pages Deploy)**:
     - Create branch `auto/ncp-<cmd_id-lower>`, commit all changes, and run `git push -u origin <branch>`.
     - Open a PR targeting `main` via `gh pr create --base main --head <branch> --title "..." --body "..."` (if GraphQL returns HTTP 403, fall back to REST: `gh api -X POST repos/bicirci/nvidia-cert-NCA-NCP-GENL/pulls -f title="..." -f body="..." -f head=<branch> -f base=main`). Capture `PR_NUM`.
     - Run `uv run --offline python scripts/sync_status_hub.py --wait-pr "$PR_NUM" --verify-url <PAGES_URL> --expect-marker <MARKER> --allow-api-blob-fallback`:
       - **Gate 1**: Waits for `NCP Auto-Merge and Pages Deploy` to validate & squash-merge PR `#PR_NUM` into `main` and verifies `origin/main == merged_sha`.
       - **Gate 2**: Waits for `deploy-pages` to finish with `success` (automatically runs `gh workflow run ncp-pages-automerge.yml --ref main` if `github-pages` branch policy restricts deployment to `main`).
       - **Gate 3**: Verifies `<PAGES_URL>` + `<MARKER>` (live HTTP 200 or API blob fallback on sandbox DNS `gaierror`), and ONLY THEN overwrites Zone A Google Doc (`1o8UFjcPGUKugd7vRvMXckqn8Py8_wv8Y0-EU_eQWhbw`) with `DONE`.
     - If any gate fails, NEVER mark `DONE` in Zone A Google Doc (leave `FAILED` or `PR_OPEN` with the exact error).
6. Report a concise summary to the user covering `gmail auth status`, `total_found` vs `pending_count`, processed `cmd_id`s, PR number & merged `main` SHA, actions/URLs produced, and Gate 1–3 sync status.
```

### 任务 2：`ncp-daily-pregen`（每日晨间预生成任务）
- **推荐频率**：每日 **北京时间 06:30** 运行（务必晚于 06:00 的 `ncp-cmd-sync`，对应 UTC Cron：`30 22 * * *`）。
- **任务指令模板（复制到 `/automation`）**：
  > 读取仓库 `bicirci/nvidia-cert-NCA-NCP-GENL` 的 `GEMINI.md`、`MISSION.md`、`NOTES.md`、`kb/CURRICULUM.md`、`kb/GLOSSARY.md` 与 `automation/state.json`。检查 `current_chapter_passed`：
  > - 若为 `false`（前一天尚未过关）：不跳跃新章节，仅在 `NCP_STATUS_HUB` 中刷新 `last_updated`（北京时间）与温和复习提示后退出；
  > - 若为 `true`（前一天已过关）：按 `GEMINI.md` 6 段式专业教程规范 + 具身智能主线 + 全双语考试术语 + 零悬空术语，生成 `next_chapter` 的专业教程（`tutorials/chXX-XX-*.md`）、更新 `kb/GLOSSARY.md`、更新 `scripts/build_site.py` 与 `scripts/build_pptx.py` 生成当日滑动 HTML PPT、翻页 5 闪卡与 `.pptx` 备份并上传至 Google Drive 目录 `12eoC0jaSqFAtIVWvFnRjmxOO2QDH0Lyc`；更新 `automation/state.json` 与 `automation/NCP_STATUS_HUB.md`（1,500–2,000 字，含反泄题等长新题 + 历史间隔抽查 + 底部 `ANSWER_KEY`），运行 `scripts/build_site.py` → 推送 `auto/ncp-daily-<date>` 分支并开 PR → 运行 `scripts/sync_status_hub.py --wait-pr <PR_NUM>` 自动等待合并与 Pages 部署过 3 门禁后同步 Google Doc。
