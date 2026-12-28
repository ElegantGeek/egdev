#!/usr/bin/env python3
"""egindex — 全局 skill 索引管理（零依赖，仅 python3 标准库）。

维护 EGDEV_HOME（默认 ~/.egdev）下 config.json + skills-index.json：
init / refresh / query / brief / stat。
退出码：0 成功 · 1 业务失败（索引缺失 / 损坏）· 2 用法错误。
"""

import hashlib
import json
import os
import re
import sys
import tempfile
from datetime import datetime, timedelta, timezone

CST = timezone(timedelta(hours=8))
CONFIG_NAME = "config.json"
INDEX_NAME = "skills-index.json"
SCOPES = ("builtin", "user", "connector")

# eglink 下辖子 skill：不单独进索引、不在 query/brief 单列，一律走 eglink。
# 来源：eglink SKILL.md（EG Link 连接调度）V3.4.0 职责——组网 / ADB / MT 管理器 MCP / 装 APK 由其下辖
# easytier-mesh / adbd / mmcp / eginstall 执行；硬编码映射，改 eglink 下辖关系时同步改这里。
EGLINK_MASTER = "eglink"
EGLINK_CHILDREN = ("easytier-mesh", "adbd", "mmcp", "eginstall")
# eglink 显示别名：子 skill 被隐藏后，其高频检索词只命中 eglink（写入 eglink 条目的 aliases）。
EGLINK_ALIASES = ["无线调试", "配对", "adb", "easytier", "组网", "mt管理器", "apk", "eginstall", "adbd", "mmcp"]
# 命中这些词的需求一律只给 eglink 候选（不展开其下辖子 skill）。
EGLINK_QUERY_HINTS = ("eglink", "adb", "adbd", "easytier", "组网", "mt管理器", "mmcp", "eginstall",
                      "无线调试", "装apk", "配对", "反编译", "改apk")


# ---------- 基础工具 ----------

def now_iso():
    return datetime.now(CST).replace(microsecond=0).isoformat()


def err(msg):
    sys.stderr.write("egindex: " + msg + "\n")


def home_dir():
    return os.environ.get("EGDEV_HOME") or os.path.join(os.path.expanduser("~"), ".egdev")


def write_json(path, obj):
    """原子写：同目录临时文件（带 pid）+ os.replace。"""
    d = os.path.dirname(os.path.abspath(path))
    os.makedirs(d, exist_ok=True)
    fd, tmp = tempfile.mkstemp(prefix=os.path.basename(path) + ".tmp.", dir=d)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(obj, f, ensure_ascii=False, indent=2)
            f.write("\n")
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, path)
    except BaseException:
        if os.path.exists(tmp):
            os.unlink(tmp)
        raise


def read_json(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


REQUIRED_SKILL_KEYS = ("name", "path", "scope", "version", "summary")


def _index_ok(index):
    """索引结构校验：dict + skills 列表条目齐备 + roots 列表。"""
    if not isinstance(index, dict):
        return False
    skills = index.get("skills")
    roots = index.get("roots")
    if not isinstance(skills, list) or not isinstance(roots, list):
        return False
    if not isinstance(index.get("skill_count"), int):
        return False
    for e in skills:
        if not isinstance(e, dict):
            return False
        if any(not isinstance(e.get(k), str) for k in REQUIRED_SKILL_KEYS):
            return False
        if "owner" in e and not isinstance(e.get("owner"), str):
            return False
    for r in roots:
        if not isinstance(r, dict) or not isinstance(r.get("path"), str) or not isinstance(r.get("scope"), str):
            return False
    return True


def load_index(home):
    """读索引；缺失返回 None，损坏退出 1。"""
    p = os.path.join(home, INDEX_NAME)
    if not os.path.exists(p):
        return None
    try:
        index = read_json(p)
    except (ValueError, OSError) as e:
        err("%s 损坏: %s" % (p, e))
        sys.exit(1)
    if not _index_ok(index):
        err("%s 损坏: 结构无效（需含 skills / roots 列表与完整条目）" % p)
        sys.exit(1)
    return index


def load_config(home):
    p = os.path.join(home, CONFIG_NAME)
    if not os.path.exists(p):
        return None
    try:
        cfg = read_json(p)
    except (ValueError, OSError) as e:
        err("%s 损坏: %s" % (p, e))
        sys.exit(1)
    if not isinstance(cfg, dict):
        err("%s 损坏: 结构无效（需为 JSON 对象）" % p)
        sys.exit(1)
    return cfg


# ---------- frontmatter 手写解析 ----------

def _parse_value(v):
    v = v.strip()
    if len(v) >= 2 and v[0] == '"' and v[-1] == '"':
        try:
            return json.loads(v)
        except ValueError:
            return v[1:-1]
    if len(v) >= 2 and v[0] == "'" and v[-1] == "'":
        return v[1:-1]
    return v


def _block_scalar(lines, i, style):
    """收集块标量（>/|）缩进行；返回 (文本, 下一行号)。"""
    parts = []
    while i < len(lines):
        ln = lines[i]
        if ln.strip() == "":
            parts.append("")
            i += 1
            continue
        if not ln[:1].isspace():
            break
        parts.append(ln.strip())
        i += 1
    while parts and parts[-1] == "":
        parts.pop()
    if style == ">":
        return " ".join(p for p in parts if p), i
    return "\n".join(parts), i


def parse_frontmatter(text):
    """返回 {name, description, _meta: {version, tags, ...}}；无 frontmatter 给空壳。"""
    fm = {"_meta": {}}
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return fm
    i = 1
    while i < len(lines):
        line = lines[i]
        if line.strip() == "---":
            break
        i += 1
        if not line.strip():
            continue
        m = re.match(r"^(\s*)([A-Za-z0-9_-]+):\s*(.*)$", line)
        if not m:
            continue
        indent, key, val = m.groups()
        val = val.strip()
        if val[:1] in (">", "|"):
            val, i = _block_scalar(lines, i, val[0])
        else:
            val = _parse_value(val)
        if indent == "":
            if key == "metadata":
                continue
            fm[key] = val
        else:
            fm["_meta"][key] = val
    return fm


def parse_skill(path, scope):
    try:
        with open(path, "rb") as f:
            raw = f.read()
    except OSError:
        return None
    text = raw.decode("utf-8", errors="replace")
    fm = parse_frontmatter(text)
    name = fm.get("name") or os.path.basename(os.path.dirname(path))
    desc = fm.get("description") or ""
    meta = fm.get("_meta") or {}
    tags = meta.get("tags") or ""
    domains = [t.strip() for t in tags.split(",") if t.strip()]
    version = meta.get("version") or "unknown"
    owner = str(meta.get("owner") or "").strip()
    return {
        "name": name,
        "path": os.path.abspath(path),
        "scope": scope,
        "version": version,
        "summary": desc[:200],
        "domains": domains,
        "owner": owner,
        "hash": "sha256:" + hashlib.sha256(raw).hexdigest(),
    }


# ---------- 根发现 ----------

def discover_roots(index):
    # ① EGDEV_SKILL_ROOTS: scope=path,scope=path
    env = os.environ.get("EGDEV_SKILL_ROOTS")
    if env:
        roots = []
        for part in env.split(","):
            part = part.strip()
            if "=" not in part:
                continue
            scope, path = part.split("=", 1)
            path = os.path.expanduser(path.strip())
            if os.path.isdir(path):
                roots.append({"path": os.path.abspath(path), "scope": scope.strip()})
        if roots:
            return roots
    # ② 现有索引 roots（目录仍存在才保留）
    if index and index.get("roots"):
        roots = [r for r in index["roots"] if os.path.isdir(r["path"])]
        if roots:
            return roots
    # ③ 由脚本位置推导：<workspace>/.user_skills/egindex/egindex.py
    #    realpath 解析符号链接找到源码；user 根 = 源码父目录，builtin 根取同级 .skills / skills。
    roots = []
    script_dir = os.path.dirname(os.path.realpath(__file__))
    parent = os.path.dirname(script_dir)
    if os.path.basename(script_dir) == "egindex" and os.path.isdir(parent):
        roots.append({"path": parent, "scope": "user"})
        for name in (".skills", "skills"):
            cand = os.path.join(os.path.dirname(parent), name)
            if os.path.isdir(cand):
                roots.append({"path": cand, "scope": "builtin"})
                break
    return roots


def scan_roots(roots):
    scanned = {}
    for root in roots:
        rpath, scope = root["path"], root["scope"]
        if not os.path.isdir(rpath):
            continue
        for name in sorted(os.listdir(rpath)):
            d = os.path.join(rpath, name)
            if not os.path.isdir(d):
                continue
            skill_md = os.path.join(d, "SKILL.md")
            if not os.path.isfile(skill_md):
                continue
            entry = parse_skill(skill_md, scope)
            if entry:
                if entry["name"] in EGLINK_CHILDREN:
                    continue  # eglink 下辖子 skill 不单独收录（统一走 eglink）
                if entry["name"] == EGLINK_MASTER:
                    entry["aliases"] = list(EGLINK_ALIASES)
                scanned[entry["path"]] = entry
    return scanned


def default_owner(skills):
    """默认自有 owner：user-scope 条目中出现最多的非空 owner（并列取字典序最小）。"""
    cnt = {}
    for s in skills:
        if s.get("scope") != "user":
            continue
        o = (s.get("owner") or "").strip()
        if o:
            cnt[o] = cnt.get(o, 0) + 1
    if not cnt:
        return ""
    return sorted(cnt.items(), key=lambda kv: (-kv[1], kv[0]))[0][0]


def is_own(entry, cfg_owner):
    """自有 skill：owner 非空且等于 config.owner（config.owner 为空时任一非空 owner 即算）。"""
    o = (entry.get("owner") or "").strip()
    if not o:
        return False
    return (not cfg_owner) or o == cfg_owner


def count_scopes(skills):
    c = {s: 0 for s in SCOPES}
    for s in skills:
        c[s.get("scope", "builtin")] = c.get(s.get("scope", "builtin"), 0) + 1
    return c


def run_refresh(home, index):
    roots = discover_roots(index)
    scanned = scan_roots(roots)
    old = {}
    if index and index.get("skills"):
        for s in index["skills"]:
            old[s["path"]] = s
    skills = []
    added = changed = 0
    for path, ent in scanned.items():
        if path in old:
            o = old[path]
            if o.get("hash") != ent["hash"] or "owner" not in o:
                changed += 1  # 内容变更，或旧条目缺 owner 字段需补齐
            ent["scope"] = o.get("scope") or ent["scope"]  # 保留原 scope（如 connector）
            skills.append(ent)
        else:
            added += 1
            skills.append(ent)
    removed = len(old) - len(set(old) & set(scanned))
    new_index = {
        "schema_version": 1,
        "updated_at": now_iso(),
        "roots": roots,
        "skill_count": len(skills),
        "skills": skills,
    }
    write_json(os.path.join(home, INDEX_NAME), new_index)
    return new_index, added, changed, removed


# ---------- 子命令 ----------

def ensure_config(home, owner=None):
    """确保 config.json 存在并补齐缺失的 owner 字段（已有 config 不覆盖其它值，损坏退出 1）；返回是否已存在。"""
    cfg_path = os.path.join(home, CONFIG_NAME)
    if os.path.exists(cfg_path):
        cfg = load_config(home)
        if owner is not None and "owner" not in cfg:
            new_cfg = {
                "schema_version": cfg.get("schema_version", 1),
                "version_policy": cfg.get("version_policy", "最新版"),
                "parallel_subagents": cfg.get("parallel_subagents", True),
                "owner": owner,
                "initialized_at": cfg.get("initialized_at") or now_iso(),
            }
            new_cfg.update({k: v for k, v in cfg.items() if k not in new_cfg})
            write_json(cfg_path, new_cfg)
        return True
    cfg = {
        "schema_version": 1,
        "version_policy": "最新版",
        "parallel_subagents": True,
        "initialized_at": now_iso(),
    }
    if owner is not None:
        cfg = {
            "schema_version": 1,
            "version_policy": "最新版",
            "parallel_subagents": True,
            "owner": owner,
            "initialized_at": cfg["initialized_at"],
        }
    write_json(cfg_path, cfg)
    return False


def cmd_init(home):
    os.makedirs(home, exist_ok=True)
    already = os.path.exists(os.path.join(home, CONFIG_NAME))
    index = load_index(home)
    index, added, changed, removed = run_refresh(home, index)
    ensure_config(home, default_owner(index["skills"]))
    c = count_scopes(index["skills"])
    prefix = "already initialized" if already else "initialized"
    print("%s: %d skills (builtin %d / user %d / connector %d)"
          % (prefix, index["skill_count"], c["builtin"], c["user"], c["connector"]))
    print("%d skills, +%d ~%d -%d" % (index["skill_count"], added, changed, removed))


def cmd_refresh(home):
    os.makedirs(home, exist_ok=True)
    index = load_index(home)
    index, added, changed, removed = run_refresh(home, index)
    ensure_config(home, default_owner(index["skills"]))
    print("%d skills, +%d ~%d -%d" % (index["skill_count"], added, changed, removed))


def _query_tokens(q):
    toks = [t.lower() for t in re.findall(r"[a-zA-Z0-9_]+", q)]
    for ch in q:
        if "\u4e00" <= ch <= "\u9fff":
            toks.append(ch)
    return toks


def _score(entry, toks):
    if not toks:
        return 0
    name = entry["name"].lower()
    summary = entry.get("summary", "").lower()
    domains = " ".join(entry.get("domains", [])).lower()
    aliases = " ".join(entry.get("aliases", [])).lower()
    path = entry["path"].lower()
    score = 0
    for t in toks:
        if not t:
            continue
        if t in name:
            score += 5
        if t in domains or t in aliases:
            score += 3
        if t in summary:
            score += 2
        if t in path:
            score += 1
    return score


def _eglink_query(q):
    norm = re.sub(r"\s+", "", q).lower()
    return any(h in norm for h in EGLINK_QUERY_HINTS)


def _print_query_row(e, cfg_owner):
    tag = "[own] " if is_own(e, cfg_owner) else ""
    print("%s%s\t%s\t%s\t%s" % (tag, e["name"], e["version"], e["scope"], e["summary"][:120]))


def cmd_query(home, query, limit):
    index = load_index(home)
    if index is None:
        err("索引缺失：先运行 egindex init / refresh")
        sys.exit(1)
    cfg = load_config(home) or {}
    cfg_owner = (cfg.get("owner") or "").strip()
    if _eglink_query(query):
        masters = [e for e in index["skills"] if e["name"] == EGLINK_MASTER]
        if masters:
            _print_query_row(masters[0], cfg_owner)
            return
    toks = _query_tokens(query)
    scored = [(_score(e, toks), e) for e in index["skills"]]
    scored = [(s, e) for s, e in scored if s > 0]
    scored.sort(key=lambda x: (0 if is_own(x[1], cfg_owner) else 1, -x[0], x[1]["name"]))
    if limit and limit > 0:
        scored = scored[:limit]
    if not scored:
        print("(no candidates)")
        return
    for _, e in scored:
        _print_query_row(e, cfg_owner)


def cmd_brief(home, scope_filter):
    index = load_index(home)
    if index is None:
        err("索引缺失：先运行 egindex init / refresh")
        sys.exit(1)
    cfg = load_config(home) or {}
    cfg_owner = (cfg.get("owner") or "").strip()
    skills = index["skills"]
    if scope_filter:
        skills = [e for e in skills if e["scope"] == scope_filter]
    order = [s for s in SCOPES] + [s for s in sorted({e["scope"] for e in skills}) if s not in SCOPES]
    by_scope = {}
    for e in skills:
        by_scope.setdefault(e["scope"], []).append(e)
    for scope in order:
        group = by_scope.get(scope)
        if not group:
            continue
        print("## %s (%d)" % (scope, len(group)))
        for e in sorted(group, key=lambda x: (0 if is_own(x, cfg_owner) else 1, x["name"])):
            tag = "[own] " if is_own(e, cfg_owner) else ""
            print("- %s%s v%s — %s" % (tag, e["name"], e["version"], e["summary"][:60]))


def cmd_stat(home):
    index = load_index(home)
    if index is None:
        err("索引缺失：先运行 egindex init / refresh")
        sys.exit(1)
    c = count_scopes(index["skills"])
    print("skills: %d (builtin %d / user %d / connector %d)"
          % (index["skill_count"], c["builtin"], c["user"], c["connector"]))
    cfg = load_config(home) or {}
    cfg_owner = (cfg.get("owner") or "").strip()
    own_count = sum(1 for e in index["skills"] if is_own(e, cfg_owner))
    print("own: %d (config.owner=%s)" % (own_count, cfg_owner or "-"))
    print("updated_at: %s" % index.get("updated_at", "-"))
    roots = index.get("roots", [])
    rtxt = ", ".join("%s=%s" % (r["scope"], r["path"]) for r in roots)
    print("roots: %s" % (rtxt or "-"))
    print("config: version_policy=%s parallel_subagents=%s"
          % (cfg.get("version_policy", "-"), cfg.get("parallel_subagents", "-")))


USAGE = """用法: egindex <command> [选项]

命令:
  init                          初始化 EGDEV_HOME 与默认配置，全量建索引（幂等）
  refresh                       增量刷新索引（缺失时自动全量初始化；补齐缺失的 owner 字段）
  query "<需求>" [--limit N]    按关键词粗筛候选 skill（默认 limit 12，0 不限；自有 [own] 优先）
  brief [--scope SCOPE]         按 scope 分组输出全量紧凑速览（自有 [own] 优先）
  stat                          输出索引计数、own 计数、更新时间、roots 与配置摘要

选项:
  --limit N     query 命中条数（默认 12，0 不限）
  --scope SCOPE user|builtin|connector
  -h, --help    显示本帮助

环境变量:
  EGDEV_HOME          覆盖默认 ~/.egdev
  EGDEV_SKILL_ROOTS   覆盖扫描根，格式 scope=path,scope=path

退出码: 0 成功 · 1 业务失败（索引缺失/损坏）· 2 用法错误
"""


def main(argv):
    args = argv[1:]
    if not args or args[0] in ("-h", "--help"):
        print(USAGE)
        return 0
    cmd = args[0]
    rest = args[1:]
    limit = None
    scope = None
    positional = []
    i = 0
    while i < len(rest):
        a = rest[i]
        if a == "--limit":
            i += 1
            if i >= len(rest):
                err("--limit 缺少数值")
                return 2
            try:
                limit = int(rest[i])
            except ValueError:
                err("--limit 必须是整数")
                return 2
        elif a == "--scope":
            i += 1
            if i >= len(rest):
                err("--scope 缺少值")
                return 2
            scope = rest[i]
        elif a.startswith("--"):
            err("未知选项: %s（见 -h）" % a)
            return 2
        else:
            positional.append(a)
        i += 1

    if limit is not None and limit < 0:
        err("--limit 必须 >= 0")
        return 2
    if scope is not None and scope not in SCOPES:
        err("--scope 只能是 user / builtin / connector")
        return 2
    if limit is not None and cmd != "query":
        err("--limit 仅用于 query")
        return 2
    if scope is not None and cmd != "brief":
        err("--scope 仅用于 brief")
        return 2
    if cmd in ("init", "refresh", "stat", "brief") and positional:
        err("%s 不接受位置参数: %s" % (cmd, " ".join(positional)))
        return 2

    home = home_dir()
    if cmd == "init":
        cmd_init(home)
    elif cmd == "refresh":
        cmd_refresh(home)
    elif cmd == "query":
        if not positional:
            err("query 缺少需求文本")
            return 2
        cmd_query(home, " ".join(positional), limit if limit is not None else 12)
    elif cmd == "brief":
        cmd_brief(home, scope)
    elif cmd == "stat":
        cmd_stat(home)
    else:
        err("未知命令: %s（见 -h）" % cmd)
        return 2
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv))
    except BrokenPipeError:
        try:
            sys.stdout.close()
        except Exception:
            pass
        os._exit(0)
