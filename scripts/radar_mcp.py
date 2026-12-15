#!/usr/bin/env python3
"""Zero-dependency MCP server & CLI client for Embodied AI Radar (stdlib only).

Usage:
  python3 radar_mcp.py                       # run as stdio MCP server (JSON-RPC 2.0)
  python3 radar_mcp.py search "pi0"          # CLI search
  python3 radar_mcp.py trending              # CLI trending snapshot
  python3 radar_mcp.py paper 2406.09246      # CLI paper lookup
  python3 radar_mcp.py feed                  # CLI latest daily arXiv feed
  python3 radar_mcp.py --selftest            # verify MCP protocol & local/remote fetch

Environment variables:
  RADAR_BASE_URL   Base URL (default: https://embodied-ai-radar.com/)
  RADAR_LOCAL_SITE Optional local _site/ directory for offline testing
  RADAR_CACHE_TTL  Disk cache TTL in seconds (default: 3600)
"""
from __future__ import annotations

import argparse
import json
import math
import os
import re
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

BASE_URL = os.environ.get("RADAR_BASE_URL", "https://embodied-ai-radar.com/").rstrip("/") + "/"
FALLBACK_URL = "https://hu-zlatan.github.io/embodied-ai-radar/"
CACHE_DIR = Path(os.environ.get("RADAR_CACHE_DIR", Path.home() / ".cache" / "embodied-ai-radar"))
CACHE_TTL = int(os.environ.get("RADAR_CACHE_TTL", "3600"))
LOCAL_SITE = Path(os.environ["RADAR_LOCAL_SITE"]) if os.environ.get("RADAR_LOCAL_SITE") else None
USER_AGENT = "embodied-ai-radar-mcp/1.0 (+https://embodied-ai-radar.com/)"

ZH = {
    "具身智能": ["embodied"], "具身": ["embodied"], "机器人": ["robot"],
    "机器人智能体": ["robot-use", "rua", "agentic"], "智能体": ["agent", "agentic", "rua"],
    "代码策略": ["code-as-policy", "coding-agent", "coding agent", "harness"], "框架": ["harness", "framework"],
    "机械臂": ["arm", "manipulator"], "操作": ["manipulat"], "操控": ["manipulat"],
    "灵巧抓取": ["dexterous grasp", "dexter"], "灵巧手": ["dexter", "hand"], "灵巧操作": ["dexter"], "灵巧": ["dexter"], "抓取": ["grasp"],
    "视触觉": ["visuotactile", "visual-tactile", "visuo-tactile"], "触觉传感器": ["tactile", "gelsight", "digit"], "触觉": ["tactile", "touch"],
    "人形机器人": ["humanoid"], "人形": ["humanoid"], "双足": ["biped", "humanoid"], "四足": ["quadruped", "legged"], "足式": ["legged"],
    "运动控制": ["locomotion"], "步态": ["gait", "locomotion"], "跑酷": ["parkour"], "全身控制": ["whole-body", "whole body"],
    "双臂": ["bimanual", "dual-arm"], "移动操作": ["mobile manipulation"], "具身导航": ["vln", "navigation"], "导航": ["navigat"],
    "世界动作模型": ["world action model", "world-action", "wam"], "世界动作": ["world-action", "world action", "wam"],
    "世界模型": ["world model"], "视频生成": ["video generation"], "扩散策略": ["diffusion polic"], "扩散": ["diffusion"],
    "流匹配": ["flow matching", "flow-matching"], "强化学习": ["reinforcement", "rl"], "模仿学习": ["imitation", "behavior cloning"],
    "自我改进": ["self-improv", "self-evolv", "rsi"], "自进化": ["self-evolv", "self-improv", "rsi"], "记忆": ["memory"],
    "大模型": ["llm", "language model", "foundation model"], "视觉语言模型": ["vlm", "vision-language model"],
    "视觉语言动作": ["vla", "vision-language-action"], "虚实迁移": ["sim-to-real", "sim2real"], "仿真": ["simulat"],
    "数据集": ["dataset"], "基准": ["benchmark"], "遥操作": ["teleop"], "开源": ["open-source", "open source"],
    "低成本": ["low-cost", "low cost"], "硬件": ["hardware"], "力控": ["force control", "impedance"], "综述": ["survey"],
}
ZH_KEYS = sorted(ZH.keys(), key=len, reverse=True)
CJK_RE = re.compile(r"[\u3400-\u9fff]")
SHORT_ASCII_RE = re.compile(r"^[a-z0-9]{1,3}$")
GENERIC_ZH = {"机器人", "具身", "具身智能"}

_MEM_CACHE: dict[str, tuple[float, dict]] = {}


def _norm(s: str) -> str:
    s = str(s or "").lower()
    s = re.sub(r"π\*?", "pi", s)
    return s.replace("ψ", "psi").replace("λ", "lambda")


def _with_spaced(s: str) -> str:
    n = _norm(s)
    return f"{n} {n.replace('-', ' ')}" if "-" in n else n


def _repo_text(u: str | None) -> str:
    if not u:
        return ""
    m = re.search(r"github\.com/([^/?#]+/[^/?#]+)", u, re.I)
    if not m:
        return ""
    slug = m.group(1).rstrip("/").lower()
    return f"{slug} {re.sub(r'[-_/]+', ' ', slug)}"


def _fetch_json(rel_path: str, local_site: Path | None = None, refresh: bool = False) -> dict:
    site = local_site or LOCAL_SITE
    if site is not None:
        return json.loads((site / rel_path).read_text(encoding="utf-8"))
    now = time.time()
    if not refresh and rel_path in _MEM_CACHE and now - _MEM_CACHE[rel_path][0] < CACHE_TTL:
        return _MEM_CACHE[rel_path][1]
    cache_file = CACHE_DIR / rel_path
    if not refresh and cache_file.exists() and now - cache_file.stat().st_mtime < CACHE_TTL:
        data = json.loads(cache_file.read_text(encoding="utf-8"))
        _MEM_CACHE[rel_path] = (now, data)
        return data
    last_err: Exception | None = None
    for base in (BASE_URL, FALLBACK_URL):
        try:
            req = urllib.request.Request(base + rel_path, headers={"User-Agent": USER_AGENT})
            with urllib.request.urlopen(req, timeout=30) as resp:
                raw = resp.read().decode("utf-8")
            data = json.loads(raw)
            try:
                cache_file.parent.mkdir(parents=True, exist_ok=True)
                cache_file.write_text(raw, encoding="utf-8")
            except OSError:
                pass
            _MEM_CACHE[rel_path] = (now, data)
            return data
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as e:
            last_err = e
    raise RuntimeError(f"Failed to fetch {rel_path}: {last_err}")


def _query_groups(text: str) -> list[list[str]]:
    groups: list[list[str]] = []
    for tok in _norm(text).split():
        if not CJK_RE.search(tok):
            alts = [tok]
            if "-" in tok:
                alts.append(tok.replace("-", " "))
            groups.append(alts)
            continue
        if tok in ZH:
            groups.append([tok] + ZH[tok])
            continue
        found: list[list[str]] = []
        i = 0
        while i < len(tok):
            hit = None
            for k in ZH_KEYS:
                if tok.startswith(k, i):
                    hit = k
                    break
            if hit:
                found.append([hit] + ZH[hit])
                i += len(hit)
            else:
                i += 1
        specific = [g for g in found if g[0] not in GENERIC_ZH]
        if specific:
            found = specific
        groups.extend(found if found else [[tok]])
    return groups


def _compile_matcher(term: str):
    t = _norm(term).strip()
    if not t:
        return None
    if SHORT_ASCII_RE.match(t):
        re_w = re.compile(r"(?:^|[^a-z0-9])" + re.escape(t) + r"(?:$|[^a-z0-9])")
        return (t, lambda s, r=re_w: bool(r.search(s)), re_w)
    re_w = None if CJK_RE.search(t) else re.compile(r"(?:^|[^a-z0-9])" + re.escape(t) + r"(?:$|[^a-z0-9])")
    return (t, lambda s, sub=t: sub in s, re_w)


def _score_item(it: dict, groups: list[list[tuple]], raw_norm: str) -> float:
    repo = _repo_text(it.get("c")) or _repo_text(it.get("l")) or _repo_text(it.get("p"))
    repo_slug = repo.split(" ")[0] if repo else ""
    t_str = _with_spaced(" ".join(x for x in (it.get("t"), it.get("al")) if x))
    id_str = _norm(" ".join(x for x in (it.get("a"), it.get("id"), str(it.get("id", "")).replace(".", "-"), repo) if x))
    tg_str = _with_spaced(" ".join(it.get("tg") or []))
    meta_str = _with_spaced(" ".join(x for x in (it.get("o"), it.get("au"), it.get("v"), it.get("pc")) if x))
    body_str = _with_spaced(" ".join(x for x in (it.get("en"), it.get("zh"), it.get("ab"), it.get("p"), it.get("pj")) if x))
    full_str = f"{t_str} {id_str} {tg_str} {meta_str} {body_str}"
    if not groups:
        return 0.0
    score = 0.0
    if raw_norm:
        raw_nodot = raw_norm.replace(".", "-")
        if (it.get("a") and (it["a"] == raw_norm or it["a"].replace(".", "-") == raw_nodot)) or it.get("id") == raw_norm:
            score += 160.0
        if repo_slug and (repo_slug == raw_norm or repo_slug.split("/")[-1] == raw_norm):
            score += 140.0
        if t_str == raw_norm or t_str.startswith(raw_norm + ":") or t_str.startswith(raw_norm + " "):
            score += 120.0
        elif " " in raw_norm and raw_norm in t_str:
            score += 45.0
    for g in groups:
        best = 0.0
        for t, fn, wre in g:
            if not fn(full_str):
                continue
            s = 0.0
            if fn(id_str):
                s = max(s, 85.0)
            if fn(t_str):
                if t_str.startswith(t) or t_str.startswith(t + ":"):
                    s = max(s, 75.0)
                elif wre is None or wre.search(t_str):
                    s = max(s, 62.0)
                else:
                    s = max(s, 40.0)
            if fn(tg_str):
                s = max(s, 30.0)
            if fn(meta_str):
                s = max(s, 22.0)
            if fn(body_str):
                s = max(s, 10.0)
            if s > best:
                best = s
        if best <= 0.0:
            return -1.0
        score += best
    if it.get("k") == "c":
        score += 8.0 + float(it.get("h") or 0) * 5.0
    if it.get("s"):
        score += math.log10(it["s"] + 1) * 3.0
    if it.get("u"):
        score += math.log10(it["u"] + 1) * 2.0
    return score


def _format_item(it: dict) -> dict:
    if it.get("k") == "c":
        slug = str(it["id"]).replace(".", "-")
        out = {
            "source": "curated",
            "id": it["id"],
            "title": it["t"],
            "year": it.get("y"),
            "type": it.get("ty"),
            "rating": it.get("h", 0),
            "topics": it.get("tp", []),
            "robot_types": it.get("em", []),
            "takeaway_en": it.get("en", ""),
            "takeaway_zh": it.get("zh", ""),
            "page": f"{BASE_URL}e/{slug}.html",
        }
        if it.get("a"):
            out["arxiv"] = it["a"]
            out["arxiv_url"] = f"https://arxiv.org/abs/{it['a']}"
        for src_k, dst_k in (("o", "org"), ("au", "authors"), ("v", "venue"), ("c", "code"), ("p", "project"), ("s", "github_stars"), ("u", "hf_upvotes")):
            if it.get(src_k) is not None:
                out[dst_k] = it[src_k]
        return out
    out = {
        "source": "daily_feed",
        "arxiv": it["id"],
        "title": it["t"],
        "published": it.get("d", ""),
        "authors": it.get("au", ""),
        "topics": it.get("tp", []),
        "robot_types": it.get("em", []),
        "arxiv_url": f"https://arxiv.org/abs/{it['id']}",
    }
    for src_k, dst_k in (("v", "venue"), ("c", "code"), ("pj", "project"), ("s", "github_stars"), ("u", "hf_upvotes"), ("ab", "abstract")):
        if it.get(src_k) is not None:
            out[dst_k] = it[src_k]
    return out


def tool_search(args: dict, local_site: Path | None = None) -> dict:
    data = _fetch_json("data/index.json", local_site=local_site)
    query = str(args.get("query") or "").strip()
    topic = str(args.get("topic") or "").strip()
    robot = str(args.get("robot") or "").strip()
    venue = str(args.get("venue") or "").strip()
    source = str(args.get("source") or "").strip()
    has_code = bool(args.get("has_code"))
    sort_mode = str(args.get("sort") or "relevance").strip()
    limit = max(1, min(50, int(args.get("limit") or 15)))

    raw_norm = _norm(query).strip()
    groups = [[m for m in (_compile_matcher(t) for t in g) if m] for g in _query_groups(query)]
    scored = []
    for it in data["items"]:
        if topic and topic not in (it.get("tp") or []):
            continue
        if robot and robot not in (it.get("em") or []):
            continue
        if venue:
            v = str(it.get("v") or "")
            if not v or (venue != "*" and v != venue and not v.startswith(venue + " ")):
                continue
        if source in ("c", "curated") and it.get("k") != "c":
            continue
        if source in ("f", "feed", "daily_feed") and it.get("k") != "f":
            continue
        if has_code and not it.get("c"):
            continue
        sc = _score_item(it, groups, raw_norm) if groups else 0.0
        if sc < 0:
            continue
        scored.append((sc, it))

    def sort_key(pair: tuple[float, dict]):
        sc, it = pair
        if sort_mode == "stars":
            return (-(it.get("s") if it.get("s") is not None else -1), -sc)
        if sort_mode == "hf":
            return (-(it.get("u") or 0), -sc)
        if sort_mode == "new":
            d = str(it.get("d") or it.get("y") or "")
            return (0, d, sc)  # reversed below
        return (-(sc if groups else 0.0), 0 if it.get("k") == "c" else 1, -(it.get("h") or 0), -(int(it.get("y") or 0)), str(it.get("t", "")))

    if sort_mode == "new":
        scored.sort(key=lambda pair: (str(pair[1].get("d") or pair[1].get("y") or ""), pair[0]), reverse=True)
    else:
        scored.sort(key=sort_key)

    return {
        "built": data.get("built"),
        "query": query,
        "total_matches": len(scored),
        "returned": min(len(scored), limit),
        "results": [_format_item(it) for _, it in scored[:limit]],
    }


def tool_trending(args: dict, local_site: Path | None = None) -> dict:
    data = _fetch_json("api/v1/trending.json", local_site=local_site)
    section = str(args.get("section") or "all").strip()
    limit = max(1, min(30, int(args.get("limit") or 10)))
    keys = {"hf": "hf_upvoted", "rising": "rising_repos", "starred": "most_starred_repos", "picks": "latest_picks"}
    if section in keys:
        k = keys[section]
        return {"built": data.get("built"), "section": section, "items": (data.get(k) or [])[:limit]}
    return {
        "built": data.get("built"),
        "latest_feed_date": data.get("latest_feed_date"),
        "hf_upvoted": (data.get("hf_upvoted") or [])[:limit],
        "rising_repos": (data.get("rising_repos") or [])[:limit],
        "most_starred_repos": (data.get("most_starred_repos") or [])[:limit],
        "latest_picks": (data.get("latest_picks") or [])[:limit],
    }


def tool_paper_detail(args: dict, local_site: Path | None = None) -> dict:
    aid = re.sub(r"^(?:arxiv[:\-]|https?://arxiv\.org/(?:abs|pdf)/)", "", str(args.get("arxiv_id") or "").strip(), flags=re.I)
    aid = re.sub(r"v\d+$", "", aid).replace("-", ".")
    row = None
    m_ym = re.match(r"^(\d{4})\.", aid)
    if m_ym:
        try:
            shard = _fetch_json(f"api/v1/by-arxiv/{m_ym.group(1)}.json", local_site=local_site)
            row = (shard.get("papers") or {}).get(aid)
        except Exception:
            row = None
    if row is None:
        by_arxiv = _fetch_json("api/v1/by-arxiv.json", local_site=local_site)
        row = (by_arxiv.get("papers") or {}).get(aid)
    if row:
        return {
            "found": True,
            "source": "curated",
            "arxiv": aid,
            "arxiv_url": f"https://arxiv.org/abs/{aid}",
            "title": row["t"],
            "year": row["y"],
            "rating": row["r"],
            "topics": row["tp"],
            "takeaway_en": row["en"],
            "takeaway_zh": row["zh"],
            "page": row["p"],
            "code": row.get("c"),
            "github_stars": row.get("s"),
            "venue": row.get("v"),
            "hf_upvotes": row.get("hf"),
        }
    idx = _fetch_json("data/index.json", local_site=local_site)
    for it in idx["items"]:
        if it.get("a") == aid or it.get("id") == aid:
            return {"found": True, **_format_item(it)}
    return {"found": False, "arxiv": aid}


def tool_daily_feed(args: dict, local_site: Path | None = None) -> dict:
    date = str(args.get("date") or "").strip()
    topic = str(args.get("topic") or "").strip()
    has_code = bool(args.get("has_code"))
    limit = max(1, min(50, int(args.get("limit") or 20)))
    rel = f"api/v1/feed/{date}.json" if re.match(r"^\d{4}-\d{2}-\d{2}$", date) else "api/v1/feed/latest.json"
    data = _fetch_json(rel, local_site=local_site)
    items = data.get("items") or []
    if topic:
        items = [p for p in items if topic in (p.get("topics") or [])]
    if has_code:
        items = [p for p in items if p.get("code")]
    return {
        "date": data.get("date"),
        "total_in_day": data.get("count"),
        "matched": len(items),
        "items": items[:limit],
    }


MCP_TOOLS = [
    {
        "name": "radar_search",
        "description": "Search Embodied AI Radar's 2,000+ curated papers/code/datasets and 4,700+ recent arXiv robotics papers (EN/ZH, supports pi0/π0, repo names, authors, and filters).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "Search keywords in English or Chinese, arXiv ID, author name, or GitHub repo."},
                "topic": {"type": "string", "description": "Topic ID: vla, manipulation, tactile, locomotion, world-models, navigation, perception, control, learning, sim, datasets, hardware."},
                "robot": {"type": "string", "description": "Robot type: arm, hand, humanoid, legged, mobile, aerial, driving, underwater, soft."},
                "venue": {"type": "string", "description": "Venue series or name (e.g., CoRL, RSS, ICRA, NeurIPS, or '*' for any accepted venue)."},
                "source": {"type": "string", "enum": ["all", "curated", "feed"], "description": "Filter by curated index or daily arXiv feed."},
                "has_code": {"type": "boolean", "description": "Only return entries with a public code repository."},
                "sort": {"type": "string", "enum": ["relevance", "new", "stars", "hf"], "description": "Sort mode (default: relevance)."},
                "limit": {"type": "integer", "minimum": 1, "maximum": 50, "default": 15},
            },
        },
    },
    {
        "name": "radar_trending",
        "description": "Get trending embodied AI research: Hugging Face Daily Papers upvotes, GitHub 7-day rising repos, most-starred open-source robotics repos, and newest curated picks.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "section": {"type": "string", "enum": ["all", "hf", "rising", "starred", "picks"], "default": "all"},
                "limit": {"type": "integer", "minimum": 1, "maximum": 30, "default": 10},
            },
        },
    },
    {
        "name": "radar_paper_detail",
        "description": "Look up a robotics paper by arXiv ID to get its curated rating, EN/ZH takeaways, verified code repo, GitHub stars, venue, and canonical radar page.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "arxiv_id": {"type": "string", "description": "arXiv identifier such as '2406.09246' or '2410.24164'."},
            },
            "required": ["arxiv_id"],
        },
    },
    {
        "name": "radar_daily_feed",
        "description": "Fetch the latest (or specific YYYY-MM-DD) daily arXiv embodied AI & robotics paper intake, optionally filtered by topic or code availability.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "date": {"type": "string", "description": "Optional YYYY-MM-DD date (defaults to latest intake)."},
                "topic": {"type": "string", "description": "Optional topic ID filter."},
                "has_code": {"type": "boolean", "description": "Only papers with public code."},
                "limit": {"type": "integer", "minimum": 1, "maximum": 50, "default": 20},
            },
        },
    },
]


def _handle_rpc(msg: dict, local_site: Path | None = None) -> dict | None:
    mid = msg.get("id")
    method = msg.get("method", "")
    params = msg.get("params") or {}
    if method == "notifications/initialized":
        return None
    if method == "initialize":
        return {
            "jsonrpc": "2.0",
            "id": mid,
            "result": {
                "protocolVersion": "2024-11-05",
                "capabilities": {"tools": {}},
                "serverInfo": {"name": "embodied-ai-radar", "version": "1.0.0"},
            },
        }
    if method == "ping":
        return {"jsonrpc": "2.0", "id": mid, "result": {}}
    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": mid, "result": {"tools": MCP_TOOLS}}
    if method == "tools/call":
        name = params.get("name")
        args = params.get("arguments") or {}
        dispatch = {
            "radar_search": tool_search,
            "radar_trending": tool_trending,
            "radar_paper_detail": tool_paper_detail,
            "radar_daily_feed": tool_daily_feed,
        }
        fn = dispatch.get(name)
        if not fn:
            return {"jsonrpc": "2.0", "id": mid, "error": {"code": -32601, "message": f"Unknown tool: {name}"}}
        try:
            res = fn(args, local_site=local_site)
            return {
                "jsonrpc": "2.0",
                "id": mid,
                "result": {"content": [{"type": "text", "text": json.dumps(res, ensure_ascii=False, indent=2)}]},
            }
        except Exception as e:
            return {
                "jsonrpc": "2.0",
                "id": mid,
                "result": {"isError": True, "content": [{"type": "text", "text": f"Error: {e}"}]},
            }
    if mid is None:
        return None
    return {"jsonrpc": "2.0", "id": mid, "error": {"code": -32601, "message": f"Method not found: {method}"}}


def _serve_stdio(local_site: Path | None = None) -> int:
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            msg = json.loads(line)
        except json.JSONDecodeError as e:
            out = {"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": str(e)}}
            sys.stdout.write(json.dumps(out, ensure_ascii=False) + "\n")
            sys.stdout.flush()
            continue
        resp = _handle_rpc(msg, local_site=local_site)
        if resp is not None:
            sys.stdout.write(json.dumps(resp, ensure_ascii=False) + "\n")
            sys.stdout.flush()
    return 0


def _selftest(local_site: Path | None = None) -> int:
    init = _handle_rpc({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}}, local_site=local_site)
    assert init and init["result"]["serverInfo"]["name"] == "embodied-ai-radar"
    tools = _handle_rpc({"jsonrpc": "2.0", "id": 2, "method": "tools/list"}, local_site=local_site)
    names = [t["name"] for t in tools["result"]["tools"]]
    assert names == ["radar_search", "radar_trending", "radar_paper_detail", "radar_daily_feed"], names
    r1 = json.loads(_handle_rpc({"jsonrpc": "2.0", "id": 3, "method": "tools/call",
                                 "params": {"name": "radar_search", "arguments": {"query": "pi0", "limit": 5}}}, local_site=local_site)["result"]["content"][0]["text"])
    assert r1["results"] and "2410.24164" in [x.get("arxiv") for x in r1["results"][:3]], r1["results"][:3]
    r2 = json.loads(_handle_rpc({"jsonrpc": "2.0", "id": 4, "method": "tools/call",
                                 "params": {"name": "radar_paper_detail", "arguments": {"arxiv_id": "2406.09246"}}}, local_site=local_site)["result"]["content"][0]["text"])
    assert r2["found"] and "OpenVLA" in r2["title"] and "/e/arxiv-2406-09246.html" in r2["page"], r2
    r3 = json.loads(_handle_rpc({"jsonrpc": "2.0", "id": 5, "method": "tools/call",
                                 "params": {"name": "radar_trending", "arguments": {"limit": 3}}}, local_site=local_site)["result"]["content"][0]["text"])
    assert r3["latest_picks"] and r3["most_starred_repos"], r3
    r4 = json.loads(_handle_rpc({"jsonrpc": "2.0", "id": 6, "method": "tools/call",
                                 "params": {"name": "radar_daily_feed", "arguments": {"limit": 3}}}, local_site=local_site)["result"]["content"][0]["text"])
    assert r4["items"], r4
    print(f"MCP selftest OK: {len(names)} tools, pi0 top1={r1['results'][0]['title'][:45]!r}, feed={r4['date']} ({r4['total_in_day']} papers)")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Embodied AI Radar MCP server & CLI")
    ap.add_argument("--local-site", type=Path, help="Read static files from a local _site/ directory")
    ap.add_argument("--selftest", action="store_true", help="Run protocol & tool self-test")
    sub = ap.add_subparsers(dest="cmd")

    sp = sub.add_parser("search")
    sp.add_argument("query", nargs="?", default="")
    sp.add_argument("--topic", default="")
    sp.add_argument("--robot", default="")
    sp.add_argument("--venue", default="")
    sp.add_argument("--source", default="all")
    sp.add_argument("--has-code", action="store_true")
    sp.add_argument("--sort", default="relevance")
    sp.add_argument("--limit", type=int, default=10)

    tp = sub.add_parser("trending")
    tp.add_argument("--section", default="all")
    tp.add_argument("--limit", type=int, default=10)

    pp = sub.add_parser("paper")
    pp.add_argument("arxiv_id")

    fp = sub.add_parser("feed")
    fp.add_argument("--date", default="")
    fp.add_argument("--topic", default="")
    fp.add_argument("--has-code", action="store_true")
    fp.add_argument("--limit", type=int, default=15)

    ns = ap.parse_args()
    if ns.selftest:
        return _selftest(local_site=ns.local_site)
    if ns.cmd == "search":
        print(json.dumps(tool_search(vars(ns), local_site=ns.local_site), ensure_ascii=False, indent=2))
        return 0
    if ns.cmd == "trending":
        print(json.dumps(tool_trending(vars(ns), local_site=ns.local_site), ensure_ascii=False, indent=2))
        return 0
    if ns.cmd == "paper":
        print(json.dumps(tool_paper_detail(vars(ns), local_site=ns.local_site), ensure_ascii=False, indent=2))
        return 0
    if ns.cmd == "feed":
        print(json.dumps(tool_daily_feed(vars(ns), local_site=ns.local_site), ensure_ascii=False, indent=2))
        return 0
    return _serve_stdio(local_site=ns.local_site)


if __name__ == "__main__":
    sys.exit(main())
