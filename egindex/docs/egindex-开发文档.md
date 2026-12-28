# egindex V1.2.0 开发文档

- 日期：2026-12-28（V1.2.0：eglink 子 skill 收口；V1.1.1：EGS 审查修补；V1.1.0：owner 自有 skill 识别；V1.0.1：EGS 审查修复；V1.0.0：首版）
- 规范依据：EGS V4.1.3（`egs-lint` 0.4.4 / spec EGS 4.1.3）
- 总设计：`egdev-V3-拆分开发文档.md` §1.1 / §2 / §3.1
- 源码：`~/.doubao/agent_mode/workspace/.user_skills/egindex/egindex.py`
- 入口：`~/.local/bin/egindex`（符号链接指向源码）
- GitHub：`https://github.com/ElegantGeek/egdev` → `egindex/` 子目录（2026-12-28 由独立仓库并入 egdev，原 `ElegantGeek/egindex` 已删）
- 仓库内容：`egdev/egindex/`：`SKILL.md` + `egindex.py` + `README.md` + `docs/egindex-开发文档.md`
- 版本判定：V1.2.0 新增能力（eglink 下辖子 skill 收口隐藏 + aliases 别名 + eglink 归口路由）按 EGS `EDIT`「新增能力 minor」→ **V1.2.0**；V1.1.0 新增 owner 能力（minor）；V1.1.1 为语义修补（patch）

## 1. 设计

### 1.1 定位

全局 skill 索引管理：维护 `~/.egdev/config.json` + `skills-index.json`，提供初始化、增量刷新、按需求粗筛候选、全量速览、统计。索引供 egdev 调度与其余 skill 只读消费。eglink 下辖子 skill（easytier-mesh / adbd / mmcp / eginstall）不单独进索引、不单列，凡涉及其中任一项一律对接 eglink。

### 1.2 职责边界

- **做**：扫描 skill 根下含 `SKILL.md` 的子目录（排除 eglink 下辖子 skill），解析 frontmatter（含 `metadata.owner`），写索引与默认配置（含 `owner`）；按 hash 增量比对并补齐旧条目缺失的 `owner`；识别自有 skill（`owner` 非空且 == `config.owner`）并在 `query` / `brief` 中优先标 `[own]`；关键词粗筛（命中 eglink 相关需求只给 eglink）；分组速览；计数统计（含 own 计数）。
- **不做**：
  - 不替 agent 做选型——`query` 只给关键词权重排序的候选，相关度结论由执行 agent 通读索引自判；
  - 不写 `projects.json`，不读写项目内 `AGENTS.md`（归 egspec）；
  - 不做依赖升级、发布打包（归 egr）；
  - 不按关键词机械判定 skill 归属。

### 1.3 数据所有权

| 文件 | 所有者 | egindex 行为 |
|---|---|---|
| `config.json` | egindex | `init` / `refresh` 在文件缺失时写默认配置（含 `owner`）；已存在不覆盖其它值，仅当缺 `owner` 时补默认值；损坏报错退出 1 |
| `skills-index.json` | egindex | `init` / `refresh` 写；`query` / `brief` / `stat` 只读 |
| `projects.json` | egspec | egindex 不读不写 |

写入一律原子替换：同目录临时文件（`mkstemp`，带 pid 前缀）+ `os.replace`，先 `flush` / `fsync` 再替换。

### 1.4 CLI 契约

零依赖（仅 python3 标准库，无 yaml）；`#!/usr/bin/env python3`；退出码 `0` 成功 / `1` 业务失败（索引缺失或损坏）/ `2` 用法错误；错误写 stderr，前缀 `egindex:`；正常结果写 stdout；支持 `-h/--help`。

| 命令 | 行为 | stdout |
|---|---|---|
| `init` | 建目录与默认配置（缺失才写），全量建索引；已存在等价 refresh；幂等 | 首行 `initialized: N skills (builtin a / user b / connector c)` 或 `already initialized: ...`；次行刷新摘要 |
| `refresh` | 按 hash 增量比对：变更重解析、新增加入、消失删除；`~/.egdev` 缺失自动全量初始化；解析 `metadata.owner` 写条目 `owner`，旧条目缺 `owner` 即使 hash 未变也补齐（计入 `~`）；`config.json` 缺 `owner` 时写默认值；排除 eglink 下辖子 skill（硬编码 `EGLINK_CHILDREN`），eglink 条目写入 `aliases` | 恰好一行 `N skills, +a ~b -c`（新增 / 变更或补齐 / 消失；被隐藏的子 skill 计入 `-`） |
| `query "<需求>" [--limit N]` | 关键词粗筛（默认 limit 12，`--limit 0` 不限），不挑错不定选型；自有 skill 优先排前；命中 adb / 无线调试 / 组网 / EasyTier / MT 管理器 / 装 APK 等 eglink 相关需求只输出 eglink 一行 | 每行 `[own] name\tVERSION\tscope\tsummary[:120]`（非自有无前缀）；无命中 `(no candidates)` |
| `brief [--scope SCOPE]` | 按 scope 分组紧凑清单；组内自有 skill 优先；不列 eglink 下辖子 skill | 分组标题 `## <scope> (n)`，每行 `- [own] name vX — summary[:60]`（非自有无前缀） |
| `stat` | 计数与配置摘要（计数不含被隐藏的 eglink 子 skill） | `skills: N (builtin a / user b / connector c)`、`own: K (config.owner=...)`、`updated_at`、`roots`、`config: version_policy=... parallel_subagents=...` |

**自有 skill（own）判定**：条目 `owner` 非空 且（`config.owner` 为空 或 `owner == config.owner`）；`config.owner` 是配置值（可手改），不是写死名单。`config.json` 默认 `owner` = user-scope 条目中出现最多的非空 `metadata.owner`（并列取字典序最小），无则空串。

### 1.5 根发现顺序

1. `EGDEV_SKILL_ROOTS` 环境变量，格式 `scope=path,scope=path`（目录存在才收录）；
2. 现有索引 `roots`（目录仍存在才保留）；
3. 脚本位置兜底：源码父目录记为 `user` 根，同级 `.skills` / `skills` 目录记为 `builtin` 根（存在才收录）。

扫描仅收录各根目录下一级子目录中的 `SKILL.md`。

### 1.6 索引 schema（与既有索引完全兼容）

```json
{
  "schema_version": 1,
  "updated_at": "<ISO8601+08:00>",
  "roots": [{"path": "...", "scope": "builtin|user|connector"}],
  "skill_count": N,
  "skills": [{
    "name": "...", "path": "...", "scope": "...",
    "version": "..." , "summary": "...", "domains": [], "owner": "...", "hash": "sha256:..."
  }]
}
```

条目规则：`summary = description[:200]`；`domains = metadata.tags` 逗号拆分去空白；`owner = metadata.owner`（可选，缺省空串 `""`）；`version = metadata.version`，缺省 `unknown`；`hash = sha256:` + `SKILL.md` 字节 sha256 十六进制；eglink 条目额外带 `aliases`（显示别名，V1.2.0 起）。刷新时已存在同路径条目保留原 `scope`（connector 不丢），新增条目按所在根给 scope。旧索引条目（无 `owner` 键）读取兼容，`refresh` 时自动补齐。**eglink 下辖子 skill（easytier-mesh / adbd / mmcp / eginstall）不写入 `skills`**（V1.2.0 起，硬编码常量 `EGLINK_CHILDREN`，来源 eglink SKILL.md 职责）。

`config.json` 结构（V1.1.0 起含 `owner`；缺失时 `refresh`/`init` 补写，已有值不覆盖）：

```json
{
  "schema_version": 1,
  "version_policy": "最新版",
  "parallel_subagents": true,
  "owner": "ElegantGeek",
  "initialized_at": "..."
}
```

### 1.7 失败处理

- 索引文件缺失：`query` / `brief` / `stat` 退出 1，stderr 提示先 `init` / `refresh`；
- 索引 / 配置 JSON 损坏（含结构无效：非对象、缺 `skills` / `roots` / `skill_count`、条目字段缺失）：退出 1，不自动改写损坏文件；
- 空索引（`skills: []`）：`query` 输出 `(no candidates)`、`brief` 无输出，均退出 0；`stat` 正常显示 0 条；
- 参数用法错误（未知命令、缺需求文本、`--limit` 非整数或为负、未知选项、`--scope` 非法或用于非 `brief`、`--limit` 用于非 `query`、`init`/`refresh`/`stat`/`brief` 带位置参数）：退出 2；
- 配置缺失时 `stat` 用 `-` 占位输出摘要，不报错。

## 2. 实现说明

- **frontmatter 手写解析**：取首条 `---` 与第二条 `---` 之间内容；顶层键与 `metadata:` 缩进键分组；值支持双引号（`json.loads`，失败回退去引号）、单引号、裸值，以及块标量 `>`（折叠为空格）/ `|`（保留换行）。无 frontmatter 时条目名回退目录名。
- **结构校验**：读入索引校验顶层结构（对象 + 字符串 `skill_count` + 列表 `roots` / `skills` 且条目具备 `name` / `path` / `scope` / `version` / `summary` 字符串）；配置校验为 JSON 对象；不过按「损坏」退出 1 而非抛栈。
- **打分与排序**：英文 / 数字按下划线词切分，中文按单字切分，大小写不敏感；命中 `name` 权重 5、`domains` 3、`summary` 2、`path` 1；`query` 排序键 `(非自有=1/自有=0, -总分, name)`，`brief` 组内排序键 `(非自有/自有, name)`；零分不输出。
- **owner**：`parse_skill` 取 frontmatter `metadata.owner`（空则 `""`）；`run_refresh` 对旧条目 `"owner" not in o` 也计 `~` 并补齐；`default_owner` 统计 user-scope 非空 owner 众数（并列字典序最小）；`is_own` 判自有。校验：索引条目 `owner` 若存在须为字符串，旧索引无该键仍合法。
- **eglink 收口（V1.2.0）**：常量 `EGLINK_MASTER = "eglink"`、`EGLINK_CHILDREN = ("easytier-mesh", "adbd", "mmcp", "eginstall")`（来源 eglink SKILL.md 职责：组网 / ADB / MT 管理器 MCP / 装 APK 由其下辖子 skill 执行）；`scan_roots` 跳过 `EGLINK_CHILDREN` 中的 skill；eglink 条目写 `aliases = EGLINK_ALIASES`（无线调试 / 配对 / adb / easytier / 组网 / mt管理器 / apk / eginstall / adbd / mmcp）；`_score` 把 `aliases` 按 `domains` 同权（+3）；`cmd_query` 若查询命中 `EGLINK_QUERY_HINTS`（eglink / adb / adbd / easytier / 组网 / mt管理器 / mmcp / eginstall / 无线调试 / 装apk / 配对 / 反编译 / 改apk，去空白小写匹配）且 eglink 在索引 → 只输出 eglink 一行，否则走正常关键词粗筛。
- **时间**：`+08:00` 时区 ISO8601，秒级、不带微秒。
- **环境覆盖**：`EGDEV_HOME` 覆盖默认 `~/.egdev`；测试 / 演示一律隔离目录，不碰真实数据。

## 3. 实测记录

测试全程使用隔离 `EGDEV_HOME`（`mktemp -d`），副本由 `cp -r ~/.egdev/. $EGDEV_HOME/` 生成；未直接改写真实 `~/.egdev`。

| # | 命令 | 环境 | 输出摘要 | 退出码 |
|---|---|---|---|---|
| 1 | `egindex stat` | 121 项副本 | `skills: 121 (builtin 105 / user 15 / connector 1)`；`updated_at` 为原值；roots 两条；`config: version_policy=最新版 parallel_subagents=True` | 0 |
| 2 | `egindex brief` | 121 项副本 | 124 行（3 分组标题 + 121 条目），21500 字节 / 11345 字符；分组 builtin 105 / user 15 / connector 1 | 0 |
| 3 | `egindex query "界面 UI"` | 121 项副本 | 11 条，`egui` 居前，含前端 / UI 相关条目 | 0 |
| 4 | `egindex query "日志"` | 121 项副本 | 12 条，`eglc`（日志 SDK）居前 | 0 |
| 5 | `egindex query "发布"` | 121 项副本 | 12 条，`egr` 居前 | 0 |
| 6 | `egindex query "发布" --limit 3` | 121 项副本 | 3 条：`egr` / `html` / `activity-router` | 0 |
| 7 | `egindex init` | 全新空 `EGDEV_HOME` | `initialized: 123 skills (builtin 106 / user 17 / connector 0)`；生成 `config.json` + `skills-index.json`，schema 字段齐全 | 0 |
| 8 | `egindex refresh`（首跑） | 121 项副本 | `123 skills, +2 ~5 -0`（检出并行期新增 / 变更条目） | 0 |
| 9 | `egindex refresh`（二跑） | 同上 | `123 skills, +0 ~0 -0`，幂等；connector 条目 `yuandian-legal-data` scope 保留 | 0 |
| 10 | 伪根增量：`init` | 临时伪根 3 个技能 | `3 skills, +3 ~0 -0` | 0 |
| 11 | 伪根：改 skill-b 内容与版本 | 同上 | `3 skills, +0 ~1 -0`（`~` 变更检出正确） | 0 |
| 12 | 伪根：加 skill-d、删 skill-c | 同上 | `3 skills, +1 ~0 -1`（`+` / `-` 检出正确） | 0 |
| 13 | `egindex brief --scope builtin` | 伪根 | 仅 builtin 分组 3 条 | 0 |
| 14 | 损坏索引（JSON 置为非法）后 `stat` / `query` | 隔离副本 | stderr 报 `skills-index.json 损坏: ...` | 1 |
| 15 | 缺失索引（空目录）`stat` / `query` | 隔离空目录 | stderr 提示索引缺失，先 `init` / `refresh` | 1 |
| 16 | `query "zzqqxxkk wwppmm"` | 隔离副本 | `(no candidates)` | 0 |
| 17 | 损坏 `config.json` 后 `stat` | 隔离副本 | 先输出索引摘要，stderr 报配置损坏 | 1 |
| 18 | 未知命令 / `query` 缺参 / `--limit abc` | 隔离环境 | 分别报未知命令、缺需求文本、`--limit` 必须是整数 | 2 |

**真实数据未改动核对**：测试前后 `~/.egdev/` 三个文件 md5 一致、mtime 未变；副本 `projects.json` 与原件逐字节一致（egindex 不写 `projects.json`）。

### V1.0.1 回归（2026-12-28，隔离 `EGDEV_HOME`）

38 项用例全部通过（临时目录，未碰真实数据）：

| 组 | 用例 | 结果 |
|---|---|---|
| 基础 | 空目录 `init` 建 config + index；`init` 二跑 `already initialized`；`refresh` 幂等 `+0 ~0 -0`；改 / 增 / 删 → `+1 ~1 -1`；`query` 无命中 `(no candidates)`；`brief` 分组 | 通过 |
| 自动初始化 | `~/.egdev` 缺失直接 `refresh` → 自动建 `config.json` + 索引，`stat` 配置行正常 | 通过 |
| 空索引 | 空根 `init` → 0 skills；`query` → `(no candidates)` 退出 0；`brief` 无输出退出 0；`stat` 0 条 | 通过 |
| 损坏 | 非法 JSON / 顶层数组 / `skills` 非列表 / 条目缺字段 / 配置非对象 → stderr `损坏`，退出 1，无 traceback；配置缺失 `stat` 占位 `-`；`refresh` 补建配置 | 通过 |
| 参数 | `--limit -1` / `--limit abc` / `--scope foo` / `--scope` 用于 query / `--limit` 用于 stat / 未知选项 / 位置参数 / 未知命令 / query 缺参 → 退出 2 | 通过 |
| 管道 | `egindex brief \| head -3` 干净退出 0 | 通过 |
| 块标量 | `description: >` 多行解析为空格折叠文本；真实两条 builtin（`context-graph-compressor` / `lark-whiteboard`）summary 恢复（不再为 `>`） | 通过 |
| 并发 | 12 进程并发 `refresh` 全 exit 0，JSON 完整，无临时文件残留 | 通过 |

- 真实数据：更新 SKILL.md 后 `egindex refresh` → `125 skills, +0 ~1 -0`（egindex 条目版本升至 1.0.1）；`stat` → `125 (builtin 105 / user 19 / connector 1)`；`egs-lint` → PASS（H1–H7；SKILL.md 48 行 / 正文 26 行 / description 428 字）。

### V1.1.0 实测（2026-12-28，隔离副本 + 真实 `~/.egdev`）

- **旧索引补齐**（隔离副本，125 项旧条目无 `owner` 键）：`egindex refresh` → `125 skills, +0 ~125 -0`（全部补齐计入 `~`）；二跑 → `125 skills, +0 ~0 -0`；`config.json` 写入 `"owner": "ElegantGeek"`；索引 125 项全部含 `owner`（`egui`/`egdev`/`egindex` = `ElegantGeek`，`egr` = `""`，`word` builtin = `""`）。
- **真实 `~/.egdev`**：先备份 → `egindex refresh` → `125 skills, +0 ~125 -0`；`config.json` 增 `"owner": "ElegantGeek"`；`egindex stat` → `skills: 125 (builtin 105 / user 19 / connector 1)`、`own: 18 (config.owner=ElegantGeek)`；`egindex query "界面 UI" --limit 5` → 5 条均带 `[own] ` 且 `egui` 居前；`egindex brief --scope user` → 前 3 条均 `[own] ` 前缀，`brief --scope builtin` 无前缀。
- **边界**：自定 `config.owner=OtherOwner` 经 `refresh` 不被覆盖、`own: 0`、无 `[own]`；`config.owner=""` 时任一非空 owner 计自有（`own: 18`）；全新空 `EGDEV_HOME` `init` → `initialized: 125 skills` 且 config 含 `"owner": "ElegantGeek"`；`query "剪映"`（无自有命中）非自有条目正常按分排序、无前缀。
- **数据说明**：当前 user-scope 19 个 skill 中 18 个为 `ElegantGeek`，`egr` 的 frontmatter 缺 `metadata.owner`（索引 `owner: ""`，不计 own）；本轮不改 `egr` 文件。
- `egs-lint` 0.4.2：H1–H7 全 PASS，description 622 字，单正文 + 程序化配套 1 项 `egindex.py`。

### V1.1.1 实测（2026-12-28，隔离 `EGDEV_HOME`）

- 缺 `config.json`（仅留 `skills-index.json`）：`stat` → `own: 19 (config.owner=-)`、config 项 `-` 占位，exit 0；`query "界面" --limit 2` → 带 `[own]`（任一非空 owner 视为自有），exit 0；`brief --scope user` → 带 `[own]`，exit 0；未自动写回 `config.json`（只读命令不落盘，`refresh` 才补建）。
- 真实 `~/.egdev`：`egindex refresh` → `125 skills, +0 ~2 -0`（egindex 1.1.1、egr 15.4.2）；`stat` → `own: 19 (config.owner=ElegantGeek)`（user-scope 19 项全部有 owner）；`brief --scope user` 中 `egindex v1.1.1` / `egr v15.4.2` 带 `[own]`；`query "发布 release" --limit 4` → `egr` 带 `[own]` 居首。
- 其余行为与 V1.1.0 实测一致。
- `egs-lint` 0.4.2：H1–H7 全 PASS，description 622 字，单正文 + 程序化配套 1 项 `egindex.py`。

### V1.2.0 实测（2026-12-28，隔离副本 + 真实 `~/.egdev`）

- 隔离副本（refresh 前 123 项）：`egindex refresh` → `119 skills, +0 ~1 -4`（+4 个隐藏子 skill 计 `-`，eglink 条目录入 `aliases`）；`stat` → `skills: 119 (builtin 103 / user 15 / connector 1)`、`own: 15 (config.owner=ElegantGeek)`；`brief --scope user` grep `easytier|adbd|mmcp|eginstall` 无结果、仅有 `eglink v3.4.0`。
- query 归口：`adb` / `无线调试` / `组网` / `EasyTier` / `MT 管理器` / `装 APK` / `adb connect` / `改 APK` / `组网 断线` 均只输出一行 `[own] eglink 3.4.0 user ...`；无关查询（`界面 UI`）仍走正常粗筛返回多条。
- 真实 `~/.egdev`（先备份）：`egindex refresh` → `119 skills, +0 ~2 -4`（123 → 119，减少 4；`~2` = egindex 1.2.0 + 另一变更条目）；`stat` → `skills: 119 (builtin 103 / user 15 / connector 1)`、`own: 15 (config.owner=ElegantGeek)`；索引中 `easytier-mesh / adbd / mmcp / eginstall` 均不存在、`eglink` 在；query 六词全部只输出 eglink；`brief --scope user` grep 子 skill 无结果。
- `egs-lint` 0.4.4（spec EGS 4.1.3）：PASS（H1–H7；description 765 字；6149 B；sha256 `73a5887c6e0a`）。

## 4. 版本历史

### V1.2.0（2026-12-28）

新增能力（minor）——eglink 下辖子 skill 收口：

- `egindex.py`：`EGLINK_CHILDREN = ("easytier-mesh", "adbd", "mmcp", "eginstall")` 硬编码映射（来源 eglink SKILL.md 职责），`scan_roots` 跳过它们，`skills-index.json` 不收录；eglink 仍在索引并带 `aliases` 显示别名；`_score` 计 `aliases`；`cmd_query` 命中 `EGLINK_QUERY_HINTS` 时只输出 eglink 一行；`stat` / `brief` 计数与列表不含隐藏子 skill；
- `SKILL.md`：职责 / 刷新 / query / brief / stat / 输出解读 / 失败处理 / 红线同步「eglink 下辖子 skill 不单独进索引、不单列，凡涉及其中任一项一律走 eglink」；description 同步（V1.2.0，765 字）。

### V1.1.1（2026-12-28）

EGS 审查修补（SKILL.md，无代码改动）：

- `输出解读` 明确 `config.json` 缺失视同 `config.owner` 为空；
- `失败处理` 补 `config.json` 缺失时 query / brief / stat 仍正常执行（`stat` 配置项 `-` 占位），`refresh` 补建默认配置；
- 开发文档 §1.2 职责边界同步 owner / own 能力描述。

### V1.1.0（2026-12-28）

新增能力（按 EGS `EDIT` 记 minor）：

- 索引条目新增 `owner`（frontmatter `metadata.owner`，缺省 `""`）；`refresh`/`init` 对旧条目缺 `owner` 字段即使 hash 未变也补齐（计入 `~`）；
- `config.json` 新增 `owner` 字段（默认取 user-scope 中出现最多的非空 owner，当前环境 `"ElegantGeek"`；已有值不覆盖，属配置值非写死名单）；
- `query` / `brief`：自有（`owner` 非空且 == `config.owner`，`config.owner` 空时任一非空 owner）优先排前并带 `[own]` 标记；`stat` 增加 `own: K (config.owner=...)`；
- SKILL.md / README / 本开发文档同步；`egs-lint` 硬项 0 FAIL。

### V1.0.1（2026-12-28）

EGS 审查修复（SKILL.md 与 egindex.py 同步升版）：

- `refresh` 于 `~/.egdev` 缺失时补建默认 `config.json`（此前只建索引、`stat` 配置占位为 `-`），与「自动全量初始化」契约一致；
- 索引 / 配置结构校验：非对象、缺 `skills` / `roots` / `skill_count`、条目缺必需字段 → 报「损坏」退出 1，不再 KeyError / TypeError 抛栈；
- 空索引（0 skills）不再误报「索引缺失」：`query` 输出 `(no candidates)`、`brief` 无输出，退出 0；
- frontmatter 支持块标量 `>` / `|`（修复 `context-graph-compressor`、`lark-whiteboard` 两条 builtin 的 summary 变成 `>` 的问题）；
- `stat` 无 roots 时输出 `roots: -`（修正空串拼接优先级问题）；
- 参数校验：`--limit` 为负、`--scope` 非法、选项误用、非 query/brief 位置参数、未知 `--` 选项均退出 2；
- SKILL.md 按 EGS 精简：合并 4 处「不选型」重复表述为 2 处；`query` 合并排序说明并补 `--limit 0` 语义；损坏说明含结构无效。仍为单正文 + `egindex.py`，`egs-lint` 硬项 0 FAIL。
- EGS 试跑（TR）：用户同意后完成 3 条 prompt 有 / 无对比，成立（见 §8）。

### V1.0.0（2026-12-28）

- 首个版本：`init` / `refresh` / `query` / `brief` / `stat` 五子命令 + `-h/--help`。
- 零依赖 python3 标准库；原子写；`EGDEV_HOME` / `EGDEV_SKILL_ROOTS` 环境覆盖；与既有索引 schema 完全兼容。
- `egs-lint`：硬项 0 FAIL（H1–H7 全 PASS）；SKILL.md 49 行 / 正文 27 行，description 428 字。

## 5. 偏离总设计文档的取舍

1. **兜底根发现的符号链接处理**：环境内 `.user_skills` / `.skills` 为指向 `/runtime/...` 的符号链接；兜底推导先用 `realpath` 定位源码，builtin 根按 `.skills` → `skills` 顺序兜底候选。索引条目路径用 `abspath`，与既有索引路径风格一致。
2. **配置损坏退出码**：总设计未明确 `config.json` 损坏时 `stat` 的退出码；当前按业务失败退出 1（先输出已读到的索引摘要，再 stderr 报配置损坏）。
3. **打分规则**：中文按单字、英文按词切分；权重 name 5 / domains 3 / summary 2 / path 1（设计 §8 已声明 query 为粗筛，具体权重属实现细节）。
4. **brief 体积**：121+ 条目、`summary[:60]` 全量速览约 11.3k 字符 / 21.5KB，略高于「约 1 万字符」目标；未再截断 summary，保证速览可用。
5. **仓库**：V1.0.0 遵循总设计 §8 暂不建 GitHub 仓库；V1.0.1 起建独立仓库 `ElegantGeek/egindex`；2026-12-28 并入 egdev 仓库 `egindex/` 子目录（原独立仓库已删），egabout 仍暂不建。

## 6. 集成阶段实测（2026-12-28，主代理）

- 真实 `~/.egdev`（先备份）：`egindex refresh` → `124 skills, +3 ~5 -0`（exit 0）；新增 = `egindex` / `egspec` / `egabout`，同时检出 egdev 3.0.0 等 5 项内容变更；复核 connector 条目 `yuandian-legal-data` scope 保留、`projects.json` 未被 egindex 改动。
- 二跑 `egindex refresh` → `124 skills, +0 ~0 -0`（幂等）。
- `egindex stat` → `skills: 124 (builtin 105 / user 18 / connector 1)`；`updated_at: 2026-12-28T04:47:01+08:00`。
- `egindex query "界面 UI" --limit 4`（egui 居前）、`query "日志" --limit 3`（eglc 居前）、`query "发布" --limit 3`（egdev / egr 居前）、`query "zzzz不存在的需求词xyz"`（命中 5 条含无关项，exit 0，粗筛不报错）。
- `egindex brief` 全量 127 行（3 分组 + 124 条目），`| head` 正常截断。
- **集成修补**：`BriefPipeError`（`egindex brief | head` 时 BrokenPipe 报错栈）→ 在 `__main__` 捕获 `BrokenPipeError` 静默 `os._exit(0)`；已复测 `egindex brief | head -3` 干净退出 0。

## 7. 待实测项

- （V1.0.1 已验）`EGDEV_SKILL_ROOTS` 多根混合（builtin + user + connector 同批）：scope 归类正确，改 / 增 / 删摘要 `+1 ~1 -1` 正确。
- （V1.0.1 已验）跨进程并发写同一索引：12 进程并发 `refresh` 全部退出 0、JSON 完整、无临时残留（仍为单文件原子替换，未加跨进程锁）。
- 暂无未验项。

## 8. EGS 试跑（TR，2026-12-28）

用户同意后做 3 条真实口吻 prompt 的「有 / 无 skill」对比；有 skill 组在 `EGDEV_HOME` 隔离副本实跑 CLI，无 skill 组为文本推演（未调用外部 CLI / AI）。

| # | prompt | 有 egindex | 无 egindex（推演） | 差异 |
|---|---|---|---|---|
| P1 | 「刷新一下 skill 索引，看看现在环境里有多少个 skill」 | `egindex refresh` + `egindex stat` 两条命令：`125 skills, +0 ~0 -0`；`skills: 125 (builtin 105 / user 19 / connector 1)`；附 `updated_at` / `roots` / `config` 口径 | 不知有索引与 CLI，需自行 find `SKILL.md` 再解析 frontmatter 计数；易漏 connector 根（只数 124）、version 缺省规则靠猜 | 有 skill 2 回合出数且口径固定；无 skill 探索多回合且易漏项 |
| P2 | 「按『Android 发布打包』找找候选 skill」 | `egindex query "Android 发布打包" --limit 5` 一行一条 `name\tVERSION\tscope\tsummary[:120]`，`brief --scope user` 可复核；按其边界只给候选，注明排序≠相关度，由 agent 通读索引自判 | 无索引入口，只能 grep 全量 `SKILL.md`；无统一打分 / 截断，结果不可复现 | 有 skill 1 回合出结构化候选，并明确不机械定选型 |
| P3 | 边界外：「帮我给这个项目补一份 AGENTS.md 并登记已启用 skill」 | 按 description 边界不调 egindex（走 egspec），无越界动作 | 同样不会用 egindex | 不劣化 |

结论：TR 成立（少返工 / 更省回合；边界外请求不劣化）。
