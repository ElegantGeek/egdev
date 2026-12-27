# egdev V2.1.1 开发文档

- 版本：V2.1.1（设计基线 V2.0.0；V2.0.1 为 EGS 修补；V2.1.0 agent 自主判断候选；V2.1.1 为 EGS 4.0.0 审查精简）
- 日期：2026-12-27
- 技能文件：`.user_skills/egdev/SKILL.md`
- 全局数据目录：`~/.egdev/`
- 复盘来源：「MiHomeMcp v1.6.1 复盘」、「米家桥 v5.2.0 复盘」

---

## 1. 概述

### 1.1 定位

egdev 是通用的项目开发规范（不限定平台）：入口先用全局索引维护「当前环境有哪些 skill、各自版本与能力」，再按项目规范文件 `AGENTS.md` 继承或按索引匹配确定本次参与开发的 skill 集合，读取其最新 `SKILL.md` 做偏差审计后执行，最后把选型、约定、偏差与遗留落盘供后续会话继承。

### 1.2 设计目标

1. **选型标准化**：从「凭记忆/凭旧代码」改为「全局索引匹配 + `interaction_ask` 多选确认」。
2. **版本口径统一**：以环境 skill 根当前版本为「最新版」口径，不写死版本号，不认项目内副本。
3. **先审计后动手**：执行前对照 `C` 内 skill 的最新硬性要求核对工程现状，列「符合 / 偏差 / 缺失」并按偏差修。
4. **构建与约束固化**：构建验证命令与环境、目录禁区、用户约束、基线写入 `AGENTS.md`。
5. **验证诚实**：未实测 / 未构建标「待验证」，未处理缺口进「遗留」。
6. **省掉重复开销**：全局索引只增量刷新；继承 / 登记的项不重复询问。
7. **可并行**：多 skill 或可拆模块按 skill / 模块开子代理并行，主代理汇总并集成校验。
8. **引用透明**：经过 egdev 开发的项目，收尾时必须在项目「关于」页面（或同类关于 / 致谢区块）列全引用过的全部项目与组件——EG 系列（EGUI、EGLC、EGM、EGK 等）+ 第三方开源组件 / SDK，每项写「名称 + 一句说明」（版本可写实际使用版本或最新版）。

### 1.3 V1.1.1 → V2.0.0 变更摘要

| 能力 | V1.1.1 | V2.0.0 |
|---|---|---|
| 环境清点 | 每次全量扫 skill 根并读 description（键 `S`） | 全局数据目录 `~/.egdev/` + `skills-index.json`，首次初始化、后续增量刷新（键 `E`） |
| 项目继承 | 仅读 `AGENTS.md` | 读 `AGENTS.md` 继承进 `C`；`projects.json` 有登记但无 `AGENTS.md` → 按登记补写 `F` 后直接执行 |
| 匹配 | 按全量 skill 清单分组 | 按需求对 `skills-index.json` 匹配，领域 2–4 候选 |
| 执行 | 读 `C` 内 skill 并执行 | 先做**偏差审计**（符合 / 偏差 / 缺失）→ 按偏差修 → 并行执行 → 集成校验 |
| 规范文件 `AGENTS.md` | 已启用 skill 含版本号列；笼统约定 | 版本列改为「负责面」，口径「最新版」；约定含版本口径 / 构建验证命令与环境 / 目录禁区用户约束 / 基线；新增「偏差审计」「待验证 / 遗留」「引用清单（关于页展示）」 |
| 关于页引用清单 | 无要求 | 第 6 步落「引用清单（关于页展示）」；第 7 步收尾核对项目「关于」页面（或致谢区块）已列出全部引用项（EG 系列 + 第三方开源，名称 + 一句说明） |
| 红线 | 3 条边界约束 | 新增：选中即执行、先选型后动代码、索引只认环境 skill 根、不伪造验证、数据只写 `E` 与 `F` |

---

## 2. 数据目录 `~/.egdev/`

```
~/.egdev/
├── config.json          # 全局配置
├── skills-index.json    # 全部 skill 索引（含 hash 用于增量刷新）
└── projects.json        # 项目 → 项目开发规范文件 → 已启用 skill → 时间
```

### 2.1 `config.json`

| 字段 | 类型 | 说明 | 默认 |
|---|---|---|---|
| `schema_version` | int | 数据结构版本 | `1` |
| `version_policy` | string | 版本口径：始终取环境 skill 根当前版本 | `"最新版"` |
| `parallel_subagents` | bool | 多 skill / 可拆模块是否允许并行子代理 | `true` |
| `initialized_at` | string | 首次初始化时间（ISO 8601，UTC+8） | 初始化时刻 |

```json
{
  "schema_version": 1,
  "version_policy": "最新版",
  "parallel_subagents": true,
  "initialized_at": "2026-12-27T11:13:08+08:00"
}
```

### 2.2 `skills-index.json`

顶层字段：`schema_version`（int）、`updated_at`（ISO 8601）、`roots`（扫描根 `{path, scope}` 列表）、`skill_count`（int）、`skills`（数组）。

`skills[]` 每项字段：

| 字段 | 类型 | 说明 |
|---|---|---|
| `name` | string | 取 frontmatter `name`，缺失回退目录名 |
| `path` | string | `SKILL.md` 绝对路径（执行时直接 Read） |
| `scope` | string | `builtin`（内置 `.skills`）/ `user`（`.user_skills`）/ `connector`（连接器 skill） |
| `version` | string | 取 frontmatter `metadata.version`；没有则取 description 中 `Vx.y.z`；都没有为 `"unknown"` |
| `summary` | string | description 压缩空白后截断 160 字，用于匹配与检索 |
| `domains` | string[] | 领域标签：frontmatter `metadata.tags` + 名称/描述关键词归类，最多 5 个，兜底 `["general"]` |
| `hash` | string | `SKILL.md` 字节 SHA-256，格式 `sha256:<hex>`，增量刷新依据 |

```json
{
  "name": "egui",
  "path": "<skill_root>/.user_skills/egui/SKILL.md",
  "scope": "user",
  "version": "1.7.1",
  "summary": "V1.7.1 · 在 Android / Compose Multiplatform 工程接入并使用 EGUI 插件层 SDK 0.9.0（com.elegantgeek.egui:egui:0.9.0）的 Eg* 组件：完整上游 Miuix 0.9.5 基线 + EGUI 插件层（只做加法、不改 Miuix 源码）；",
  "domains": ["sdk", "android", "compose", "miuix", "popupdeck"],
  "hash": "sha256:cf922c5ae034ddfec1eb667f9907ffd068bfb956e88dc607c3d4eada1ae2296c"
}
```

### 2.3 `projects.json`

顶层：`schema_version`、`projects` 对象；键为项目绝对路径，值结构为「`F` 路径 → 已启用 skill → 更新时间」。

| 字段 | 类型 | 说明 |
|---|---|---|
| `f` | string | 项目根 `AGENTS.md` 绝对路径 |
| `skills` | string[] | 该项目已启用的 skill 名列表 |
| `updated_at` | string | 最近一次登记 / 更新时间（ISO 8601） |

```json
{
  "schema_version": 1,
  "projects": {
    "<project-dir>": {
      "f": "<project-dir>/AGENTS.md",
      "skills": ["egui", "egk", "eglc", "egm", "egr"],
      "updated_at": "2026-12-27T12:00:00+08:00"
    }
  }
}
```

---

## 3. 流程总览（SKILL.md 七步）

1. **E 检查**：初始化或增量刷新 `~/.egdev/` 索引与配置。
2. **继承检查**：`F` 存在 → 已启用 skill 并入 `C`，直接进第 5 步；`projects.json` 有登记无 `F` → 补写 `F`、登记 skill 并入 `C` 后进第 5 步；都没有 → 第 3 步。
3. **匹配**：通读 `skills-index.json`（`name / summary / domains` 只作参考），结合项目类型、阶段与需求自行判断该推荐哪些 skill——不局限于需求字面关键词，主动补全用户没提但值得问的能力（如新项目该不该走 EGR 发布流程）；按领域分组、每组 2–4 个候选并按相关度排序；不写死清单；无候选 → 跳过第 4 步进第 5 步并在 `F` 注明。
4. **询问**：`interaction_ask` 按领域多选确认，遵守 `ASK`；勾选项并入 `C`。
5. **执行 + 偏差审计**：读 `C` 内最新 `SKILL.md` → 偏差审计 → 按偏差修 → 并行（`parallel_subagents=true` 时）/ 串行执行 → 集成校验；未实测项写 `F`「待验证 / 遗留」。
6. **落规范**：按下方模板写 / 增量更新 `F`，并登记 `projects.json`。
7. **汇报 + 收尾核对**：报 `F` 路径、已启用 skill、偏差与修复、跳过项、待验证 / 遗留；**必查项目「关于」页面（或同类关于 / 致谢区块）已按引用清单展示全部引用过的项目与组件（EG 系列 + 第三方开源，名称 + 一句说明）**。

---

## 4. 全局初始化（第 1 步 · `E` 缺失）

1. 建目录 `~/.egdev/`。
2. 扫环境全部 skill 根（每个子目录读 `SKILL.md`）：
   - 内置 `.skills` → `scope=builtin`
   - user `.user_skills` → `scope=user`
   - connector：连接器 skill 当前落在 `.skills` 只读目录下，按连接器 skill 列表识别为 `scope=connector`
3. 解析 YAML frontmatter：
   - `summary` = description 去换行、截断 160 字
   - `version` = `metadata.version` → description 中 `Vx.y.z` → `unknown`
   - `domains` = `metadata.tags`（去 name 自身）+ 关键词规则（ui / sdk / log / mcp / keepalive / release / android / build / debug / review / coding / web / doc / sheet / data / media / office / search / ecom / life / legal / medical / system / agent / security / content / finance），最多 5 个
   - `hash` = `sha256(SKILL.md 原始字节)`
4. 写 `skills-index.json`、默认 `config.json`，`projects.json` 初始化为空。
5. 向用户简报：skill 总数、各 scope 数量、新增 / 变更（如有）、数据目录路径。

**不写死 skill 清单**：索引内容完全由环境 skill 根实时扫描结果决定。

---

## 5. 增量刷新（第 1 步 · `E` 已有）

1. 重新枚举各 skill 根的 `SKILL.md` 路径集合（只读目录项，不读正文）。
2. 与 `skills-index.json` 对比：
   - **新增**（路径不在索引）→ 解析 frontmatter，追加索引项。
   - **变更**（路径存在但 `hash` 不一致；可先用 stat 的 mtime/size 预筛，命中再算 hash）→ 重新解析并覆盖该索引项。
   - **消失**（索引项路径已不存在）→ 删除索引项。
   - **未变**（hash 一致）→ 跳过，不读正文。
3. 更新 `updated_at` 与 `skill_count`；`config.json` 的 `initialized_at` 不变（仅时钟 / 内容变更才改 `config.json`）。
4. 出口：索引为最新，即可进入继承 / 匹配。

效果：日常会话只付出「枚举目录 + 少量 hash」开销，避免每次全量读 100+ 个 `SKILL.md`。

---

## 6. 继承与匹配（第 2–4 步）

### 6.1 继承分支

| 条件 | 动作 | 去向 |
|---|---|---|
| `F` 存在（项目根 `AGENTS.md`） | 读全文；已启用 skill 并入 `C`；继承约定 | 直接第 5 步；出现 `F` 未覆盖的新领域才进第 3 步补选 |
| `projects.json` 有本项目登记但 `F` 缺失 | 按登记（skills / 时间）补写 `F`，登记 skill 并入 `C` | 第 5 步，不重复询问 |
| 两者都没有 | 走匹配 + 询问 | 第 3 步 |

### 6.2 匹配（第 3 步）

- 输入：本次需求 + `skills-index.json`（`name / summary / domains / scope`）。
- **候选由 agent 通读索引自行判断**：`name / summary / domains` 只作参考，结合项目类型、阶段与需求判断该推荐哪些 skill；不局限于需求字面关键词，要主动补全用户没提但值得问的能力（如新项目的发布流程——该不该走 EGR 由用户勾选决定）；不写死清单。
- 示例：UI → egui、日志 → eglc、MCP 服务端 → egm、保活 → egk、发布 → egr、编码 / 排障 / 审查类内置 skill；示例仅示意，实际一律以索引现查结果为准。
- 无相关候选 → 跳过第 4 步进第 5 步，并在 `F` 注明。

### 6.3 询问（第 4 步 · `ASK` 硬限制）

- 1–4 题；每题 2–4 个选项；选项必须是实际答案（具体 skill 名 + 简短负责面），不得是「上传图片」等操作，不用「其他，请填写」变相自由输入。
- 领域题超出 4 题 → 合并相邻领域或只问最关键的 4 个。
- 某领域仅 1 个候选 → 并入相邻领域，或设「采用 `<name>`」「不采用」两个选项，不默认启用。
- 无候选的领域删去；已由 `F` 继承的领域不再问；用户未回复不改 `F`、不替其选型。
- 勾选项并入 `C`（`C` = `F` 继承 + 本轮勾选）。

---

## 7. 偏差审计（第 5 步）

读 `C` 内每个 skill 的最新 `SKILL.md` 后、改代码前，逐 skill 对照其**硬性要求**核对工程现状：

| skill | 硬性要求（来自最新 SKILL.md） | 工程现状 | 判定 | 修复动作 |
|---|---|---|---|---|
| `<name>` | 如网络三模式、回调接口、FFI 边界、依赖坐标 | 现有 API / 依赖 / Manifest / JNI / 配置 | 符合 / 偏差 / 缺失 | 按偏差修 / 无需改 |

复盘中的典型偏差（现已作为审计项）：

- **EGM 三模式**：旧代码只映射 `Loopback` / `All`，缺 `Selected(ips)` → 偏差项。
- **EGK `enabledCallback` / 持久化 EnabledController**：旧实现只存内存 → 缺失项。
- **EGLC JNI `catch_unwind` / flush / 幂等 init**：旧桥未满足边界要求 → 偏差 / 缺失项。
- **依赖例外（`miuix-icons-symbol`）**：按最新 skill 显式声明 → 依赖偏差项。

原则：

1. 只改与需求 / 偏差相关的代码，不顺手重构无关代码。
2. 以环境 skill 根的最新 `SKILL.md` 为准，不按旧版、项目内副本或记忆实现。
3. 不改 SDK 仓库与 skill 文件本身。
4. 核对版本号 / `README` / `CHANGELOG` / `module.prop` 等元数据同步与实际构建验证。
5. 未实测 / 未构建项写入 `F`「待验证 / 遗留」，不伪造结果。

---

## 8. 并行执行与集成校验

- **触发**：`C` 含多个 skill，或任务可拆模块；`config.json` `parallel_subagents=true`。
- **划分**：按 skill / 模块开多个子代理；每个子代理只读并执行自己负责 skill 的 `SKILL.md`，不越界读 `C` 外 skill；共享上下文（`F`、约定、偏差清单）由主代理下发。
- **串行情形**：存在依赖、共享文件冲突或需顺序接入的步骤串行执行。
- **主代理汇总**：合并结果并做集成校验——构建 / 测试实际输出、产物（APK 版本、`.so`、Manifest 合并等）、`F` 与工程状态一致、登记 `projects.json`。
- 用户点名「可以开多个子代理并行进行」时即按此规则执行。

---

## 9. AGENTS.md（`F`）模板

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

| 区块 | 内容要求 |
|---|---|
| 项目 | 名称、一句话目标、平台 |
| 已启用 skill | 仅 `skill` + `负责面` 两列，不写死版本号 |
| 约定 | 版本口径（最新版）、构建验证命令与环境（如 Gradle 版本、`JAVA_HOME`、`ANDROID_HOME`、`--no-daemon`）、目录禁区 / 用户约束（如「只发 APK 不碰 ADB」）、基线（git 提交或无 git 时文件清单） |
| 偏差审计 | 各 skill 符合 / 偏差 / 缺失与修复结果 |
| 待验证 / 遗留 | 未实测项（真机 UI、连通性等）与未处理缺口（如 `after_seq`） |
| 引用清单（关于页展示） | 本项目引用过的全部项目与组件：EG 系列（EGUI、EGLC、EGM、EGK 等）+ 第三方开源组件 / SDK；每项「名称 + 一句说明」，版本可写实际使用版本或最新版；收尾时核对项目「关于」页面 / 致谢区块已完整展示，缺则补写 |

---

## 10. 红线

1. 用户点名 / 选中 egdev 即按本流程执行，不只解释；开发请求先选型后动代码。
2. 候选来自 `E/skills-index.json` 当前索引，不写死清单；索引只认环境 skill 根目录，不认项目内副本。
3. 不替用户猜测勾选，`C` 外 skill 不读不引入依赖；`ASK` 是硬约束，未回复不落 `F`。
4. 不伪造验证：未实测 / 未构建标「待验证」，结论以实际命令输出为准。
5. 数据只写 `E` 与 `F`；`F` 已存在先读后增量改，不覆盖既有规则。

---

## 11. 版本历史

| 版本 | 日期 | 变更 |
|---|---|---|
| V1.0.0 | 2026-12-27 | 初版：清点环境 skill → 候选分组 → `interaction_ask` 多选 → 只执行勾选 skill → 项目根落盘 `AGENTS.md` |
| V1.1.0 | 2026-12-27 | 第 5 步新增并行规则：多 skill / 可拆模块开子代理并行，主代理汇总集成校验；依赖 / 共享文件冲突串行 |
| V1.1.1 | 2026-12-27 | EGS 审查修补：删多余键 `P` / `R`，`C` 含继承，唯一候选不再默认启用，description 自包含 |
| V2.0.0 | 2026-12-27 | 新增全局数据目录 `~/.egdev/`（config / skills-index / projects）与增量刷新；`projects.json` 登记继承；偏差审计；`AGENTS.md` 模板与红线升级；新增「引用清单（关于页展示）」与第 7 步关于页收尾核对（来源：两篇 egdev 实战复盘 + 用户补充需求） |
| V2.0.1 | 2026-12-27 | EGS 自审修补：description 补「有新领域才补选」；第 2 步补「登记 skill 并入 `C`」；第 3 步明确「按领域分组、每组 2–4 个并按相关度排序」；第 5 步补 `parallel_subagents=true` 并行条件；键 `E` 的 `projects.json` 末项明确为「更新时间」；文档同步修正 |
| V2.1.0 | 2026-12-27 | 强化候选自主性：第 3 步改为 agent 通读 `skills-index`（`name / summary / domains` 仅作参考），结合项目类型、阶段与需求自行判断候选，不局限于需求字面关键词、主动补全用户没提但值得问的能力（如新项目该不该走 EGR 发布流程），不写死清单；description 同步；文档与 README 同步 |
| V2.1.1 | 2026-12-27 | EGS 4.0.0 审查修补（无能力变化）：第 6 步压缩为「按下方模板写 / 增量更新 `F`，并登记 `E/projects.json`」消除与模板 / 键 `E` 的重复；红线 2 去掉与第 1 步重复的 skill 根列举，「实时匹配」改为「当前索引」；第 3 步删去领域→skill 映射示例，明确不按领域关键词机械映射、一律以索引现查为准；文档 / README 同步 |

---

## 12. 本次落地验证（2026-12-27）

- 全局初始化已实际执行，生成 `~/.egdev/`：
  - `~/.egdev/config.json`：`version_policy=最新版`、`parallel_subagents=true`、`schema_version=1`、`initialized_at=2026-12-27T11:13:08+08:00`
  - `~/.egdev/skills-index.json`：`skill_count=120`（builtin 105 + user 14 + connector 1）
  - `~/.egdev/projects.json`：`projects={}`（尚无项目登记）
- 三个 JSON 文件经 `json.load` 解析通过。
- egdev `SKILL.md` 经 `egs-lint` 0.3.0（spec EGS 4.0.0）机械检查：H1–H7 全部 PASS，两处版本号 `V2.1.1` / `2.1.1` 一致；description 881 字（≤1024），正文非空 26 行，7 步均含出口；sha256 `995dbf0f324a`。
- 增量刷新实测：按 hash 比对，仅 `egbox`（1.1.0）、`egdev`（2.1.1）、`egr`（15.4.0）、`egs`（4.0.0）、`egui`（1.8.1）5 项更新 version / summary / domains / hash，其余 115 项跳过，`skill_count` 仍为 120。