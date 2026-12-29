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
- **常见漏信根因（已彻底修复）**：发给自己的邮件（`From == To`）或被查看过的邮件在 Gmail 中默认已是 **已读（Read）**，因此**严禁使用 `is:unread` 过滤**！必须通过 `scripts/fetch_ncp_cmds.py`（底层执行 `gmail readonly read 'in:anywhere subject:"NCP-CMD" newer_than:30d' --max 20`）拉取并仅靠 `automation/state.json` 的 `processed_cmd_ids` 去重；同时在创建/编辑 `/automation` 时请确认已勾选绑定 `github`、`gdrive`、`gmail` 三个插件。
- **任务指令模板（复制到 `/automation`）**：
  > 1. 先执行 `git pull --rebase origin main`，并读取仓库 `bicirci/nvidia-cert-NCA-NCP-GENL` 的 `GEMINI.md`、`NOTES.md`、`automation/state.json`。
  > 2. 运行 `uv run python scripts/fetch_ncp_cmds.py`（**严禁使用 `is:unread` 过滤 Gmail**，只按 `automation/state.json` 的 `processed_cmd_ids` 做幂等去重）。若 `pending_count == 0` 则直接结束汇报无新指令。
  > 3. 按时间顺序执行每条 pending 指令：① `submit_quiz`：对照考纲与 `ANSWER_KEY` 批改并按证据门槛写入 `learning-records/NNNN-*.md`，过关则置 `current_chapter_passed: true`；② `GENERATE_INTERACTIVE_LESSON` / `request_visual_lab`：生成完整流程 3Blue1Brown 交互 HTML 存入 `lessons/NNNN-*.html`；③ `log_preporato`：更新 `latest_preporato_score` 与错题本。
  > 4. 执行完成后运行 `uv run --with markdown python scripts/build_site.py`，更新 `automation/state.json` 与 `automation/NCP_STATUS_HUB.md`（非 URL 字数严格 ≤ 2,000，含 5 大区块与底部 `ANSWER_KEY`，`INBOX_ACK` 保留最近 5 条），运行 `uv run --with markdown python scripts/sync_status_hub.py` 原地覆写 Google Doc，最后 `git add -A && git commit && git push origin main`。

### 任务 2：`ncp-daily-pregen`（每日晨间预生成任务）
- **推荐频率**：每日 **北京时间 06:30** 运行（务必晚于 06:00 的 `ncp-cmd-sync`，对应 UTC Cron：`30 22 * * *`）。
- **任务指令模板（复制到 `/automation`）**：
  > 读取仓库 `bicirci/nvidia-cert-NCA-NCP-GENL` 的 `GEMINI.md`、`MISSION.md`、`NOTES.md`、`kb/CURRICULUM.md`、`kb/GLOSSARY.md` 与 `automation/state.json`。检查 `current_chapter_passed`：
  > - 若为 `false`（前一天尚未过关）：不跳跃新章节，仅在 `NCP_STATUS_HUB` 中刷新 `last_updated`（北京时间）与温和复习提示后退出；
  > - 若为 `true`（前一天已过关）：按 `GEMINI.md` 6 段式专业教程规范 + 具身智能主线 + 全双语考试术语 + 零悬空术语，生成 `next_chapter` 的专业教程（`tutorials/chXX-XX-*.md`）、更新 `kb/GLOSSARY.md`、更新 `scripts/build_site.py` 与 `scripts/build_pptx.py` 生成当日滑动 HTML PPT、翻页 5 闪卡与 `.pptx` 备份并上传至 Google Drive 目录 `12eoC0jaSqFAtIVWvFnRjmxOO2QDH0Lyc`；更新 `automation/state.json` 与 `automation/NCP_STATUS_HUB.md`（1,500–2,000 字，含反泄题等长新题 + 历史间隔抽查 + 底部 `ANSWER_KEY`），运行 `scripts/build_site.py` 与 `scripts/sync_status_hub.py` 同步 GitHub Pages 和 Google Doc，最后 `git commit && git push origin main`。
