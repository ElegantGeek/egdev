# egdev

通用项目开发调度 skill（当前版本 V3.5.0，纯调度）：**固定对接的子项目只有 egindex 与 egspec 两个**（索引 / 规范文件），egdev 只定先后、派活与失败去向；egabout、egui、eglc、egm、egk、egr 等其他 skill 只是从索引选进 `C` 的候选执行 skill，不是 egdev 的子项目（egabout 是否参与由选型判断与用户勾选决定）。

## 定位

egdev 是给 AI Agent 使用的**通用项目开发调度**，不限定平台、不抄子 skill 内容。接开发 / 开新项目请求时按序派活：

- **egindex**（V1.2.0，本仓库 [`egindex/`](egindex/) 子目录）：维护 `~/.egdev/config.json` + `skills-index.json`，CLI `init / refresh / query / brief / stat`。
- **egspec**（V1.1.1，本仓库 [`egspec/`](egspec/) 子目录）：维护项目根 `AGENTS.md` 与 `~/.egdev/projects.json`，CLI `show / register / validate`。
- **egabout**（V1.0.1）：核对 / 整理项目「关于」页引用清单（EG 系列 + 第三方开源），CLI `scan / check / list`，可单独用于老项目。

两个固定子项目（egindex、egspec）各有独立 `SKILL.md` 与零依赖 python3 CLI（装 `~/.local/bin`，源码在各自 skill 目录）；egabout 同样自带 CLI 但它只是候选执行 skill，不属于 egdev 子项目。

## 核心流程（9 步纯调度）

1. **刷索引**：调 `egindex refresh`（`~/.egdev/` 缺失先 `egindex init`）；失败如实报并停（旧索引可用时问用户是否沿用）。
2. **继承检查**：调 `egspec show --project <目录>`；`agents_md: exists` → 读 `AGENTS.md`（`F`），已启用 skill 预填进 `C`（第 4 步列出确认），**仍进第 3 步选型**；`registered: yes` 且缺 `F` → 按 egspec 补写 `F`、登记 skill 预填进 `C`（第 4 步列出确认）后仍进第 3 步；两者皆无 → 第 3 步。三态都汇入选型，不因继承而截断。
3. **选型（每次必做）**：`egindex brief` / `egindex query "<需求>"` 粗筛或通读索引；结合需求与项目现状（有没有 UI / 日志 / MCP / 保活 / 发布等，`F` 未覆盖的、索引里新出现的如 `egabout`）自行判断推荐「增量候选」——不按需求字面关键词机械匹配、不写死清单、不限 SDK；候选里必须包含继承自 `F` 的已启用 skill（标注「已启用」）与增量候选一起；按领域分组、每组 2–4 个按相关度排序。候选（含继承已启用 + 增量）交第 4 步；每次都进第 4 步，不可跳过。
4. **询问（每次必做，不得跳过）**：无论新项目 / 有 `F` 继承 / 有无增量候选，都必须调用 `interaction_ask` 弹窗**列出本轮全部候选**（可多轮弹窗，全部列完；守 `ASK`）——已启用的继承 skill（标「已启用」）+ 增量候选，由用户勾选确认本轮最终参与开发的 `C`（继承项被取消勾选则本轮不执行该项）；无增量候选时同样列出已启用清单多选确认（取消勾选即本轮不执行）；连已启用也为空时出「继续执行」「重新选型」「取消」确认题（「重新选型」回第 3 步，「取消」停并如实报）；不允许只用正文问或省略。`C` 确定后进第 5 步。
5. **读 skill 与偏差审计**（动 `D` 与代码前）：读 `C` 内每个 skill 最新 `SKILL.md`，对照硬性要求做偏差审计（符合 / 偏差 / 缺失），偏差项列入 `D` 待修；`C` 外 skill 不读不引入依赖。
6. **立开发文档（`D`）**（基于偏差清单、动代码前必做）：写 / 增量更新项目开发文档（默认项目根 `开发文档.md`；已有 `docs/` 目录或用户指定按其惯例；已存在先读再改）；内容含目标与范围、按偏差清单拆任务（每个任务标负责的 skill 与对应偏差修复）、优先级、依赖关系、并行分组（哪些可并行 / 哪些串行或有前置）、验收标准、遗留 / 清理项；必须按「多任务并行」编排（能并行的一组任务对应并行子代理）；写失败如实报并停、不动代码。
7. **执行**：严格按 `D` 走；`C` 含多个 skill 或可拆模块且 `parallel_subagents=true` 时按 `D` 并行分组开子代理并行，主代理汇总并集成校验，依赖 / 共享文件冲突 / 有前置的任务串行；核对版本号 / README / CHANGELOG 等元数据同步与实际构建验证；未实测项记「待验证 / 遗留」。
8. **落规范**：按 egspec 流程写 / 增量更新 `AGENTS.md`（约定写入 `开发文档：<D 路径>`），`egspec register` + `egspec validate`；出口判据 `validate PASS（全部必填块通过）` 且已登记，FAIL 按缺块补齐重验。
9. **汇报**：`F` 路径、`D` 路径、`C` 与负责面、偏差与修复、未采用项 / 待验证 / 遗留；选了 egabout 才报关于页核对结果。

## 安装

1. `SKILL.md` 放 `.user_skills/egdev/SKILL.md`；固定子项目 egindex、egspec 各自放入 `.user_skills/<name>/`（含 SKILL.md 与 CLI 源码），并在 `~/.local/bin/` 放 `egindex` / `egspec` 可执行入口（或符号链接）；egabout 作为普通候选 skill 放入 `.user_skills/egabout/`（其 CLI 仅在勾选后使用）。
2. 首次执行 `egindex init` 自动创建 `~/.egdev/`（`config.json`、`skills-index.json`），`egspec register` 自动创建 `projects.json`。
3. 环境要求：Agent 具备文件读写、命令执行能力，以及 `interaction_ask` 交互弹窗能力。

## 使用

- 每次执行 egdev 都必须调用 `interaction_ask` 弹窗确认本轮参与的 skill（跳过或只正文问即违规）。
- 触发范围（带语境，不用裸泛词）：开发项目、开发功能、写代码、改代码、改项目、改功能、加功能、新增功能、修 bug、修问题、重构项目、优化代码、迭代项目、升级改造、维护项目、继续做项目、接着做项目，以及任何项目 / 功能 / 代码的开发、修改、维护请求；skill 本身的创建 / 改造 / 审查走 egs，不触发 egdev。
- 直接点名触发，例如：
  - 「用 egdev 给我这个新项目定一套开发规范」
  - 「按 egdev 选一下这次要引哪些 skill」
  - 「这个项目补一份 AGENTS.md 开发规范」
- 只刷索引 / 只补 `AGENTS.md` / 只核对关于页可直接点名 `egindex` / `egspec` / `egabout`，不走 egdev 整链。
- 同项目后续会话读取 `AGENTS.md` / `projects.json`，已启用 skill 预填并随弹窗一起列出确认（不隐藏）；每次选型仍由 agent 通读索引结合项目现状判断有无值得问的增量候选。
- 未实测 / 未构建项必须标「待验证」，未处理缺口记入「遗留」，不伪造验证。

## 目录结构

```
.
├── SKILL.md                  # egdev skill 本体（V3.5.0，纯调度）
├── README.md                 # 本说明
├── docs/
│   ├── egdev-开发文档.md      # V3.5.0 架构、调度流程、数据所有权与版本历史
│   └── egdev-修复文档.md      # 复盘问题与修复记录（R1–R16 + 审查 + V3.0.0 拆分 + V3.1.0 选型开放 + V3.2.0 开发文档 + V3.2.1 触发扩展 + V3.3.0 必问弹窗 + V3.3.1 审查修补 + V3.4.0 继承 skill 上弹窗 + V3.4.1 子项目边界 + V3.5.0 审阅问题全改）
├── egindex/                  # 固定子项目 egindex（V1.2.0）
│   ├── SKILL.md              # egindex skill 本体
│   ├── egindex.py            # 零依赖 python3 CLI 源码
│   ├── README.md             # 子项目说明
│   └── docs/egindex-开发文档.md
├── egspec/                   # 固定子项目 egspec（V1.1.1）
│   ├── SKILL.md              # egspec skill 本体
│   ├── egspec.py             # 零依赖 python3 CLI 源码
│   ├── README.md             # 子项目说明
│   └── docs/egspec-开发文档.md
└── .gitignore
```

运行时全局数据目录（不在仓库内）：

```
~/.egdev/
├── config.json          # egindex 所有：version_policy / parallel_subagents / schema_version / initialized_at
├── skills-index.json    # egindex 所有：name/path/scope/version/summary/domains/hash
└── projects.json        # egspec 所有：项目路径 → AGENTS.md 路径 → 已启用 skill → 更新时间
```

## 文档

- [docs/egdev-开发文档.md](docs/egdev-开发文档.md)：V3.5.0 定位与拆分动机、数据所有权、9 步调度与失败去向、ASK / 红线、子 CLI 契约摘要、`AGENTS.md` 模板、版本历史与验证记录。
- [docs/egdev-修复文档.md](docs/egdev-修复文档.md)：V1.1.1 → V3.5.0 的逐条修复记录（R1–R16、V2.0.1 / V2.1.1 EGS 审查修补、V3.0.0 拆分重构 M1–M8、V3.1.0 选型开放 N1–N6、V3.2.0 立开发文档 P1–P4、V3.2.1 触发词扩展 Q1、V3.3.0 必问弹窗 T1–T3、V3.3.1 EGS 审查修补 U1–U3、V3.4.0 继承 skill 上弹窗 W1–W4、V3.4.1 子项目边界 X1、V3.5.0 审阅问题全改 Y1–Y6）。
- [egindex/README.md](egindex/README.md)：固定子项目 egindex（V1.2.0）说明。
- [egindex/docs/egindex-开发文档.md](egindex/docs/egindex-开发文档.md)：egindex 设计、CLI 契约、实测记录与版本历史。
- [egspec/README.md](egspec/README.md)：固定子项目 egspec（V1.1.1）说明。
- [egspec/docs/egspec-开发文档.md](egspec/docs/egspec-开发文档.md)：egspec 设计、CLI 契约、六块判定、实测记录与版本历史。

## 版本

- **V3.5.0**（当前，2026-12-28）：纯 review 问题全改——① ASK 容量冲突：一轮最多 4 题 × 2–4 选项，放不下按领域分多轮 interaction_ask 弹完、全部候选列到、单题 >4 拆多题；② 流程改 9 步：「读 `C` 内 skill + 偏差审计」提到立 `D` 之前，立 `D` 基于偏差清单拆任务，执行严格按 `D`、写 `D` 失败如实报并停、不动代码；③ 红线 5 改为 egdev 自身只写 `~/.egdev/`、`F` 与 `D`，项目代码 / 产物由 `C` 内 skill 按 `D` 修改；④ 触发词去裸泛词改带语境（开发项目 / 开发功能 / 写代码 / 改代码 / 改项目 / 改功能 / 加功能 / 新增功能 / 修 bug / 修问题 / 重构项目 / 优化代码 / 迭代项目 / 升级改造 / 维护项目 / 继续做项目 / 接着做项目）+「任何项目 / 功能 / 代码的开发、修改、维护请求」；⑤ 去重：子项目边界只留职责段（description 一句），每次必调 interaction_ask 保留第 4 步 + 红线（其余用「守 `ASK`」）；⑥ 第 4 步无增量候选固定为「列出已启用清单多选确认（取消勾选即本轮不执行）」，落规范出口改 `validate PASS（全部必填块通过）`，F 约定写 `开发文档：<D 路径>`（egspec V1.1.1 模板加可选行）。
- V3.4.1：明确子项目边界——egdev 固定对接的子项目只有 egindex（`I`）与 egspec（`S`）两个；`C` 内其他 skill（egui / eglc / egm / egk / egr / egabout 等）是从索引选进 `C` 的候选执行 skill，不是子项目；description / 职责段 / 键节同步。
- V3.4.0：继承已启用 skill 也上弹窗——第 3 步候选必须包含继承自 `F` 的已启用 skill（标「已启用」）与增量候选；第 4 步弹窗列出全部候选（已启用继承 + 增量），由用户勾选确认最终 `C`（继承项取消勾选则本轮不执行）；`ASK`/description 去掉「已启用不重复问/列」；仍每次必调 `interaction_ask`。
- V3.3.1：EGS 审查修补——第 4 步补「重新选型」回第 3 步、选「取消」停并如实报的去向；`ASK` 补「全部无候选仍按第 4 步出确认题」；汇报用词改「未采用项」；「每次执行必调 interaction_ask」要求不变。
- V3.3.0：每次执行必调 `interaction_ask`——第 3 步删「无值得问候选 → 跳过第 4 步」；第 4 步改为每次必做：无论新项目 / 有 `F` 继承 / 有无增量候选，都必须调用 `interaction_ask` 弹窗确认本轮参与 skill（无增量候选也出「按当前 `C` 执行」「重新选型」「取消」等确认题），不允许只正文问或省略；description 加「每次执行都必须 interaction_ask 弹窗确认」；红线补「每次执行必调 interaction_ask，跳过或只正文问即违规」。
- V3.2.1：触发词扩展——开发、写代码、改代码、改项目、改功能、加功能、新增功能、修 bug、修问题、重构、迭代、优化、升级改造、维护项目、继续做、接着做等开发 / 修改类口语请求均可触发；边界明确不用于 skill 本身的创建 / 改造 / 审查（走 egs），与 egs 触发词无重叠。
- V3.2.0：开发前先立开发文档——第 4 步询问确定 `C` 后、第 6 步执行前新增第 5 步「立 `D`」（默认项目根 `开发文档.md`，已有 `docs/` 或用户指定按其惯例；含目标 / 任务拆解 / 优先级 / 依赖 / 并行分组 / 验收 / 遗留清理，按多任务并行编排）；执行严格按 `D` 走，并行分组对应并行子代理；红线补「未立 `D` 不动代码」；流程 8 步。
- V3.1.0：选型开放——继承检查三态都汇入第 3 步选型（删「有新领域才补选 / 不重复问已记录项」截断）；选型每次必做（通读索引 + 结合需求与项目现状自主判断增量候选，已启用不重复列）；egabout 不再写死为收尾步骤，降为索引普通候选，选了才按其流程执行并汇报关于页核对；`ASK` 改为「已在 `C` 的已启用 skill 不重复问，每次仍由 agent 判断有无值得问的新候选」。
  - 子 skill 版本：egindex V1.2.0（本仓库 `egindex/` 子目录）；egspec V1.1.0（本仓库 `egspec/` 子目录）；egabout V1.0.1。
- V3.0.0：拆分重构——egdev 降为纯调度；索引 / 规范文件 / 关于页拆给 egindex / egspec / egabout（各带零依赖 CLI）；`~/.egdev/` 数据兼容不迁移。
- V2.1.1：EGS 4.0.0 审查精简。
- V2.1.0：强化候选自主性（agent 通读索引自判、不写死清单）。
- V2.0.1：EGS 审查修补。
- V2.0.0：全局数据目录 `~/.egdev/` + 索引增量刷新、`projects.json` 登记继承、偏差审计、`AGENTS.md` 模板与红线升级、关于页引用清单收尾核对。
- V1.1.1：EGS 审查修补。
- V1.1.0：并行子代理与集成校验。
- V1.0.0：初版（清点 → 候选 → 弹窗多选 → 执行 → 落盘 `AGENTS.md`）。