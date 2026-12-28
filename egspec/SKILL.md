---
name: egspec
description: "V1.1.1 · 项目开发规范文件 AGENTS.md（F）与 ~/.egdev/projects.json（P）管理：继承检查 show（读 F 与登记状态、判继承分支）、按六块模板落规范 / 增量读写 F（约定可写可选 `开发文档：<D 路径>`）、登记项目与已启用 skill register、模板六块校验 validate。触发词：AGENTS.md、项目规范文件、项目登记、项目已启用 skill、校验 AGENTS.md、项目继承检查、devspec、egspec。仅当要读写 / 校验项目 AGENTS.md 或维护 projects.json 项目登记时使用；不用于选型 / 刷索引（走 egindex / egdev）、不用于关于页引用清单核对（走 egabout）、不替 agent 判断约定内容与选型勾选。"
metadata:
  version: "1.1.1"
  category: "workflow"
  tags: "devspec, agents-md, project, workflow, audit"
  owner: "ElegantGeek"
---

# egspec — AGENTS.md 与 projects.json 管理

## 键

- `F` = 项目根 `AGENTS.md`：存在先读全文再增量改（不覆盖既有规则）；缺失按 F 模板新建。
- `P` = `~/.egdev/projects.json`（本 skill 独占写）：`{schema_version, projects:{<abs 项目目录>:{agents_md, skills, updated_at}}}`。
- `CLI` = `egspec`（`~/.local/bin/egspec` → 同目录 `egspec.py`）：`--project DIR`（默认 cwd 的 realpath）；`EGDEV_HOME` 覆盖默认 `~/.egdev`；退出码 0 成功 / 1 业务失败 / 2 用法错误。

## 流程

1. **继承检查**：开局 `CLI show --project <dir>`，出口按输出分支：
   - `agents_md: exists` → 继承：读 F「已启用 skill」表并入执行集；`registered_skills` 另列对照。
   - `agents_md: missing` 且 `registered: yes` → 按 P 登记的 skills 补写 F，登记 skill 并入执行集。
   - 皆 `no` → 无继承，交上层选型。
   - 退出 1（P 损坏）→ 退化为人工读 F，并在汇报注明。
2. **落规范**：按 F 规则写 / 增量改 F（各块内容由 agent 按项目实情填，本 skill 只给块结构）→ `CLI register --project <dir> --skills <逗号分隔>`（更新 / 新增本项目条目，去重保序，`updated_at` 本地时区 ISO）→ `CLI validate --project <dir>`。出口：`validate: PASS (6/6)`。
3. **校验不过**：`FAIL missing: <块名,...>` → 按缺块补写 F 再验；仍不过或 F 缺失（`FAIL missing: AGENTS.md`）→ 如实报遗留，不伪造 PASS（不阻断已完成开发，汇报注明）。`register` 写 P 失败 → 报错因与尝试路径，不伪造成功。出口：复验 PASS 或如实报遗留。

## F 模板（六块）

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

六块对应：① 项目信息（`- 项目：`）；② 已启用 skill 表（含「已启用 skill」的行 + 紧随的表格有数据行）；③ 约定；④ 偏差审计；⑤ 待验证·遗留；⑥ 引用清单。

## 红线

- 只写 P 与 F；不写 `config.json` / `skills-index.json`（归 egindex）。
- 不替 agent 判断约定内容、选型与勾选（版本口径、构建命令、禁区等值由 agent 填）。
- P 只动本项目条目，其它条目与 `schema_version` 原样保留。