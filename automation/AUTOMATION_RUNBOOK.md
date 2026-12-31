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

## 三、Antigravity `/automation` 双定时任务配置（极简指针 + 持久记忆架构 · 北京时间 `Asia/Shanghai`）

> **设计原则（Thin Prompt + Raft Persistent Memory 思想）**：定时任务 Prompt **绝不堆砌冗长流程**，只写清 **3 个指针**：
> 1. **持久记忆入口**：先跑 `scripts/automation_doctor.py --boot` 再读 [`automation/MEMORY.md`](MEMORY.md)（内含持久身份、边界、状态索引与 Cleaner 6 KiB 体积管控）；
> 2. **固定流程 SOP**：[`automation/workflows/ncp-cmd-sync.md`](workflows/ncp-cmd-sync.md) / [`automation/workflows/ncp-daily-pregen.md`](workflows/ncp-daily-pregen.md)；
> 3. **本轮额外操作 & 人工落印队列**：[`automation/EXTRA_TASKS.md`](EXTRA_TASKS.md)。

| 定时任务 | 推荐频率（`Asia/Shanghai`） | 持久记忆入口 | 固定流程（SOP） | 额外操作队列 |
| :--- | :--- | :--- | :--- | :--- |
| **`ncp-cmd-sync`** | 每 4 小时（`02/06/10/14/18/22:00`） | `automation/MEMORY.md` + `automation_doctor.py --boot` | [`workflows/ncp-cmd-sync.md`](workflows/ncp-cmd-sync.md) | [`EXTRA_TASKS.md`](EXTRA_TASKS.md) |
| **`ncp-daily-pregen`** | 每日 `06:30` | `automation/MEMORY.md` + `automation_doctor.py --boot` | [`workflows/ncp-daily-pregen.md`](workflows/ncp-daily-pregen.md) | [`EXTRA_TASKS.md`](EXTRA_TASKS.md) |

### 任务 1：`ncp-cmd-sync` 极简 Prompt（直接复制粘贴）

```text
Scheduled task `ncp-cmd-sync` for `/home/antigravity/bicirci/nvidia-cert-NCA-NCP-GENL` (all timestamps in `Asia/Shanghai`).
1. Sync & boot: `git checkout main && git pull --rebase origin main && uv run --offline python scripts/automation_doctor.py --boot`.
2. Load persistent memory: read `automation/MEMORY.md` (and follow its state pointers as needed).
3. Execute the fixed workflow defined in `automation/workflows/ncp-cmd-sync.md`.
4. Check `automation/EXTRA_TASKS.md` (`## Pending` items tagged `[ncp-cmd-sync]` or `[all]`): execute any extra tasks, then move them to `## Completed` with Beijing timestamp.
5. Publish any changes strictly via `scripts/publish_auto_pr.py --task ncp-cmd-sync ...` (per `GEMINI.md` Section IV; NEVER `git push origin main`) and report a concise summary.
```

### 任务 2：`ncp-daily-pregen` 极简 Prompt（直接复制粘贴）

```text
Scheduled task `ncp-daily-pregen` for `/home/antigravity/bicirci/nvidia-cert-NCA-NCP-GENL` (all timestamps in `Asia/Shanghai`).
1. Sync & boot: `git checkout main && git pull --rebase origin main && uv run --offline python scripts/automation_doctor.py --boot`.
2. Load persistent memory: read `automation/MEMORY.md` (and follow its state pointers as needed).
3. Execute the fixed workflow defined in `automation/workflows/ncp-daily-pregen.md`.
4. Check `automation/EXTRA_TASKS.md` (`## Pending` items tagged `[ncp-daily-pregen]` or `[all]`): execute any extra tasks, then move them to `## Completed` with Beijing timestamp.
5. Publish any changes strictly via `scripts/publish_auto_pr.py --task ncp-daily-pregen ...` (per `GEMINI.md` Section IV; NEVER `git push origin main`) and report a concise summary.
```
