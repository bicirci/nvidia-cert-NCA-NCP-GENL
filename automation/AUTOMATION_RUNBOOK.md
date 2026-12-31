# NCP-GENL 双端自动化运维手册（Linear 指令队列 + 极简学习看板）

本规范定义 **Antigravity Remote Project** 与 **User / Web Gemini Agent** 的异步双向协作协议。所有定时任务与留痕时间戳均严格以 **北京时间（`Asia/Shanghai`, UTC+8）** 为基准。

> **通道变更（2026-12-31）**：已一次性停用 Gmail `[NCP-CMD]`、`processed_cmd_ids` 与 `INBOX_ACK`，全面切换至 **Linear MCP** 承载异步指令、状态流转与 4 项回执；Zone A Google Doc (`NCP_STATUS_HUB`) 仅保留极简只读学习看板。

---

## 一、物理隔离架构

| 通道 | 角色 | 写入权限 | 读取权限 | 存放内容 |
| :--- | :--- | :--- | :--- | :--- |
| **Zone A：`NCP_STATUS_HUB`（Google Doc）** | 极简只读学习看板 | **仅 Antigravity 单向覆写** | User / Web Gemini 只读 | `METADATA`、`TODAY_LINKS`、`FLASHCARDS_TODAY`（5张）、`ACTIVE_QUIZ`、底部 `ANSWER_KEY`（严格 ≤ 2,000 非 URL 字符；无 `INBOX_ACK`） |
| **Zone B：Linear（`GEM` / `NCP-GENL Sync`）** | 异步指令与回执通道 | **User / Web Gemini 建单**；Antigravity 更新状态与回执评论 | 双向可见 | 挂 `ncp-cmd` 的任务 Issue；状态机 `Todo` → `In Progress` → `Done` / `Blocked`；所有正文与评论首行固定 `**Actor**: ...` |
| **交付站点：GitHub Pages** | 通勤阅读与交互前端 | Antigravity `scripts/build_site.py` + `publish_auto_pr.py` | 手机免登录直开 | 教程 HTML（KaTeX + 暗黑模式）、滑动 HTML PPT、翻页闪卡、≤ 3 卡纯 SVG 图解、术语表 |
| **离线备份：Google Drive 目录** | 大文件与 PPTX 存档 | Antigravity `gdrive mutate upload` | User / Web Gemini | >1MB PDF 资料、每日 `.pptx` 总结备份 |

### 关键资源坐标
- **Linear Team**：`Gemini-auto`（Key: `GEM`, ID: `30f02ce5-84a6-4d36-a989-c48c17a47023`）
- **Linear Project**：`NCP-GENL Sync`（ID: `3d09eef9-39a3-460f-94cb-e37957573f5d`）— `https://linear.app/gemini-auto/project/ncp-genl-sync-9aecb77a5637`
- **Linear 标签（Team `GEM`）**：
  - `ncp-cmd`（`d3158ee4-7b61-4003-8938-1483d5c07a03`）：指令队列总标签（必挂，供 `ncp-cmd-sync` 扫描）
  - `lesson`（`27027da0-2ceb-4505-8ea1-89bb430c9cba`）：交互图解 / 专业教程生成或重构
  - `quiz-grade`（`fcc7c420-c439-41f6-997a-91949fcf49ff`）：测验批改、费曼验收与 `learning-records/` 更新
  - `ci-fix`（`324d36b5-0132-4503-9530-a07d6a269455`）：CI / Lint / 构建 / GitHub Pages 修复
  - `needs-input`（`65a6f1eb-b2be-4606-872d-cc5103bb071a`）：阻塞待人工确认或补充信息
- **Linear 4 态流转**：`Todo` → `In Progress` → `Done` / `Blocked`（注：若 `GEM` 尚未在 Linear 设置中添加自定义 `Blocked` 状态，阻塞时暂保 `In Progress` 并挂 `needs-input` 标签 + 发 `status: BLOCKED` 回执）
- **Zone A 学习看板 (`NCP_STATUS_HUB`)**：`https://docs.google.com/document/d/1o8UFjcPGUKugd7vRvMXckqn8Py8_wv8Y0-EU_eQWhbw/edit`
- **Google Drive 目录**：`https://drive.google.com/drive/folders/12eoC0jaSqFAtIVWvFnRjmxOO2QDH0Lyc`
- **GitHub Pages 首页**：`https://bicirci.github.io/nvidia-cert-NCA-NCP-GENL/`

---

## 二、Linear 指令建单与回执标准格式

### 1. 身份首行铁律（`Actor` Header）
所有 Issue 正文与每一条评论，**第一行必须固定为 `**Actor**: <身份>`**：
- `**Actor**: User` / `**Actor**: Web Gemini (Main Agent)`（发起指令或补充回复）
- `**Actor**: Antigravity (ncp-cmd-sync)`（定时指令同步任务）
- `**Actor**: Antigravity (ncp-daily-pregen)`（每日晨间预生成任务）
- `**Actor**: Antigravity (interactive)`（交互式会话）

### 2. 建单格式（`Todo` + 必挂 `ncp-cmd` + 可选分类标签）
```markdown
**Actor**: Web Gemini (Main Agent)

- `chapter`: 1.2
- `type`: quiz-grade   # 对应标签：quiz-grade | lesson | ci-fix
- `submitted_at`: 2026-12-31 22:10 (Asia/Shanghai)

### 内容
- Q1: C - 理由：97:3 不平衡需要 Stratified K-Fold + Pipeline，防漏报优先看 Recall 与 F1
- Q2: B - 理由：500N 尖峰选 RobustScaler，特征归零选 L1，重罚过冲选 RMSE
- Q3（费曼）：...
```

### 3. 接单评论（`Todo` → `In Progress`）
```markdown
**Actor**: Antigravity (ncp-cmd-sync)

已接单（`Todo` → `In Progress`），开始执行。
- `accepted_at`: 2026-12-31 22:15 (Asia/Shanghai)
```

### 4. 终态 4 项回执评论（`In Progress` → `Done` 或 `Blocked`）
```markdown
**Actor**: Antigravity (ncp-cmd-sync)

- `status`: DONE   # DONE | BLOCKED | FAILED
- `updated_at`: 2026-12-31 22:20 (Asia/Shanghai)
- `artifacts`:
  - PR: https://github.com/bicirci/nvidia-cert-NCA-NCP-GENL/pull/XX (`<main_sha>`)
  - Pages: https://bicirci.github.io/nvidia-cert-NCA-NCP-GENL/...
- `gates`:
  - `lint_pages.py`: PASS
  - Gate 1 (auto-merge) / Gate 2 (Pages deploy) / Gate 3 (marker): PASS
```

---

## 三、Antigravity `/automation` 双定时任务配置（极简指针 + Linear · 北京时间 `Asia/Shanghai`）

> **设计原则（极简零漂移）**：定时任务 Prompt 只写清 **3 个指针**：
> 1. **持久记忆索引**：[`automation/MEMORY.md`](MEMORY.md)（持久身份 + 两轴边界 + 全库状态指针）；
> 2. **固定流程 SOP**：[`automation/workflows/ncp-cmd-sync.md`](workflows/ncp-cmd-sync.md) / [`automation/workflows/ncp-daily-pregen.md`](workflows/ncp-daily-pregen.md)；
> 3. **本轮额外操作**：[`automation/EXTRA_TASKS.md`](EXTRA_TASKS.md)。

| 定时任务 | 推荐频率（`Asia/Shanghai`） | 持久记忆入口 | 固定流程（SOP） | 额外操作队列 |
| :--- | :--- | :--- | :--- | :--- |
| **`ncp-cmd-sync`** | 每 4 小时（`02/06/10/14/18/22:00`） | [`automation/MEMORY.md`](MEMORY.md) | [`workflows/ncp-cmd-sync.md`](workflows/ncp-cmd-sync.md) | [`EXTRA_TASKS.md`](EXTRA_TASKS.md) |
| **`ncp-daily-pregen`** | 每日 `06:30` | [`automation/MEMORY.md`](MEMORY.md) | [`workflows/ncp-daily-pregen.md`](workflows/ncp-daily-pregen.md) | [`EXTRA_TASKS.md`](EXTRA_TASKS.md) |

### 任务 1：`ncp-cmd-sync` 极简 Prompt（直接复制粘贴）

```text
Scheduled task `ncp-cmd-sync` for `/home/antigravity/bicirci/nvidia-cert-NCA-NCP-GENL` (all timestamps in `Asia/Shanghai`).
1. Sync repo: `git checkout main && git pull --rebase origin main`.
2. Load persistent memory & IDs: read `automation/MEMORY.md` and `automation/state.json`.
3. Execute `automation/workflows/ncp-cmd-sync.md`: scan Linear MCP (`GEM` / `NCP-GENL Sync` / label `ncp-cmd` / state `Todo`), transition `Todo` → `In Progress` → `Done` (or `Blocked` + `needs-input`), prefix every issue body/comment with `**Actor**: Antigravity (ncp-cmd-sync)`, and post the 4-field receipt (`status / updated_at / artifacts / gates`). Gmail `[NCP-CMD]` is retired.
4. Check `automation/EXTRA_TASKS.md` (`## Pending` items tagged `[ncp-cmd-sync]` or `[all]`): execute and move to `## Completed` with Beijing timestamp.
5. Publish repo changes via `uv run --offline python scripts/publish_auto_pr.py` (per `GEMINI.md` Section IV; NEVER `git push origin main`), only mark Linear issues `Done` after Gates 1–3 pass, and report a concise summary.
```

### 任务 2：`ncp-daily-pregen` 极简 Prompt（直接复制粘贴）

```text
Scheduled task `ncp-daily-pregen` for `/home/antigravity/bicirci/nvidia-cert-NCA-NCP-GENL` (all timestamps in `Asia/Shanghai`).
1. Sync repo: `git checkout main && git pull --rebase origin main`.
2. Load persistent memory & state: read `automation/MEMORY.md` and `automation/state.json`.
3. Execute `automation/workflows/ncp-daily-pregen.md` (keep Zone A `NCP_STATUS_HUB.md` as a concise learning dashboard ≤ 2,000 non-URL chars, without `INBOX_ACK`; if posting any Linear note, prefix line 1 with `**Actor**: Antigravity (ncp-daily-pregen)`).
4. Check `automation/EXTRA_TASKS.md` (`## Pending` items tagged `[ncp-daily-pregen]` or `[all]`): execute and move to `## Completed` with Beijing timestamp.
5. Publish via `uv run --offline python scripts/publish_auto_pr.py` (per `GEMINI.md` Section IV; NEVER `git push origin main`) and report a concise summary.
```
