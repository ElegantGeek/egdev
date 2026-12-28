# egdev V4.0.0 开发文档（纯调度 + 单一子项目 egspec）

- 版本：V4.0.0（纯调度；固定子项目只有 egspec 一个；选型候选来自当前环境可用 skill 清单；每次执行必调 interaction_ask 且已启用继承 skill 一并列出确认；偏差审计在立 `D` 之前；8 步流程）
- 日期：2026-12-29（V4.0.0 移除索引子项目，major）
- 技能文件：`.user_skills/egdev/SKILL.md`
- 全局数据目录：`~/.egdev/`（仅 `projects.json`，归 egspec）
- 固定对接子项目（仅一个）：`egspec` V1.1.2（本仓库 `egspec/` 子目录）；其余 skill（egui / eglc / egm / egk / egr / egabout 等）只是从当前环境可用 skill 清单选进 `C` 的候选执行 skill，不是 egdev 的子项目（egspec 开发文档：`egspec/docs/egspec-开发文档.md`）
- 复盘来源：「MiHomeMcp v1.6.1 复盘」、「米家桥 v5.2.0 复盘」（V2 时代）

---

## 1. 定位与拆分动机

### 1.1 V4 定位

egdev 是**通用项目开发调度**（不限平台）：只决定先后、派活给谁、失败去哪，不写、不抄、不改子 skill 的内容与步骤。**egdev 固定对接的子项目只有 egspec（`S`）一个**；`C` 内其他 skill 是候选执行 skill，不是子项目。项目开发规范链路的实际能力：

| skill | 版本 | 职责（DUTY） | 数据 / 产物 | CLI |
|---|---|---|---|---|
| `egdev` | V4.0.0 | 调度：继承检查 → 选型（每次必做）→ 询问 → 读 skill 与偏差审计 → 立开发文档 → 执行 → 落规范 → 汇报 | 只写调度产物 `D`（项目开发文档）；`F` / `projects.json` 经 `S` 写入 | 无（调 `egspec` + 读 `C` 内 SKILL.md） |
| `egspec` | V1.1.2 | 项目开发规范文件 `AGENTS.md` 与 `~/.egdev/projects.json`：继承检查 / 落规范 / 登记 / 校验 | `~/.egdev/projects.json`、项目 `AGENTS.md` | `egspec show/register/validate` |
| `egabout` | V1.0.1 | 关于页引用清单：扫依赖 / 核对缺项 / 列引用清单 / 补写关于页（可单独用于老项目；在 egdev 中只是候选执行 skill，勾选才执行） | 只读 `AGENTS.md` + 项目文件 | `egabout scan/check/list` |

### 1.2 拆分动机

1. **单点职责**：调度与规范文件管理分离，每个 skill 的 description 唯一锚定自己的职责。
2. **独立复用**：补写 / 校验 `AGENTS.md`、核对关于页在非新项目场景也能单独触发；在 egdev 整链中 egabout 只是候选执行 skill，不写死为收尾步骤。
3. **PROG 程序化**：`projects.json` 读写、`AGENTS.md` 六块校验可机械判定 → 做成零依赖 CLI（egspec）。
4. **调度即 eglink 模式**：egdev V4 与 eglink 同构——只派活、定先后、报失败去向，不内联子 skill 的做法。
5. **候选源去依赖（V4.0.0）**：候选改由 Agent 直接读取当前环境可用 skill 清单（系统披露的 skill 列表 + 必要时读环境 skill 根 `SKILL.md` frontmatter）判断，不再依赖独立索引 skill 与索引数据文件；少一层同步与失效风险。

### 1.3 触发边界（description 声明）

- `egdev`：仅当要开发、修改、维护项目 / 功能 / 代码或首次建立项目开发规范时使用。触发词带语境：开发项目、开发功能、写代码、改代码、改项目、改功能、加功能、新增功能、修 bug、修问题、重构项目、优化代码、迭代项目、升级改造、维护项目、继续做项目、接着做项目，以及开发规范、开发规格、egdev、开新项目、统一规范的 skill、引用这个 skill 开发、项目开发规范、选型，加一句「以及任何项目 / 功能 / 代码的开发、修改、维护请求」。边界：不用于 skill 本身的创建 / 改造 / 审查（走 egs）、只读写 `AGENTS.md` / 登记（走 egspec）、只核对关于页（走 egabout）、封装 / 打包发布（走 egr）、直接执行业务 skill。
- 子项目边界：egdev 固定对接的子项目只有 egspec 一个；`C` 内其他 skill（egui / eglc / egm / egk / egr / egabout 等）是从当前环境可用 skill 清单选进 `C` 的候选执行 skill，不是 egdev 的子项目。各 skill 有各自 description 与触发词（见各自 SKILL.md 与开发文档），互不越界；与 `egs` 触发词（skill / 技能 / EGS / 审 skill / 改 skill 等）零重叠：skill 本身的创建 / 改造 / 审查走 egs，不进 egdev。

---

## 2. `~/.egdev/` 数据所有权

| 文件 | 所有者 | 结构 |
|---|---|---|
| `projects.json` | egspec | `schema_version` / `projects{ "<abs 项目目录>": { "agents_md", "skills", "updated_at" } }` |

- V4.0.0 删除索引数据文件（旧索引 skill 的 `config.json` / `skills-index.json`）；`~/.egdev/` 仅保留 `projects.json`。
- 测试隔离：egspec 支持 `EGDEV_HOME` 覆盖默认 `~/.egdev`（egabout 不读写 `~/.egdev`）。
- 实际 `projects.json` 字段为 `agents_md`（V2 开发文档旧稿写的 `f` 为笔误，以实际文件与 egspec 实现为准）。

---

## 3. 调度流程（egdev SKILL.md 八步）

1. **继承检查**：调 `egspec show --project <项目目录>`，按 `agents_md` / `registered` 三态：
   - `agents_md: exists` → 读 `F`，已启用 skill 预填进 `C`（第 3 步列出确认），**仍进第 2 步选型**。
   - `registered: yes` 且 `agents_md: missing` → 按 egspec 补写流程落 `F`，skill 预填进 `C`（第 3 步列出确认），仍进第 2 步选型。
   - 两者皆无 → 仍进第 2 步选型。
   - egspec 失败 → 如实报，退化为直接读项目根 `AGENTS.md` 判断并在汇报注明，再按三态走。
   - 出口：`C` 的继承部分已定，三态都汇入第 2 步。
2. **选型（每次必做）**：候选来源 = **当前环境可用 skill 清单**（系统披露的 skill 列表；必要时读环境 skill 根（如 `.skills` / `.user_skills`）下各 `SKILL.md` 的 frontmatter `name` + `description`）；结合需求与项目现状（有没有 UI / 日志 / MCP / 保活 / 发布等，`F` 未覆盖的、清单里新出现的如 `egabout` 等）自主判断推荐「增量候选」——不按需求字面关键词机械匹配、不写死清单、不限 SDK；候选里必须包含继承自 `F` 的已启用 skill（标注「已启用」）与增量候选一起；**eglink 收口**：eglink 下辖子 skill（easytier-mesh / adbd / mmcp / eginstall）不单独列为候选，涉及连接设备 / 组网 / ADB / MT 管理器 MCP / 装 APK 一律只列 `eglink`；按领域分组，每组 2–4 个按相关度排序。出口：候选（含继承已启用 + 增量）→ 第 3 步（每次都进，不可跳过）。
3. **询问**（每次必做，不得跳过）：无论新项目 / 有 `F` 继承 / 有无增量候选，都必须调用 `interaction_ask` 弹窗**列出本轮全部候选**（可多轮弹窗，全部列完；守 `ASK`）——已启用的继承 skill（标「已启用」）+ 增量候选，由用户勾选确认本轮最终参与开发的 `C`（继承项被取消勾选则本轮不执行该项）；无增量候选时同样列出已启用清单多选确认（取消勾选即本轮不执行）；连已启用也为空时出「继续执行」「重新选型」「取消」确认题（「重新选型」→ 回第 2 步，「取消」→ 停并如实报）；不允许只用正文问或省略。出口：`C` 已确定 → 第 4 步。
4. **读 skill 与偏差审计**（动 `D` 与代码前）：读 `C` 内每个 skill 最新 `SKILL.md`；对照其硬性要求做偏差审计（符合 / 偏差 / 缺失），偏差项列入 `D` 待修；`C` 外 skill 不读不引入依赖。出口：偏差清单已出 → 第 5 步。
5. **立 `D`**（基于偏差清单、动代码前必做）：按 `D` 的路径约定（默认项目根 `开发文档.md`；已有 `docs/` 目录或用户指定则按其惯例）写 / 增量更新 `D`（已存在先读再改）；内容：目标与范围、任务拆解（按偏差清单拆任务，每个任务标负责的 skill 与对应偏差修复）、优先级、依赖关系、并行分组（哪些任务可并行、哪些必须串行 / 有前置）、验收标准、遗留 / 清理项；必须按「多任务并行」编排（能并行的一组任务对应并行子代理）。出口：`D` 已落盘 → 第 6 步；写失败 → 如实报并停、不动代码。
6. **执行**：严格按 `D` 走；`C` 含多个 skill 或可拆模块时按 `D` 的并行分组开子代理并行（默认可并行；每组对应一个并行子代理，只执行自己负责的 skill），主代理汇总并集成校验；`D` 中依赖 / 共享文件冲突 / 有前置的任务串行；核对版本号 / README / CHANGELOG 等元数据同步与实际构建验证；未实测项记「待验证 / 遗留」。出口：按 `D` 完成开发并通过集成校验 → 第 7 步；子任务失败如实记并报，不伪造结果 → 第 7 步。
7. **落规范**：按 egspec 流程写 / 增量更新 `F`（约定写入 `开发文档：<D 路径>`），`egspec register --project <目录> --skills <C>`，`egspec validate --project <目录>`；FAIL 按缺块补齐重验，仍 FAIL 如实报并仍进第 8 步。出口：`validate PASS（全部必填块通过）` 且已登记 → 第 8 步。
8. **汇报**：报 `F` 绝对路径、`D` 路径、`C` 与各自负责面、偏差审计结论与修复、未勾选 / 未采用项、待验证 / 遗留；选了 egabout 才报其关于页核对结果。出口：完成。

### 3.1 失败去向总表

| 失败点 | 去向 |
|---|---|
| `egspec show` 失败 | 如实报 → 退化人工读 `AGENTS.md` 判断，汇报注明 → 按三态继续 |
| 用户未回复 `interaction_ask` | 不改 `F`、不替其选型、不跳过弹窗继续 |
| `C` 内某 skill 执行失败 / 偏差无法修 | 如实记入「待验证 / 遗留」→ 仍进落规范与汇报，不伪造结果 |
| `D` 写失败 | 如实报错因与尝试路径并停，不动代码 |
| `egspec validate` FAIL | 按报缺块补齐重验；仍 FAIL 如实报 → 仍进汇报（出口判据 `validate PASS（全部必填块通过）`） |
| egabout（勾选时才在 `C`）核对 FAIL | 按其流程核对补写后复跑；仍 FAIL / 无关于页来源 → 写明待验证 → 汇报 |
| 子 skill 或 CLI 未装 | 报缺并停，不手写内联替代 |

---

## 4. 键与 `ASK`

- 键：`F` = 项目根 `AGENTS.md`（项目开发规范文件）、`S` = egspec（读写 `F` + `~/.egdev/projects.json`）、`C` = 本轮最终执行的 skill 全集（interaction_ask 弹窗勾选确认，含标「已启用」的继承 skill；继承项被取消勾选则本轮不执行）、`D` = 项目开发文档（默认项目根 `开发文档.md`；已有 `docs/` 目录或用户指定则按其惯例）、`ASK` = interaction_ask 硬限制。（V3.1.0 删除键 `A`：egabout 不再固定派活；V4.0.0 删除键 `I`：不再有索引 skill。）
- `ASK`（interaction_ask 硬限制）：
  - 一轮最多 4 题 × 每题 2–4 个选项；选项必须是实际答案（具体 skill 名 + 简短负责面），不得是操作类选项，不用「其他，请填写」变相自由输入。
  - 一轮放不下（候选多 / 领域多）就按领域分多轮 interaction_ask 弹完，全部候选都要列到；单题候选 >4 拆多题。
  - 某领域仅 1 个候选 → 并入相邻领域或设「采用 <name>」「不采用」两选项，不默认启用；无候选领域删去。
  - 已启用的继承 skill 也要在弹窗里列出让用户确认（不隐藏、不只列增量）；用户未回复不改 `F`、不替其选型、不跳过弹窗继续。

---

## 5. 红线

1. 点名 / 选中 egdev 即按本流程调度，不只解释；开发请求先选型后动代码，未立 `D` 不动代码。
2. 只调度不内联替代：规范派 `S`；子 skill 或 CLI 未装 → 报缺并停，不手写替代。
3. 候选来自当前环境 skill 清单（不写死清单、不依赖索引 CLI）；不替用户猜选，`C` 外 skill 不读不引入依赖；守 `ASK`；每次执行必调 interaction_ask，跳过或只正文问即违规。
4. 不伪造验证：未实测 / 未构建标「待验证」，结论以实际命令输出为准。
5. 数据只写 `~/.egdev/projects.json`、`F` 与 `D`（`projects.json` / `F` 经 `S` 写入）；项目代码 / 产物由 `C` 内 skill 按 `D` 修改；`F` / `D` 已存在先读后增量改，不覆盖既有内容。

---

## 6. 子项目 egspec 的 CLI 契约摘要（候选 egabout 仅勾选后按其自身流程）

### 6.1 egspec（`~/.local/bin/egspec`）

- `egspec show [--project DIR]`：`project` / `agents_md: exists|missing` / `registered: yes|no` / `skills` / `registered_skills` / `updated_at`。
- `egspec register --project DIR --skills a,b`：写 `projects.json` 条目（绝对路径 `agents_md` + skills + `updated_at`）。
- `egspec validate [--project DIR]`：检查 `AGENTS.md` 六块，`validate: PASS (6/6)` 或 `validate: FAIL missing: ...`。

### 6.2 egabout（`~/.local/bin/egabout`，候选执行 skill）

- `egabout scan [DIR]`：扫 Gradle / Maven / Cargo / npm / requirements / libs，输出 `dep: name@ver (src)`。
- `egabout list [DIR]`：列 `AGENTS.md` 引用清单条目。
- `egabout check [DIR]`：依赖 vs 引用清单 vs 关于页文案，输出 `refs / deps / about_sources / missing_in_refs / missing_in_about / check: PASS|FAIL`。

---

## 7. `AGENTS.md` 模板（egspec 维护）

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

## 8. 偏差审计（第 4 步）与并行（第 6 步，egdev 只保留调度边界）

- **偏差审计**：第 4 步（立 `D` 之前）读 `C` 内每个 skill 最新 `SKILL.md`，逐 skill 对照硬性要求核对工程现状（符合 / 偏差 / 缺失），产出偏差清单；偏差项写入第 5 步的 `D` 作为待修任务，第 6 步执行时只改与需求 / 偏差相关的代码；以环境 skill 根最新版为准，不改 SDK 仓库与 skill 文件。
- **并行**：`C` 含多个 skill 或任务可拆模块 → 按 `D` 的并行分组开子代理并行（默认可并行，不再有 `config.json` 开关），每个子代理只读并执行自己负责的 skill；存在依赖、共享文件冲突或需顺序接入的步骤串行；主代理汇总并做集成校验（构建 / 测试实际输出、产物、`F` 与工程状态一致）。

---

## 9. 版本历史

| 版本 | 日期 | 变更 |
|---|---|---|
| V1.0.0 | 2026-12-27 | 初版：清点环境 skill → 候选分组 → `interaction_ask` 多选 → 只执行勾选 skill → 项目根落盘 `AGENTS.md` |
| V1.1.0 | 2026-12-27 | 第 5 步新增并行规则：多 skill / 可拆模块开子代理并行，主代理汇总集成校验；依赖 / 共享文件冲突串行 |
| V1.1.1 | 2026-12-27 | EGS 审查修补：删多余键 `P` / `R`，`C` 含继承，唯一候选不再默认启用，description 自包含 |
| V2.0.0 | 2026-12-27 | 新增全局数据目录 `~/.egdev/` 与项目登记继承；偏差审计；`AGENTS.md` 模板与红线升级；新增「引用清单（关于页展示）」与关于页收尾核对 |
| V2.0.1 | 2026-12-27 | EGS 自审修补：description 补「有新领域才补选」；第 2 步补「登记 skill 并入 `C`」；第 3 步明确分组排序；第 5 步补并行条件；键 `E` 末项明确 |
| V2.1.0 | 2026-12-27 | 强化候选自主性：agent 通读索引（`name / summary / domains` 仅作参考），结合项目类型、阶段与需求自行判断候选，不局限于需求字面关键词、主动补全用户没提但值得问的能力，不写死清单；description 同步 |
| V2.1.1 | 2026-12-27 | EGS 4.0.0 审查修补：第 6 步压缩为「按模板写 / 增量更新 `F`，并登记 `E/projects.json`」；红线 2 去掉重复的 skill 根列举、「实时匹配」改「当前索引」；第 3 步删去领域→skill 映射示例 |
| V3.0.0 | 2026-12-28 | **拆分重构（major）**：egdev 降为纯调度（仿 eglink：只定先后 / 派活 / 失败去向，不抄子 skill 内容）；规范文件与登记拆到 egspec V1.0.0（`AGENTS.md` + `projects.json`，CLI show/register/validate）；关于页引用清单拆到 egabout V1.0.0（CLI scan/check/list）；流程改为 7 步纯调度；`~/.egdev/` 数据兼容不迁移 |
| V3.1.0 | 2026-12-28 | **选型开放（minor）**：① 继承检查三态都汇入第 3 步选型；② 第 3 步选型每次必做（通读清单 + 结合需求与项目现状自主判断「增量候选」，已启用不重复列）；③ egabout 从写死的第 6 步移出，降为普通候选（删键 `A`）；④ 选型与询问拆为第 3 / 第 4 步；⑤ `ASK` 改「已在 `C` 的已启用 skill 不重复问」；⑥ description 去掉固定表述 |
| V3.2.0 | 2026-12-28 | **开发前先立开发文档（minor）**：新增第 5 步「立 `D`」——按 `D` 路径约定写 / 增量更新开发文档（默认项目根 `开发文档.md`，已有 `docs/` 或用户指定按其惯例，已存在先读再改），内容含目标与范围、任务拆解、优先级、依赖关系、并行分组、验收标准、遗留 / 清理项，按「多任务并行」编排；执行严格按 `D` 走；流程 8 步；新增键 `D`；description 加「选型后先立开发文档（多任务并行编排）再执行」；红线补「未立 `D` 不动代码」 |
| V3.2.1 | 2026-12-28 | **触发词扩展（patch）**：description 触发词扩为开发、写代码、改代码、改项目、改功能、加功能、新增功能、修 bug、修问题、重构、迭代、优化、升级改造、维护项目、继续做、接着做 + 原有触发词；边界补「不用于 skill 本身的创建 / 改造 / 审查（走 egs）」；与 egs 触发词零重叠 |
| V3.3.0 | 2026-12-28 | **每次必调 interaction_ask（minor）**：删第 3 步「跳过第 4 步」分支；第 4 步改为每次必做不得跳过（无增量候选也出确认题）；description 加「每次执行都必须 interaction_ask 弹窗确认」；红线补「每次执行必调 interaction_ask，跳过或只正文问即违规」 |
| V3.3.1 | 2026-12-28 | **EGS 审查修补（patch）**：第 4 步补确认题选项去向（重新选型 → 回第 3 步；取消 → 停并如实报）；`ASK` 补「全部无候选仍按第 4 步出确认题」；汇报用词改「未勾选 / 未采用项」 |
| V3.4.0 | 2026-12-28 | **继承已启用 skill 也上弹窗（minor）**：第 3 步候选必须包含继承自 `F` 的已启用 skill（标「已启用」）与增量候选；第 4 步弹窗列出全部候选，勾选确认最终 `C`（继承项被取消勾选则本轮不执行）；`ASK` 改为已启用继承 skill 也要列出让用户确认；description / 键 `F` / `C` 同步 |
| V3.4.1 | 2026-12-28 | **子项目边界明确（patch）**：固定对接子项目只有两个（当时为 egindex 与 egspec），`C` 内其他 skill 是候选执行 skill；写入 description、职责段与键节 |
| V3.5.0 | 2026-12-28 | **纯 review 问题全改（minor）**：① ASK 容量——一轮最多 4 题 × 2–4 选项，放不下按领域分多轮 interaction_ask 弹完、全部候选列到、单题候选 >4 拆多题；② 流程 8 → 9 步：「读 `C` 内 skill + 偏差审计」提到立 `D` 之前，立 `D` 基于偏差清单拆任务；③ 红线 5 改「egdev 自身只写 `~/.egdev/`、`F` 与 `D`；项目代码 / 产物由 `C` 内 skill 按 `D` 修改」；④ 触发词去裸泛词改带语境；⑤ 去重（子项目边界只留职责段；每次必调 interaction_ask 只留第 4 步 + 红线）；⑥ 第 4 步无增量候选固定为已启用清单多选确认；落规范出口改 `validate PASS（全部必填块通过）`；配套 egspec V1.1.1 模板加可选行 `开发文档：<D 路径>` |
| V4.0.0 | 2026-12-29 | **移除索引子项目（major）**：删除索引 skill（`.user_skills/egindex/`、`~/.local/bin/egindex`、仓库 `egindex/` 子目录、`~/.egdev/skills-index.json` 与 `config.json`、相关开发文档）；流程去「刷索引」改 8 步（继承检查 → 选型 → 询问 → 读 skill 与偏差审计 → 立 `D` → 执行 → 落规范 → 汇报）；键删 `I`，固定子项目只剩 egspec（`S`）；选型候选来源改「当前环境可用 skill 清单（系统披露列表 + 必要时读环境 skill 根 `SKILL.md` frontmatter）」并把 eglink 下辖子 skill 收口规则写入选型（eglink 下辖 easytier-mesh / adbd / mmcp / eginstall 不单独列候选，涉及连接设备 / 组网 / ADB / MT 管理器 MCP / 装 APK 只列 `eglink`）；执行并行去掉 `config.json` 开关，默认可并行；红线改为规范派 `S`、候选来自环境清单不依赖索引 CLI、数据只写 `~/.egdev/projects.json`、`F` 与 `D`；description 同步更新；配套 egspec V1.1.2 |

---

## 10. V4.0.0 审查与验证（2026-12-29）

- `egs-lint` 0.4.4（spec EGS 4.1.3）：
  - egdev V4.0.0：PASS（H1–H7；description 795 字；8 步均含出口；8739 B；sha256 `e419dd75e4b9`）。
  - egspec V1.1.2：PASS（H1–H7；description 349 字；3 步均含出口；3834 B；sha256 `a3b0e17c3a20`）。
- 版本判定：移除一个对接子项目与整套索引流程、改候选来源与流程步数，属重写级行为变化 → major（4.0.0）；egspec 仅清理文案 → patch（1.1.2）。
- 完整 EGS 审查（DUTY / FM / 三律 / 键 / 自检 / 红线 / 触发判定 / 与 egs 不冲突）：通过。
- egindex 清理核对：`.user_skills/`、`.skills/` 无 egindex；`PATH` 无 `egindex` 命令；`~/.egdev/` 仅保留 `projects.json`；仓库无 `egindex/` 子目录；项目目录 `egindex-开发文档.md` 已删。
- egspec 回归：`egspec show` / `egspec validate` 行为未变；真实 `~/.egdev/projects.json` 未触动。
