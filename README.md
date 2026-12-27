# egdev

通用项目开发调度 skill（当前版本 V3.0.0，纯调度）：把「索引 / 规范文件 / 关于页」拆给 egindex、egspec、egabout 三个能力 skill，egdev 只定先后、派活与失败去向。

## 定位

egdev 是给 AI Agent 使用的**通用项目开发调度**，不限定平台、不抄子 skill 内容。接开发 / 开新项目请求时按序派活：

- **egindex**（V1.0.1，[ElegantGeek/egindex](https://github.com/ElegantGeek/egindex)）：维护 `~/.egdev/config.json` + `skills-index.json`，CLI `init / refresh / query / brief / stat`。
- **egspec**（V1.1.0，[ElegantGeek/egspec](https://github.com/ElegantGeek/egspec)）：维护项目根 `AGENTS.md` 与 `~/.egdev/projects.json`，CLI `show / register / validate`。
- **egabout**（V1.0.0）：核对 / 整理项目「关于」页引用清单（EG 系列 + 第三方开源），CLI `scan / check / list`，可单独用于老项目。

三个子 skill 各有独立 `SKILL.md` 与零依赖 python3 CLI（装 `~/.local/bin`，源码在各自 skill 目录）。

## 核心流程（7 步纯调度）

1. **刷索引**：调 `egindex refresh`（`~/.egdev/` 缺失先 `egindex init`）；失败如实报并停（旧索引可用时问用户是否沿用）。
2. **继承检查**：调 `egspec show --project <目录>`；`agents_md: exists` → 已启用 skill 并入 `C`，有新领域才补选；`registered: yes` 且缺 `AGENTS.md` → 按 egspec 补写 `F` 后直接执行；两者皆无 → 第 3 步。
3. **选型**：先 `egindex brief` / `egindex query "<需求>"` 粗筛，由 agent 通读索引自主判断候选——不按需求字面关键词机械匹配，主动补全用户没提但值得问的能力（如新项目该不该走 EGR 发布流程），按领域分组、每组 2–4 个按相关度排序，不写死清单；`interaction_ask` 按领域多选（守 `ASK`），勾选项并入 `C`。
4. **执行**：读 `C` 内最新 `SKILL.md` → 偏差审计（符合 / 偏差 / 缺失）→ 按偏差修复；`C` 外 skill 不读不引入依赖；多 skill / 可拆模块且 `parallel_subagents=true` 时开子代理并行，主代理汇总并集成校验，有依赖 / 共享文件冲突的步骤串行。
5. **落规范**：按 egspec 流程写 / 增量更新 `AGENTS.md`，`egspec register` + `egspec validate`；FAIL 按缺块补齐重验。
6. **关于页**：`egabout check <目录>`；有缺项就核对并补写引用清单与关于页 / 致谢块后复跑。
7. **汇报**：`F` 路径、`C` 与负责面、偏差与修复、跳过期 / 待验证 / 遗留、关于页核对结果。

## 安装

1. `SKILL.md` 放 `.user_skills/egdev/SKILL.md`；三个子 skill 各自放入 `.user_skills/<name>/`（含 SKILL.md 与 CLI 源码），并在 `~/.local/bin/` 放 `egindex` / `egspec` / `egabout` 可执行入口（或符号链接）。
2. 首次执行 `egindex init` 自动创建 `~/.egdev/`（`config.json`、`skills-index.json`），`egspec register` 自动创建 `projects.json`。
3. 环境要求：Agent 具备文件读写、命令执行能力，以及 `interaction_ask` 交互弹窗能力。

## 使用

- 直接点名触发，例如：
  - 「用 egdev 给我这个新项目定一套开发规范」
  - 「按 egdev 选一下这次要引哪些 skill」
  - 「这个项目补一份 AGENTS.md 开发规范」
- 只刷索引 / 只补 `AGENTS.md` / 只核对关于页可直接点名 `egindex` / `egspec` / `egabout`，不走 egdev 整链。
- 同项目后续会话读取 `AGENTS.md` / `projects.json` 继承选型，不重复询问；有新领域才补选。
- 未实测 / 未构建项必须标「待验证」，未处理缺口记入「遗留」，不伪造验证。

## 目录结构

```
.
├── SKILL.md                  # egdev skill 本体（V3.0.0，纯调度）
├── README.md                 # 本说明
├── docs/
│   ├── egdev-开发文档.md      # V3.0.0 架构、调度流程、数据所有权与版本历史
│   └── egdev-修复文档.md      # 复盘问题与修复记录（R1–R16 + V2.0.1 / V2.1.1 审查 + V3.0.0 拆分）
└── .gitignore
```

运行时全局数据目录（不在仓库内）：

```
~/.egdev/
├── config.json          # egindex 所有：version_policy / parallel_subagents / schema_version / initialized_at
├── skills-index.json    # egindex 所有：name/path/scope/version/summary/domains/hash
└── projects.json        # egspec 所有：项目路径 → AGENTS.md 路径 → 已启用 skill → 更新时间
```

## 文档

- [docs/egdev-开发文档.md](docs/egdev-开发文档.md)：V3.0.0 定位与拆分动机、数据所有权、7 步调度与失败去向、ASK / 红线、三个子 CLI 契约摘要、`AGENTS.md` 模板、版本历史与验证记录。
- [docs/egdev-修复文档.md](docs/egdev-修复文档.md)：V1.1.1 → V3.0.0 的逐条修复记录（R1–R16、V2.0.1 / V2.1.1 EGS 审查修补、V3.0.0 拆分重构 M1–M8）。

## 版本

- **V3.0.0**（当前）：拆分重构——egdev 降为纯调度；索引 / 规范文件 / 关于页拆给 egindex / egspec / egabout（各带零依赖 CLI）；`~/.egdev/` 数据兼容不迁移。
  - 子 skill 版本：egindex V1.0.1（独立仓库 ElegantGeek/egindex，2026-12-28 EGS 审查修补）；egspec V1.1.0（独立仓库 ElegantGeek/egspec，2026-12-28 EGS 审查修补）；egabout V1.0.0。
- V2.1.1：EGS 4.0.0 审查精简。
- V2.1.0：强化候选自主性（agent 通读索引自判、不写死清单）。
- V2.0.1：EGS 审查修补。
- V2.0.0：全局数据目录 `~/.egdev/` + 索引增量刷新、`projects.json` 登记继承、偏差审计、`AGENTS.md` 模板与红线升级、关于页引用清单收尾核对。
- V1.1.1：EGS 审查修补。
- V1.1.0：并行子代理与集成校验。
- V1.0.0：初版（清点 → 候选 → 弹窗多选 → 执行 → 落盘 `AGENTS.md`）。