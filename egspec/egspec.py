#!/usr/bin/env python3
# egspec V1.1.0 — AGENTS.md + ~/.egdev/projects.json 管理（零依赖，仅标准库）
import argparse
import json
import os
import re
import sys
import tempfile
from datetime import datetime, timezone, timedelta

SKILL_DIR = os.path.dirname(os.path.abspath(__file__))


def egdev_home() -> str:
    return os.environ.get("EGDEV_HOME") or os.path.join(os.path.expanduser("~"), ".egdev")


def projects_path() -> str:
    return os.path.join(egdev_home(), "projects.json")


def load_projects():
    """返回 (data, corrupt_msg)。文件缺失视为空库，不算损坏。"""
    p = projects_path()
    if not os.path.exists(p):
        return {"schema_version": 1, "projects": {}}, None
    try:
        with open(p, "r", encoding="utf-8") as f:
            data = json.load(f)
    except (OSError, json.JSONDecodeError) as e:
        return None, str(e)
    if not isinstance(data, dict) or not isinstance(data.get("projects"), dict):
        return None, "projects 字段缺失或类型错误"
    for k, v in data["projects"].items():
        if not isinstance(v, dict):
            return None, f"项目条目类型错误: {k}"
    return data, None


def save_projects(data: dict) -> None:
    p = projects_path()
    os.makedirs(os.path.dirname(p), exist_ok=True)
    fd, tmp = tempfile.mkstemp(
        dir=os.path.dirname(p), prefix="projects.", suffix=f".pid{os.getpid()}", text=True
    )
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
            f.write("\n")
        os.replace(tmp, p)
    except BaseException:
        try:
            os.unlink(tmp)
        except OSError:
            pass
        raise


def local_iso_now() -> str:
    tz = datetime.now().astimezone().tzinfo or timezone(timedelta(hours=8))
    return datetime.now(tz).isoformat(timespec="seconds")


def normalize(line: str) -> str:
    """去首尾空白、去掉列表符与两侧空白，全角冒号转半角便于宽松匹配。"""
    s = line.strip()
    if s.startswith("-"):
        s = s[1:].strip()
    return s.replace("：", ":")


def parse_skills_from_agents_md(text: str) -> list:
    """从「已启用 skill」紧邻的表格解析数据行首列；跳过表头与分隔行。"""
    rows: list[str] = []
    lines = text.splitlines()
    for i, raw in enumerate(lines):
        if "已启用 skill" not in raw:
            continue
        # 只认该行之后紧随的表格（可隔空行）；遇首个非空非表格行即止，不跨到后续其它表
        for nxt in lines[i + 1:]:
            s = nxt.strip()
            if not s:
                continue
            if not s.startswith("|"):
                break
            cells = [c.strip().replace("\\|", "|")
                     for c in re.split(r"(?<!\\)\|", s.strip("|"))]
            if not cells:
                continue
            first = cells[0]
            if set(first) <= set("-: ") or first.lower() == "skill":
                continue
            if first:
                rows.append(first)
        break
    # 去重保序
    seen, out = set(), []
    for n in rows:
        if n not in seen:
            seen.add(n)
            out.append(n)
    return out


BLOCKS = [
    ("项目信息", lambda t: any(
        re.match(r"^项目\s*[:：]", normalize(l)) for l in t.splitlines())),
    ("已启用 skill", lambda t: _block_has_skill_table(t)),
    ("约定", lambda t: any(re.match(r"^约定", normalize(l)) for l in t.splitlines())),
    ("偏差审计", lambda t: any(re.match(r"^偏差审计", normalize(l)) for l in t.splitlines())),
    ("待验证·遗留", lambda t: any(re.match(r"^待验证", normalize(l)) for l in t.splitlines())),
    ("引用清单", lambda t: any(re.match(r"^引用清单", normalize(l)) for l in t.splitlines())),
]


def _block_has_skill_table(text: str) -> bool:
    if "已启用 skill" not in text:
        return False
    return len(parse_skills_from_agents_md(text)) > 0


def cmd_show(args) -> int:
    project = os.path.realpath(args.project)
    md_path = os.path.join(project, "AGENTS.md")
    md_exists = os.path.exists(md_path)

    data, err = load_projects()
    if err:
        print(f"egspec: projects.json 损坏: {err}", file=sys.stderr)
        return 1
    entry = data["projects"].get(project)
    registered = entry is not None
    raw_skills = entry.get("skills", []) if registered else []
    reg_skills = [str(s) for s in raw_skills] if isinstance(raw_skills, list) else []
    updated_at = entry.get("updated_at", "") if registered else ""

    md_skills: list[str] = []
    if md_exists:
        try:
            with open(md_path, "r", encoding="utf-8") as f:
                md_skills = parse_skills_from_agents_md(f.read())
        except OSError as e:
            print(f"egspec: 读取 AGENTS.md 失败: {e}", file=sys.stderr)
            return 1

    print(f"project: {project}")
    print(f"agents_md: {'exists' if md_exists else 'missing'}")
    print(f"registered: {'yes' if registered else 'no'}")
    print(f"skills: {','.join(md_skills)}")
    print(f"registered_skills: {','.join(reg_skills)}")
    print(f"updated_at: {updated_at}")
    return 0


def cmd_register(args) -> int:
    project = os.path.realpath(args.project)
    skills: list[str] = []
    for s in (args.skills or "").split(","):
        s = s.strip()
        if s and s not in skills:
            skills.append(s)

    data, err = load_projects()
    if err:
        print(f"egspec: projects.json 损坏: {err}", file=sys.stderr)
        return 1

    data["projects"][project] = {
        "agents_md": os.path.join(project, "AGENTS.md"),
        "skills": skills,
        "updated_at": local_iso_now(),
    }
    save_projects(data)
    print(f"registered: {project} ({len(skills)} skills)")
    return 0


def cmd_validate(args) -> int:
    project = os.path.realpath(args.project)
    md_path = os.path.join(project, "AGENTS.md")
    if not os.path.exists(md_path):
        print("validate: FAIL missing: AGENTS.md")
        return 1
    try:
        with open(md_path, "r", encoding="utf-8") as f:
            text = f.read()
    except OSError as e:
        print(f"egspec: 读取 AGENTS.md 失败: {e}", file=sys.stderr)
        return 1

    missing = [name for name, pred in BLOCKS if not pred(text)]
    if missing:
        print(f"validate: FAIL missing: {','.join(missing)}")
        return 1
    print("validate: PASS (6/6)")
    return 0


def _add_project_arg(ap: argparse.ArgumentParser) -> None:
    ap.add_argument("--project", help="项目目录（默认当前工作目录 realpath）")


def main() -> int:
    ap = argparse.ArgumentParser(
        prog="egspec",
        description="AGENTS.md 与 projects.json 管理：show / register / validate",
    )
    sub = ap.add_subparsers(dest="cmd", required=True)

    p_show = sub.add_parser("show", help="继承检查：读 AGENTS.md 与登记状态")
    _add_project_arg(p_show)
    p_show.set_defaults(func=cmd_show)

    p_reg = sub.add_parser("register", help="登记项目与已启用 skill 到 projects.json")
    _add_project_arg(p_reg)
    p_reg.add_argument("--skills", required=True, help="逗号分隔 skill 名")
    p_reg.set_defaults(func=cmd_register)

    p_val = sub.add_parser("validate", help="按六块模板校验 AGENTS.md")
    _add_project_arg(p_val)
    p_val.set_defaults(func=cmd_validate)

    args = ap.parse_args()
    if not args.project:
        args.project = os.getcwd()
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
