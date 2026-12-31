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
2. First verify `gmail auth status` and `gdrive auth status` (if either is not logged in, report the exact auth failure immediately instead of claiming no commands were found). Then run `uv run --offline python scripts/fetch_ncp_cmds.py` to fetch and deduplicate `[NCP-CMD]` emails. NEVER filter Gmail by `is:unread` (self-sent `From == To` emails are already marked Read); rely strictly on `in:anywhere subject:"NCP-CMD" newer_than:30d` and `automation/state.json`'s `processed_cmd_ids`.
3. Inspect the JSON output of `scripts/fetch_ncp_cmds.py`. If `pending_count == 0`, report `total_found` and exit cleanly without modifying files. Otherwise, parse each pending email's `cmd_id`, `type`, `chapter`, and `payload`.
4. Execute every pending command in chronological order (match `type` case-insensitively):
   - `submit_quiz` / `SUBMIT_QUIZ`: Grade against `kb/` and `ANSWER_KEY` in `automation/NCP_STATUS_HUB.md`. Following the evidence threshold in `GEMINI.md`, write verified mastery evidence into `learning-records/NNNN-*.md`. If passed, set `current_chapter_passed` to `true` in `automation/state.json`; record weak areas in `weak_topics` and mistakes in `kb/05-mistakes/`.
   - `request_visual_lab` / `GENERATE_INTERACTIVE_LESSON` / `UPGRADE_SKILL_AND_REGENERATE_LESSON`: Generate a mobile-first **6-card intuitive pure-SVG interactive HTML lesson** (0 `<canvas>`, bilingual EN/ZH labels, Embodied AI analogies, deploy marker `<meta name="ncp-cmd-id" content="...">`, per `GEMINI.md` II.3 & `.agents/skills/teach-ncp-genl/SKILL.md`) under `lessons/NNNN-*.html`, and surface its GitHub Pages link in `TODAY_LINKS`.
   - `log_preporato` / `LOG_PREPORATO`: Update `latest_preporato_score` in `automation/state.json` and update `kb/05-mistakes/`.
   - `request_tutorial` / `update_plan` / `BUGFIX_AUDIT_AND_REDEPLOY` (any case): Handle according to `GEMINI.md` and `automation/AUTOMATION_RUNBOOK.md`.
5. After all pending commands are processed (STRICT ORDER — see `GEMINI.md` Section IV & `.github/workflows/ncp-pages-automerge.yml`):
   - Run `uv run --offline python scripts/build_site.py` to rebuild GitHub Pages (`lessons/` is the sole source of truth for `docs/lessons/`).
   - Update `automation/state.json` (append processed IDs to `processed_cmd_ids`, update `last_processed_cmd_id`, and retain the latest 5 entries in `inbox_ack_recent`) and `automation/NCP_STATUS_HUB.md` (1,500–2,000 non-URL chars; 5 main sections + bottom `ANSWER_KEY`; Asia/Shanghai timestamp).
   - **Ship via single-command `scripts/publish_auto_pr.py` (NEVER `git push origin main`)**:
     ```bash
     uv run --offline python scripts/publish_auto_pr.py \
       --slug <cmd-id-lower> \
       --message "<commit & PR title>" \
       --verify-url <PAGES_URL> \
       --expect-marker "<VERSION_OR_CMD_MARKER>" \
       --allow-api-blob-fallback
     ```
     This atomically runs pre-flight validation → creates & pushes `auto/ncp-<slug>` → opens PR (REST fallback on GraphQL 403) → runs `scripts/sync_status_hub.py --wait-pr` (Gate 1: auto-merge to `main`; Gate 2: Pages `success` with auto `workflow_dispatch --ref main`; Gate 3: live HTTP 200 + marker) → overwrites Zone A Google Doc (`1o8UFjcPGUKugd7vRvMXckqn8Py8_wv8Y0-EU_eQWhbw`) ONLY after all 3 gates pass → cleans up local branch.
   - If any gate fails, NEVER mark `DONE` in Zone A Google Doc (report exact error).
6. Report a concise summary to the user covering `gmail auth status`, `total_found` vs `pending_count`, processed `cmd_id`s, PR number & merged `main` SHA, actions/URLs produced, and Gate 1–3 sync status.
```

### 任务 2：`ncp-daily-pregen`（每日晨间预生成任务）
- **推荐频率**：每日 **北京时间 06:30** 运行（务必晚于 06:00 的 `ncp-cmd-sync`，对应 UTC Cron：`30 22 * * *`）。
- **任务指令模板（复制到 `/automation`）**：
  > 读取仓库 `bicirci/nvidia-cert-NCA-NCP-GENL` 的 `GEMINI.md`、`MISSION.md`、`NOTES.md`、`kb/CURRICULUM.md`、`kb/GLOSSARY.md`、`automation/AUTOMATION_RUNBOOK.md` 与 `automation/state.json`。严格遵守 `GEMINI.md` 第四节发布协议（严禁 `git push origin main`，离线运行使用 `uv run --offline python`）。检查 `current_chapter_passed`：
  > - 若为 `false`（前一天尚未过关）：不跳跃新章节，仅在 `automation/NCP_STATUS_HUB.md` 中刷新 `last_updated`（北京时间）与温和复习提示，并运行 `uv run --offline python scripts/publish_auto_pr.py --slug daily-nudge-<YYYYMMDD> --message "chore(automation): refresh daily review nudge"` 走 `auto/ncp-*` 自动合并与 3 门禁同步 Google Doc；
  > - 若为 `true`（前一天已过关）：按 `GEMINI.md` 6 段式专业教程规范 + 具身智能主线 + 全双语考试术语 + 零悬空术语，生成 `next_chapter` 的专业教程（`tutorials/chXX-XX-*.md`）、更新 `kb/GLOSSARY.md`、更新 `scripts/build_site.py` 与 `scripts/build_pptx.py` 生成当日滑动 HTML PPT、翻页 5 闪卡与 `.pptx` 备份并上传至 Google Drive 目录 `12eoC0jaSqFAtIVWvFnRjmxOO2QDH0Lyc`；更新 `automation/state.json` 与 `automation/NCP_STATUS_HUB.md`（1,500–2,000 字，含反泄题等长新题 + 历史间隔抽查 + 底部 `ANSWER_KEY`），运行 `uv run --offline python scripts/build_site.py` 后调用 `uv run --offline python scripts/publish_auto_pr.py --slug daily-<next-chapter> --message "..." --verify-url <PAGES_URL> --expect-marker "<MARKER>" --allow-api-blob-fallback` 自动合入 `main`、部署 Pages 并过 3 门禁同步 Google Doc。
