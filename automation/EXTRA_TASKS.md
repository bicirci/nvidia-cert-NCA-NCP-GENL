# Extra Ad-Hoc Tasks for Scheduled Automations（固定流程外的本轮额外操作队列）

> **用途**：需要让下一次定时任务在**固定流程（`automation/workflows/*.md`）之外**顺带执行某项一次性/临时操作时，直接往下方 `## Pending` 添加一条即可，**无需修改定时任务 Prompt**。
>
> **标签约定**：
> - `[ncp-cmd-sync]`：由下一次 `ncp-cmd-sync` 执行
> - `[ncp-daily-pregen]`：由下一次 `ncp-daily-pregen` 执行
> - `[all]`：由最先触发的任一定时任务认领执行
>
> **幂等规则**：任务执行完成后，Automation 必须把该条目从 `## Pending` 移入 `## Completed` 并附上北京时间与结果摘要，防止重复执行。

---

## Pending

_None_

---

## Completed

- _(示例格式) `- [2026-12-31 16:37 CST] [all] 任务说明 — 结果摘要 (PR #X / SHA)`_
