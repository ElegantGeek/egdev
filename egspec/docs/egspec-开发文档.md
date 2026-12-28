# egspec V1.1.1 开发文档

- 日期：2026-12-28
- 依据：EGS V4.1.1（`egs-lint` 0.4.2 / spec EGS 4.1.1）；总设计《egdev-V3-拆分开发文档.md》§2（数据所有权）、§3.2（CLI 契约）、§4（AGENTS.md 模板与六块判定）
- 产物：skill 正文 `SKILL.md` + 程序化配套 `egspec.py`（零依赖 python3），安装入口 `~/.local/bin/egspec`（指向源码符号链接）
- 版本：V1.1.1 为 F 模板「约定」块新增可选行 `开发文档：<D 路径>`（2026-12-28）；V1.1.0 为 EGS 审查修补；V1.0.0 初版内容见 §3 / §4 历史
- GitHub：`https://github.com/ElegantGeek/egdev` → `egspec/` 子目录（2026-12-28 由独立仓库并入 egdev，原 `ElegantGeek/egspec` 已删）
- 仓库内容：`egdev/egspec/`：`SKILL.md` + `egspec.py` + `README.md` + `docs/egspec-开发文档.md`

---

## 1. 设计

### 1.1 定位

项目开发规范文件 `AGENTS.md`（下称 F）与 `~/.egdev/projects.json`（下称 P）的管理 skill：继承检查、按模板落规范 / 增量读写、项目登记、模板校验。是 egdev 调度链中「第 2 步继承检查」与「第 5 步落规范」的执行方。

### 1.2 职责边界

| 负责 | 不负责 |
|---|---|
| 读 F 与 P，判继承分支（F 在 / P 在 F 缺 / 都无） | 候选 skill 选型、刷索引、config 与索引写入（归 egindex / egdev） |
| 按六块模板新建 / 增量更新 F | 关于页引用清单核对与关于页文案（归 egabout） |
| 登记项目与已启用 skill 到 P；模板六块校验 | 替 agent 判断约定内容、版本口径、选型与勾选 |

### 1.3 数据所有权与 P schema

- P 由 egspec 独占写；`config.json` / `skills-index.json` 归 egindex，egspec 不写。
- 路径：`$EGDEV_HOME/projects.json`，`EGDEV_HOME` 缺省 `~/.egdev`。
- schema（向后兼容现有结构，保留 `schema_version` 与其它已有项目条目不变）：

```json
{
  "schema_version": 1,
  "projects": {
    "<abs 项目目录>": {
      "agents_md": "<abs>/AGENTS.md",
      "skills": ["<name>"],
      "updated_at": "<ISO8601 本地 +08:00>"
    }
  }
}
```

- 写入原子性：同目录临时文件（`mkstemp`，前缀 `projects.`，后缀带 pid）+ `os.replace`；临时文件写失败回滚删除。

### 1.4 CLI 契约

通用：`#!/usr/bin/env python3`，仅标准库；`--project DIR`（默认 cwd 的 realpath）；支持 `-h/--help`；退出码 0 成功 / 1 业务失败 / 2 用法错误；错误写 stderr 且以 `egspec:` 开头，正常结果写 stdout。

| 命令 | 行为 | stdout | 退出码 |
|---|---|---|---|
| `egspec show [--project DIR]` | 读 F 是否存在、P 是否登记；从 F「已启用 skill」表解析 skill 列表，P 登记列表另列 | `project:` / `agents_md: exists\|missing` / `registered: yes\|no` / `skills:` / `registered_skills:` / `updated_at:`（无登记则后两字段为空） | 0（P 损坏 1；F 读失败 1） |
| `egspec register --project DIR --skills a,b` | 写 / 更新 P 本项目条目：`agents_md=<abs>/AGENTS.md`、skills 逗号拆分去重保序、`updated_at` 本地 +08:00 ISO；P 缺失则建 `schema_version=1` 空库 | `registered: <abs> (N skills)` | 0 |
| `egspec validate [--project DIR]` | 按六块判定 F；F 缺失报缺 AGENTS.md | `validate: PASS (6/6)` 或 `validate: FAIL missing: <块名,...>` | 0 通过 / 1 不通过或 F 缺失 |

### 1.5 AGENTS.md 六块与 validate 判定

| 块 | 判定（宽松匹配：去列表符、宽松空白、全 / 半角冒号） |
|---|---|
| ① 项目信息 | 行首 `- 项目：` / `- 项目:` |
| ② 已启用 skill | 文本含「已启用 skill」，且紧随（可隔空行）的表格有数据行（首列非表头 `skill`、非分隔行 `---`；遇首个非空非表格行即止，不跨到后续其它表） |
| ③ 约定 | 行首 `- 约定` |
| ④ 偏差审计 | 行首 `- 偏差审计` |
| ⑤ 待验证·遗留 | 行首 `- 待验证` |
| ⑥ 引用清单 | 行首 `- 引用清单` |

表数据行解析：跳过分隔行（单元格仅 `-` / `:` / 空格）与表头行（首列小写 `skill`），取首列；转义竖线 `\|` 不切分并还原为 `|`；去重保序。

### 1.6 失败与退出码

- P 文件缺失：视为空库（show 未登记、register 新建），不报错。
- P 损坏（JSON 解析失败 / `projects` 类型错误 / 项目条目非对象）：stderr 报错退出 1，不回退写。
- F 缺失：show 记 `missing` 退出 0；validate 退出 1。
- validate FAIL 列出缺块；补齐后复验；连续不过如实报遗留，不伪造 PASS。
- 用法错误（缺 `--skills` 等）：argparse 退出 2。

### 1.7 兼容性

- 与现有 P（含 EGDemo 登记）逐字段兼容：`schema_version` 保留，其它项目条目原样保留，只增 / 改本项目条目。
- 与现有 F 模板兼容：真实 EGDemo `AGENTS.md` 六块可被 validate 判 PASS，skill 表解析出 `egui,eglc,egk,egm`。
- 不写死任何本机绝对路径；路径由 `--project` / cwd realpath 与 `EGDEV_HOME` 推导。

## 2. 实现说明

- 标准库：`argparse / json / os / re / sys / tempfile / datetime`。
- 项目目录统一 `os.path.realpath`；F 路径 `<project>/AGENTS.md`。
- 时间戳：`datetime.now(本地时区).isoformat(timespec="seconds")`，缺时区兜底 +08:00。
- 六块判定为纯谓词列表 `BLOCKS`，缺块收集后输出；匹配前先 `normalize`（去 `-`、去空白、全角冒号转半角）。
- skill 表解析先定位含「已启用 skill」的行，允许其后隔空行，只解析紧随的表格；遇首个非空非表格行即止（不跨到后续其它表）；单元格按未转义 `|` 切分并还原 `\|`。
- CLI 源码与 SKILL.md 同目录；符号链接 `~/.local/bin/egspec` → 源码，保证 `PATH` 入口与源码单一事实。

## 3. 实测记录（2026-12-28，隔离环境）

隔离方式：`EGDEV_HOME=$(mktemp -d)`，先 `cp -r ~/.egdev/. "$EGDEV_HOME/"` 做副本；项目目录 `mktemp -d`。全程未改写真实 `~/.egdev`。

### 3.1 完整六块 F（临时项目）

```
$ egspec show --project <tmp-proj>
project: <tmp-proj>
agents_md: exists
registered: no
skills: egui,eglc
registered_skills:
updated_at:
exit=0

$ egspec validate --project <tmp-proj>
validate: PASS (6/6)
exit=0
```

### 3.2 register 后复查与 P 落盘

```
$ egspec register --project <tmp-proj> --skills egui,eglc
registered: <tmp-proj> (2 skills)
exit=0

$ egspec show --project <tmp-proj>
project: <tmp-proj>
agents_md: exists
registered: yes
skills: egui,eglc
registered_skills: egui,eglc
updated_at: 2026-12-28T04:43:53+08:00
exit=0
```

P 落盘核对：原 EGDemo 条目原样保留（`skills=[egui,eglc,egk,egm]`，`updated_at=2026-12-28T04:02:49+08:00`），`schema_version=1` 保留；新增临时项目条目。

### 3.3 缺块与无 F 场景

```
# 去掉「约定」块后
$ egspec validate --project <tmp-proj>
validate: FAIL missing: 约定
exit=1

# 空目录（无 F、未登记）
$ egspec show --project <tmp-empty>
agents_md: missing / registered: no / skills: / registered_skills: / updated_at:
exit=0

$ egspec validate --project <tmp-empty>
validate: FAIL missing: AGENTS.md
exit=1
```

### 3.4 边界补测

- P 损坏（内容 `{not json`）：show stderr `egspec: projects.json 损坏: Expecting property name enclosed in double quotes...`，exit=1。
- 空库新建：`EGDEV_HOME` 为空目录，register 自动建 `schema_version=1` 库；`--skills egk,egui,egk,egui,eglc` 去重保序落盘 `egk,egui,eglc`。
- 用法错误：`register` 缺 `--skills`，argparse 报必需参数，exit=2。
- 真实项目只读兼容（EGDemo，未写其目录与真实 P）：

```
$ egspec show --project /home/user/Doubao/chats/38462334921625346/EGDemo
agents_md: exists / registered: yes
skills: egui,eglc,egk,egm / registered_skills: egui,eglc,egk,egm
updated_at: 2026-12-28T04:02:49+08:00
exit=0

$ egspec validate --project .../EGDemo
validate: PASS (6/6)
exit=0
```

### 3.5 真实 `~/.egdev` 未改动核对

测试前后 `sha256sum ~/.egdev/*.json` 一致：

| 文件 | sha256（前 16） | mtime |
|---|---|---|
| config.json | `623f7f44ef9129f5` | 2026-12-27 11:13:08 |
| projects.json | `99a223e4c5c5b6c` | 2026-12-28 04:02:49 |
| skills-index.json | `531e6b5baf1d6c4a` | 2026-12-28 03:53:02 |

### 3.6 egs-lint

`egs-lint SKILL.md`：H1–H7 全 PASS，description 343 字（≤1024），0 处本机绝对路径，配套 1 项 `egspec.py`；exit=0。

### 3.7 V1.1.0 回归（EGS 审查修补后，2026-12-28）

- egs-lint：H1–H7 全 PASS，description 343 字，配套 1 项 `egspec.py`，正文 19 非空行、步骤 3 步均含「出口」；sha256 `bce54b1331d9…`（SKILL.md）/ `bccc5b706f7b…`（egspec.py）；exit=0。
- 正常六块 F 回归：`validate: PASS (6/6)`、`show` 得 `skills: egui,eglc`、`registered_skills` 分列——与 V1.0.0 一致。
- 修复①（跨表误读）：`已启用 skill` 行后无表、后续有引用清单表 → 修前 `validate: PASS (6/6)` 且 `skills: 名称,foo`；修后 `validate: FAIL missing: 已启用 skill` 退出 1、`skills:` 空。空行隔开的合法 skill 表仍正常解析（`PASS (6/6)`、`skills: egui`）。
- 修复②（转义竖线）：`| egui \| UI | 界面 |` → `skills: egui | UI,eglc`，`validate: PASS (6/6)`。
- 修复③（P 条目非对象）：`"projects":{"/x":"oops"}` → show stderr `egspec: projects.json 损坏: 项目条目类型错误: /x` 退出 1。
- 补验 §5 原待实测项：8 进程并发 `register` 同一项目 → 全部 exit 0、JSON 完整、无临时文件残留（last-writer-wins）；`TZ=Asia/Tokyo` → `2026-12-28T06:04:40+09:00`、`TZ=America/New_York` → `-05:00`。
- 真实 EGDemo 只读：`show` 解析 `egui,eglc,egk,egm`、`validate: PASS (6/6)`；真实 `~/.egdev/projects.json` 未改动（sha256 `99a223e4c5c5b6c…`）。

## 4. 版本历史

| 版本 | 日期 | 变更 |
|---|---|---|
| V1.0.0 | 2026-12-28 | 初版：show / register / validate 三命令；P 原子写与 `EGDEV_HOME` 隔离；六块模板校验；与现有 P / F 结构兼容 |
| V1.1.1 | 2026-12-28 | F 模板「约定」块新增可选行 `开发文档：<D 路径>`（不参与六块判定，validate 仍 `PASS (6/6)`）；SKILL.md description 同步；egspec 为 egdev 调度链写入 `D` 路径 |
| V1.1.0 | 2026-12-28 | EGS 审查修补：①「已启用 skill」表解析只认紧邻表，不再跨到后续引用清单等表误读；② 支持转义竖线 `\|`；③ P 项目条目非对象按损坏报错（exit 1）；④ SKILL.md 去重（删「何时用哪个命令」、合并落规范步骤 / 失败处理 / 红线重复、`CLI` 键改实际引用、三步均标出口）；⑤ 补验并发 register 与非 +08 时区 |

## 5. 待实测 / 已知限制（V1.1.1 更新）

- V1.1.1 回归：六块 F 中「约定」块加 `  - 开发文档：<路径>` → `validate: PASS (6/6)` exit 0（可选行不改变六块判定）。

- 已补验（V1.1.0）：8 进程并发 register 同一项目 → 全部 exit 0、JSON 完整、无临时残留（last-writer-wins）；非 +08 时区偏移正常（+09:00 / -05:00）；转义竖线解析已支持。
- 遗留限制：F 表格单元格内换行 / 多行嵌套不解析（按行切表；模板不涉及）。
- 与 egindex / egabout 集成联调已在主对话 V3.0.0 集成阶段完成。

## 6. EGS 审查记录（V1.1.0，2026-12-28）

- 审查发现并修复：①「已启用 skill」表解析跨表误读（validate 误 PASS、show 误列引用清单行）；② 转义竖线 `\|` 切分错误；③ P 项目条目非对象时 show 抛 AttributeError 未按损坏处理；④ SKILL.md 冗余：`CLI` 键悬空、删重复「何时用哪个命令」、合并落规范步骤 / 失败处理 / 红线重复，三步补「出口」。
- egs-lint：V1.1.0 PASS（H1–H7；正文 19 非空行；3 步均含「出口」；description 343 字）。
- TR 试跑（用户经弹窗同意后做，对话内文本级有 / 无对比 + 有 skill 侧实测）：3 条 prompt（① 补 AGENTS.md 并登记已启用 skill；② 查这个项目登记了哪些 skill；③ 边界外「刷新索引 + 改 egspec 版本」）——有 skill 走 `show → 写 F → register → validate` 一条链 `PASS (6/6)`；无 skill 无入口（不知 `~/.egdev/projects.json` 与六块模板），回合更多且易越界。试跑成立。
