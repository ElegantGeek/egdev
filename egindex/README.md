# egindex

全局 skill 索引管理 skill（当前版本 V1.2.0）：维护 `~/.egdev/config.json` + `skills-index.json`，提供 `init / refresh / query / brief / stat` 五个零依赖 python3 子命令；索引供 egdev 调度与其余 skill 只读消费。

## 定位

- **做**：扫描 skill 根下含 `SKILL.md` 的子目录（排除 eglink 下辖子 skill），解析 frontmatter（含 `metadata.owner`），写索引与默认配置；按 hash 增量比对并补齐旧条目缺失的 `owner`；识别自有 skill（`owner` 非空且 == `config.owner`）并在 `query` / `brief` 中优先标 `[own]`；关键词粗筛（命中 eglink 相关需求只给 eglink）；分组速览；计数统计。
- **不做**：不做选型决定（`query` 只给关键词权重排序的候选，结论由执行 agent 通读索引自判）；不写 `projects.json`、不碰项目 `AGENTS.md`（归 egspec）；不负责发布打包（归 egr）。

## CLI（`~/.local/bin/egindex`）

零依赖（仅 python3 标准库，无 yaml）；退出码 `0` 成功 / `1` 业务失败（索引缺失或损坏）/ `2` 用法错误；错误写 stderr，前缀 `egindex:`。

| 命令 | 行为 | stdout |
|---|---|---|
| `egindex init` | 建目录与默认配置（缺失才写），全量建索引；已存在等价 refresh；幂等 | 首行 `initialized: N skills (builtin a / user b / connector c)` 或 `already initialized: ...`；次行刷新摘要 |
| `egindex refresh` | 按 hash 增量比对：变更重解析、新增加入、消失删除；`~/.egdev` 缺失自动全量初始化；解析 `metadata.owner` 写入条目 `owner`，旧条目缺 `owner` 即使 hash 未变也补齐（计入 `~`）；`config.json` 缺 `owner` 时写默认值；排除 eglink 下辖子 skill，eglink 条目写入 `aliases` | 恰好一行 `N skills, +a ~b -c`（新增 / 变更或补齐 / 消失；被隐藏子 skill 计入 `-`） |
| `egindex query "<需求>" [--limit N]` | 关键词粗筛（默认 limit 12，`--limit 0` 不限），不替选型；自有 skill 优先排前；命中 adb / 无线调试 / 组网 / EasyTier / MT 管理器 / 装 APK 等 eglink 相关需求只输出 eglink 一行 | 每行 `[own] name\tVERSION\tscope\tsummary[:120]`（非自有无前缀）；无命中 `(no candidates)` |
| `egindex brief [--scope SCOPE]` | 按 scope 分组紧凑清单（`user` / `builtin` / `connector`），组内自有优先；不列 eglink 下辖子 skill | 分组标题 `## <scope> (n)`，每行 `- [own] name vX — summary[:60]`（非自有无前缀） |
| `egindex stat` | 计数与配置摘要（计数不含被隐藏的 eglink 子 skill） | `skills: N (...)`、`own: K (config.owner=...)`、`updated_at`、`roots`、`config: version_policy=... parallel_subagents=...` |

环境变量：`EGDEV_HOME` 覆盖默认 `~/.egdev`；`EGDEV_SKILL_ROOTS` 覆盖扫描根，格式 `scope=path,scope=path`。

## 安装

1. `SKILL.md` 与 `egindex.py` 放 `.user_skills/egindex/`（同目录）；`~/.local/bin/egindex` 放指向 `egindex.py` 的符号链接（或可执行副本）。
2. 首次执行 `egindex init` 自动创建 `~/.egdev/`（`config.json`、`skills-index.json`）。
3. 测试 / 演示用隔离 `EGDEV_HOME` 临时目录，不改真实数据。

## eglink 收口（V1.2.0）

- eglink 下辖子 skill：`easytier-mesh` / `adbd` / `mmcp` / `eginstall`（硬编码常量 `EGLINK_CHILDREN`，来源 eglink SKILL.md 职责）。它们**不单独进索引、不在 query / brief / stat 单列**；`eglink` 本身保留在索引中并带 `aliases` 显示别名（无线调试 / 配对 / adb / easytier / 组网 / mt管理器 / apk / eginstall / adbd / mmcp）。
- 凡涉及组网 / ADB / 无线调试 / MT 管理器 / 装 APK / 反编译等任一项，一律对接 `eglink`：`egindex query` 命中这些需求（`EGLINK_QUERY_HINTS`）只输出 `eglink` 一行候选。

## owner 与自有 skill

- 每个索引条目带 `owner`（取 `SKILL.md` frontmatter `metadata.owner`，缺省 `""`）。
- `config.json` 的 `owner` 是配置值（可手改，不是写死名单）：初始化 / 补写时默认取 user-scope 条目里出现最多的非空 `owner`（当前环境为 `ElegantGeek`）；已有值 `refresh` 不覆盖。
- 自有判定：`owner` 非空且 == `config.owner`（`config.owner` 为空时任一非空 `owner` 即算）；自有条目在 `query` / `brief` 中优先排前并带 `[own] ` 前缀，`stat` 报 `own` 计数。

## 数据所有权

`~/.egdev/` 下 `config.json` + `skills-index.json` 归 egindex 所有（`init` / `refresh` 写，`query` / `brief` / `stat` 只读；`config.json` 含 `owner` 值，缺失时补写、已有不覆盖）；`projects.json` 归 egspec，egindex 不读不写。写入一律原子替换（同目录临时文件 + `os.replace`）。

## 目录结构

```
.
├── SKILL.md                  # egindex skill 本体（V1.2.0）
├── egindex.py                # 零依赖 python3 CLI 源码
├── README.md                 # 本说明
├── docs/
│   └── egindex-开发文档.md    # 设计、CLI 契约、实测记录、版本历史
└── .gitignore
```

## 文档

- [docs/egindex-开发文档.md](docs/egindex-开发文档.md)：定位与职责边界、数据所有权、CLI 契约、根发现顺序、索引 schema、失败处理、实测记录与版本历史。

## 版本

- **V1.2.0**（当前，2026-12-28）：eglink 子 skill 收口——`egindex.py` 排除 `easytier-mesh / adbd / mmcp / eginstall` 不进索引（eglink 保留并带 `aliases` 别名），query 命中 adb / 无线调试 / 组网 / EasyTier / MT 管理器 / 装 APK 等只给 eglink；SKILL.md / README / 开发文档同步。
- V1.1.1：EGS 审查修补（仅文档语义）——SKILL.md 明确 `config.json` 缺失时 `config.owner` 视空（任一非空 owner 即自有），query / brief / stat 仍正常执行；开发文档同步。
- V1.1.0（2026-12-28）：新增 owner 能力——索引条目写 `metadata.owner`、`config.json` 增 `owner`（默认取 user-scope 最多 owner）、旧条目缺 `owner` 时刷新补齐、`query`/`brief` 自有 `[own]` 优先、`stat` 报 own 计数；SKILL.md / README / 开发文档同步。
- V1.0.1（2026-12-28）：EGS 审查修补——`refresh` 于 `~/.egdev` 缺失时补建默认 `config.json`；索引 / 配置结构校验（损坏退出 1 不抛栈）；空索引 query / brief 按无候选处理；frontmatter 支持块标量 `>` / `|`；`stat` roots 空显示 `-`；参数校验（`--limit` 负值、`--scope` 非法 / 误用、未知选项、多余位置参数退出 2）；SKILL.md 精简。
- V1.0.0（2026-12-28）：首版——`init` / `refresh` / `query` / `brief` / `stat` 五子命令 + `-h/--help`；零依赖标准库、原子写、`EGDEV_HOME` / `EGDEV_SKILL_ROOTS` 环境覆盖；与既有 `~/.egdev` 索引 schema 兼容。