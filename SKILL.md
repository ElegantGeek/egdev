---
name: egdev
description: "V5.2.1 · 通用项目开发调度（不限平台，纯调度：只按下辖 skill 清单依次调各自 CLI / 流程，不写业务代码、不抄下辖 skill 内容；固定下辖 11 个 = 8 个可勾选 egui / egm / egmc / egk / egw / egwc / egr / eglink（eglink 自己再派 easytier-mesh / adbd / mmcp / eginstall / mcp-link，egdev 不列）+ 固定项 3 个 egspec / egabout / eglc（每次执行，不参与勾选））：接开发 / 修改项目类请求时——egspec 继承检查（egspec show 拿 AGENTS.md 已启用清单）→ 每次必调 interaction_ask 弹窗只列 8 个可勾选 skill 由用户多选本轮要用的 `C`（旧项目已启用标「已启用」；选项 >4 分多轮全部列完）→ 按 `C` 内各 skill 最新版 SKILL.md 自身流程执行（多 skill / 可拆模块默认可并行子代理，主代理汇总集成校验）→ 固定项每次执行（egspec 落规范 / 登记 / validate；egabout 关于页引用清单；eglc 日志接入，各按最新 SKILL.md 流程走）→ 汇报。始终用各 skill 环境最新版，不写死版本号。触发词：开发项目、开发功能、写代码、改代码、改项目、改功能、加功能、新增功能、修 bug、修问题、重构项目、优化代码、迭代项目、升级改造、维护项目、继续做项目、接着做项目、开发规范、开发规格、egdev、开新项目、统一规范的 skill、引用这个 skill 开发、项目开发规范、选型，以及任何项目 / 功能 / 代码的开发、修改、维护请求。仅当要开发、修改、维护项目 / 功能 / 代码或首次建立项目开发规范时使用；不用于 skill 本身的创建 / 改造 / 审查（走 egs）、只读写 AGENTS.md 或登记（走 egspec）、只核对关于页（走 egabout）、封装 / 打包发布（走 egr）、直接执行业务 skill。"
metadata:
  version: "5.2.1"
  category: "workflow"
  tags: "egdev, devspec, workflow, project, scaffold, dispatch"
  owner: "ElegantGeek"
---

# egdev — 项目开发调度

纯调度：只决定先后、派给谁、如实报；不写业务代码、不抄下辖 skill 的内容与步骤；候选清单固定（不自判）。下辖 11 个 = 8 个可勾选（egui、egm、egmc、egk、egw、egwc、egr、eglink）+ 固定项 3 个（egspec、egabout、eglc，每次执行，不参与勾选；eglink 的 easytier-mesh / adbd / mmcp / eginstall / mcp-link 由 eglink 自己派，egdev 不列）。

## 键

- 下辖清单 = 8 个可勾选：egui（UI 组件 SDK 接入 / 使用）、egm（MCP 服务端 SDK 接入 / 配置）、egmc（MCP 客户端 SDK 对接）、egk（后台保活 SDK 对接）、egw（WebDAV 服务端 SDK 接入 / 使用）、egwc（WebDAV 客户端 SDK 接入 / 使用）、egr（发布流程 GitHub Release）、eglink（连接设备 / 装 APK / MCP 接入配置（子 skill 由它自己派））；固定项 3 个（每次执行，不参与勾选）：egspec（项目规范 `AGENTS.md` + `~/.egdev/projects.json` 登记）、egabout（关于页引用清单）、eglc（日志 SDK 接入 / 使用）
- `C` = 本轮 interaction_ask 弹窗勾选确认的可勾选 skill 集合（不含固定项 egspec / egabout / eglc）
- `CLI` = `egdev`（`~/.local/bin/egdev` → 同目录 `egdev.py`，零依赖 python3）：`egdev list`（列 11 个下辖 skill 的名称 / 版本 / 负责面 / 是否已安装 / CLI 是否可用，固定项 3 个（egspec / egabout / eglc）标 fixed）、`egdev list --json`、`egdev check`（缺任一 skill 或 CLI → 报缺 exit 1，齐全 → exit 0）；退出码 0 成功 / 1 缺失 / 2 用法错误
- `ASK` = interaction_ask 的硬限制（见下节）

## 流程

1. **继承检查**：`egdev check`（缺任何下辖 skill / CLI → 报缺并停）；调 `egspec show --project <项目目录>` 拿 `AGENTS.md` 已启用清单，用于第 2 步标「已启用」。`egspec` 失败 → 如实报，退化为直接读项目根 `AGENTS.md` 并在汇报注明。出口：已启用清单已得 → 第 2 步。
2. **询问**（每次必调，不得跳过）：`egdev list` 取 8 个可勾选下辖 skill 的名称 + 版本 + 负责面；调 interaction_ask 弹窗列出**全部 8 个可勾选 skill**（旧项目已启用的标「已启用」；固定项 egspec / egabout / eglc 不列），用户多选本轮要用的 `C`（守 `ASK`）；未回复不继续、不改 `AGENTS.md`。出口：`C` 已确定（可为空，固定项仍执行）→ 第 3 步。
3. **执行**：对 `C` 内每个 skill 读环境最新 `SKILL.md`，按其自身流程 / CLI 走（不抄内容）；固定项 `egabout`（关于页引用清单）、`eglc`（日志接入）每次固定执行（各按其最新 `SKILL.md` 流程走；`egspec` 继承检查在第 1 步、落规范在第 4 步）；多 skill / 可拆模块默认可并行子代理（每组只跑自己负责的 skill），主代理汇总并集成校验；未实测 / 未构建记「待验证 / 遗留」。出口：`C` 内各 skill 与固定项 egabout / eglc 按其流程完成 → 第 4 步。
4. **落规范**（固定）：按 egspec 最新流程落 `AGENTS.md`（已启用 skill 填 `C` + 固定项 egspec / egabout / eglc）、`egspec register --project <项目目录> --skills <本轮执行 skill：C + 固定项>`、`egspec validate --project <项目目录>`。出口：`validate PASS（全部必填块通过）` 且已登记 → 第 5 步；FAIL 按缺块补齐重验，仍 FAIL 如实报 → 仍进第 5 步。
5. **汇报**：`C` 与固定项及各自负责面、各 skill 结果、未选 / 未采用项、待验证 / 遗留。出口：完成。

## ASK（interaction_ask 硬限制）

- 一轮最多 4 题 × 每题 2–4 个选项；选项必须是实际答案（skill 名 + 一句负责面），不得是「上传图片」等操作，不用「其他，请填写」变相自由输入。
- 8 个可勾选 skill 全部列出：一次放不下（单题 >4 个选项）就分多轮 interaction_ask 弹完，直到 8 个全部列完；固定项 egspec / egabout / eglc 不进弹窗。
- 每次执行必调 interaction_ask（新项目 / 旧项目一样），不能跳过、不能只正文问；用户未回复不继续、不改 `AGENTS.md`。

## 红线

- 只调度不内联替代：按 `C` 内每个 skill 自身最新版流程 / CLI 执行；缺失（`egdev check` exit 1）→ 报缺并停，不手写替代。
- 每次执行必调 interaction_ask，跳过或只正文问即违规；用户未回复不继续、不改 `AGENTS.md`。
- 下辖清单固定这 11 个（8 可勾选 + 3 固定 egspec / egabout / eglc）；eglink 下子 skill（easytier-mesh / adbd / mmcp / eginstall / mcp-link）不列、走 eglink；不自判候选清单。
- 始终用各 skill 环境最新版，不写死版本号。
- 不写业务代码；项目数据由各自 CLI 写入（egspec 写 `AGENTS.md` 与 `~/.egdev/projects.json`），egdev 自身不写项目数据。
