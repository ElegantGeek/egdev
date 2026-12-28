# egdev V3.5.0 开发文档（纯调度 + 两子项目）

- 版本：V3.5.0（纯调度；固定子项目只有 egindex / egspec 两个；每次执行必调 interaction_ask 且已启用继承 skill 一并列出确认；偏差审计在立 `D` 之前；9 步流程）
- 日期：2026-12-28（V3.5.0 纯 review 问题全改）
- 技能文件：`.user_skills/egdev/SKILL.md`
- 全局数据目录：`~/.egdev/`（`config.json` + `skills-index.json` 归 egindex；`projects.json` 归 egspec）
- 固定对接子项目（仅两个）：`egindex` V1.2.0（本仓库 `egindex/` 子目录）、`egspec` V1.1.1（本仓库 `egspec/` 子目录）；其余 skill（egui / eglc / egm / egk / egr / egabout 等）只是从索引选进 `C` 的候选执行 skill，不是 egdev 的子项目（各自开发文档：`egindex-开发文档.md`、`egspec-开发文档.md`、`egabout-开发文档.md`）
- 总设计文档：`egdev-V3-拆分开发文档.md`
- 复盘来源：「MiHomeMcp v1.6.1 复盘」、「米家桥 v5.2.0 复盘」（V2 时代）

---

## 1. 定位与拆分动机

### 1.1 V3 定位

egdev 是**通用项目开发调度**（不限平台）：只决定先后、派活给谁、失败去哪，不写、不抄、不改子 skill 的内容与步骤。**egdev 固定对接的子项目只有两个：egindex（`I`）与 egspec（`S`）**；`C` 内其他 skill 是候选执行 skill，不是子项目。项目开发规范链路的实际能力：

| skill | 版本 | 职责（DUTY） | 数据 / 产物 | CLI |
|---|---|---|---|---|
| `egdev` | V3.5.0 | 调度：刷索引 → 继承检查 → 选型（每次必做）→ 询问 → 读 skill 与偏差审计 → 立开发文档 → 执行 → 落规范 → 汇报 | 只写调度产物 `D`（项目开发文档） | 无（调子 CLI + 读子 SKILL.md） |
| `egindex` | V1.2.0 | 全局 skill 索引维护：初始化 / 增量刷新 / 粗筛 / 速览 / 统计 | `~/.egdev/config.json`、`~/.egdev/skills-index.json` | `egindex init/refresh/query/brief/stat` |
| `egspec` | V1.1.1 | 项目开发规范文件 `AGENTS.md` 与 `~/.egdev/projects.json`：继承检查 / 落规范 / 登记 / 校验（F 约定可写可选行 `开发文档：<D 路径>`） | `~/.egdev/projects.json`、项目 `AGENTS.md` | `egspec show/register/validate` |
| `egabout` | V1.0.1 | 关于页引用清单：扫依赖 / 核对缺项 / 列引用清单 / 补写关于页（可单独用于老项目；在 egdev 中只是索引普通候选，勾选才执行） | 只读 `AGENTS.md` + 项目文件 | `egabout scan/check/list` |

### 1.2 拆分动机

1. **单点职责**：V2 的 egdev 同时做索引协议、规范模板、关于页核对与调度，正文膨胀且改一处牵全身；拆后每个 skill 的 description 唯一锚定自己的职责。
2. **独立复用**：刷新索引、补写 / 校验 `AGENTS.md`、核对关于页在非新项目场景也能单独触发（如老项目补关于页走 egabout，不动 egdev 整链）；在 egdev 整链中 egabout 只是索引普通候选，不写死为收尾步骤。
3. **PROG 程序化**：索引刷新 / hash 比对、`projects.json` 读写、依赖与关于页扫描都是可机械化的判据 → 做成零依赖 CLI（egindex / egspec / egabout），SKILL.md 只写何时调、怎么解读、失败怎么办。
4. **调度即 eglink 模式**：egdev V3 与 eglink 同构——只派活、定先后、报失败去向，不内联子 skill 的做法。

### 1.3 触发边界（description 声明）

- `egdev`：仅当要开发、修改、维护项目 / 功能 / 代码或首次建立项目开发规范时使用。触发词去裸泛词、改带语境：开发项目、开发功能、写代码、改代码、改项目、改功能、加功能、新增功能、修 bug、修问题、重构项目、优化代码、迭代项目、升级改造、维护项目、继续做项目、接着做项目，以及开发规范、开发规格、egdev、开新项目、统一规范的 skill、引用这个 skill 开发、项目开发规范、选型，加一句「以及任何项目 / 功能 / 代码的开发、修改、维护请求」。边界：不用于 skill 本身的创建 / 改造 / 审查（走 egs）、只刷索引（走 egindex）、只读写 `AGENTS.md` / 登记（走 egspec）、只核对关于页（走 egabout）、封装 / 打包发布（走 egr）、直接执行业务 skill。
- 子项目边界（V3.4.1 明确）：egdev 固定对接的子项目只有 egindex 与 egspec 两个；`C` 内其他 skill（egui / eglc / egm / egk / egr / egabout 等）是从索引选进 `C` 的候选执行 skill，不是 egdev 的子项目。各 skill 有各自 description 与触发词（见各自 SKILL.md 与开发文档），互不越界；与 `egs` 触发词（skill / 技能 / EGS / 审 skill / 改 skill 等）零重叠：skill 本身的创建 / 改造 / 审查走 egs，不进 egdev。

---

## 2. `~/.egdev/` 数据所有权

| 文件 | 所有者 | 结构（兼容现状） |
|---|---|---|
| `config.json` | egindex | `schema_version` / `version_policy` / `parallel_subagents` / `initialized_at` |
| `skills-index.json` | egindex | `schema_version` / `updated_at` / `roots[]` / `skill_count` / `skills[]`（`name,path,scope,version,summary,domains,hash`） |
| `projects.json` | egspec | `schema_version` / `projects{ "<abs 项目目录>": { "agents_md", "skills", "updated_at" } }` |

- 互不越权写：egindex 不写 `projects.json`；egspec 不写索引与 config；egabout 只读 `AGENTS.md`（补写仅限用户/调度确认后改关于页与引用清单相关块）。
- 实际 `projects.json` 字段为 `agents_md`（V2 开发文档旧稿写的 `f` 为笔误，以实际文件与 egspec 实现为准）。
- 兼容：V2.1.1 的 `config.json`、`skills-index.json`（121 项）、`projects.json`（含 EGDemo 登记）在 V3 拆分后原样可读，不需迁移。
- 测试隔离：三个 CLI 均支持 `EGDEV_HOME` 覆盖默认 `~/.egdev`（egabout 不读写 `~/.egdev`，不依赖该变量）。

---

## 3. 调度流程（egdev SKILL.md 九步）

1. **刷索引**：调 `egindex refresh`（`~/.egdev/` 缺失先 `egindex init`），看一行摘要。命令缺失 / 失败 → 如实报并停（旧索引可用时问用户是否沿用旧索引继续）。出口：索引最新 → 第 2 步。
2. **继承检查**：调 `egspec show --project <项目目录>`，按 `agents_md` / `registered` 三态：
   - `agents_md: exists` → 读 `F`，已启用 skill 预填进 `C`（第 4 步列出确认），**仍进第 3 步选型**。
   - `registered: yes` 且 `agents_md: missing` → 按 egspec 补写流程落 `F`，skill 预填进 `C`（第 4 步列出确认），仍进第 3 步选型。
   - 两者皆无 → 仍进第 3 步选型。
   - egspec 失败 → 如实报，退化为直接读项目根 `AGENTS.md` 判断并在汇报注明，再按三态走。
   - 出口：`C` 的继承部分已定，三态都汇入第 3 步。
3. **选型（每次必做）**：先 `egindex brief` 速览，需要再 `egindex query "<需求>"` 粗筛或读索引；通读索引并结合需求与项目现状（有没有 UI / 日志 / MCP / 保活 / 发布等，`F` 未覆盖的、索引里新出现的如 `egabout` 等）自行判断推荐「增量候选」——不按需求字面关键词机械匹配、不写死清单、不限 SDK；候选里必须包含继承自 `F` 的已启用 skill（标注「已启用」）与增量候选一起；按领域分组，每组 2–4 个按相关度排序。出口：候选（含继承已启用 + 增量）→ 第 4 步（每次都进，不可跳过）。
4. **询问**（每次必做，不得跳过）：无论新项目 / 有 `F` 继承 / 有无增量候选，都必须调用 `interaction_ask` 弹窗**列出本轮全部候选**（可多轮弹窗，全部列完；守 `ASK`）——已启用的继承 skill（标「已启用」）+ 增量候选，由用户勾选确认本轮最终参与开发的 `C`（继承项被取消勾选则本轮不执行该项）；无增量候选时同样列出已启用清单多选确认（取消勾选即本轮不执行）；连已启用也为空时出「继续执行」「重新选型」「取消」确认题（「重新选型」→ 回第 3 步，「取消」→ 停并如实报）；不允许只用正文问或省略。出口：`C` 已确定 → 第 5 步。
5. **读 skill 与偏差审计**（动 `D` 与代码前）：读 `C` 内每个 skill 最新 `SKILL.md`；对照其硬性要求做偏差审计（符合 / 偏差 / 缺失），偏差项列入 `D` 待修；`C` 外 skill 不读不引入依赖。出口：偏差清单已出 → 第 6 步。
6. **立 `D`**（基于偏差清单、动代码前必做）：按 `D` 的路径约定（默认项目根 `开发文档.md`；已有 `docs/` 目录或用户指定则按其惯例）写 / 增量更新 `D`（已存在先读再改）；内容：目标与范围、任务拆解（按偏差清单拆任务，每个任务标负责的 skill 与对应偏差修复）、优先级、依赖关系、并行分组（哪些任务可并行、哪些必须串行 / 有前置）、验收标准、遗留 / 清理项；必须按「多任务并行」编排（能并行的一组任务对应并行子代理）。出口：`D` 已落盘 → 第 7 步；写失败 → 如实报并停、不动代码。
7. **执行**：严格按 `D` 走；`C` 含多个 skill 或可拆模块且 `config.json` `parallel_subagents=true` 时按 `D` 的并行分组开子代理并行（每组对应一个并行子代理，只执行自己负责的 skill），主代理汇总并集成校验；`D` 中依赖 / 共享文件冲突 / 有前置的任务串行；核对版本号 / README / CHANGELOG 等元数据同步与实际构建验证；未实测项记「待验证 / 遗留」。出口：按 `D` 完成开发并通过集成校验 → 第 8 步；子任务失败如实记并报，不伪造结果 → 第 8 步。
8. **落规范**：按 egspec 流程写 / 增量更新 `F`（约定写入 `开发文档：<D 路径>`），`egspec register --project <目录> --skills <C>`，`egspec validate --project <目录>`；FAIL 按缺块补齐重验，仍 FAIL 如实报并仍进第 9 步。出口：`validate PASS（全部必填块通过）` 且已登记 → 第 9 步。
9. **汇报**：报 `F` 绝对路径、`D` 路径、`C` 与各自负责面、偏差审计结论与修复、未勾选 / 未采用项、待验证 / 遗留；选了 egabout 才报其关于页核对结果。出口：完成。

### 3.1 失败去向总表

| 失败点 | 去向 |
|---|---|
| `egindex` 命令缺失 / 失败 | 如实报并停（旧索引可用时问用户是否沿用旧索引继续） |
| `egspec show` 失败 | 如实报 → 退化人工读 `AGENTS.md` 判断，汇报注明 → 按三态继续 |
| 用户未回复 `interaction_ask` | 不改 `F`、不替其选型、不跳过弹窗继续 |
| `C` 内某 skill 执行失败 / 偏差无法修 | 如实记入「待验证 / 遗留」→ 仍进落规范与汇报，不伪造结果 |
| `D` 写失败 | 如实报错因与尝试路径并停，不动代码 |
| `egspec validate` FAIL | 按报缺块补齐重验；仍 FAIL 如实报 → 仍进汇报（出口判据 `validate PASS（全部必填块通过）`） |
| egabout（勾选时才在 `C`）核对 FAIL | 按其流程核对补写后复跑；仍 FAIL / 无关于页来源 → 写明待验证 → 汇报 |
| 子 skill 或 CLI 未装 | 报缺并停，不手写内联替代 |

---

## 4. 键与 `ASK`

- 键：`I` = egindex、`F` = 项目根 `AGENTS.md`（项目开发规范文件）、`S` = egspec（读写 `F` + `~/.egdev/projects.json`）、`C` = 本轮最终执行的 skill 全集（interaction_ask 弹窗勾选确认，含标「已启用」的继承 skill；继承项被取消勾选则本轮不执行）、`D` = 项目开发文档（默认项目根 `开发文档.md`；已有 `docs/` 目录或用户指定则按其惯例）、`ASK` = interaction_ask 硬限制。（V3.1.0 删除键 `A`：egabout 不再固定派活，只是索引普通候选。）
- `ASK`（interaction_ask 硬限制）：
  - 一轮最多 4 题 × 每题 2–4 个选项；选项必须是实际答案（具体 skill 名 + 简短负责面），不得是操作类选项，不用「其他，请填写」变相自由输入。
  - 一轮放不下（候选多 / 领域多）就按领域分多轮 interaction_ask 弹完，全部候选都要列到；单题候选 >4 拆多题。
  - 某领域仅 1 个候选 → 并入相邻领域或设「采用 <name>」「不采用」两选项，不默认启用；无候选领域删去。
  - 已启用的继承 skill 也要在弹窗里列出让用户确认（不隐藏、不只列增量）；用户未回复不改 `F`、不替其选型、不跳过弹窗继续。

---

## 5. 红线

1. 点名 / 选中 egdev 即按本流程调度，不只解释；开发请求先选型后动代码，未立 `D` 不动代码。
2. 只调度不内联替代子 skill：索引 / 规范各自派 `I` / `S`；子 skill 或 CLI 未装 → 报缺并停，不手写替代。
3. 候选来自当前索引、不写死清单；不替用户猜选，`C` 外 skill 不读不引入依赖；`ASK` 是硬约束，未回复不落 `F`；每次执行必调 interaction_ask，跳过或只正文问即违规。
4. 不伪造验证：未实测 / 未构建标「待验证」，结论以实际命令输出为准。
5. egdev 自身只写 `~/.egdev/`、`F` 与 `D`；项目代码 / 产物由 `C` 内 skill 按 `D` 修改；`F` / `D` 已存在先读后增量改，不覆盖既有内容。

---

## 6. 固定子项目与候选的 CLI 契约摘要（egindex / egspec 为子项目；egabout 仅候选）

完整契约见 `egdev-V3-拆分开发文档.md` §3 与各子 skill 开发文档。

### 6.1 egindex（`~/.local/bin/egindex`）

- `egindex init`：缺文件则全量初始化，已有则等价 refresh（幂等，不覆盖已有 config）。
- `egindex refresh`：按 hash 增量；stdout 恰好一行 `N skills, +a ~b -c`。
- `egindex query "<需求>" [--limit N]`：粗筛候选，每行 `name\tVERSION\tscope\tsummary[:120]`，默认 limit 12；无命中 `(no candidates)`。
- `egindex brief`：按 scope 分组紧凑速览（`- name vX — summary[:60]`）。
- `egindex stat`：计数 / updated_at / roots / config 摘要。

### 6.2 egspec（`~/.local/bin/egspec`）

- `egspec show [--project DIR]`：`project` / `agents_md: exists|missing` / `registered: yes|no` / `skills` / `registered_skills` / `updated_at`。
- `egspec register --project DIR --skills a,b`：写 `projects.json` 条目（绝对路径 `agents_md` + skills + `updated_at`）。
- `egspec validate [--project DIR]`：检查 `AGENTS.md` 六块，`validate: PASS (6/6)` 或 `validate: FAIL missing: ...`。

### 6.3 egabout（`~/.local/bin/egabout`）

- `egabout scan [DIR]`：扫 Gradle / Maven / Cargo / npm / requirements / libs，输出 `dep: name@ver (src)`。
- `egabout list [DIR]`：列 `AGENTS.md` 引用清单条目。
- `egabout check [DIR]`：依赖 vs 引用清单 vs 关于页文案，输出 `refs / deps / about_sources / missing_in_refs / missing_in_about / check: PASS|FAIL`。

---

## 7. `AGENTS.md` 模板（egspec 维护，沿用 V2）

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
  - 开发文档：<D 路径>（可选）
- 偏差审计：<符合 / 偏差 / 修复结果>
- 待验证 / 遗留：<未实测项 / 缺口>
- 引用清单（关于页展示）：
  | 名称（项目 / 组件） | 一句说明（版本可写实际使用版本或最新版） |
  |---|---|
  | <EGUI / EGLC / EGM / EGK / 第三方开源组件 ...> | <...> |
```

| 区块 | 内容要求 |
|---|---|
| 项目 | 名称、一句话目标、平台 |
| 已启用 skill | 仅 `skill` + `负责面` 两列，不写死版本号 |
| 约定 | 版本口径（最新版）、构建验证命令与环境（Gradle 版本、`JAVA_HOME`、`ANDROID_HOME`、`--no-daemon` 等）、目录禁区 / 用户约束、基线（git 提交或无 git 时文件清单）、可选 `开发文档：<D 路径>`（由 egdev 落规范时写入；egspec validate 不要求） |
| 偏差审计 | 各 skill 符合 / 偏差 / 缺失与修复结果 |
| 待验证 / 遗留 | 未实测项（真机 UI、连通性等）与未处理缺口 |
| 引用清单（关于页展示） | 本项目引用过的全部项目与组件：EG 系列 + 第三方开源组件 / SDK；每项「名称 + 一句说明」；选了 egabout 时按其流程核对关于页 / 致谢区块已完整展示，缺则补写 |

---

## 8. 偏差审计（第 5 步）与并行（第 7 步，egdev 只保留调度边界）

- **偏差审计**：第 5 步（立 `D` 之前）读 `C` 内每个 skill 最新 `SKILL.md`，逐 skill 对照硬性要求核对工程现状（符合 / 偏差 / 缺失），产出偏差清单；偏差项写入第 6 步的 `D` 作为待修任务，第 7 步执行时只改与需求 / 偏差相关的代码；以环境 skill 根最新版为准，不改 SDK 仓库与 skill 文件。
- **并行**：`C` 含多个 skill 或任务可拆模块且 `config.json` `parallel_subagents=true` → 按 skill / 模块开子代理并行，每个子代理只读并执行自己负责的 skill；存在依赖、共享文件冲突或需顺序接入的步骤串行；主代理汇总并做集成校验（构建 / 测试实际输出、产物、`F` 与工程状态一致）。

---

## 9. 版本历史

| 版本 | 日期 | 变更 |
|---|---|---|
| V1.0.0 | 2026-12-27 | 初版：清点环境 skill → 候选分组 → `interaction_ask` 多选 → 只执行勾选 skill → 项目根落盘 `AGENTS.md` |
| V1.1.0 | 2026-12-27 | 第 5 步新增并行规则：多 skill / 可拆模块开子代理并行，主代理汇总集成校验；依赖 / 共享文件冲突串行 |
| V1.1.1 | 2026-12-27 | EGS 审查修补：删多余键 `P` / `R`，`C` 含继承，唯一候选不再默认启用，description 自包含 |
| V2.0.0 | 2026-12-27 | 新增全局数据目录 `~/.egdev/`（config / skills-index / projects）与增量刷新；`projects.json` 登记继承；偏差审计；`AGENTS.md` 模板与红线升级；新增「引用清单（关于页展示）」与第 7 步关于页收尾核对 |
| V2.0.1 | 2026-12-27 | EGS 自审修补：description 补「有新领域才补选」；第 2 步补「登记 skill 并入 `C`」；第 3 步明确「按领域分组、每组 2–4 个并按相关度排序」；第 5 步补 `parallel_subagents=true` 并行条件；键 `E` 的 `projects.json` 末项明确为「更新时间」 |
| V2.1.0 | 2026-12-27 | 强化候选自主性：第 3 步改为 agent 通读 `skills-index`（`name / summary / domains` 仅作参考），结合项目类型、阶段与需求自行判断候选，不局限于需求字面关键词、主动补全用户没提但值得问的能力（如新项目该不该走 EGR 发布流程），不写死清单；description 同步 |
| V2.1.1 | 2026-12-27 | EGS 4.0.0 审查修补：第 6 步压缩为「按下方模板写 / 增量更新 `F`，并登记 `E/projects.json`」；红线 2 去掉重复的 skill 根列举、「实时匹配」改为「当前索引」；第 3 步删去领域→skill 映射示例，明确不按领域关键词机械映射 |
| V3.0.0 | 2026-12-28 | **拆分重构（major）**：egdev 降为纯调度（仿 eglink：只定先后 / 派活 / 失败去向，不抄子 skill 内容）；索引拆到 egindex V1.0.0（`~/.egdev/config.json` + `skills-index.json`，CLI init/refresh/query/brief/stat）；规范文件与登记拆到 egspec V1.0.0（`AGENTS.md` + `projects.json`，CLI show/register/validate）；关于页引用清单拆到 egabout V1.0.0（CLI scan/check/list）；流程改为 7 步纯调度（刷索引 → 继承检查 → 选型询问 → 执行 → 落规范 → 关于页 → 汇报），保留 ASK 硬限制与 V2 红线；`~/.egdev/` 数据兼容不迁移 |
| V3.1.0 | 2026-12-28 | **选型开放（minor）**：① 继承检查三态（有 `F` / 仅登记 / 皆无）都汇入第 3 步选型，删「有新领域才补选」「不重复问已记录项」截断；② 第 3 步选型每次必做：通读索引并结合需求与项目现状（UI / 日志 / MCP / 保活 / 发布等，`F` 未覆盖的、索引新出现的如 egabout）自主判断「增量候选」，已启用不重复列；③ egabout 从写死的第 6 步移出，降为索引普通候选（删键 `A`，红线去关于页固定派活，汇报仅当选了才提）；④ 选型与询问拆为第 3 / 第 4 步：agent 判断无值得问的新候选 → 跳过第 4 步直接第 5 步执行并在 `F` 注明；⑤ `ASK` 改为「已在 `C` 的已启用 skill 不重复问；每次仍由 agent 看索引判断有无值得问的新候选」；⑥ description 去掉「有新领域才补选」「egabout 核对关于页引用清单」固定表述 |
| V3.2.0 | 2026-12-28 | **开发前先立开发文档（minor）**：① 第 4 步询问（`C` 确定）后、执行前新增第 5 步「立 `D`」——按 `D` 路径约定写 / 增量更新开发文档（默认项目根 `开发文档.md`，已有 `docs/` 或用户指定按其惯例，已存在先读再改），内容含目标与范围、任务拆解（每个任务标负责的 skill）、优先级、依赖关系、并行分组（可并行 / 必须串行或有前置）、验收标准、遗留 / 清理项，必须按「多任务并行」编排（能并行的一组任务对应并行子代理）；② 执行严格按 `D` 走，并行分组对应并行子代理；③ 流程改为 8 步（刷索引 → 继承检查 → 选型 → 询问 → 立 `D` → 执行 → 落规范 → 汇报）；④ 新增键 `D`；description 加「选型后先立开发文档（多任务并行编排）再执行」；红线补「未立 `D` 不动代码」、数据落盘补 `D` |
| V3.2.1 | 2026-12-28 | **触发词扩展（patch）**：description 触发词扩为开发、写代码、改代码、改项目、改功能、加功能、新增功能、修 bug、修问题、重构、迭代、优化、升级改造、维护项目、继续做、接着做 + 原有 egdev 触发词；「仅当」改为要开发、修改、维护项目 / 功能 / 代码或首次建立项目开发规范；边界补「不用于 skill 本身的创建 / 改造 / 审查（走 egs）」；与 egs 触发词零重叠；description 580 字 ≤1024 |
| V3.3.0 | 2026-12-28 | **每次必调 interaction_ask（minor）**：① 第 3 步出口删「无值得问的新候选 → 跳过第 4 步直接第 5 步」；② 第 4 步改为「询问（每次必做，不得跳过）」——无论新项目 / 有 `F` 继承 / 有无增量候选都必须调 `interaction_ask` 弹窗确认本轮参与 skill，有增量候选按领域分组多选，无增量候选也出「按当前 `C` 执行 / 重新选型 / 取消」等 2–4 个实际选项确认题；不允许只正文问或省略；③ description 加「每次执行都必须 interaction_ask 弹窗确认」；④ 红线补「每次执行必调 interaction_ask，跳过或只正文问即违规」；ASK 节「不重复列候选（仍须弹窗确认）」「未回复不跳过弹窗继续」 |
| V3.3.1 | 2026-12-28 | **EGS 审查修补（patch）**：① 第 4 步补确认题选项去向（选「重新选型」→ 回第 3 步，选「取消」→ 停并如实报），消除死端；② `ASK` 补「全部无候选仍按第 4 步出确认题」，避免「无候选的领域删去」被误解为可不出弹窗；③ 第 8 步汇报用词「未勾选 / 跳过项」改为「未勾选 / 未采用项」 |
| V3.4.0 | 2026-12-28 | **继承已启用 skill 也上弹窗（minor）**：① 第 3 步删「已在 `C` 的已启用 skill 不重复列」，候选必须包含继承自 `F` 的已启用 skill（标「已启用」）与增量候选；② 第 4 步弹窗列出全部候选（已启用继承 + 增量），由用户勾选确认最终 `C`（继承项被取消勾选则本轮不执行该项）；无增量候选时把已启用清单列出确认；仍每次必调 `interaction_ask`；③ `ASK` 改为「已启用继承 skill 也要列出让用户确认（不隐藏、不只列增量）」；④ description 去掉「已启用不重复问」，改「每次执行都必须 interaction_ask 弹窗确认本轮参与的 skill（含已启用的继承 skill 一并列出确认）」；⑤ 键 `F` 独立定义，`C` 定义改为弹窗勾选确认的最终集合 |
| V3.4.1 | 2026-12-28 | **子项目边界明确（patch）**：egdev 固定对接的子项目只有 egindex（`I`）与 egspec（`S`）两个；`C` 内其他 skill（egui / eglc / egm / egk / egr / egabout 等）是从索引选进 `C` 的候选执行 skill，不是子项目；写入 description、职责段与键节 |
| V3.5.0 | 2026-12-28 | **纯 review 问题全改（minor）**：① ASK 容量冲突——一轮最多 4 题 × 2–4 选项，放不下按领域分多轮 interaction_ask 弹完、全部候选列到、单题候选 >4 拆多题；② 流程 8 → 9 步：「读 `C` 内 skill + 偏差审计」提到立 `D` 之前，立 `D` 基于偏差清单拆任务、多任务并行编排，执行严格按 `D`（并行 / 集成校验 / 元数据同步 / 未实测记待验证），写 `D` 失败如实报并停；③ 红线 5：egdev 自身只写 `~/.egdev/`、`F` 与 `D`，项目代码 / 产物由 `C` 内 skill 按 `D` 修改；④ 触发词去裸泛词改带语境（开发项目 / 开发功能 / 写代码 / 改代码 / 改项目 / 改功能 / 加功能 / 新增功能 / 修 bug / 修问题 / 重构项目 / 优化代码 / 迭代项目 / 升级改造 / 维护项目 / 继续做项目 / 接着做项目 + 任何项目 / 功能 / 代码的开发、修改、维护请求）；⑤ 去重：子项目边界只留职责段、每次必调 interaction_ask 只留第 4 步 + 红线（其余「守 `ASK`」）；⑥ 第 4 步无增量候选固定为「列出已启用清单多选确认」，落规范出口改 `validate PASS（全部必填块通过）`；配套 egspec V1.1.1 模板加可选行 `开发文档：<D 路径>` |

---

## 10. 落地验证（2026-12-28）

### 10.1 egs-lint（0.4.2 / spec EGS 4.1.1）

| skill | 版本 | 结果 | description 字数 | 备注 |
|---|---|---|---|---|
| `egdev` | V3.0.0 | **PASS**（H1–H7） | 472 | 7 步均含出口；正文 30 非空行；sha256 `05ed660f1a23` |
| `egindex` | V1.2.0 | **PASS**（H1–H7） | 765 | 单正文 + PROG 1 项 `egindex.py`；正文 30 行；sha256 `73a5887c6e0a` |
| `egspec` | V1.1.0 | **PASS**（H1–H7） | 343 | 单正文 + PROG 1 项 `egspec.py`；正文 19 行；sha256 `bce54b1331d9` |
| `egabout` | V1.0.0 | **PASS**（H1–H7） | 437 | 单正文 + PROG 1 项 `egabout.py`；正文 21 行 |

合计 4 个：PASS 4 · FAIL 0；4 个 frontmatter 均仅 `name/description/metadata`，owner `ElegantGeek`，0 处本机绝对路径。

### 10.2 三 CLI 实测

- **egindex**（真实 `~/.egdev` + 隔离副本）：`init`（空目录全量建索引，幂等）、`refresh`（`124 skills, +3 ~5 -0`，二跑 `+0 ~0 -0`）、`query`（界面 / 日志 / 发布 / 无命中）、`brief`（全量分组速览）、`stat`（`skills: 124 (builtin 105 / user 18 / connector 1)`）全部 exit 0；坏索引 / 缺索引 exit 1；用法错误 exit 2。集成时修补 `brief | head` 的 BrokenPipeError（静默退出 0）。详见 `egindex-开发文档.md` §3 / §6。
- **egspec**（隔离 `EGDEV_HOME` + 临时项目 + 真实 EGDemo 只读）：`show`（未登记 `registered: no` → register 后 `registered: yes` / `registered_skills: egui,eglc`）、`register`（`registered: <tmp> (2 skills)`，P 原 EGDemo 条目与 `schema_version` 保留，skills 去重保序）、`validate`（六块 `PASS (6/6)` exit 0；缺块 `FAIL missing: 约定` exit 1；缺 F `FAIL missing: AGENTS.md`）；真实 EGDemo `show` 解析 `egui,eglc,egk,egm`、`validate: PASS (6/6)`。详见 `egspec-开发文档.md` §3。
- **egabout**（临时 fixture + 真实 EGDemo 只读）：`scan`（Gradle / Cargo / npm / libs 等识别；空项目 `no dependencies found` exit 0）、`list`（列引用清单；无 AGENTS.md exit 1）、`check`（齐全 fixture `refs: 2 / deps: 2 / about_sources: 1 / check: PASS` exit 0；缺关于页文案报 `missing_in_about` exit 1；多依赖报 `missing_in_refs` exit 1）。真实 EGDemo 只读 `scan` 31 条、`check` 12 refs / 31 deps → FAIL（`.deps/` vendored 传递依赖与命名写法差异，属启发式候选，由 agent 复核）。详见 `egabout-开发文档.md` §6。

### 10.3 索引收录与数据兼容

- `egindex refresh`：`124 skills, +3 ~5 -0`（收录 egindex / egspec / egabout，egdev 升 3.0.0，顺带刷新 4 个已变更 skill）；`stat` 复核 `builtin 105 / user 18 / connector 1`。
- `config.json`、`projects.json` 内容 md5 与拆分前一致（EGDemo 登记原样保留）；`projects.json` 真实文件未被测试误写（集成期间一次误写已从备份恢复并 md5 复核）。
- 三个新 skill 文件：`.user_skills/egindex/`、`.user_skills/egspec/`、`.user_skills/egabout/`（各 `SKILL.md` + 同目录 CLI）；`~/.local/bin/egindex`、`egspec`、`egabout` 均为指向源码的符号链接。

### 10.4 本地仓库与远端

- 本地 egdev 仓库（`docs/` 与 `SKILL.md`、`README.md`）：`SKILL.md`（V3.0.0）、`README.md`、`docs/egdev-开发文档.md`、`docs/egdev-修复文档.md` 已同步；commit 并推送到 `ElegantGeek/egdev` main（commit hash 见交付汇报）。
- `egindex` 已并入 egdev 本仓库 `egindex/` 子目录（`SKILL.md` + `egindex.py` + `README.md` + `docs/egindex-开发文档.md`，V1.2.0，2026-12-28：owner 自有 skill 识别 + eglink 下辖子 skill 收口；原独立仓库 `ElegantGeek/egindex` 已删）；`egspec` 已并入 egdev 本仓库 `egspec/` 子目录（`SKILL.md` + `egspec.py` + `README.md` + `docs/egspec-开发文档.md`，V1.1.0，2026-12-28 EGS 审查修补；原独立仓库 `ElegantGeek/egspec` 已删）；`egabout` 暂不建 GitHub 仓库；文档路径：`egindex-开发文档.md`、`egspec-开发文档.md`、`egabout-开发文档.md`（项目目录下）。

---

## 11. V3.1.0 审查与验证（2026-12-28）

- `egs-lint` 0.4.4（spec EGS 4.1.3）：PASS（H1–H7；description 454 字；7 步均含出口；正文 29 非空行；5969 B；sha256 `fa107005a7ab`）。
- 完整 EGS 审查（DUTY / FM / 三律 / 键 / 自检 / 红线 / 触发判定）：通过，未发现需再修补项；`egabout` 已从固定步骤与键 `A` 移除，description 与正文一致（egabout 仅为索引普通候选）。
- `~/.egdev` 索引：`egindex refresh` 后 egdev 条目 3.0.0 → 3.1.0（hash 同步），见交付汇报。

---

## 12. V3.2.0 审查与验证（2026-12-28）

- `egs-lint` 0.4.4（spec EGS 4.1.3）：PASS（H1–H7；description 473 字；8 步均含出口；正文 31 非空行；6784 B；sha256 `a1cebdbf284d`）。
- 完整 EGS 审查（DUTY / FM / 三律 / 键 / 自检 / 红线 / 触发判定）：通过；新增键 `D`，执行步骤改为严格按 `D` 走，红线「未立 `D` 不动代码」，红线 5 数据落盘含 `D`。

---

## 13. V3.2.1 审查与验证（2026-12-28）

- `egs-lint` 0.4.4（spec EGS 4.1.3）：PASS（H1–H7；description 580 字；8 步均含出口；7057 B；sha256 `10e9c2bf9e6d`）。
- 触发判定：3 条应触发（「帮我改一下这个项目加个导出功能」「修一下这个 bug」「继续做上次没做完的重构」）命中；3 条近似负样本（「帮我审一下这个 skill」「把 skill 规范改成 EGS」「只刷新一下 skill 索引」）分别走 egs / egindex，不误触。
- 与 egs description 触发词集合交集为空；egs 的「skill / 技能 / 审 skill / 改 skill / 建技能 / EGS」均不在 egdev 触发词内。

---

## 14. V3.3.0 审查与验证（2026-12-28）

- `egs-lint` 0.4.4（spec EGS 4.1.3）：PASS（H1–H7；description 601 字；8 步均含出口；7451 B；sha256 `84e41f11779c`）。
- 完整 EGS 审查（DUTY / FM / 三律 / 键 / 自检 / 红线 / 触发判定）：通过；第 4 步无跳过路径（死端已删），每次执行都有 interaction_ask 出口；description / 第 4 步 / ASK / 红线四处一致。

---

## 15. V3.3.1 审查与验证（2026-12-28）

- `egs-lint` 0.4.4（spec EGS 4.1.3）：PASS（H1–H7；description 601 字；8 步均含出口；7579 B；sha256 `c96d24a918f5`）。
- 完整 EGS 审查（DUTY / FM / 三律 / 键 / 自检 / 红线 / 触发判定）：通过；修补 3 处（U1–U3，见修复文档 §10）；「每次执行必调 interaction_ask、不得跳过」在 description / 第 3–4 步 / ASK / 红线四处一致，无残留跳过分支。

---

## 16. V3.4.0 审查与验证（2026-12-28）

- `egs-lint` 0.4.4（spec EGS 4.1.3）：PASS（H1–H7；description 615 字；8 步均含出口；8017 B；sha256 `4c9f2706ccf1`）。
- 完整 EGS 审查（DUTY / FM / 三律 / 键 / 自检 / 红线 / 触发判定）：通过；键 `F` 独立定义无悬空；继承已启用 skill 在 description / 第 2–4 步 / ASK 一致上弹窗确认。

---

## 17. V3.4.1 审查与验证（2026-12-28）

- `egs-lint` 0.4.4（spec EGS 4.1.3）：PASS（H1–H7；description 677 字；8 步均含出口；8405 B；sha256 `327b1eea7a04`）。
- 完整 EGS 审查（DUTY / FM / 三律 / 键 / 自检 / 红线 / 触发判定）：通过；description、职责段、键节三处一致声明固定子项目仅 egindex / egspec 两个。

---

## 18. V3.5.0 审查与验证（2026-12-28）

- 改动来源：对 V3.4.1 的纯 review 发现 6 类问题（ASK 容量冲突 / 偏差审计与立 D 顺序 / 红线 5 数据边界 / 触发词裸泛词 / 重复表述 / 小项歧义与 `6/6` 校验措辞、F 未写 `D` 路径），本轮全改。
- `egs-lint` 0.4.4（spec EGS 4.1.3）：egdev V3.5.0 PASS（H1–H7；description 724 字；9 步均含出口；8645 B；sha256 `fbaee1d312cb`）；egspec V1.1.1 PASS（H1–H7；description 365 字；3 步均含出口；3918 B；sha256 `0bc674ac9ede`）。
- 版本判定：新增第 5 步（读 skill 与偏差审计前移、流程 9 步、偏差清单进 `D`）属能力/行为变化 → minor（V3.5.0）；egspec 仅模板加可选行 → patch（V1.1.1）。
- egspec 回归：六块 F「约定」块加 `- 开发文档：<路径>` → `validate: PASS (6/6)` exit 0，`show` 正常解析 skill 表。
- `egindex` 无需改动（本轮不碰 egindex 本体）。
