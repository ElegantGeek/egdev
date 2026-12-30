# egdev V5.2.1 开发文档（纯调度 + 固定下辖清单）

- 版本：V5.2.1（纯调度；固定下辖 11 个 = 8 个可勾选 + 3 个固定项 egspec / egabout / eglc，固定项每次执行、不参与勾选、不进弹窗；每次执行必调 interaction_ask 列全部 8 个可勾选 skill；流程 5 步）
- 日期：2026-12-30（V5.2.0 固定项扩为 egabout / eglc + 新增 egwc；V5.2.1 旧表述修补 + egm CLI 声明 egmctl）
- 技能文件：`.user_skills/egdev/SKILL.md`
- 程序化配套：`.user_skills/egdev/egdev.py`（零依赖 python3；`~/.local/bin/egdev` 符号链接）
- 全局数据目录：`~/.egdev/projects.json`（归 egspec）
- 固定子项目：`egspec` V1.1.2（本仓库 `egspec/` 子目录）；其余下辖 skill 为固定下辖清单成员

## 1. 定位

egdev 是**通用项目开发调度**（不限平台）：像 eglink 一样的纯调度——只决定先后、派给谁、如实报；**不写业务代码、不抄下辖 skill 内容、不自判候选清单**。下辖清单固定 11 个（8 可勾选 + 3 固定 egspec / egabout / eglc）：

| kind | skill | 负责面 | CLI |
|---|---|---|---|
| selectable | `egui` | UI 组件 SDK 接入 / 使用 | 无（流程型，读最新 `SKILL.md`） |
| selectable | `egm` | MCP 服务端 SDK 接入 / 配置 | `egmctl` |
| selectable | `egmc` | MCP 客户端 SDK 对接 | `egmc` |
| selectable | `egk` | 后台保活 SDK 对接 | 无 |
| selectable | `egw` | WebDAV 服务端 SDK 接入 / 使用 | 无 |
| selectable | `egwc` | WebDAV 客户端 SDK 接入 / 使用 | `egwc` |
| selectable | `egr` | 发布流程 GitHub Release | `egr` |
| selectable | `eglink` | 连接设备 / 装 APK / MCP 接入配置（其下 easytier-mesh / adbd / mmcp / eginstall / mcp-link 由 eglink 自己派，egdev 不列） | 无（读最新 `SKILL.md`） |
| fixed | `egspec` | 项目规范 `AGENTS.md` + `~/.egdev/projects.json` 登记 | `egspec`（show / register / validate） |
| fixed | `egabout` | 关于页引用清单 | `egabout`（scan / check / list） |
| fixed | `eglc` | 日志 SDK 接入 / 使用 | 无 |

- 固定项 3 个（`egspec`、`egabout`、`eglc`）：每次执行、不参与勾选、不进弹窗选项。`egspec` 第 1 步继承检查 + 第 4 步落规范 / 登记 / validate；`egabout`（关于页引用清单）与 `eglc`（日志接入）第 3 步固定执行，各按其最新 `SKILL.md` 流程走。
- 始终用各 skill 环境最新版，不写死版本号（版本由 `egdev list` 实时读环境 `SKILL.md` frontmatter）。

## 2. CLI 契约（`~/.local/bin/egdev` → `egdev.py`，零依赖 python3）

| 命令 | 行为 | 退出码 |
|---|---|---|
| `egdev list` | 列 11 个下辖 skill（TSV：`kind name version installed cli role`；`kind` = selectable / fixed；`cli` = `cmd:ok` / `cmd:missing` / `-`） | 0 |
| `egdev list --json` | 同上的 JSON 数组（`name / version / role / kind / installed / cli`） | 0 |
| `egdev check` | 检查 11 个下辖 skill 已安装 + 声明的 CLI 可用；缺失逐条 stderr 报缺；齐 → `egdev check: OK (8 selectable + 3 fixed)`（数量按 `SKILLS` 动态算） | 0 齐全 / 1 缺失 / 2 用法错误 |

- 环境变量 `EGDEV_SKILL_ROOTS`（`os.pathsep` 分隔）可覆盖 skill 根搜索路径；默认查 `~/.doubao/agent_mode/workspace/.user_skills`、`~/.doubao/agent_mode/workspace/.skills`、`~/.claude/skills`、`~/.codex/skills`。
- 版本解析：`SKILL.md` frontmatter `metadata.version` → 回退 `description` 的 `V<版本> ·`。
- 实测（2026-12-30，V5.2.1）：`egdev list` 输出 11 行（8 selectable：egui / egm / egmc / egk / egw / egwc / egr / eglink + 3 fixed：egspec / egabout / eglc），egm 行 CLI 列 `egmctl:ok`，版本实时读取；`egdev check` → `OK (8 selectable + 3 fixed)` exit 0；`--json` 正常。

## 3. 流程（5 步）

1. **继承检查**：`egdev check`（缺任何下辖 skill / CLI → 报缺并停）；调 `egspec show --project <项目目录>` 拿 `AGENTS.md` 已启用清单，用于第 2 步标「已启用」；`egspec` 失败 → 退化读项目根 `AGENTS.md` 并在汇报注明。出口：已启用清单已得 → 第 2 步。
2. **询问**（每次必调，不得跳过）：`egdev list` 取 8 个可勾选 skill 的名称 + 版本 + 负责面；`interaction_ask` 弹窗列出**全部 8 个可勾选 skill**（旧项目已启用标「已启用」；固定项 egspec / egabout / eglc 不列），用户多选本轮要用的 `C`；守 `ASK`；未回复不继续、不改 `AGENTS.md`。出口：`C` 已确定（可为空，固定项仍执行）→ 第 3 步。
3. **执行**：对 `C` 内每个 skill 读环境最新 `SKILL.md`，按其自身流程 / CLI 走（不抄内容）；固定项 `egabout`（关于页引用清单）、`eglc`（日志接入）每次固定执行（各按其最新 `SKILL.md` 流程走；`egspec` 继承检查在第 1 步、落规范在第 4 步）；多 skill / 可拆模块默认可并行子代理（每组只跑自己负责的 skill），主代理汇总并集成校验；未实测 / 未构建记「待验证 / 遗留」。出口：`C` 内各 skill 与固定项 egabout / eglc 按其流程完成 → 第 4 步。
4. **落规范（固定）**：按 egspec 最新流程落 `AGENTS.md`（已启用 skill 填 `C` + 固定项 egspec / egabout / eglc）、`egspec register --project <项目目录> --skills <本轮执行 skill：C + 固定项>`、`egspec validate --project <项目目录>`。出口：`validate PASS（全部必填块通过）` 且已登记 → 第 5 步；FAIL 按缺块补齐重验，仍 FAIL 如实报 → 仍进第 5 步。
5. **汇报**：`C` 与固定项及各自负责面、各 skill 结果、未选 / 未采用项、待验证 / 遗留。出口：完成。

### 3.1 失败去向

| 失败点 | 去向 |
|---|---|
| `egdev check` 缺失 | 报缺并停，不手写替代 |
| `egspec show` 失败 | 如实报 → 退化读项目根 `AGENTS.md` 并在汇报注明 |
| 用户未回复 `interaction_ask` | 不继续、不改 `AGENTS.md` |
| `C` 内某 skill 执行失败 | 如实记「待验证 / 遗留」，不伪造结果 → 继续 |
| `egspec validate` FAIL | 补缺块重验；仍 FAIL 如实报 → 仍进汇报 |

## 4. 键与 `ASK`

- 键：`下辖清单`（8 可勾选 + 3 固定 egspec / egabout / eglc）、`C`（弹窗勾选确认的可勾选 skill 集合，不含固定项）、`CLI`（`egdev` 三命令与退出码）、`ASK`（见下）。
- `ASK`：
  - 一轮最多 4 题 × 每题 2–4 个选项；选项必须是实际答案（skill 名 + 一句负责面），不得操作类选项 / 自由输入。
  - 8 个可勾选 skill 全部列出：一次放不下（单题 >4 选项）分多轮 `interaction_ask` 弹完，直到 8 个全部列完；固定项 egspec / egabout / eglc 不进弹窗。
  - 每次执行必调 `interaction_ask`（新项目 / 旧项目一样），不能跳过、不能只正文问；用户未回复不继续、不改 `AGENTS.md`。

## 5. 红线

1. 只调度不内联替代：按 `C` 内每个 skill 自身最新版流程 / CLI 执行；缺失（`egdev check` exit 1）→ 报缺并停，不手写替代。
2. 每次执行必调 `interaction_ask`，跳过或只正文问即违规；用户未回复不继续、不改 `AGENTS.md`。
3. 下辖清单固定这 11 个（8 可勾选 + 3 固定 egspec / egabout / eglc）；eglink 下子 skill（easytier-mesh / adbd / mmcp / eginstall / mcp-link）不列、走 eglink；不自判候选清单。
4. 始终用各 skill 环境最新版，不写死版本号。
5. 不写业务代码；项目数据由各自 CLI 写入（egspec 写 `AGENTS.md` 与 `~/.egdev/projects.json`），egdev 自身不写项目数据。

## 6. `AGENTS.md` 模板（egspec 维护）

见 `egspec/SKILL.md` 与 `egspec/docs/egspec-开发文档.md`（六块模板 + 可选 `开发文档：<D 路径>` 行；egdev 不维护模板正文）。

## 7. 版本历史

| 版本 | 日期 | 变更 |
|---|---|---|
| V3.0.0–V4.0.0 | 2026-12-28/29 | 拆分纯调度 → 选型开放 → 立开发文档 → 触发词扩展 → 每次必调 interaction_ask → 继承 skill 上弹窗 → 子项目边界 → 纯 review 问题全改 → 移除索引子项目（详见 `docs/egdev-修复文档.md` 与 git 历史） |
| V5.2.1 | 2026-12-30 | **旧表述修补 + egm CLI 声明（patch）**：SKILL.md 键 `C` 的不含固定项补齐为「egspec / egabout / eglc」；键 `CLI` 改「固定项 3 个（egspec / egabout / eglc）标 fixed」；`egdev.py` `list` 子命令 help 改「列出 8 个可勾选 + 3 固定项的名称 / 版本 / 负责面 / 安装状态」，egm 的 cli 由 `None` 改为 `egmctl`（`egdev list` 显示 `egmctl:ok`）；开发文档标题 / 版本行改到 V5.2.1、§1 表 egm CLI 填 `egmctl`；README 目录注释更新、安装节补齐 CLI 清单（egspec / egabout / egr / egmc / egwc / egmctl） |
| V5.2.0 | 2026-12-30 | **固定项扩为 3 个 + 新增 egwc（minor）**：egabout、eglc 改为 fixed（同 egspec：每次执行、不参与勾选、不进弹窗）；新增 selectable `egwc`（WebDAV 客户端 SDK 接入 / 使用，CLI `egwc`，已安装 `.user_skills/egwc/SKILL.md`）；下辖 11 = 8 可勾选（egui / egm / egmc / egk / egw / egwc / egr / eglink）+ 3 固定（egspec / egabout / eglc）；流程固定项位置写明（egspec 继承检查 + 落规范；egabout / eglc 第 3 步固定执行）；`egdev.py` 调整并动态计数 `OK (8 selectable + 3 fixed)` |
| V5.1.0 | 2026-12-30 | **下辖清单扩容（minor）**：新增可勾选 `egmc`（MCP 客户端 SDK 对接，CLI `egmc`）、`egw`（WebDAV 服务端 SDK 接入 / 使用）；下辖 8 → 10 个 = 9 可勾选 + 固定 egspec；`egdev.py` 增 SKILLS 条目与动态计数；description / 职责段 / 键 / 流程 / ASK / 红线同步 9/10 |
| V5.0.2 | 2026-12-29 | **同步 eglink V3.6.2（patch）**：eglink 下辖子 skill 增补 `mcp-link`（easytier-mesh / adbd / mmcp / eginstall / mcp-link，均由 eglink 自己派，egdev 不列）；eglink 负责面改「连接设备 / 装 APK / MCP 接入配置（子 skill 由它自己派）」；description / 职责段 / 键 / 红线 / README 同步 |
| V5.0.1 | 2026-12-29 | **EGS 审查修补（patch）**：第 4 步落规范写明 `AGENTS.md` 已启用 skill 填 `C` 与 `egspec register` / `egspec validate` 的 `--project <项目目录> --skills <C>` 参数，消除执行歧义；同步 egspec 开发文档中「第 7 步落规范」→「第 4 步固定落规范」 |
| V5.0.0 | 2026-12-29 | **大改回纯调度 + 固定下辖清单（major）**：① 下辖 8 个 = 7 可勾选（egui / eglc / egm / egk / egr / egabout / eglink）+ 固定项 egspec（每次执行，不参与勾选）；eglink 子 skill 不列；② 流程 5 步（egspec 继承检查 → 必调 interaction_ask 列全部 7 个可勾选 skill 得多选 `C` → 按 `C` 内各 skill 最新版自身流程执行 / 默认可并行子代理 / 集成校验 → 固定走 egspec 落规范 / 登记 / validate → 汇报）；③ 新增 `egdev.py` CLI：`egdev list`、`egdev list --json`、`egdev check`；④ description / 键 / ASK / 红线全部按纯调度重写（删 `I` / `F` / `D` / 偏差审计等上一版残留）；⑤ 始终用环境最新版，不写死版本号 |

## 8. 审查与验证（V5.0.0，2026-12-29）

- `egs-lint` 0.4.4（spec EGS 4.1.3）：egdev V5.0.0 PASS（H1–H7，H4 程序化配套 1 项 `egdev.py`；description 821 字；5 步均含出口；6063 B；sha256 `4671fb3b8d98`）。
- 版本判定：重写为纯调度 + 固定下辖清单 + 新增 CLI → major（5.0.0）。
- 完整 EGS 审查（DUTY / FM / 三律 / 键 / 自检 / 红线 / 触发判定）：通过。
- CLI 实测：`egdev list` 8 行（7 selectable + 1 fixed）；`egdev list --json` 合法 JSON；`egdev check` exit 0 `OK (7 selectable + 1 fixed)`。

## 9. V5.0.1 审查与验证（2026-12-29）

- `egs-lint` 0.4.4（spec EGS 4.1.3）：egdev V5.0.1 PASS（H1–H7；description 821 字；5 步均含出口；H4 程序化配套 1 项 `egdev.py`）。
- 完整 EGS 审查（DUTY / FM / 三律 / 键 / 自检 / 红线 / 触发判定）：通过；唯一发现为落规范步缺 `register` 参数与 `AGENTS.md` 已启用 skill 来源，已修补；另同步 egspec 文档步骤编号引用。
- 版本判定：补全既有流程的 CLI 参数与来源，无新能力 → patch（5.0.1）。
- CLI 复测：`egdev list` 8 行（7 selectable + 1 fixed）；`egdev check` exit 0 `OK (7 selectable + 1 fixed)`；`egdev list --json` 合法。

## 10. V5.0.2 审查与验证（2026-12-29）

- 改动：对齐 eglink V3.6.2 下辖第五个 skill `mcp-link`（MCP 接入 / 配置 / 客户端配置 / 端口校验与端口档案）——egdev 的 description / 职责段 / 键 / 红线中 eglink 子 skill 清单补 `mcp-link`，eglink 负责面更新为「连接设备 / 装 APK / MCP 接入配置（子 skill 由它自己派）」，同步 `egdev.py` 与 README；eglink 本体未改。
- `egs-lint` 0.4.4（spec EGS 4.1.3）：egdev V5.0.2 PASS（H1–H7；5 步均含出口；H4 程序化配套 1 项 `egdev.py`）。
- 版本判定：对接描述同步，无行为变化 → patch（5.0.2）。
- CLI：`egdev list` 的 eglink role 已更新；`egdev check` 仍 `OK (7 selectable + 1 fixed)` exit 0。

## 11. V5.1.0 审查与验证（2026-12-30）

- 改动：下辖清单 7 可勾选 → 9 可勾选（新增 egmc、egw），总计 10（9 + 1 fixed）；egdev.py SKILLS 增 `egmc`（CLI egmc）与 `egw`（无 CLI）；`check` 输出数量动态计算；SKILL.md description / 职责段 / 键 / 流程 / ASK / 红线与 README / 开发文档 / 修复文档同步。
- `egs-lint` 0.4.4（spec EGS 4.1.3）：egdev V5.1.0 PASS（H1–H7；H4 程序化配套 `egdev.py` 1 项；5 步均含出口）。
- 版本判定：新增下辖 skill（能力扩容）→ minor（5.1.0）。
- CLI 实测：`egdev list` 10 行；`egdev check` → `OK (9 selectable + 1 fixed)` exit 0；`egdev list --json` 正常。

## 12. V5.2.0 审查与验证（2026-12-30）

- 改动：固定项由 1 个扩为 3 个（egspec、egabout、eglc）；新增可勾选 egwc（WebDAV 客户端 SDK 接入 / 使用，CLI egwc）并安装 `.user_skills/egwc/SKILL.md`（与 `/home/user/EGWC/skills/egwc/SKILL.md` 逐字节一致）；下辖 11 = 8 可勾选 + 3 固定；`egdev.py` 调整 SKILLS、`check` 动态 `OK (8 selectable + 3 fixed)`。
- `egs-lint` 0.4.4（spec EGS 4.1.3）：egdev V5.2.0 PASS（H1–H7；H4 程序化配套 `egdev.py` 1 项；description 905 字；5 步均含出口）。
- 版本判定：固定项结构变化 + 新增下辖 skill → minor（5.2.0）。
- CLI 实测：`egdev list` 11 行；`egdev check` → `OK (8 selectable + 3 fixed)` exit 0。

## 13. V5.2.1 审查与验证（2026-12-30）

- 改动（6 处旧表述 + egm CLI 声明）：① SKILL.md 键 `C` 补「不含固定项 egspec / egabout / eglc」；② SKILL.md 键 `CLI` 改「固定项 3 个（egspec / egabout / eglc）标 fixed」；③ `egdev.py` `list` help 改「列出 8 个可勾选 + 3 固定项的名称 / 版本 / 负责面 / 安装状态」，egm cli 改 `egmctl`；④ 开发文档标题与版本行改到 V5.2.1 正确表述、§1 表 egm CLI 填 `egmctl`；⑤ README 目录注释由 V5.0.0 改为 V5.2.1；⑥ README 安装节第 2 条补齐 egdev.py 声明的 CLI 清单（`egspec`、`egabout`、`egr`、`egmc`、`egwc`、`egmctl`）。
- `egs-lint` 0.4.4（spec EGS 4.1.3）：egdev V5.2.1 PASS（H1–H7；H4 程序化配套 `egdev.py` 1 项；description 905 字；5 步均含出口；6941 B；sha256 `de71aa33fffc`）。
- 完整 EGS 审查（DUTY / FM / 三律 / 键 / 自检 / 红线 / 触发判定）：通过，无残留旧数量 / 旧固定项表述。
- 版本判定：修补旧表述与 CLI 声明，无行为变化 → patch（5.2.1）。
- CLI 实测：`egdev list` 11 行，egm 行 `selectable egm 4.0.1 yes egmctl:ok`；`egdev check` → `OK (8 selectable + 3 fixed)` exit 0；`egdev --help` list 描述为新文案。
