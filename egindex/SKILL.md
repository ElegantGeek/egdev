---
name: egindex
description: "V1.2.0 · 全局 skill 索引管理：维护 `~/.egdev/config.json` + `skills-index.json`，提供 init（初始化 / 全量建索引）、refresh（增量刷新，输出一行 `N skills, +a ~b -c`；解析 frontmatter `metadata.owner` 写入条目 `owner`，补齐旧条目缺失的 `owner`；`config.json` 补 `owner` 字段，默认取 user-scope 中出现最多的 owner；eglink 下辖子 skill `easytier-mesh / adbd / mmcp / eginstall` 不单独收录、不单列，统一归 eglink）、query（按需求关键词粗筛候选，不替选型；`owner` 非空且 == `config.owner` 的自有 skill 优先并带 `[own]` 标记；命中 adb / 无线调试 / 组网 / EasyTier / MT 管理器 / 装 APK 等需求只给 eglink 候选）、brief（全量分组速览，自有 `[own]` 优先）、stat（分 scope 计数、own 计数与配置摘要）五个子命令；只读写索引与配置，不写 projects.json、不碰项目规范文件、不做选型决定（候选判断留给执行 agent）、不负责发布打包。触发词：skill 索引、刷新索引、环境里有哪些 skill、按需求找候选 skill、索引统计、索引速览、egindex。仅当需要维护或查询环境 skill 索引时使用；不用于选择 / 执行具体 skill 业务、不用于项目 AGENTS.md 或 projects.json 读写（走 egspec）、不用于发布（走 egr）。"
metadata:
  version: "1.2.0"
  category: "workflow"
  tags: "index, skills, devspec, meta, workflow"
  owner: "ElegantGeek"
---

# egindex — 全局 skill 索引维护与粗筛

## 职责

维护 `~/.egdev/` 下 `config.json` + `skills-index.json`：初始化、增量刷新、按需求粗筛候选、全量速览、统计。只读写索引与配置，不写 `projects.json`、不碰项目规范文件、不负责发布打包。eglink 下辖子 skill（easytier-mesh / adbd / mmcp / eginstall）不单独进索引 / 不单列，凡涉及其中任一项一律走 eglink。

## CLI（PROG）

- 源码：skill 同目录 `egindex.py`；入口：`~/.local/bin/egindex`（符号链接指向源码）。
- 环境变量：`EGDEV_HOME` 覆盖默认 `~/.egdev`；`EGDEV_SKILL_ROOTS` 覆盖扫描根，格式 `scope=path,scope=path`。
- 退出码：`0` 成功；`1` 业务失败（索引缺失 / 损坏）；`2` 用法错误。错误写 stderr，前缀 `egindex:`；正常结果写 stdout。

## 命令去向

- 首次使用、`~/.egdev` 或索引缺失 → `egindex init`：建目录与默认配置并全量建索引；已存在时等价刷新。首行区分 `initialized` / `already initialized`。
- 新增 / 删除 / 改动 skill 后索引可能过期 → `egindex refresh`：按 hash 增量比对，stdout 恰好一行 `N skills, +a ~b -c`（新增 / 变更 / 消失）；`~/.egdev` 缺失时自动全量初始化。同时解析 `metadata.owner` 写入每个条目 `owner`（无则空串），旧条目缺 `owner` 字段即使 hash 未变也补齐（计入 `~`）；`config.json` 缺 `owner` 时写入默认值（user-scope 中出现最多的非空 owner），已有值不覆盖。构建 / 刷新时排除 eglink 下辖子 skill（硬编码映射 `eglink → easytier-mesh, adbd, mmcp, eginstall`，来源 eglink SKILL.md 职责），eglink 本身仍收录并带 `aliases` 显示别名。
- 按需求找候选 → `egindex query "<需求>" [--limit N]`：关键词粗筛（默认 12，`--limit 0` 不限），每行 `[own] name\tVERSION\tscope\tsummary[:120]`（非自有不带前缀）；无命中 `(no candidates)`。自有 skill 优先排前，同组内按关键词权重，不代表相关度，候选由执行 agent 通读索引自判。命中 adb / 无线调试 / 组网 / EasyTier / MT 管理器 / 装 APK 等 eglink 相关需求时只输出 eglink 一行，不出现其下辖子 skill。
- 通览环境内全部 skill → `egindex brief [--scope user|builtin|connector]`：按 scope 分组紧凑清单，组内自有 skill 优先并带 `[own] ` 前缀；eglink 下辖子 skill 不出现，只列 eglink。
- 核对索引规模与配置口径 → `egindex stat`：分 scope 计数（不含被隐藏的 eglink 子 skill）、`own: K (config.owner=...)`、`updated_at`、roots、config 摘要。

## 输出解读

- 索引条目字段：`name / path / scope / version / summary / domains / owner / hash`（eglink 额外带 `aliases` 显示别名）；`owner` 取 frontmatter `metadata.owner`，无则空串；`version` 缺省 `unknown`；需要完整信息直接读 `skills-index.json`。
- eglink 下辖子 skill（easytier-mesh / adbd / mmcp / eginstall）不在索引里、不出现在 query / brief / stat 中；想用其中任一项只对接 eglink。
- 自有 skill = `owner` 非空且 == `config.owner`（`config.owner` 为空时任一非空 `owner` 即算；`config.json` 缺失视同 `config.owner` 为空）；`config.owner` 是配置值（可手改），不是写死名单。
- 刷新摘要中 `~` 为内容变更（hash 不同）或补齐旧条目缺失的 `owner`，`-` 为已消失条目。

## 失败处理

- 索引缺失：query / brief / stat 退出 `1` 并 stderr 报缺失 → 先 `init` 或 `refresh`。
- `config.json` 缺失：query / brief / stat 仍正常执行（`config.owner` 视空，`stat` 配置项用 `-` 占位）；`refresh` 补建默认配置。
- 索引 / 配置 JSON 损坏（含结构无效）：退出 `1`，不自动改写损坏文件；保留备份后重建，或询问用户。
- 退出码 `2`：参数用法错误，按 `egindex -h` 修正。
- 扫描只收录各 skill 根目录下含 `SKILL.md` 的子目录，但排除 eglink 下辖子 skill（见职责）。

## 红线

- 只写 `~/.egdev/config.json` 与 `skills-index.json`，不写 `projects.json` 与项目内文件。
- 不做选型决定；query 只给候选，不按关键词机械判定 skill 归属。
- 写 JSON 走原子替换（同目录临时文件 + 替换），避免并行踩写。
- eglink 下辖子 skill 不单独进索引 / 不单列；涉及组网 / ADB / MT 管理器 / 装 APK 等一律归 eglink，query 命中相关需求只给 eglink 候选。
- 测试 / 演示必须用隔离 `EGDEV_HOME` 临时目录，不改真实数据。