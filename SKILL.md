---
name: egdev
description: "V3.0.0 · 通用项目开发调度（不限平台，纯调度不抄子 skill）：接开发 / 开新项目请求时依次派活——egindex 刷全局索引 → egspec 继承检查（有 AGENTS.md 继承已启用 skill，有新领域才补选）→ agent 通读索引自主判断候选（不按需求字面关键词机械匹配，主动补全用户没提但值得问的能力，如新项目是否走 egr 发布流程，不写死清单）→ interaction_ask 多选 → 执行选中 skill（偏差审计、可并行子代理、集成校验）→ egspec 落规范与登记 → egabout 核对关于页引用清单 → 汇报。触发词：开发规范、开发规格、egdev、开新项目、我要开发一个项目、统一规范的 skill、引用这个 skill 开发、项目开发规范、选型。仅当要开发 / 开新项目或首次建立项目开发规范时使用；不用于只刷索引（走 egindex）、只读写 AGENTS.md 或登记（走 egspec）、只核对关于页（走 egabout）、封装 / 打包发布（走 egr）、直接执行业务 skill。"
metadata:
  version: "3.0.0"
  category: "workflow"
  tags: "egdev, devspec, workflow, project, scaffold, skill-selection, index, audit"
  owner: "ElegantGeek"
---

# egdev — 项目开发调度

只调度不干活：不写、不抄、不改子 skill 的内容与步骤；只决定先后、派给谁、失败去哪。具体能力由 `I` / `S` / `A` 与 `C` 内 skill 提供。

## 键

- `I` = egindex（索引 `~/.egdev/config.json` + `skills-index.json`）
- `S` = egspec（项目根 `AGENTS.md` 即 `F` + `~/.egdev/projects.json`）
- `A` = egabout（关于页引用清单）
- `C` = 本次执行的 skill 全集：`F` 继承的已启用 skill + 本轮 interaction_ask 勾选的 skill
- `ASK` = interaction_ask 的硬限制（见下节）

## 流程

1. **刷索引**：调 `I`：`egindex refresh`（`~/.egdev/` 缺失先 `egindex init`），看它的一行摘要。出口：索引为最新 → 第 2 步。命令缺失 / 失败 → 如实报并停（旧索引可用时问用户是否沿用旧索引继续）。
2. **继承检查**：调 `S`：`egspec show --project <项目目录>`，按 `agents_md` / `registered` 三态走：
   - `agents_md: exists` → 读 `F`，已启用 skill 并入 `C`；有 `F` 未覆盖的新领域 → 第 3 步补选，否则 → 第 4 步（不重复问已记录项）。
   - `registered: yes` 且 `agents_md: missing` → 按 `S` 的补写流程落 `F`，skill 并入 `C` → 第 4 步。
   - 两者皆无 → 第 3 步。
   `S` 失败 → 如实报，退化为直接读项目根 `AGENTS.md` 判断并在汇报注明，再按上述三态走。出口：已定去向。
3. **选型**：先 `egindex brief` 速览，需要再 `egindex query "<需求>"` 粗筛或读索引；由 agent 自行判断推荐哪些 skill——结合项目类型、阶段与需求，不按需求字面关键词机械匹配，主动补全用户没提但值得问的能力（如新项目该不该走 EGR 发布流程）；按领域分组，每组 2–4 个按相关度排序；不写死清单、不限 SDK，也不按领域关键词机械映射。用 interaction_ask 按领域多选（multi_select）问「哪些 skill 参与本次开发」，守 `ASK`；勾选项并入 `C`。出口：`C` 已确定 → 第 4 步；无相关候选 → 跳过询问直接进第 4 步并在 `F` 注明。
4. **执行**：读 `C` 内每个 skill 最新 `SKILL.md`；对照其硬性要求做偏差审计（符合 / 偏差 / 缺失）并按偏差修；`C` 外 skill 不读不引入依赖。`C` 含多个 skill 或可拆模块且 `~/.egdev/config.json` `parallel_subagents=true` 时，按 skill / 模块开子代理并行（每个只执行自己负责的 skill），主代理汇总并集成校验；有依赖、共享文件冲突或需顺序接入的步骤串行。核对版本号 / README / CHANGELOG / module.prop 等元数据同步与实际构建验证；未实测项记「待验证 / 遗留」。出口：按选型完成开发并通过集成校验 → 第 5 步；子任务失败如实记并报，不伪造结果 → 第 5 步。
5. **落规范**：按 `S` 的流程写 / 增量更新 `F`，`egspec register --project <目录> --skills <C>`，`egspec validate --project <目录>`。出口：`validate: PASS (6/6)` 且已登记 → 第 6 步；FAIL 按缺块补齐重验，仍 FAIL 如实报 → 仍进第 6 步。
6. **关于页**：按 `A` 的流程 `egabout check <目录>`；有 `missing_in_refs` / `missing_in_about` 就核对并补写引用清单与关于页 / 致谢块后复跑。出口：`check: PASS` 或写明待验证 → 第 7 步。
7. **汇报**：报 `F` 绝对路径、`C` 与各自负责面、偏差审计结论与修复、未勾选 / 跳过项、待验证 / 遗留、关于页核对结果。出口：完成。

## ASK（interaction_ask 硬限制）

- 1–4 题；每题 2–4 个选项；选项必须是实际答案（如具体 skill 名 + 简短负责面），不得是「上传图片」等操作，不用「其他，请填写」变相自由输入。
- 领域题超出 4 题 → 合并相邻领域或只问最关键的 4 个；某领域仅 1 个候选 → 并入相邻领域，或设「采用 <name>」「不采用」两个选项，不默认启用；无候选的领域删去。
- 已由 `F` 继承的领域不再问；用户未回复不改 `F`、不替其选型。

## 红线

- 用户点名 / 选中 egdev 即按本流程调度，不只解释；开发请求先选型后动代码。
- 只调度不内联替代子 skill：索引 / 规范 / 关于页各自派 `I` / `S` / `A`；子 skill 或 CLI 未装 → 报缺并停，不手写替代。
- 候选来自当前索引、不写死清单；不替用户猜选，`C` 外 skill 不读不引入依赖；`ASK` 是硬约束，未回复不落 `F`。
- 不伪造验证：未实测 / 未构建标「待验证」，结论以实际命令输出为准。
- 数据只写 `~/.egdev/` 与 `F`；`F` 已存在先读后增量改，不覆盖既有规则。