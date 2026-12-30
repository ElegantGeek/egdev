# egdev

通用项目开发调度 skill（当前版本 V5.2.1，纯调度）：**固定下辖 11 个 skill = 8 个可勾选（egui / egm / egmc / egk / egw / egwc / egr / eglink）+ 3 个固定项（egspec / egabout / eglc，每次执行、不参与勾选）**。egdev 只定先后、派活、如实报；不写业务代码、不抄下辖 skill 内容、不自判候选清单。eglink 的 easytier-mesh / adbd / mmcp / eginstall / mcp-link 由 eglink 自己派，egdev 不列。

## 定位与下辖清单

- **可勾选（8）**：`egui`（UI 组件 SDK 接入 / 使用）、`egm`（MCP 服务端 SDK 接入 / 配置，CLI `egmctl`）、`egmc`（MCP 客户端 SDK 对接，CLI `egmc`）、`egk`（后台保活 SDK 对接）、`egw`（WebDAV 服务端 SDK 接入 / 使用）、`egwc`（WebDAV 客户端 SDK 接入 / 使用，CLI `egwc`）、`egr`（发布流程 GitHub Release，CLI `egr`）、`eglink`（连接设备 / 装 APK / MCP 接入配置，其子 skill easytier-mesh / adbd / mmcp / eginstall / mcp-link 由它自己派）。
- **固定项（3）**：`egspec`（项目规范 `AGENTS.md` + `~/.egdev/projects.json` 登记，CLI `egspec`；第 1 步继承检查 + 第 4 步落规范 / 登记 / validate）、`egabout`（关于页引用清单，CLI `egabout`；第 3 步固定执行）、`eglc`（日志 SDK 接入 / 使用；第 3 步固定执行）——每次执行、不参与勾选、不进弹窗。
- 始终用各 skill 环境最新版，不写死版本号。

## CLI（`~/.local/bin/egdev` → 同目录 `egdev.py`，零依赖 python3）

| 命令 | 行为 | 退出码 |
|---|---|---|
| `egdev list` | 列 11 个下辖 skill：`kind`（selectable / fixed）`name` `version` `installed` `cli`（`cmd:ok|missing` 或 `-`）`role` | 0 |
| `egdev list --json` | 同上的 JSON 数组（`name / version / role / kind / installed / cli`） | 0 |
| `egdev check` | 检查 11 个下辖 skill 是否已安装、声明的 CLI 是否可用；缺失报缺 | 0 齐全 / 1 缺失 / 2 用法错误 |

## 核心流程（5 步纯调度）

1. **继承检查**：`egdev check`；调 `egspec show --project <目录>` 拿 `AGENTS.md` 已启用清单，用于第 2 步标「已启用」；`egspec` 失败退化读项目根 `AGENTS.md` 并在汇报注明。
2. **询问（每次必调，不得跳过）**：`egdev list` 取 8 个可勾选 skill 的名称 / 版本 / 负责面；`interaction_ask` 弹窗列出**全部 8 个可勾选 skill**（已启用标「已启用」；固定项 egspec / egabout / eglc 不列），用户多选本轮要用的 `C`；选项 >4 分多轮全部列完（1–4 题 × 每题 2–4 选项）；不能跳过、不能只正文问；未回复不继续、不改 `AGENTS.md`；`C` 可为空（固定项仍执行）。
3. **执行**：对 `C` 内每个 skill 读环境最新 `SKILL.md`，按其自身流程 / CLI 走；固定项 egabout（关于页引用清单）、eglc（日志接入）每次固定执行（按各自最新 SKILL.md 流程）；多 skill / 可拆模块默认可并行子代理，主代理汇总集成校验；未实测 / 未构建记「待验证 / 遗留」。
4. **落规范（固定）**：按 egspec 最新流程落 `AGENTS.md`（已启用 skill 填 `C` + 固定项 egspec / egabout / eglc）、`egspec register --project <项目目录> --skills <C + 固定项>`、`egspec validate --project <项目目录>`；出口 `validate PASS（全部必填块通过）` 且已登记；FAIL 补块重验，仍 FAIL 如实报。
5. **汇报**：`C` 与固定项及各自负责面、各 skill 结果、未选 / 未采用项、待验证 / 遗留。

## 安装

1. `SKILL.md` + `egdev.py` 放 `.user_skills/egdev/`；`~/.local/bin/egdev` 指向 `egdev.py`（符号链接或可执行副本）。
2. 复用各下辖 skill 自带 CLI（即 `egdev.py` 声明的 CLI 清单）：`egspec`（show / register / validate）、`egabout`（scan / check / list）、`egr`（发布流程 CLI）、`egmc`、`egwc`、`egmctl`。

## 使用

- 每次执行 egdev 都必须调用 `interaction_ask` 弹窗确认本轮参与的 skill（跳过或只正文问即违规）。
- 触发范围（带语境）：开发项目、开发功能、写代码、改代码、改项目、改功能、加功能、新增功能、修 bug、修问题、重构项目、优化代码、迭代项目、升级改造、维护项目、继续做项目、接着做项目，以及任何项目 / 功能 / 代码的开发、修改、维护请求；skill 本身的创建 / 改造 / 审查走 egs。

## 目录结构

```
.
├── SKILL.md                  # egdev skill 本体（V5.2.1，纯调度）
├── egdev.py                  # 零依赖 python3 CLI（list / check）
├── README.md                 # 本说明
├── docs/
│   ├── egdev-开发文档.md      # V5.2.1 架构、5 步调度、下辖清单、CLI 契约、版本历史
│   └── egdev-修复文档.md      # 复盘问题与修复记录（含 V5.2.1 记录）
├── egspec/                   # 固定子项目 egspec（V1.1.2）
│   ├── SKILL.md
│   ├── egspec.py
│   ├── README.md
│   └── docs/egspec-开发文档.md
└── .gitignore
```

运行时全局数据目录：`~/.egdev/projects.json`（egspec 所有）。

## 版本

- **V5.2.1**（当前，2026-12-30）：**旧表述修补 + egm CLI 声明（patch）**——SKILL.md 键 `C` 不含固定项补齐 egspec / egabout / eglc；键 `CLI` 改固定项 3 个标 fixed；`egdev.py` `list` help 改「列出 8 个可勾选 + 3 固定项的名称 / 版本 / 负责面 / 安装状态」；egm cli 由 none 改 `egmctl`（`egdev list` 显示 `egmctl:ok`）；开发文档标题 / 版本行 / §1 表同步，README 目录注释更新、安装节补齐 CLI 清单（`egspec`、`egabout`、`egr`、`egmc`、`egwc`、`egmctl`）；`egdev check` 仍 `OK (8 selectable + 3 fixed)`。
- V5.2.0（2026-12-30）：**固定项扩为 3 个 + 新增 egwc（minor）**——下辖 11 个 = 8 可勾选（egui / egm / egmc / egk / egw / egwc / egr / eglink）+ 3 固定项（egspec / egabout / eglc，每次执行、不参与勾选、不进弹窗）；egabout、eglc 改为 fixed（同 egspec）；新增 `egwc`（WebDAV 客户端 SDK 接入 / 使用，CLI `egwc`，已安装到 `.user_skills/egwc/`）；`egdev check` 输出 `OK (8 selectable + 3 fixed)`；description / 职责段 / 键 / 流程 / ASK / 红线同步。
- V5.1.0（2026-12-30）：**下辖清单扩容（minor）**——新增可勾选 skill `egmc`（MCP 客户端 SDK 对接，CLI `egmc`）与 `egw`（WebDAV 服务端 SDK 接入 / 使用），下辖 8 → 10 个 = 9 个可勾选（egui / eglc / egm / egmc / egk / egw / egr / egabout / eglink）+ 固定项 egspec；`egdev.py` 增两条、`egdev check` 数量动态计算；description / 职责段 / 键 / ASK / 红线同步为 9 可勾选 / 10 下辖（eglink 子 skill 仍不列）。
- V5.0.2（2026-12-29）：同步 eglink V3.6.2——eglink 下辖子 skill 增补 `mcp-link`（共 easytier-mesh / adbd / mmcp / eginstall / mcp-link，由 eglink 自己派，egdev 不列）；eglink 负责面改「连接设备 / 装 APK / MCP 接入配置（子 skill 由它自己派）」；SKILL / egdev.py / README / docs 同步。
- V5.0.1（2026-12-29）：EGS 审查修补——第 4 步落规范写明 `AGENTS.md` 已启用 skill 填 `C`、`egspec register --project <项目目录> --skills <C>`、`egspec validate --project <项目目录>`（补全 CLI 参数，消除歧义）；同步 egspec 文档步骤引用。
- V5.0.0（2026-12-29）：**大改回纯调度 + 固定下辖清单（major）**——下辖 8 个 skill = 7 个可勾选（egui / eglc / egm / egk / egr / egabout / eglink）+ 固定项 egspec（每次执行、不参与勾选）；流程 5 步：egspec 继承检查 → 每次必调 interaction_ask 弹窗列全部 7 个可勾选 skill 多选确认 `C` → 按 `C` 内各 skill 最新版自身流程执行（默认可并行子代理）→ 固定走 egspec 落规范 / 登记 / validate → 汇报；新增 `egdev.py` CLI（`egdev list` / `list --json` / `egdev check`）；红线含只调度不内联替代、每次必调 interaction_ask、下辖清单固定这 8 个（eglink 子 skill 不列）、最新版、不写业务代码。
- V4.0.0（2026-12-29）：移除索引子项目（major）——删掉旧索引 skill / CLI / 数据；流程 8 步；候选来源改环境 skill 清单；键删 `I`；数据只写 `~/.egdev/projects.json`、`AGENTS.md` 与 `D`。
- V3.5.0：纯 review 问题全改——ASK 容量（多轮列全候选）、流程 9 步（偏差审计前移）、红线 5 明确数据边界、触发词改带语境、去重、无增量候选固定为已启用清单确认；`validate PASS（全部必填块通过）`；F 约定写 `开发文档：<D 路径>`。
- V3.4.1：明确子项目边界（当时两个）。
- V3.4.0：继承已启用 skill 也上弹窗。
- V3.3.1 / V3.3.0：每次必调 `interaction_ask`（删跳过分支、补确认题去向）。
- V3.2.1 / V3.2.0 / V3.1.0 / V3.0.0 / V2.x / V1.x：历史见 `docs/egdev-修复文档.md` 与版本历史。
