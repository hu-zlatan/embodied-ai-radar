"""Generate AI-agent-native static assets into _site/ alongside the HTML site.

Outputs (all 100% static, identical on EdgeOne and GitHub Pages):
- /llms.txt                      Concise llmstxt.org navigation guide for AI agents
- /latest.md                     Single-file weekly snapshot (picks + HF + rising + latest arXiv)
- /topics/<id>.md                Clean Markdown mirror per topic (rated + newest entries)
- /venues/<slug>.md              Clean Markdown mirror per conference/journal
- /robots/<id>.md                Clean Markdown mirror per robot embodiment
- /digest/<week>.md              Direct Markdown copy of each weekly digest
- /api/v1/manifest.json          Self-describing API index, enums and field schema
- /api/v1/trending.json          HF upvotes, GitHub 7-day rising, most-starred, latest picks
- /api/v1/picks-recent.json      Curated picks added in the last 30 days
- /api/v1/feed/latest.json       Most recent daily arXiv intake
- /api/v1/feed/<date>.json       Per-day arXiv intake (last 30 days)
- /api/v1/topics/<id>.json       Per-topic curated + recent feed entries
- /api/v1/venues/<slug>.json     Per-venue curated + accepted feed entries
- /api/v1/by-arxiv.json          Compact arXiv-ID lookup map for fast citation verification
- /skill/SKILL.md                Installable Agent Skill instructions
- /skill/radar_mcp.py            Zero-dependency local MCP server / CLI client
"""
from __future__ import annotations

import datetime as dt
import json
import re
import shutil
from pathlib import Path

from radar import ROOT, entry_slug

SITE_URL = "https://embodied-ai-radar.com/"
REPO_URL = "https://github.com/hu-zlatan/embodied-ai-radar"
FEED_JSON_DAYS = 30
MD_UNRATED_LIMIT = 40
MD_FEED_LIMIT = 20


def _plain(t: str) -> str:
    return re.sub(r"\$([πΨλ])_\{?([^}$]+)\}?\$", r"\1\2", str(t or "")).strip()


def _dump_json(path: Path, obj: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")


def _curated_record(e: dict, repo_stat_fn, meta: dict) -> dict:
    st = repo_stat_fn(e) or {}
    m = meta.get(e.get("arxiv") or "") or {}
    rec = {
        "id": e["id"],
        "slug": entry_slug(e["id"]),
        "title": _plain(e["title"]),
        "type": e.get("type"),
        "year": e.get("year"),
        "rating": e.get("rating", 0),
        "topics": e["topics"],
        "robot_types": e.get("emb") or [],
        "tags": e.get("tags") or [],
        "takeaway_en": e["takeaway_en"],
        "takeaway_zh": e["takeaway_zh"],
        "page": f"{SITE_URL}e/{entry_slug(e['id'])}.html",
    }
    if e.get("arxiv"):
        rec["arxiv"] = e["arxiv"]
        rec["arxiv_url"] = f"https://arxiv.org/abs/{e['arxiv']}"
    if e.get("url"):
        rec["url"] = e["url"]
    if e.get("code"):
        rec["code"] = e["code"]
    if e.get("project"):
        rec["project"] = e["project"]
    if e.get("org"):
        rec["org"] = e["org"]
    if e.get("venue"):
        rec["venue"] = str(e["venue"])
    if e.get("honor"):
        rec["honor"] = e["honor"]
    if e.get("added"):
        rec["added"] = str(e["added"])
    if m.get("authors"):
        rec["authors"] = m["authors"][:8]
    if st.get("stars") is not None:
        rec["github_stars"] = st["stars"]
    if st.get("license"):
        rec["code_license"] = st["license"]
    if e.get("hf"):
        rec["hf_upvotes"] = e["hf"]["upvotes"]
    return rec


def _feed_record(p: dict, venue_fn, honor_fn) -> dict:
    rec = {
        "id": p["id"],
        "title": _plain(p["title"]),
        "published": p.get("published", ""),
        "primary": p.get("primary", ""),
        "authors": (p.get("authors") or [])[:8],
        "topics": p.get("topics") or [],
        "robot_types": p.get("emb") or [],
        "arxiv_url": f"https://arxiv.org/abs/{p['id']}",
        "abstract": (p.get("abstract") or "")[:360],
    }
    if p.get("code"):
        rec["code"] = p["code"][0]
        if p.get("stars") is not None:
            rec["github_stars"] = p["stars"]
    if p.get("project"):
        rec["project"] = p["project"][0]
    v = venue_fn(p)
    if v:
        rec["venue"] = v
    h = honor_fn(p)
    if h:
        rec["honor"] = h
    if p.get("hf"):
        rec["hf_upvotes"] = p["hf"]["upvotes"]
    return rec


def _md_curated_line(e: dict, repo_stat_fn) -> str:
    stars_rating = "★" * e.get("rating", 0)
    prefix = f"[{stars_rating}] " if stars_rating else ""
    main = f"https://arxiv.org/abs/{e['arxiv']}" if e.get("arxiv") else (e.get("url") or e.get("code") or e.get("project") or "")
    meta_bits = [str(e["year"])]
    if e.get("org"):
        meta_bits.append(str(e["org"]))
    if e.get("venue"):
        v = str(e["venue"]) + (f" ({e['honor']})" if e.get("honor") else "")
        meta_bits.append(v)
    st = repo_stat_fn(e) or {}
    links = [f"[details]({SITE_URL}e/{entry_slug(e['id'])}.html)"]
    if e.get("code"):
        gh = f" ({st['stars']:,}★)" if st.get("stars") is not None else ""
        links.append(f"[code]({e['code']}){gh}")
    if e.get("project"):
        links.append(f"[project]({e['project']})")
    if e.get("hf"):
        links.append(f"HF ▲{e['hf']['upvotes']}")
    return (
        f"- {prefix}**[{_plain(e['title'])}]({main})** ({' · '.join(meta_bits)}) — "
        f"{e['takeaway_en']} / {e['takeaway_zh']} · {' · '.join(links)}"
    )


def _md_feed_line(p: dict, venue_fn) -> str:
    bits = [p.get("published", "")]
    v = venue_fn(p)
    if v:
        bits.append(v)
    links = [f"[arXiv](https://arxiv.org/abs/{p['id']})"]
    if p.get("code"):
        gh = f" ({p['stars']:,}★)" if p.get("stars") is not None else ""
        links.append(f"[code]({p['code'][0]}){gh}")
    if p.get("project"):
        links.append(f"[project]({p['project'][0]})")
    if p.get("hf"):
        links.append(f"HF ▲{p['hf']['upvotes']}")
    return f"- **[{_plain(p['title'])}](https://arxiv.org/abs/{p['id']})** ({' · '.join(b for b in bits if b)}) · {' · '.join(links)}"


def write_agent_assets(
    *,
    out: Path,
    today: dt.date,
    topics: list[dict],
    embs: list[dict],
    entries: list[dict],
    feed: list[dict],
    by_topic: dict[str, list[dict]],
    feed_by_topic: dict[str, list[dict]],
    by_emb: dict[str, list[dict]],
    feed_by_emb: dict[str, list[dict]],
    venues: dict[str, dict],
    vkeys: list[str],
    venue_slug_fn,
    lab_list: list[dict],
    by_lab: dict[str, list[dict]],
    digests: list[Path],
    meta: dict,
    stats: dict,
    by_repo: dict[str, dict],
    gains: dict[str, int],
    span: int,
    repo_stat_fn,
    paper_venue_fn,
    paper_honor_fn,
) -> dict[str, int]:
    """Build /llms.txt, Markdown mirrors, /api/v1/ JSON endpoints, and /skill/ files."""
    api = out / "api" / "v1"
    api.mkdir(parents=True, exist_ok=True)
    latest_date = feed[0]["published"] if feed else today.isoformat()

    # ---- 1. /api/v1/trending.json
    hf_cut = (today - dt.timedelta(days=14)).isoformat()
    cur_by_arxiv = {str(e["arxiv"]): e for e in entries if e.get("arxiv")}
    hf_map: dict[str, dict] = {}
    for p in feed:
        if p.get("hf") and str(p["hf"].get("date", "")) >= hf_cut:
            hf_map[p["id"]] = {
                "arxiv": p["id"], "title": _plain(p["title"]), "upvotes": p["hf"]["upvotes"],
                "hf_date": p["hf"].get("date"), "url": f"https://arxiv.org/abs/{p['id']}",
                "code": (p.get("code") or [None])[0], "topics": p.get("topics") or [],
            }
    for a, e in cur_by_arxiv.items():
        if e.get("hf") and str(e["hf"].get("date", "")) >= hf_cut:
            hf_map[a] = {
                "arxiv": a, "id": e["id"], "title": _plain(e["title"]), "upvotes": e["hf"]["upvotes"],
                "hf_date": e["hf"].get("date"), "page": f"{SITE_URL}e/{entry_slug(e['id'])}.html",
                "code": e.get("code"), "topics": e["topics"],
                "takeaway_en": e["takeaway_en"], "takeaway_zh": e["takeaway_zh"],
            }
    hf_top = sorted(hf_map.values(), key=lambda x: (-x["upvotes"], x["arxiv"]))[:20]

    owner_of: dict[str, dict] = {}
    for p in feed:
        for u in p.get("code") or []:
            k = u.split("github.com/", 1)[-1].rstrip("/").lower() if "github.com/" in u else ""
            if k and k not in owner_of:
                owner_of[k] = {"repo": k, "code": u, "title": _plain(p["title"]),
                               "arxiv": p["id"], "url": f"https://arxiv.org/abs/{p['id']}"}
    for k, e in by_repo.items():
        owner_of[k] = {"repo": k, "code": e["code"], "title": _plain(e["title"]),
                       "arxiv": e.get("arxiv"), "page": f"{SITE_URL}e/{entry_slug(e['id'])}.html",
                       "takeaway_en": e["takeaway_en"]}
    rising_top = [
        dict(owner_of[k], stars_gained=g, stars=(stats.get(k) or {}).get("stars"))
        for g, k in sorted(((g, k) for k, g in gains.items() if g > 0 and k in owner_of), reverse=True)[:20]
    ]
    popular_top = [
        {
            "repo": k, "code": e["code"], "stars": stats[k]["stars"], "stars_gained": gains.get(k, 0),
            "license": stats[k].get("license"), "title": _plain(e["title"]),
            "page": f"{SITE_URL}e/{entry_slug(e['id'])}.html", "topics": e["topics"],
            "takeaway_en": e["takeaway_en"],
        }
        for k, e in sorted(by_repo.items(), key=lambda x: (-stats[x[0]]["stars"], x[0]))[:30]
    ]

    picks_all = sorted((e for e in entries if e.get("added")), key=lambda e: (str(e["added"]), e.get("rating", 0), e["id"]), reverse=True)
    picks_7_cut = (today - dt.timedelta(days=7)).isoformat()
    picks_recent = [_curated_record(e, repo_stat_fn, meta) for e in picks_all[:80]]
    picks_latest = picks_recent[:25]

    _dump_json(api / "trending.json", {
        "schema": "embodied-ai-radar.trending.v1",
        "built": today.isoformat(),
        "latest_feed_date": latest_date,
        "rising_window_days": span,
        "hf_upvoted": hf_top,
        "rising_repos": rising_top,
        "most_starred_repos": popular_top,
        "latest_picks": picks_latest,
    })

    # ---- 2. /api/v1/picks-recent.json (compact: newest 80 curated picks, ~80 KB)
    _dump_json(api / "picks-recent.json", {
        "schema": "embodied-ai-radar.picks.v1",
        "built": today.isoformat(),
        "count": len(picks_recent),
        "total_picks": len(picks_all),
        "items": picks_recent,
    })

    # ---- 3. /api/v1/feed/latest.json and per-day feed/<date>.json
    all_days = sorted({p["published"] for p in feed if p.get("published")}, reverse=True)
    feed_days_written = []
    for i, d in enumerate(all_days[:FEED_JSON_DAYS]):
        day_ps = [p for p in feed if p.get("published") == d]
        day_ps = [p for p in day_ps if p.get("code")] + [p for p in day_ps if not p.get("code")]
        payload = {
            "schema": "embodied-ai-radar.feed-day.v1",
            "date": d,
            "count": len(day_ps),
            "with_code": sum(1 for p in day_ps if p.get("code")),
            "items": [_feed_record(p, paper_venue_fn, paper_honor_fn) for p in day_ps],
        }
        _dump_json(api / "feed" / f"{d}.json", payload)
        if i == 0:
            _dump_json(api / "feed" / "latest.json", payload)
        feed_days_written.append(d)

    # ---- 4. /api/v1/topics/<id>.json + /topics/<id>.md
    for t in topics:
        tid = t["id"]
        cur_sorted = sorted(by_topic[tid], key=lambda e: str(e.get("added") or ""), reverse=True)
        cur_sorted.sort(key=lambda e: (-e["rating"], -int(e["year"]), e["title"].lower()))
        recent_fp = feed_by_topic[tid][:30]
        _dump_json(api / "topics" / f"{tid}.json", {
            "schema": "embodied-ai-radar.topic.v1",
            "built": today.isoformat(),
            "id": tid,
            "en": t["en"],
            "zh": t["zh"],
            "desc_en": t["desc_en"],
            "desc_zh": t["desc_zh"],
            "html_url": f"{SITE_URL}topics/{tid}.html",
            "md_url": f"{SITE_URL}topics/{tid}.md",
            "curated_count": len(cur_sorted),
            "curated": [_curated_record(e, repo_stat_fn, meta) for e in cur_sorted],
            "recent_arxiv": [_feed_record(p, paper_venue_fn, paper_honor_fn) for p in recent_fp],
        })

        rated = [e for e in cur_sorted if e["rating"] > 0]
        unrated = sorted((e for e in cur_sorted if e["rating"] == 0),
                         key=lambda e: (str(e.get("added") or ""), int(e["year"]), e["title"]), reverse=True)
        md_lines = [
            f"# {t['en']} · {t['zh']}",
            "",
            f"> {t['desc_en']}",
            f"> {t['desc_zh']}",
            "",
            f"- Built: {today.isoformat()} · Total curated: {len(cur_sorted)} · Full JSON: {SITE_URL}api/v1/topics/{tid}.json · Web: {SITE_URL}topics/{tid}.html",
            "",
        ]
        if rated:
            md_lines += [f"## Rated entries ({len(rated)})", ""]
            md_lines += [_md_curated_line(e, repo_stat_fn) for e in rated]
            md_lines.append("")
        shown_unrated = unrated[:MD_UNRATED_LIMIT]
        if shown_unrated:
            md_lines += [f"## Recent curated entries (showing {len(shown_unrated)} of {len(unrated)})", ""]
            md_lines += [_md_curated_line(e, repo_stat_fn) for e in shown_unrated]
            if len(unrated) > len(shown_unrated):
                md_lines.append(f"\n_All {len(cur_sorted)} curated entries in JSON: {SITE_URL}api/v1/topics/{tid}.json_")
            md_lines.append("")
        if recent_fp[:MD_FEED_LIMIT]:
            md_lines += [f"## Recent arXiv feed ({min(len(recent_fp), MD_FEED_LIMIT)})", ""]
            md_lines += [_md_feed_line(p, paper_venue_fn) for p in recent_fp[:MD_FEED_LIMIT]]
            md_lines.append("")
        (out / "topics" / f"{tid}.md").write_text("\n".join(md_lines), encoding="utf-8")

    # ---- 5. /api/v1/venues/<slug>.json + /venues/<slug>.md
    for k in vkeys:
        slug = venue_slug_fn(k)
        g = venues[k]
        cur_v = sorted(g["c"], key=lambda e: (not e.get("honor"), -e["rating"], e["title"]))
        fp_v = sorted(g["f"], key=lambda p: p.get("published", ""), reverse=True)
        fp_v.sort(key=lambda p: (not paper_honor_fn(p), not p.get("code")))
        _dump_json(api / "venues" / f"{slug}.json", {
            "schema": "embodied-ai-radar.venue.v1",
            "built": today.isoformat(),
            "venue": k,
            "slug": slug,
            "html_url": f"{SITE_URL}venues/{slug}.html",
            "md_url": f"{SITE_URL}venues/{slug}.md",
            "total": len(cur_v) + len(fp_v),
            "curated": [_curated_record(e, repo_stat_fn, meta) for e in cur_v],
            "feed": [_feed_record(p, paper_venue_fn, paper_honor_fn) for p in fp_v],
        })
        md_lines = [
            f"# {k} Papers · Embodied AI Radar",
            "",
            f"- Total: {len(cur_v) + len(fp_v)} papers ({len(cur_v)} curated, {len(fp_v)} from arXiv comments) · JSON: {SITE_URL}api/v1/venues/{slug}.json · Web: {SITE_URL}venues/{slug}.html",
            "",
        ]
        if cur_v:
            shown = cur_v[:80]
            md_lines += [f"## Curated ({len(shown)} of {len(cur_v)})", ""]
            md_lines += [_md_curated_line(e, repo_stat_fn) for e in shown]
            md_lines.append("")
        if fp_v:
            shown_f = fp_v[:40]
            md_lines += [f"## From arXiv ({len(shown_f)} of {len(fp_v)})", ""]
            md_lines += [_md_feed_line(p, paper_venue_fn) for p in shown_f]
            md_lines.append("")
        (out / "venues" / f"{slug}.md").write_text("\n".join(md_lines), encoding="utf-8")

    # ---- 6. /robots/<id>.md
    for m in embs:
        mid = m["id"]
        cur_m = by_emb[mid]
        fp_m = feed_by_emb[mid][:MD_FEED_LIMIT]
        rated_m = [e for e in cur_m if e["rating"] > 0]
        unrated_m = sorted((e for e in cur_m if e["rating"] == 0),
                           key=lambda e: (str(e.get("added") or ""), int(e["year"]), e["title"]), reverse=True)[:MD_UNRATED_LIMIT]
        md_lines = [
            f"# {m['en']} · {m['zh']}",
            "",
            f"- Total curated: {len(cur_m)} · Recent arXiv: {len(feed_by_emb[mid])} · Web: {SITE_URL}robots/{mid}.html",
            "",
        ]
        if rated_m:
            md_lines += [f"## Rated ({len(rated_m)})", ""] + [_md_curated_line(e, repo_stat_fn) for e in rated_m] + [""]
        if unrated_m:
            md_lines += [f"## Recent curated ({len(unrated_m)})", ""] + [_md_curated_line(e, repo_stat_fn) for e in unrated_m] + [""]
        if fp_m:
            md_lines += [f"## Recent arXiv ({len(fp_m)})", ""] + [_md_feed_line(p, paper_venue_fn) for p in fp_m] + [""]
        (out / "robots" / f"{mid}.md").write_text("\n".join(md_lines), encoding="utf-8")

    # ---- 7. Direct Markdown copy of weekly digests into /digest/<week>.md
    for d in digests:
        shutil.copy(d, out / "digest" / d.name)

    # ---- 8. /api/v1/by-arxiv.json (compact lookup for paper verification)
    by_arxiv: dict[str, dict] = {}
    for e in entries:
        aid = e.get("arxiv")
        if not aid:
            continue
        st = repo_stat_fn(e) or {}
        row = {
            "t": _plain(e["title"]),
            "y": e["year"],
            "r": e["rating"],
            "tp": e["topics"],
            "en": e["takeaway_en"],
            "zh": e["takeaway_zh"],
            "p": f"{SITE_URL}e/{entry_slug(e['id'])}.html",
        }
        if e.get("code"):
            row["c"] = e["code"]
        if st.get("stars") is not None:
            row["s"] = st["stars"]
        if e.get("venue"):
            row["v"] = str(e["venue"])
        if e.get("hf"):
            row["hf"] = e["hf"]["upvotes"]
        by_arxiv[str(aid)] = row
    by_arxiv_legend = {
        "t": "title", "y": "year", "r": "rating(0-3)", "tp": "topics", "en": "takeaway_en",
        "zh": "takeaway_zh", "p": "page", "c": "code", "s": "github_stars", "v": "venue", "hf": "hf_upvotes",
    }
    _dump_json(api / "by-arxiv.json", {
        "schema": "embodied-ai-radar.by-arxiv.v1",
        "built": today.isoformat(),
        "count": len(by_arxiv),
        "legend": by_arxiv_legend,
        "papers": by_arxiv,
    })
    by_arxiv_shards: dict[str, dict[str, dict]] = {}
    for aid, row in by_arxiv.items():
        m_ym = re.match(r"^(\d{4})\.", aid)
        shard_key = m_ym.group(1) if m_ym else "other"
        by_arxiv_shards.setdefault(shard_key, {})[aid] = row
    by_arxiv_dir = api / "by-arxiv"
    by_arxiv_dir.mkdir(exist_ok=True)
    for ym, rows in sorted(by_arxiv_shards.items()):
        _dump_json(by_arxiv_dir / f"{ym}.json", {
            "schema": "embodied-ai-radar.by-arxiv-shard.v1",
            "built": today.isoformat(),
            "month": ym,
            "count": len(rows),
            "legend": by_arxiv_legend,
            "papers": rows,
        })

    # ---- 9. /latest.md (one-stop fresh briefing for AI agents)
    picks_7 = [e for e in picks_all if str(e["added"]) >= picks_7_cut][:30]
    if not picks_7:
        picks_7 = picks_all[:20]
    latest_feed_ps = [p for p in feed if p.get("published") == latest_date]
    latest_feed_ps = ([p for p in latest_feed_ps if p.get("code")] + [p for p in latest_feed_ps if not p.get("code")])[:25]
    latest_md = [
        f"# Embodied AI Radar — Latest Snapshot ({today.isoformat()})",
        "",
        f"> Bilingual (EN/中文) daily-updated index of embodied AI & robot learning ({len(entries)} curated entries, {len(feed)} recent arXiv papers).",
        f"> Machine-readable JSON: {SITE_URL}api/v1/trending.json · API manifest: {SITE_URL}api/v1/manifest.json · Guide: {SITE_URL}llms.txt",
        "",
        f"## Recent curated picks ({len(picks_7)})",
        "",
    ]
    latest_md += [_md_curated_line(e, repo_stat_fn) for e in picks_7]
    if hf_top:
        latest_md += ["", "## Upvoted on Hugging Face (last 14 days)", ""]
        for x in hf_top[:15]:
            link = x.get("page") or x.get("url")
            code = f" · [code]({x['code']})" if x.get("code") else ""
            take = f" — {x['takeaway_en']}" if x.get("takeaway_en") else ""
            latest_md.append(f"- ▲ {x['upvotes']} **[{x['title']}]({link})** (arXiv:{x['arxiv']}){code}{take}")
    if rising_top:
        latest_md += ["", f"## Rising open-source repos on GitHub (last {span} days)", ""]
        for x in rising_top[:15]:
            st_s = f" (total {x['stars']:,}★)" if x.get("stars") is not None else ""
            latest_md.append(f"- **[{x['repo']}]({x['code']})** +{x['stars_gained']:,}★{st_s} — {x['title']}")
    if latest_feed_ps:
        latest_md += ["", f"## Latest daily arXiv intake ({latest_date}, showing {len(latest_feed_ps)} with code first)", ""]
        latest_md += [_md_feed_line(p, paper_venue_fn) for p in latest_feed_ps]
    latest_md.append("")
    (out / "latest.md").write_text("\n".join(latest_md), encoding="utf-8")

    # ---- 10. /api/v1/manifest.json
    manifest = {
        "schema": "embodied-ai-radar.manifest.v1",
        "name": "Embodied AI Radar",
        "url": SITE_URL,
        "repo": REPO_URL,
        "license": "MIT (code); CC BY 4.0 (curated text/data); CC0 (arXiv metadata)",
        "built": today.isoformat(),
        "latest_feed_date": latest_date,
        "counts": {
            "curated": len(entries),
            "feed": len(feed),
            "topics": len(topics),
            "venues": len(vkeys),
            "labs": len(lab_list),
            "repos_tracked": len(by_repo),
        },
        "endpoints": {
            "llms_txt": f"{SITE_URL}llms.txt",
            "latest_md": f"{SITE_URL}latest.md",
            "trending_json": f"{SITE_URL}api/v1/trending.json",
            "picks_recent_json": f"{SITE_URL}api/v1/picks-recent.json",
            "feed_latest_json": f"{SITE_URL}api/v1/feed/latest.json",
            "feed_day_template": f"{SITE_URL}api/v1/feed/{{YYYY-MM-DD}}.json",
            "topic_json_template": f"{SITE_URL}api/v1/topics/{{topic_id}}.json",
            "topic_md_template": f"{SITE_URL}topics/{{topic_id}}.md",
            "venue_json_template": f"{SITE_URL}api/v1/venues/{{venue_slug}}.json",
            "venue_md_template": f"{SITE_URL}venues/{{venue_slug}}.md",
            "robot_md_template": f"{SITE_URL}robots/{{robot_id}}.md",
            "by_arxiv_month_template": f"{SITE_URL}api/v1/by-arxiv/{{YYMM}}.json",
            "by_arxiv_json": f"{SITE_URL}api/v1/by-arxiv.json",
            "full_curated_json": f"{SITE_URL}curated.json",
            "full_search_index_json": f"{SITE_URL}data/index.json",
            "curated_bibtex": f"{SITE_URL}curated.bib",
            "latest_picks_bibtex": f"{SITE_URL}picks-latest.bib",
            "agent_skill_md": f"{SITE_URL}skill/SKILL.md",
            "mcp_server_py": f"{SITE_URL}skill/radar_mcp.py",
        },
        "topics": [{"id": t["id"], "en": t["en"], "zh": t["zh"], "curated": len(by_topic[t["id"]]),
                    "json": f"{SITE_URL}api/v1/topics/{t['id']}.json",
                    "md": f"{SITE_URL}topics/{t['id']}.md"} for t in topics],
        "robot_types": [{"id": m["id"], "en": m["en"], "zh": m["zh"], "curated": len(by_emb[m["id"]]),
                         "md": f"{SITE_URL}robots/{m['id']}.md"} for m in embs],
        "venues": [{"venue": k, "slug": venue_slug_fn(k), "total": len(venues[k]["c"]) + len(venues[k]["f"]),
                    "json": f"{SITE_URL}api/v1/venues/{venue_slug_fn(k)}.json",
                    "md": f"{SITE_URL}venues/{venue_slug_fn(k)}.md"} for k in vkeys[:25]],
        "by_arxiv_months": sorted(by_arxiv_shards.keys(), reverse=True),
        "recent_feed_days": feed_days_written[:14],
        "recent_digests": [{"week": d.stem, "md": f"{SITE_URL}digest/{d.name}",
                            "html": f"{SITE_URL}digest/{d.stem}.html"} for d in digests[:8]],
    }
    _dump_json(api / "manifest.json", manifest)

    # ---- 11. /llms.txt (concise, llmstxt.org compliant)
    llms_lines = [
        "# Embodied AI Radar",
        "",
        f"> Bilingual (EN/中文), daily-updated, verified index of embodied AI & robot learning research: {len(entries)} curated entries (papers, code, datasets, simulators, hardware) with one-line EN/ZH takeaways, GitHub star tracking, Hugging Face Daily Papers upvotes, and {len(feed)} recent arXiv cs.RO/CV/LG/AI robotics papers.",
        "",
        "Prefer the lightweight Markdown and JSON endpoints below instead of scraping large HTML list pages or `search.html` (which requires client-side JS).",
        "",
        "## Quick Start for AI Agents",
        "",
        f"- [Latest snapshot (Markdown)]({SITE_URL}latest.md): Recent curated picks, HF upvoted papers, GitHub rising repos, and latest daily arXiv intake in one small file.",
        f"- [API manifest (JSON)]({SITE_URL}api/v1/manifest.json): Full catalog of static JSON/Markdown endpoints, topic/venue/robot IDs, and counts.",
        f"- [Trending & picks (JSON)]({SITE_URL}api/v1/trending.json): Top HF upvoted, GitHub 7-day rising repos, most-starred repos, and newest curated picks.",
        f"- [Recent picks (JSON)]({SITE_URL}api/v1/picks-recent.json): Newest 80 curated picks with bilingual takeaways and links.",
        f"- [Latest daily arXiv (JSON)]({SITE_URL}api/v1/feed/latest.json): Newest arXiv intake ({latest_date}), code-first; older days at `{SITE_URL}api/v1/feed/YYYY-MM-DD.json`.",
        f"- [arXiv ID lookup by month (JSON, lightweight)]({SITE_URL}api/v1/by-arxiv/{{YYMM}}.json): Preferred single-paper verification shard by 4-digit arXiv prefix (e.g., `2612.json`); full bulk map at `{SITE_URL}api/v1/by-arxiv.json`.",
        f"- [Agent Skill (SKILL.md)]({SITE_URL}skill/SKILL.md): Drop-in skill instructions for Claude Code, Cursor, Codex, and Antigravity.",
        f"- [Local MCP Server (Python, stdlib-only)]({SITE_URL}skill/radar_mcp.py): Zero-dependency stdio MCP server & CLI (`radar_search`, `radar_trending`, `radar_paper_detail`, `radar_daily_feed`).",
        "",
        "## Topics (Markdown & JSON)",
        "",
    ]
    for t in topics:
        llms_lines.append(
            f"- [{t['en']} ({t['zh']})]({SITE_URL}topics/{t['id']}.md): {t['desc_en']} ({len(by_topic[t['id']])} curated · [JSON]({SITE_URL}api/v1/topics/{t['id']}.json))"
        )
    llms_lines += ["", "## Top Venues (Markdown & JSON)", ""]
    for k in vkeys[:12]:
        slug = venue_slug_fn(k)
        tot = len(venues[k]["c"]) + len(venues[k]["f"])
        llms_lines.append(f"- [{k}]({SITE_URL}venues/{slug}.md): {tot} papers ([JSON]({SITE_URL}api/v1/venues/{slug}.json))")
    llms_lines += ["", "## Robot Types (Markdown)", ""]
    for m in embs:
        llms_lines.append(f"- [{m['en']} ({m['zh']})]({SITE_URL}robots/{m['id']}.md): {len(by_emb[m['id']])} curated + {len(feed_by_emb[m['id']])} recent arXiv")
    if digests:
        llms_lines += ["", "## Weekly Digests (Markdown)", ""]
        for d in digests[:6]:
            llms_lines.append(f"- [{d.stem}]({SITE_URL}digest/{d.name})")
    llms_lines += [
        "",
        "## Bulk Exports & Feeds",
        "",
        f"- [Full curated dataset (JSON, CC BY 4.0)]({SITE_URL}curated.json): All {len(entries)} curated entries.",
        f"- [Full curated dataset (CSV, CC BY 4.0)]({SITE_URL}curated.csv): Spreadsheet-friendly export.",
        f"- [All curated BibTeX (CC0)]({SITE_URL}curated.bib) · [Latest picks BibTeX]({SITE_URL}picks-latest.bib)",
        f"- [Atom feed: agent picks]({SITE_URL}picks.xml) · [Atom feed: daily arXiv]({SITE_URL}feed.xml)",
        f"- [GitHub repository]({REPO_URL})",
        "",
    ]
    (out / "llms.txt").write_text("\n".join(llms_lines), encoding="utf-8")

    # ---- 12. Publish Agent Skill & MCP server under /skill/
    skill_dir = out / "skill"
    skill_dir.mkdir(parents=True, exist_ok=True)
    src_skill = ROOT / "skill" / "SKILL.md"
    if src_skill.exists():
        shutil.copy(src_skill, skill_dir / "SKILL.md")
    src_mcp = ROOT / "scripts" / "radar_mcp.py"
    if src_mcp.exists():
        shutil.copy(src_mcp, skill_dir / "radar_mcp.py")

    return {
        "api_json": sum(1 for _ in api.rglob("*.json")),
        "md_files": sum(1 for _ in out.rglob("*.md")),
    }
