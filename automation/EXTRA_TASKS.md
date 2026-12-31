# Extra Ad-Hoc Tasks & Human-Commit Handoff Queue（固定流程外任务与人工落印区）

> **设计源自 Raft (`botiverse/raft-source`) 的 Agent-Draft + Human-Commit 与按需队列模式**：
> - **`## Pending`**：你或上轮会话希望下一次定时任务在固定 SOP（`automation/workflows/*.md`）之外顺带执行的临时操作。支持标签 `[ncp-cmd-sync]`、`[ncp-daily-pregen]`、`[all]`。执行完后由 Automation 自动移入 `## Completed`。
> - **`## Waiting on Human (Agent-Draft + Human-Commit)`**：超出自动化权限边界、必须由人类以自己身份落印的草案（如修改线上 Cron Trigger、修改 `.github/workflows/*.yml`、OAuth 授权）。完成后你删除或移入 `## Completed`。

---

## Pending

_None_

---

## Waiting on Human (Agent-Draft + Human-Commit)

- [2026-12-31 16:48 CST] **[Trigger UI 更新]** 将 `automation/AUTOMATION_RUNBOOK.md` 第三节中的两段极简 5 行 Prompt 复制覆盖至线上 `ncp-cmd-sync` 与 `ncp-daily-pregen` 定时任务（或新开交互会话调用 `/schedule` 确认更新）。

---

## Completed

- _(示例格式) `- [2026-12-31 16:37 CST] [all] 任务说明 — 结果摘要 (PR #X / SHA)`_
