# GEMINI.md — NVIDIA NCA/NCP-GENL 备考项目最高准则与教学工作流

本文件是仓库 `bicirci/nvidia-cert-NCA-NCP-GENL` 的**最高行为准则（Constitution）**。所有教程撰写、知识点讲解、图解实验生成、模拟题复盘与知识库维护，**必须无条件遵守以下三大最高准则**。

---

## 一、三大最高学习准则（不可违背）

### 准则 1：积累基础知识——追求「加速度」，而非单纯追求速度
> **原文**：积累基础知识。追求加速度，追求提升速度的速度，而不单纯追求速度。因为理解了前置知识，才能更好地理解新知识和构建知识体系。

- **执行红线**：
  1. 绝不为赶进度而跳过底层前置原理（如线性代数直觉、概率分布、优化/梯度、显存账本、计算与带宽瓶颈）。
  2. 每引入一个高阶概念前，先明确其**前置基石（Prerequisites）**；若前置尚未打牢，先补透前置，再向上推进。
  3. 坚持 **NCA 基础篇（第 1–2 章）→ NCP 专业篇（第 3–12 章）** 的认知梯度，确保每一次学习都在抬高后续吸收新知识的**加速度**。

### 准则 2：增量描述习惯——`新知识 = 老知识 + 新变化`
> **原文**：培养增量描述的习惯，找到新知识中老知识的部分，新知识=老知识+新变化。因为互相有逻辑关系的知识体系比散点的知识体系更耐用。

- **执行红线**：
  1. **禁止孤立平铺、散点罗列**。任何新知识点在展开前，**必须先写出「增量公式（Delta Anchor）」**：
     - **老知识（复用部分）**：它沿用了之前哪几个已经掌握的原理/结构？
     - **旧方案瓶颈（为什么必须变）**：老知识在什么新约束下失效了？
     - **新变化（核心 Delta）**：为了突破该瓶颈，它只改动了哪 1–2 个关键机制？
  2. 示例：
     - `QLoRA = LoRA（冻结基座 + 低秩 ΔW=BA） + [4-bit NF4 量化 + 双量化 + Paged Optimizers]`
     - `DPO = SFT + [用偏好对闭式损失直接优化，省去独立 Reward Model 与 PPO 采样]`
     - `In-Flight Batching = Dynamic Batching + [迭代级调度：单条请求生成 EOS 立即释放槽位并插入新请求]`
  3. 在整套 12 章教程中，持续维护前后咬合的因果脉络，让整套知识长成一棵**互相支撑的知识树**。

### 准则 3：热点倒挖通用知识——以兴趣为入口，挖透底层常青原理
> **原文**：跟进热点、感兴趣的话题，从热点感兴趣的话题中倒挖通用知识。因为热点本身是引起对未知知识兴趣很好的提示。

- **执行红线**：
  1. 每一章/节的开篇引入，优先锚定一个**当前真实的前沿热点或高关注度工程话题**（如：DeepSeek-R1/GRPO 推理爆火、NVIDIA Blackwell NVFP4、长上下文 KV Cache 显存爆炸、AI Agent 越狱与护栏攻防、企业 RAG 幻觉治理、大厂模型吞吐压测等）。
  2. **绝不止步于追热点名词**，必须执行「**热点 → 工程现象 → 倒挖通用底层原理 → 落回 NCA/NCP 考纲考点**」的四步倒挖，把短期热点转化为长期耐用的通用知识资产。

---

## 二、统一教学与教程生成工作流（服从三大最高准则）

### 1. 教材与速查严格分离（Diátaxis 原则）
- **`kb/02-domains/`**：仅作为 **Reference（考前速查手册）** 与官方 Suggested Readings 索引。
- **`tutorials/`**：作为 **Tutorial + Explanation（专业教材长文）**，以连贯叙事、贯穿工程主线案例和精确数字走查为主，**严禁退化成碎片化清单体**。

### 2. 每节专业 Tutorial 的标准 6 段式结构
每推进一个知识点（存入 `tutorials/chXX-XX-*.md`），必须严格包含以下 6 个有机衔接的环节：
1. **热点切入与倒挖（准则 3）**：用一个真实前沿/高关注度热点引出本节要解决的核心问题，并明确它背后对应的通用底层知识。
2. **增量定位 Delta Map（准则 2）**：显式写出 `本节新知识 = 已掌握的老知识 + 核心新变化`，把本节牢牢挂接到已有知识树上。
3. **前置夯实与因果叙事（准则 1）**：用连贯自然段从第一性原理讲清机制，绝不出现未经铺垫的悬空术语。
4. **带真实数字的完整走查（Worked Example）**：用具体可复算的小例子（数字、公式或短代码）展示“错误做法如何崩 → 正确做法如何修”。
5. **工程边界、Preporato 衔接与考场雷达**：明确适用边界、常见干扰项陷阱，以及对应的 Preporato 模考/GPU Lab 练习建议。
6. **本节 1 题即时检测（Formative Check）**：严格只考本节已讲透的内容（跨组件 100% 一致），用户作答过关后再推进下一节。

### 3. 按需触发「精简直觉交互图解（≤ 3 卡 · 先讲人话再画图 · 纯 SVG）」
- 平时聚焦深度教程与逐点过关；**仅当用户明确表示某概念抽象、需要直观画面时**，按 [`.agents/skills/teach-ncp-genl/SKILL.md`](.agents/skills/teach-ncp-genl/SKILL.md) 生成移动端友好、亮色高可读、严格聚焦单一概念的交互 HTML（**双语考试术语、具身智能+日常类比、可选暗黑切换**）：
  1. **顺序铁律（先解释再画图）**：永远先用清晰的大白话讲透核心概念直觉与增量锚点（`新知识 = 老知识 + 新变化`），**再**展示图解/图表。
  2. **篇幅上限（最多 3 张卡片 / 分区）**：每份图解严格控制在 **≤ 3 张卡片**，只讲透用户点名的单一概念，**严禁发散添加无关知识点或臃肿的独立可选实验台**。
  3. **纯净渲染与零缺字**：一律采用响应式纯内联 **`<svg viewBox="...">`**（**0 `<canvas>`** 与 HiDPI DPR 循环）；SVG `<text>` 内严禁使用易变方框 `▯` 的 Unicode 符号（如 `✓`/`✗`/`❌`），改用矢量 `<path>` 或清晰 ASCII；标签必须留足边距防重叠。
  4. **全站统一顶栏 + CI Lint 门禁**：全部 GitHub Pages HTML（含 `lessons/*.html`、`tutorials/`、`slides/`、`flashcards/`、`glossary.html`、`index.html`）必须继承唯一规范顶栏（`data-ncp-nav="v1"`：`首页 / 教程 / PPT / 闪卡 / 图解 / 术语表`，含当前页高亮）。任何标记为 `DONE` 的命令必须先通过 **`scripts/lint_pages.py` 静态校验**、`git push` SHA 对齐、GitHub Pages 构建 `success` 与部署内容标记核验（由 `scripts/sync_status_hub.py` 强制校验），否则只能标记 `FAILED`。

### 4. 当日学习收尾双验收（Storage Strength 强化）
当天计划的知识点全部逐条过关后，统一执行收尾闭环（遵循 `/teach` 的 **Fluency vs. Storage Strength** 理念，通过**合意难度 Desirable Difficulty：主动提取 Retrieval + 间隔重复 Spacing + 交错练习 Interleaving** 打造长期记忆）：
1. **交错式综合新场景变式题**：3–5 道融合当日多个知识点 + 1 道抽查历史 `learning-records/` 的全新工程情景题，检验迁移与抗遗忘能力。
2. **费曼反向输出**：由用户用自己的话（优先采用**增量描述法**）向 Agent 讲解核心因果，Agent 扮演挑剔考官追问边界条件，并按**证据门槛**沉淀至 `learning-records/` 与错题本（`kb/05-mistakes/`）。

### 5. 吸收自 `/teach` 技能的状态化教学与反泄题硬规则（详见 [`.agents/skills/teach-ncp-genl/SKILL.md`](.agents/skills/teach-ncp-genl/SKILL.md)）
1. **状态化工作区**：以 [`MISSION.md`](MISSION.md) 为北极星、[`NOTES.md`](NOTES.md) 记录教学偏好、[`kb/GLOSSARY.md`](kb/GLOSSARY.md) 锁定全库统一术语口径、[`learning-records/`](learning-records/) 以 ADR 形式记录**已验证掌握的知识点、先验知识与纠正过的误区**（仅讲过不算学会，必须有作答/费曼证据才落盘），用以动态计算**最近发展区（ZPD）**。
2. **知识获取 vs. 技能内化分离**：讲新知识时「难度是敌人」（保护工作记忆，靠热点倒挖 + 增量定位 + 清晰叙事降低理解阻力）；做练习与检测时「难度是工具」（靠主动提取与紧密反馈环建立长期记忆）。
3. **反泄题出题铁律（Anti-Leak Quiz Rules）**：所有选择题的 4 个选项**字数/长度必须尽量一致**、**正确答案位置（A/B/C/D）随机轮换**、**严禁通过排版加粗或细节密度暗示答案**。
4. **严格引用纪律**：只引用本会话实际打开核验过或已收录在 `kb/` 中的可信链接，绝不凭参数记忆编造外部 URL。

---

## 三、知识库溯源与大文件硬约束

1. **权威溯源优先级**：P0 官方 Study Guide & 10 域知识卡（[`kb/INDEX.md`](kb/INDEX.md)） > P1 核验实考复盘与 Preporato 题库解析 > P2 第三方外链。问答与解析必须附带官方 Objective 编号与本地/原始链接。
2. **> 1MB 大文件禁入 Git**：所有超过 `1 MB` 的资料必须先上传至 Google Drive 目录 [NVIDIA-NCP-GENL-Study-Materials](https://drive.google.com/drive/folders/12eoC0jaSqFAtIVWvFnRjmxOO2QDH0Lyc)，仓库中仅保留一一对应的 Markdown 文件（记录 `gdrive_url`、`source_url` 与转化内容）。

---

## 四、GitHub 自动化推送与发布硬协议（所有会话与 Automations 无条件遵守）

> 远程沙盒默认策略会拦截直接向 `main` 的推送（`HTTP 403`），且仓库已启用 GitHub Actions 自动校验合并与 Pages 部署（[`.github/workflows/ncp-pages-automerge.yml`](.github/workflows/ncp-pages-automerge.yml)）。**无论定时任务 Prompt 如何描述，所有发布必须严格执行本协议**：

1. **严禁直推 `main`**：绝不执行 `git push origin main`；一切改动必须推送至约定前缀分支 **`auto/ncp-*`** 并开 PR 指向 `main`。
2. **离线默认命令**：沙盒内 `pypi.org` 可能无法解析，运行仓库 Python 脚本一律优先 **`uv run --offline python ...`**（不要用 `uv run --with markdown`）。
3. **单命令标准发布入口（强烈优先）**：改动就绪并跑完 `uv run --offline python scripts/build_site.py` 后，直接执行：
   ```bash
   uv run --offline python scripts/publish_auto_pr.py \
     --slug <short-slug> \
     --message "<commit/PR title>" \
     --verify-url <PAGES_URL> \
     --expect-marker "<VERSION_OR_CMD_MARKER>" \
     --allow-api-blob-fallback
   ```
   该脚本自动完成：**本地预检（语法 / `state.json` / `NCP_STATUS_HUB.md` ≤ 2,000 非 URL 字符 / `lessons/` 与 `docs/lessons/` 字节一致 / `lint_pages.py`）→ 建 `auto/ncp-*` 分支并提交推送 → 创建 PR（GraphQL 403 时自动降级 REST API）→ 调用 `scripts/sync_status_hub.py --wait-pr` 等待自动合并 + Pages `success` + URL 标记核验（Gate 1–3）→ 全部通过后才覆写 Zone A Google Doc 极简学习看板并切回最新 `main`（随后将对应 Linear Issue 标为 `Done`）**。
4. **反假 `DONE` 铁律**：严禁在 PR 合入 `main` 且通过 Gate 1–3 之前将 Linear Issue 标为 `Done`；若任意门禁失败，只能保留 `In Progress`（或 `Blocked` + `needs-input`）并在 4 项回执中标注 `FAILED` / `BLOCKED` 与精确错误。

