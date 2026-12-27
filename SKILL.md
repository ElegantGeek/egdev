---
name: egdev
description: "V2.1.0 · 通用项目开发规范（不限平台）：接到开发 / 开新项目请求时先检查全局数据目录 `~/.egdev/`（config.json / skills-index.json / projects.json），缺失则扫描环境全部 skill 根初始化索引与默认配置，已有则按 hash/stat 增量刷新；项目根 AGENTS.md 存在则继承已启用 skill 直接执行（不重复询问，有新领域才补选）；projects.json 有本项目登记但无 AGENTS.md 则补写后直接执行、不重复询问；无继承时由 agent 通读 skills-index（name / summary / domains 仅作参考），结合项目类型、阶段与需求自行判断候选并按领域分组用 interaction_ask 多选确认参与本次开发的 skill——不局限于需求字面关键词，要主动补全用户没提但值得问的能力（如新项目该不该走 egr 发布流程），不写死清单；只读取并执行已启用 / 勾选 skill 的最新 SKILL.md，先做偏差审计（符合 / 偏差 / 缺失）并按偏差修复，多 skill 或可拆模块按 skill / 模块开多个子代理并行执行，主代理汇总并集成校验，有依赖或共享文件冲突的步骤串行；在项目根落盘或增量更新 AGENTS.md（项目信息、已启用 skill 与负责面、版本口径 / 构建验证命令与环境 / 目录禁区用户约束 / 基线、偏差审计、待验证 / 遗留、引用清单）并登记 projects.json，收尾核对项目「关于」页面或致谢区块是否按引用清单展示全部引用过的项目与组件（EG 系列 + 第三方开源，名称 + 一句说明）。触发词：开发规范、开发规格、egdev、开新项目、我要开发一个项目、统一规范的 skill、引用这个 skill 开发、项目开发规范、选型。仅当要开发 / 开新项目或首次建立项目开发规范时使用；不用于直接执行既有 skill 的业务、不用于封装 / 打包发布（走 egr）、不替代所勾选 skill 的内容。"
metadata:
  version: "2.1.0"
  category: "workflow"
  tags: "egdev, devspec, workflow, project, scaffold, skill-selection, index, audit"
  owner: "ElegantGeek"
---

# egdev — 项目开发规范与 skill 选型

职责边界：通用项目开发规范，不限定平台。入口先维护 `~/.egdev/` 全局 skill 索引；再按 `F` / `projects.json` 继承或按索引匹配确定 `C`，读 `C` 内最新 skill 做偏差审计并执行（可并行），最后落盘 `F` 与 `projects.json` 供后续会话继承。具体能力一律由 `C` 内 skill 提供，本 skill 不重抄、不写死 skill 清单。

## 键

- `E` = 全局数据目录 `~/.egdev/`：`config.json`（`version_policy=最新版`、`parallel_subagents=true`、`schema_version`、`initialized_at`）、`skills-index.json`（`name/path/scope/version/summary/domains/hash`）、`projects.json`（项目路径 → `F` 路径 → 已启用 skill → 更新时间）。
- `F` = 项目根的项目开发规范文件，默认 `AGENTS.md`；已存在先读全文再增量更新。
- `C` = 本次开发执行的 skill 全集：`F` 继承的已启用 skill + 本轮 interaction_ask 勾选的 skill。
- `ASK` = interaction_ask 的硬限制与询问规则（见下节）。

## 流程

1. **E 检查**：`E` 缺失 → 建目录，扫环境全部 skill 根（内置 `.skills` + user `.user_skills` + connector），解析各 `SKILL.md` frontmatter 写 `skills-index.json`，写默认 `config.json`，向用户简报；`E` 已有 → 按 hash / stat 对比 skill 根，只重读新增 / 变更 skill 更新索引，删已消失项。出口：`skills-index.json` 与 `config.json` 为最新。
2. **继承检查**：`F` 存在 → 读全文，已启用 skill 并入 `C`，直接进第 5 步（不重复询问已记录项；出现 `F` 未覆盖的新领域才进第 3 步补选）；`projects.json` 有本项目登记但 `F` 缺失 → 按登记补写 `F`、登记 skill 并入 `C` 后直接进第 5 步，不重复问；两者都没有 → 第 3 步。出口：有继承 / 登记 → 第 5 步（或补选）；无 → 第 3 步。
3. **匹配**：通读 `E/skills-index.json`（`name / summary / domains` 只作参考），结合项目类型、阶段与需求自行判断该推荐哪些 skill；不局限于需求字面关键词，要主动补全用户没提但值得问的能力（如新项目该不该走 EGR 发布流程）；按领域分组，每组 2–4 个候选并按相关度排序；不写死清单、不限 SDK（示例：UI → egui、日志 → eglc、MCP 服务端 → egm、保活 → egk、发布 → egr、编码 / 排障类内置 skill，一律以索引现查为准）。出口：候选按领域成组；无相关候选 → 跳过第 4 步进第 5 步并在 `F` 注明。
4. **询问**：用 interaction_ask 按领域多选（multi_select）问用户「哪些 skill 参与本次开发」，遵守 `ASK`；勾选项并入 `C`。出口：`C` 已确定。
5. **执行 + 偏差审计**：对 `C` 内每个 skill 读最新 `SKILL.md`；对照其硬性要求核对工程现状，列「符合 / 偏差 / 缺失」，按偏差修复（只改与需求 / 偏差相关的代码）；`C` 外 skill 不读不引入依赖。`C` 含多个 skill 或任务可拆模块且 `config.json` `parallel_subagents=true` 时，按 skill / 模块开多个子代理并行执行（每个子代理只读并执行自己负责 skill 的 SKILL.md，不越界读 `C` 外 skill），主代理汇总并做集成校验；存在依赖、共享文件冲突或需顺序接入的步骤串行。核对版本号 / README / CHANGELOG / module.prop 等元数据同步与实际构建验证；未实测项写入 `F`「待验证 / 遗留」。出口：按选型完成开发并通过集成校验。
6. **落规范**：写 / 增量更新 `F` 并登记 `E/projects.json`（项目路径 → `F` 路径 → 已启用 skill → 时间），`F` 至少含：项目信息（名称、目标、平台）、已启用 skill（skill + 负责面，不写死版本号，口径「最新版」）、约定（版本口径 / 构建验证命令与环境 / 目录禁区用户约束 / 基线）、偏差审计（符合 / 偏差 / 修复）、待验证 / 遗留、**引用清单（关于页展示）**。出口：`F` 与 `projects.json` 已落盘。
7. **汇报**：报 `F` 绝对路径、已启用 skill（最新版口径）、偏差审计结论与修复项、未勾选 / 跳过项、待验证 / 遗留；**收尾核对**：项目「关于」页面（或同类关于 / 致谢区块）已按引用清单展示全部引用过的项目与组件（全部 EG 系列 + 第三方开源组件 / SDK，名称 + 一句说明，版本可写实际使用版本或最新版，缺则补写）；对照下方模板自检 `F` 齐全。出口：完成。

## ASK（interaction_ask 硬限制）

- 1–4 题；每题 2–4 个选项；选项必须是实际答案（如具体 skill 名 + 简短负责面），不得是「上传图片」等操作，不用「其他，请填写」变相自由输入。
- 领域题超出 4 题 → 合并相邻领域或只问最关键的 4 个；某领域仅 1 个候选 → 并入相邻领域，或设「采用 <name>」「不采用」两个选项，不默认启用；无候选的领域删去。
- 已由 `F` 继承的领域不再问；用户未回复不改 `F`、不替其选型。

## 规范文件模板（`F`）

```markdown
# 项目开发规范 — <项目名>
- 项目：<名称>｜<一句话目标>｜平台 <...>
- 已启用 skill：
  | skill | 负责面 |
  |---|---|
  | <name> | <...> |
- 约定：
  - 版本口径：最新版（以环境 skill 根当前版本为准，不写死版本号）
  - 构建验证命令与环境：<命令 / JDK / Gradle / ANDROID_HOME / --no-daemon 等>
  - 目录禁区 / 用户约束：<...>
  - 基线：<git 提交 / 无 git 时的文件清单>
- 偏差审计：<符合 / 偏差 / 修复结果>
- 待验证 / 遗留：<未实测项 / 缺口>
- 引用清单（关于页展示）：
  | 名称（项目 / 组件） | 一句说明（版本可写实际使用版本或最新版） |
  |---|---|
  | <EGUI / EGLC / EGM / EGK / 第三方开源组件 ...> | <...> |
```

## 红线

- 用户点名 / 选中 egdev 即按本流程执行，不只解释；开发请求先选型后动代码。
- 候选来自 `E/skills-index.json` 实时匹配，不写死清单；索引只认环境 skill 根目录（内置 `.skills` + user `.user_skills` + connector），不认项目内副本。
- 不替用户猜测勾选，`C` 外 skill 不读不引入依赖；`ASK` 是硬约束，未回复不落 `F`。
- 不伪造验证：未实测 / 未构建标「待验证」，结论以实际命令输出为准。
- 数据只写 `E` 与 `F`；`F` 已存在先读后增量改，不覆盖既有规则。