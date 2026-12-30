#!/usr/bin/env python3
"""egdev CLI：下辖 skill 清单（8 可勾选 + 3 固定）与缺失检查，零依赖。"""
import argparse
import json
import os
import re
import shutil
import sys
from pathlib import Path

# kind, name, CLI（None 表示流程型 skill 无 CLI）, 负责面
SKILLS = [
    ("selectable", "egui", None, "UI 组件 SDK 接入 / 使用"),
    ("selectable", "egm", None, "MCP 服务端 SDK 接入 / 配置"),
    ("selectable", "egmc", "egmc", "MCP 客户端 SDK 对接"),
    ("selectable", "egk", None, "后台保活 SDK 对接"),
    ("selectable", "egw", None, "WebDAV 服务端 SDK 接入 / 使用"),
    ("selectable", "egwc", "egwc", "WebDAV 客户端 SDK 接入 / 使用"),
    ("selectable", "egr", "egr", "发布流程 GitHub Release"),
    ("selectable", "eglink", None, "连接设备 / 装 APK / MCP 接入配置（子 skill 由它自己派）"),
    ("fixed", "egspec", "egspec", "项目规范 AGENTS.md + projects.json 登记"),
    ("fixed", "egabout", "egabout", "关于页引用清单"),
    ("fixed", "eglc", None, "日志 SDK 接入 / 使用"),
]


def skill_roots():
    env = os.environ.get("EGDEV_SKILL_ROOTS")
    if env:
        return [Path(p).expanduser() for p in env.split(os.pathsep) if p]
    home = Path.home()
    return [
        home / ".doubao/agent_mode/workspace/.user_skills",
        home / ".doubao/agent_mode/workspace/.skills",
        home / ".claude/skills",
        home / ".codex/skills",
    ]


def find_skill(name):
    for root in skill_roots():
        p = root / name / "SKILL.md"
        if p.is_file():
            return p.resolve()
    return None


def read_version(path):
    try:
        text = path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return None
    fm = re.match(r"^---\s*\n(.*?)\n---\s*\n", text, re.S)
    head = fm.group(1) if fm else text[:4000]
    m = re.search(r'^\s*version:\s*"?([^"\s]+)"?\s*$', head, re.M)
    if m:
        return m.group(1).strip()
    m = re.search(r"\bV(\d+(?:\.\d+)*)\s*·", head)
    return m.group(1) if m else None


def collect():
    out = []
    for kind, name, cli, role in SKILLS:
        path = find_skill(name)
        installed = path is not None
        version = read_version(path) if installed else None
        cli_ok = (shutil.which(cli) is not None) if cli else None
        out.append({
            "name": name,
            "kind": kind,
            "version": version,
            "installed": installed,
            "path": str(path) if path else None,
            "cli": cli,
            "cli_available": cli_ok,
            "role": role,
        })
    return out


def cmd_list(args):
    items = collect()
    if args.json:
        payload = [
            {"name": i["name"], "version": i["version"], "role": i["role"],
             "kind": i["kind"], "installed": i["installed"], "cli": i["cli"]}
            for i in items
        ]
        print(json.dumps(payload, ensure_ascii=False, indent=2))
        return 0
    for i in items:
        if i["cli"]:
            cli_s = i["cli"] + (":ok" if i["cli_available"] else ":missing")
        else:
            cli_s = "-"
        print("\t".join([
            i["kind"], i["name"], i["version"] or "-",
            "yes" if i["installed"] else "no", cli_s, i["role"],
        ]))
    return 0


def cmd_check(args):
    missing = []
    for i in collect():
        if not i["installed"]:
            missing.append(f"{i['name']}（skill 未安装）")
        elif i["cli"] and not i["cli_available"]:
            missing.append(f"{i['name']}（CLI `{i['cli']}` 不可用）")
    if missing:
        for m in missing:
            print(f"egdev: 缺失 {m}", file=sys.stderr)
        return 1
    ns = sum(1 for k, _, _, _ in SKILLS if k == "selectable")
    nf = sum(1 for k, _, _, _ in SKILLS if k == "fixed")
    print(f"egdev check: OK ({ns} selectable + {nf} fixed)")
    return 0


def main():
    p = argparse.ArgumentParser(prog="egdev", description="egdev 下辖 skill 清单与依赖检查")
    sub = p.add_subparsers(dest="cmd")
    pl = sub.add_parser("list", help="列出 7 个可勾选 + 固定 egspec 的名称 / 版本 / 负责面 / 安装状态")
    pl.add_argument("--json", action="store_true", help="JSON 输出")
    pl.set_defaults(func=cmd_list)
    pc = sub.add_parser("check", help="检查下辖 skill 与 CLI 是否齐全（缺了 exit 1）")
    pc.set_defaults(func=cmd_check)
    args = p.parse_args()
    if not getattr(args, "func", None):
        p.print_help()
        return 2
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
