# egspec

项目开发规范文件 `AGENTS.md` 与 `~/.egdev/projects.json` 管理 skill（当前版本 V1.1.2）：继承检查 `show`、登记 `register`、模板六块校验 `validate` 三个零依赖 python3 子命令；是 egdev 调度链中「继承检查」与「落规范」的执行方。

## 定位

- **做**：读项目根 `AGENTS.md`（F）与 `~/.egdev/projects.json`（P），判继承分支（F 在 / P 在 F 缺 / 都无）；按六块模板新建或增量更新 F；登记项目与已启用 skill 到 P；按六块模板校验 F。
- **不做**：候选 skill 选型（归 egdev）；关于页引用清单核对（归 egabout）；不替 agent 判断约定内容、版本口径与勾选。

## CLI（`~/.local/bin/egspec`）

零依赖（仅 python3 标准库）；退出码 `0` 成功 / `1` 业务失败 / `2` 用法错误；错误写 stderr，前缀 `egspec:`。

| 命令 | 行为 | stdout |
|---|---|---|
| `egspec show [--project DIR]` | 读 F 是否存在、P 是否登记、已启用 skill（F 解析优先，登记列表另列） | `project:` / `agents_md: exists\|missing` / `registered: yes\|no` / `skills:` / `registered_skills:` / `updated_at:` |
| `egspec register --project DIR --skills a,b` | 写 / 更新 P 本项目条目（`agents_md` + skills 去重保序 + `updated_at` 本地时区 ISO）；P 缺失则建 `schema_version=1` | `registered: <abs> (N skills)` |
| `egspec validate [--project DIR]` | 按六块判定 F：① 项目信息 ② 已启用 skill 表 ③ 约定 ④ 偏差审计 ⑤ 待验证·遗留 ⑥ 引用清单 | `validate: PASS (6/6)` 或 `validate: FAIL missing: <块名,...>` |

`--project DIR` 默认 cwd 的 realpath；环境变量 `EGDEV_HOME` 覆盖默认 `~/.egdev`。

## 安装

1. `SKILL.md` 与 `egspec.py` 放 `.user_skills/egspec/`（同目录）；`~/.local/bin/egspec` 放指向 `egspec.py` 的符号链接（或可执行副本）。
2. 首次 `egspec register` 自动创建 `~/.egdev/projects.json`（`schema_version=1`）。
3. 测试 / 演示用隔离 `EGDEV_HOME` 临时目录，不改真实 `~/.egdev`。

## AGENTS.md 六块

1. 项目信息（`- 项目：`）
2. 已启用 skill 表（含「已启用 skill」的行 + 紧随的表格有数据行）
3. 约定（含版本口径、构建命令等；可写可选行 `开发文档：<D 路径>`，不参与六块判定）
4. 偏差审计
5. 待验证·遗留
6. 引用清单（关于页展示）

## 数据所有权

`~/.egdev/projects.json` 归 egspec 独占写（`show` / `validate` 只读 F）；只写 `P` 与 `F`。写入一律原子替换（同目录临时文件 + `os.replace`）。

## 目录结构

```
.
├── SKILL.md                  # egspec skill 本体（V1.1.2）
├── egspec.py                 # 零依赖 python3 CLI 源码
├── README.md                 # 本说明
├── docs/
│   └── egspec-开发文档.md     # 设计、CLI 契约、六块判定、实测记录、版本历史
└── .gitignore
```

## 文档

- [docs/egspec-开发文档.md](docs/egspec-开发文档.md)：定位与职责边界、数据所有权与 P schema、CLI 契约、六块判定、失败与退出码、实测记录、版本历史、EGS 审查记录。

## 版本

- **V1.1.2**（当前，2026-12-29）：移除索引子项目依赖——description 去掉刷索引 / 索引子项目字样，改「不用于选型（走 egdev）」；红线改「只写 P 与 F」；文档清理相关引用。
- V1.1.1：F 模板「约定」块新增可选行 `开发文档：<D 路径>`（不参与六块判定，validate 仍 `PASS (6/6)`）；description 同步。
- V1.1.0：EGS 审查修补——「已启用 skill」表解析只认紧邻表（不再跨到后续其它表误读）、支持转义竖线 `\|`、P 项目条目非对象按损坏报错（exit 1）；SKILL.md 去重（删「何时用哪个命令」、合并重复、`CLI` 键改实际引用、三步补「出口」）。
- V1.0.0（2026-12-28）：首版——`show` / `register` / `validate` 三命令；P 原子写与 `EGDEV_HOME` 隔离；六块模板校验；与既有 P / F 结构兼容。