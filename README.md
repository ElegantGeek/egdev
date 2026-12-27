# egdev

通用项目开发规范 skill（当前版本 V2.1.1）：全局初始化 + skill 索引 + 选型落盘 AGENTS.md。

## 定位

egdev 是给 AI Agent 使用的**通用项目开发规范与 skill 选型流程**，不限定平台。

当环境里有一批 skill（如 EGUI / EGLC / EGM / EGK / EGR 等 SDK skill，以及内置的编码、排障、审查 skill）时，egdev 负责：

- 维护 `~/.egdev/` 全局数据目录：索引当前环境全部可用 skill（版本、摘要、领域、hash）。
- 接到开发 / 开新项目请求时，先做全局初始化或增量刷新，再按项目规范继承，或由 agent 通读索引、结合项目类型 / 阶段 / 需求自行判断候选 skill。
- 用 `interaction_ask` 按领域多选确认本次参与开发的 skill，只读取并执行勾选项的最新 `SKILL.md`。
- 执行前做**偏差审计**（对照最新 skill 硬性要求核对工程现状：符合 / 偏差 / 缺失），再修复、并行执行、集成校验。
- 在项目根落盘 / 增量更新 `AGENTS.md`，并登记 `projects.json`，后续会话继承选型、不重复询问。
- 收尾核对项目「关于」页面（或致谢区块）已按「引用清单」列全引用过的 EG 系列与第三方开源组件 / SDK。

## 核心流程（7 步）

1. **E 检查**：`~/.egdev/` 缺失 → 扫描环境全部 skill 根（内置 `.skills` + user `.user_skills` + connector），生成 `skills-index.json` 与默认 `config.json` 并向用户简报；已有 → 按 hash / stat 增量刷新，只重读新增 / 变更 skill，删已消失项。
2. **继承检查**：项目根 `AGENTS.md` 存在 → 已启用 skill 并入 `C`，直接进第 5 步（不重复询问，有新领域才补选）；`projects.json` 有本项目登记但无 `AGENTS.md` → 按登记补写 `AGENTS.md`、登记 skill 并入 `C` 后直接执行；两者都没有 → 第 3 步。
3. **匹配**：通读 `skills-index.json`（name / summary / domains 只作参考），结合项目类型、阶段与需求自行判断该推荐哪些 skill——不局限于需求字面关键词，主动补全用户没提但值得问的能力（如新项目该不该走 EGR 发布流程）；按领域分组，每组 2–4 个候选并按相关度排序，不写死清单；无相关候选 → 跳过第 4 步进第 5 步并在 `AGENTS.md` 注明。
4. **询问**：`interaction_ask` 按领域多选（1–4 题、每题 2–4 个实际选项），用户勾选项并入 `C`。
5. **执行 + 偏差审计**：读 `C` 内最新 `SKILL.md` → 列「符合 / 偏差 / 缺失」→ 按偏差修复；`C` 外 skill 不读不引入依赖；`parallel_subagents=true` 且多 skill / 可拆模块时开多个子代理并行，主代理汇总并集成校验，有依赖或共享文件冲突的步骤串行。
6. **落规范**：按 `SKILL.md` 模板写 / 增量更新 `AGENTS.md`，并登记 `projects.json`。
7. **汇报 + 收尾核对**：汇报路径、已启用 skill、偏差与修复、跳过项、待验证 / 遗留；必查项目「关于」页面或致谢区块已按引用清单展示全部引用项（EG 系列 + 第三方开源，名称 + 一句说明）。

## 安装

1. 将 `SKILL.md` 放入当前环境的用户 skill 根对应目录：`.user_skills/egdev/SKILL.md`（不同 Agent 的 user skill 根目录名可能不同，保持目录名为 `egdev` 即可）。
2. 首次执行会自动创建 `~/.egdev/`（`config.json`、`skills-index.json`、`projects.json`），无需手工初始化。
3. 环境要求：执行 Agent 具备文件读写、命令执行能力，以及 `interaction_ask` 交互弹窗能力。

## 使用

- 直接点名触发，例如：
  - 「用 egdev 给我这个新项目定一套开发规范」
  - 「按 egdev 选一下这次要引哪些 skill」
  - 「这个项目补一份 AGENTS.md 开发规范」
- 首次会清点环境 skill → 给出领域候选 → 弹窗多选确认 → 偏差审计 → 执行 → 落盘 `AGENTS.md`。
- 同项目后续会话读取 `AGENTS.md` / `projects.json` 继承选型，不重复询问；有新领域才补选。
- 版本口径默认「最新版」：以环境 skill 根当前版本为准，`AGENTS.md` 不写死版本号。
- 未实测 / 未构建项必须标「待验证」，未处理缺口记入「遗留」，不伪造验证。

## 目录结构

```
.
├── SKILL.md                  # egdev skill 本体（V2.1.1）
├── README.md                 # 本说明
├── docs/
│   ├── egdev-开发文档.md      # V2.1.1 设计与数据 schema
│   └── egdev-修复文档.md      # 实战复盘问题与修复记录（R1–R16 + V2.0.1 / V2.1.1 审查修补）
└── .gitignore
```

运行时全局数据目录（不在仓库内）：

```
~/.egdev/
├── config.json          # version_policy=最新版、parallel_subagents=true、schema_version、initialized_at
├── skills-index.json    # name/path/scope/version/summary/domains/hash
└── projects.json        # 项目路径 → AGENTS.md 路径 → 已启用 skill → 更新时间
```

## 文档

- [docs/egdev-开发文档.md](docs/egdev-开发文档.md)：目标、数据目录与字段 schema、全局初始化、增量刷新、继承与匹配、偏差审计、并行与集成校验、`AGENTS.md` 模板、红线、版本历史。
- [docs/egdev-修复文档.md](docs/egdev-修复文档.md)：基于「MiHomeMcp v1.6.1 复盘」与「米家桥 v5.2.0 复盘」的 15 条问题（R1–R15）加 1 条自主性反馈（R16）的逐条根因、修复动作与落点，以及 V2.0.1、V2.1.1 EGS 审查修补记录。

## 版本

- **V2.1.1**（当前）：EGS 4.0.0 审查精简——第 6 步不再重复模板区块与 `projects.json` 结构，红线 2 去掉重复的 skill 根列举、「实时匹配」改为「当前索引」；无能力变化。
- V2.1.0：强化候选自主性——agent 通读索引、结合项目类型 / 阶段 / 需求自行判断推荐哪些 skill，不局限于字面关键词，主动补全用户没提但值得问的能力（如新项目该不该走 EGR 发布流程），不写死清单。
- V2.0.1：EGS 审查修补。
- V2.0.0：全局数据目录 `~/.egdev/` + 索引增量刷新、`projects.json` 登记继承、偏差审计、`AGENTS.md` 模板与红线升级、关于页引用清单收尾核对。
- V1.1.1：EGS 审查修补。
- V1.1.0：并行子代理与集成校验。
- V1.0.0：初版（清点 → 候选 → 弹窗多选 → 执行 → 落盘 `AGENTS.md`）。