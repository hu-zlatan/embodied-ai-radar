"""Generate the static website into _site/ from data/. Usage: python scripts/build_site.py

Pages: index (highlights + instant search), one page per topic, the daily arXiv feed,
weekly digests, plus data/index.json for client-side search, sitemap.xml and feed.xml (Atom).
Bilingual: every text exists in EN and ZH; CSS shows one based on <html class="zh">.
"""
from __future__ import annotations

import csv
import datetime as dt
import html
import io
import json
import math
import re
import shutil
import sys
from collections import Counter
from pathlib import Path

import yaml

from build_agent_assets import write_agent_assets
from hf_papers import load as load_hf, merge_links
from project_code import merge as merge_project_code
from repo_stats import apply_feed_stats, load_feed_stats, load_history, load_stats, repo_key, star_gains, stats_updated
from radar import (ROOT, bibtex, classify, entry_slug, honor_of, load_program, venue_of, load_arxiv_feed, load_conferences, load_curated,
                   load_curated_meta, load_embodiments, labs_of, load_labs, load_resources, load_start, load_topics,
                   load_venue_papers)

OUT = ROOT / "_site"
SRC = ROOT / "site_src"
INDEXNOW_KEY = "a585a6743cfcfea081943fb8fcf4bd9e"  # public by design: it must be readable on the site
DIGEST = ROOT / "digest"
# Canonical address (owner domain, served by EdgeOne). GitHub Pages keeps a
# copy at GH_PAGES_URL whose pages declare SITE_URL as canonical.
SITE_URL = "https://embodied-ai-radar.com/"
GH_PAGES_URL = "https://hu-zlatan.github.io/embodied-ai-radar/"
REPO_URL = "https://github.com/hu-zlatan/embodied-ai-radar"
OWN_REPO = "hu-zlatan/embodied-ai-radar"  # key in data/repo_stats.json for the header star button
# Star icon (star-fill-16) from Primer Octicons (MIT), shown next to "Star" in the header button
GH_STAR = ('<svg class="ghb-star" viewBox="0 0 16 16" width="13" height="13" aria-hidden="true"><path fill="currentColor" d="M8 .25a.75.75 0 0 1 .673.418l1.882 3.815 4.21.612a.75.75 0 0 1 .416 1.279l-3.046 2.97.719 4.192a.751.751 0 0 1-1.088.791L8 12.347l-3.766 1.98a.75.75 0 0 1-1.088-.79l.72-4.194L.818 6.374a.75.75 0 0 1 .416-1.28l4.21-.611L7.327.668A.75.75 0 0 1 8 .25Z"/></svg>')
# GitHub mark from Primer Octicons (MIT), for the header "Star on GitHub" button
GH_MARK = ('<svg viewBox="0 0 16 16" width="14" height="14" aria-hidden="true"><path fill="currentColor" d="M8 0c4.42 0 8 3.58 8 8a8.013 8.013 0 0 1-5.45 7.59c-.4.08-.55-.17-.55-.38 0-.27.01-1.13.01-2.2 0-.75-.25-1.23-.54-1.48 1.78-.2 3.65-.88 3.65-3.95 0-.88-.31-1.59-.82-2.15.08-.2.36-1.02-.08-2.12 0 0-.67-.22-2.2.82-.64-.18-1.32-.27-2-.27-.68 0-1.36.09-2 .27-1.53-1.03-2.2-.82-2.2-.82-.44 1.1-.16 1.92-.08 2.12-.51.56-.82 1.28-.82 2.15 0 3.06 1.86 3.75 3.64 3.95-.23.2-.44.55-.51 1.07-.46.21-1.61.55-2.33-.66-.15-.24-.6-.83-1.23-.82-.67.01-.27.38.01.53.34.19.73.9.82 1.13.16.45.68 1.31 2.69.94 0 .67.01 1.3.01 1.49 0 .21-.15.45-.55.38A7.995 7.995 0 0 1 0 8c0-4.42 3.58-8 8-8Z"/></svg>')
# Douyin button in the starbar (owner request, 2026-11-23): musical-note glyph, tinted with the Douyin red
DY_URL = "https://v.douyin.com/d3vP8UFIO6U/"
DY_ICON = ('<svg viewBox="0 0 24 24" width="12" height="12" aria-hidden="true"><path fill="currentColor" d="M19.59 6.69a4.83 4.83 0 0 1-3.77-4.25V2h-3.45v13.67a2.89 2.89 0 0 1-5.2 1.74 2.89 2.89 0 0 1 2.31-4.64 2.93 2.93 0 0 1 .88.13V9.4a6.84 6.84 0 0 0-1-.05A6.33 6.33 0 0 0 5 20.1a6.34 6.34 0 0 0 10.86-4.43v-7a8.16 8.16 0 0 0 4.77 1.52v-3.4a4.85 4.85 0 0 1-1-.1z"/></svg>')
RADAR_MARK = (
    '<svg class="bmark" viewBox="0 0 32 32" width="18" height="18" aria-hidden="true">'
    '<rect width="32" height="32" fill="#2e1065"/>'
    '<path d="M0 0H32V32Z" fill="#ff2e5b"/>'
    '<circle cx="16" cy="16" r="11" fill="none" stroke="#fff" stroke-width="3.2"/>'
    '<path d="M16 16V5A11 11 0 0 1 23.8 8.2Z" fill="#fff"/>'
    '<circle cx="16" cy="16" r="3.2" fill="#ff2e5b"/>'
    '<path d="M13 14.8A3.2 3.2 0 0 1 19 17.2Z" fill="#2e1065"/>'
    '</svg>'
)
FAVICON_URI = (
    "data:image/svg+xml,"
    "%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E"
    "%3Crect width='32' height='32' fill='%232e1065'/%3E"
    "%3Cpath d='M0 0H32V32Z' fill='%23ff2e5b'/%3E"
    "%3Ccircle cx='16' cy='16' r='11' fill='none' stroke='%23fff' stroke-width='3.2'/%3E"
    "%3Cpath d='M16 16V5A11 11 0 0 1 23.8 8.2Z' fill='%23fff'/%3E"
    "%3Ccircle cx='16' cy='16' r='3.2' fill='%23ff2e5b'/%3E"
    "%3Cpath d='M13 14.8A3.2 3.2 0 0 1 19 17.2Z' fill='%232e1065'/%3E"
    "%3C/svg%3E"
)


def _asset_version() -> str:
    """Short hash of the site's CSS and JS, appended as ?v= so browsers fetch new styles after a deploy."""
    import hashlib
    h = hashlib.sha1()
    for n in ("style.css", "app.js"):
        h.update((ROOT / "site_src" / "assets" / n).read_bytes())
    return h.hexdigest()[:8]


ASSET_V = _asset_version()
FEED_DAYS_ON_SITE = 60   # feed papers kept in the search index
TOPIC_FEED_MAX = 40      # recent feed papers per topic page
FEED_ABSTRACT_DAYS = 14  # abstracts (for search) kept in the index only for this many days

esc = html.escape
EMB: dict[str, dict] = {}  # embodiment id -> {en, zh}, filled in build()
STATS: dict[str, dict] = {}  # 'owner/repo' -> {stars, pushed, archived}, from data/repo_stats.json
VENUE_PAGES: set[str] = set()  # venue keys like 'CoRL 2026' that have a page venues/<slug>.html, filled in build()
VENUE_FILTER_MIN = 40  # venue pages this long get a client-side filter box
VENUE_MIN = 3  # a venue+year gets its own page once it has this many papers (curated + feed)
LAB_PAGES: dict[str, dict] = {}  # lab id -> lab (data/labs.yaml) for labs with a page labs/<id>.html, filled in build()
LAB_MIN = 3  # a lab gets its own page once this many curated entries match it


def paper_venue(p: dict) -> str | None:
    """Accepted venue of a feed paper: the official program when it lists the paper, else the arXiv comment."""
    return p["prog"]["venue"] if p.get("prog") else venue_of(p.get("comment"))


def paper_honor(p: dict) -> str | None:
    """'Oral' / 'Spotlight' from the official program, else from the arXiv comment."""
    if p.get("prog"):
        kinds = p["prog"]["sessions"]
        if kinds:
            return "Oral" if any(k.startswith("O") for k in kinds) else "Spotlight"
        return None
    return honor_of(p.get("comment"))


def venue_key(v: str | None) -> str | None:
    """'CoRL 2026' from 'CoRL 2026' or 'NeurIPS 2021 Datasets and Benchmarks'; None without a year."""
    m = re.match(r"^(.+?) (20\d\d|19\d\d)\b", str(v or "").strip())
    return f"{m.group(1)} {m.group(2)}" if m else None


def venue_slug(k: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", k.lower()).strip("-")


def venue_badge(v: str, root: str) -> str:
    k = venue_key(v)
    if k in VENUE_PAGES:
        return f'<a class="badge venue" href="{root}venues/{venue_slug(k)}.html">{esc(v)}</a>'
    return f'<span class="badge venue">{esc(v)}</span>'


def fmt_stars(n: int) -> str:
    return f"{n / 1000:.1f}k".replace(".0k", "k") if n >= 1000 else str(n)


def license_class(spdx: str | None) -> str:
    """Filter group of a GitHub-detected SPDX id. None = not fetched yet, '' = no license detected."""
    if spdx is None:
        return ""
    if not spdx:
        return "none"
    if spdx == "NOASSERTION":
        return "other"
    if "-NC" in spdx:
        return "nc"
    if spdx.startswith(("GPL", "AGPL", "LGPL", "MPL", "EPL", "EUPL", "CC-BY-SA", "OSL")):
        return "copyleft"
    return "perm"


def license_label(spdx: str | None) -> str:
    if spdx is None:
        return ""
    if not spdx:
        return bi("no license found", "未检测到许可证")
    return bi("custom license", "自定义许可证") if spdx == "NOASSERTION" else esc(spdx)


def repo_stat(e: dict) -> dict | None:
    """GitHub stats for the entry's code repo (or website/project if that is a GitHub repo)."""
    for k in ("code", "url", "project"):
        st = STATS.get(repo_key(e.get(k)) or "")
        if st:
            return st
    return None


def hf_link(arxiv_id: str | None, h: dict | None) -> str:
    """' · ▲ 12 HF' link to the paper's Hugging Face page when it was listed on HF Daily Papers."""
    if not arxiv_id or not h:
        return ""
    return (f' · <a class="hf" href="https://huggingface.co/papers/{esc(str(arxiv_id))}" rel="noopener" '
            f'title="Hugging Face 点赞 · Upvotes on Hugging Face Daily Papers">▲ {int(h["upvotes"])} HF</a>')


def emb_chips(ids: list[str]) -> str:
    return "".join(f'<span class="chip emb">{bi(EMB[i]["en"], EMB[i]["zh"])}</span>' for i in ids if i in EMB)


def bi(en: str, zh: str, tag: str = "span") -> str:
    """Bilingual text: both versions rendered, CSS shows the active one.
    A CSS-hidden separator prevents search snippets and text-only agents from fusing EN+ZH tokens."""
    return f'<{tag} lang="en">{esc(en)}</{tag}><i class="bi-sep"> · </i><{tag} lang="zh">{esc(zh)}</{tag}>'


def entry_href(eid: str, root: str = "") -> str:
    return f"{root}e/{entry_slug(eid)}.html"


def ld_script(obj: dict) -> str:
    return '<script type="application/ld+json">' + json.dumps(obj, ensure_ascii=False).replace("</", "<\\/") + "</script>"


def search_aliases(text: str) -> str:
    """ASCII symbol aliases so queries like 'pi0', 'pi0.5', 'psi0', 'lambda0' find Greek-symbol titles."""
    t = plain_title(text)
    out = []
    if "π" in t:
        out.append(t.replace("π", "pi"))
        out.append(re.sub(r"π\*?", "pi", t))
        out.append(re.sub(r"π\*(\d)", r"pistar\1", t))
    if "Ψ" in t or "ψ" in t:
        out.append(t.replace("Ψ", "psi").replace("ψ", "psi"))
    if "λ" in t or "Λ" in t:
        out.append(t.replace("λ", "lambda").replace("Λ", "lambda"))
    if not out:
        return ""
    tokens = []
    for s in out:
        for w in re.findall(r"[a-z0-9]+(?:[._-][a-z0-9]+)*", s.lower()):
            if w not in tokens and any(w.startswith(p) for p in ("pi", "psi", "lambda")):
                tokens.append(w)
                if "." in w:
                    tokens.append(w.replace(".", ""))
    return " ".join(dict.fromkeys(tokens))


def cap_date(d: str | None, today: dt.date) -> str:
    s = str(d or "")[:10]
    t = today.isoformat()
    if not re.match(r"^\d{4}-\d{2}-\d{2}$", s):
        return t
    return min(s, t)


def links_of(e: dict) -> list[tuple[str, str, str]]:
    out = []
    if e.get("arxiv"):
        out.append(("Paper", "论文", f"https://arxiv.org/abs/{e['arxiv']}"))
    if e.get("url"):
        out.append(("Website", "官网", e["url"]))
    if e.get("code"):
        out.append(("Code", "代码", e["code"]))
    if e.get("project"):
        out.append(("Project", "项目页", e["project"]))
    return out


TYPE_LABEL = {
    "paper": ("Paper", "论文"), "code": ("Code", "代码"), "dataset": ("Dataset", "数据集"),
    "benchmark": ("Benchmark", "基准"), "simulator": ("Simulator", "仿真器"), "hardware": ("Hardware", "硬件"),
}


def bib_block(b: str | None) -> str:
    """Collapsed BibTeX (works without JS; app.js adds the copy button behaviour)."""
    if not b:
        return ""
    return (f'<details class="bib"><summary>BibTeX</summary><pre>{esc(b)}</pre>'
            f'<button type="button" class="copy">{bi("Copy", "复制")}</button></details>')


def plain_title(t: str) -> str:
    return re.sub(r"\$([πΨλ])_\{?([^}$]+)\}?\$", r"\1\2", t)


def title_html(t: str) -> str:
    # Render the few LaTeX titles we have ($π_0$, $π_{0.5}$) readably.
    t = re.sub(r"\$([πΨλ])_\{?([^}$]+)\}?\$", r"\1\2", t)
    return esc(t).replace("π0.5", "π<sub>0.5</sub>").replace("π0", "π<sub>0</sub>")


SCHEMA_TYPE = {"paper": "ScholarlyArticle", "code": "SoftwareSourceCode", "dataset": "Dataset",
               "benchmark": "Dataset", "simulator": "SoftwareSourceCode", "hardware": "CreativeWork"}


PROGRAM = "corl-2026"
PROGRAM_HOME_UNTIL = dt.date(2026, 11, 30)  # home-page link to the conference guide stops after this date


# Themes of a conference, counted on titles only so every accepted paper counts, with or without arXiv.
PROGRAM_THEMES = [
    ("vla", "Vision-language-action & visuomotor", "VLA 与视觉运动策略", r"\bVLAs?\b|vision-language-action|visuomotor"),
    ("tactile", "Tactile, force & contact", "触觉、力与接触", r"tactile|\btouch|\bforce\b|contact-rich"),
    ("humanoid", "Humanoids", "人形机器人", r"humanoid"),
    ("dex", "Dexterous hands", "灵巧手", r"dexter|\bhands?\b|\bfingers?\b"),
    ("loco", "Locomotion & whole-body", "运动与全身控制", r"locomotion|legged|quadruped|parkour|whole-body"),
    ("imitation", "Imitation & demonstrations", "模仿学习与示教", r"imitation|behaviou?ral cloning|demonstration"),
    ("world", "World models", "世界模型", r"world[- ]models?|\bJEPA\b|latent dynamics"),
    ("gen", "Diffusion & flow", "扩散与流匹配", r"diffusion|flow[- ]matching|flow polic"),
    ("rl", "Reinforcement learning", "强化学习", r"reinforcement learning|\bRL\b"),
    ("human", "Learning from human video", "从人类视频学习", r"egocentric|human[- ]video|human demonstration|human-to-robot"),
    ("nav", "Navigation", "导航", r"navigat"),
    ("agent", "LLMs & agents", "大模型与智能体", r"\bLLMs?\b|\bVLMs?\b|\bagentic\b|language model"),
    ("memory", "Memory", "记忆", r"\bmemory\b"),
    ("s2r", "Sim-to-real", "仿真到现实", r"sim[- ]?(?:to|2)[- ]?real"),
]


def program_themes_of(title: str) -> list[str]:
    return [t[0] for t in PROGRAM_THEMES if re.search(t[3], title, re.I)]


def has_program_code(x: dict, cur_by_id: dict, rec_by_id: dict) -> bool:
    return bool(x.get("arxiv") and (cur_by_id.get(str(x["arxiv"]), {}).get("code") or rec_by_id.get(str(x["arxiv"]), {}).get("code")))


def program_numbers(papers: list[dict], cur_by_id: dict, rec_by_id: dict) -> str:
    """'The conference in numbers': a few counts and one bar per title theme, each bar a link to that filter."""
    total = len(papers)
    honored = [x for x in papers if x["sessions"]]
    others = [x for x in papers if not x["sessions"]]

    def code_pct(rows: list[dict]) -> int:
        return round(100 * sum(1 for x in rows if has_program_code(x, cur_by_id, rec_by_id)) / len(rows)) if rows else 0
    n_arxiv = sum(1 for x in papers if x.get("arxiv"))
    stats = [(str(total), "accepted papers", "篇录用论文"),
             (str(len(honored)), "orals & spotlights", "篇 Oral / Spotlight"),
             (f"{round(100 * n_arxiv / total)}%", "on arXiv", "已上 arXiv"),
             (f"{code_pct(papers)}%", "with code found", "已找到代码")]
    counts = [(t, sum(1 for x in papers if t[0] in program_themes_of(x["title"]))) for t in PROGRAM_THEMES]
    counts.sort(key=lambda c: -c[1])
    top = max((n for _, n in counts), default=0) or 1
    bars = "".join(f'<li><a href="?theme={t[0]}#vf">{bi(t[1], t[2])}</a><span class="nb-track"><span class="nb-bar" style="width:{100 * n / top:.0f}%"></span></span>'
                   f'<span class="nb-n">{n}<span class="muted"> · {100 * n / total:.1f}%</span></span></li>' for t, n in counts if n)
    tiles = "".join(f'<div class="nb-stat"><b>{v}</b><span class="muted">{bi(en, zh)}</span></div>' for v, en, zh in stats)
    a, b = code_pct(honored), code_pct(others)
    return (f'<h2 id="numbers">{bi("The conference in numbers", "数说本届会议")}</h2><div class="nb-stats">{tiles}</div>'
            f'<p class="muted">{bi(f"Code found: {a}% of orals and spotlights, {b}% of the other papers. This counts only links we could find, so the real share is higher.", f"已找到代码：Oral 与 Spotlight 中占 {a}%，其余论文中占 {b}%。这里只统计我们能找到的链接，实际比例更高。")}</p>'
            f'<h3>{bi("Themes in paper titles", "论文标题中的主题")}</h3><ul class="nb-list">{bars}</ul>'
            f'<p class="muted">{bi("Keyword counts on the titles of all accepted papers: a paper can count in several themes, and a paper that does not name a theme in its title is not counted. Click a theme to list its papers.", "基于全部录用论文标题的关键词统计：一篇论文可计入多个主题，标题未提及的不计入。点击主题可列出对应论文。")}</p>')


def load_program_extra(slug: str) -> dict:
    """Hand-kept extras for a program page (Chinese session names, keynotes, workshops). Missing → {}."""
    try:
        return yaml.safe_load((ROOT / "data" / "program" / f"{slug}-extra.yaml").read_text(encoding="utf-8")) or {}
    except (OSError, yaml.YAMLError):
        return {}


def program_card(x: dict, s: dict | None, cur: dict | None, rec: dict | None, tby: dict) -> str:
    """One paper on the program page: official title and slots, plus what we know from arXiv."""
    aid = x.get("arxiv")
    topics = (cur or {}).get("topics") or (rec or {}).get("topics") or []
    code = ((cur or {}).get("code") and [cur["code"]]) or (rec or {}).get("code") or []
    project = (cur or {}).get("project") or ((rec or {}).get("project") or [None])[0]
    url = f"https://arxiv.org/abs/{aid}" if aid else f"https://openreview.net/forum?id={x['or']}"
    tags = []
    for sid in x["sessions"]:
        tags.append(f'<a class="badge venue" href="#s-{esc(sid)}">{"Oral" if sid.startswith("O") else "Spotlight"} {esc(sid)}</a>')
    if x.get("poster"):
        tags.append(f'<a class="badge" href="#s-{esc(x["poster"])}">{bi("Poster", "海报")} {esc(x["poster"][1:])} · #{x.get("poster_no", "")}</a>')
    if code:
        tags.append('<span class="badge code">code</span>')
    links = [f'<a href="{esc(url)}" rel="noopener">{"arXiv" if aid else "OpenReview"}</a>']
    if aid:
        links.append(f'<a href="https://openreview.net/forum?id={esc(x["or"])}" rel="noopener">OpenReview</a>')
    if code:
        links.append(f'<a href="{esc(code[0])}" rel="noopener">{bi("Code", "代码")}</a>')
    if project:
        links.append(f'<a href="{esc(project)}" rel="noopener">{bi("Project", "项目页")}</a>')
    if cur:
        links.append(f'<a href="{esc(entry_href(cur["id"], "../"))}">{bi("Details", "详情")}</a>')
    authors = (rec or {}).get("authors", [])
    au = ", ".join(authors[:4]) + (" et al." if len(authors) > 4 else "")
    chips = "".join(f'<a class="chip topic t-{t}" href="../topics/{t}.html">{bi(tby[t]["en"], tby[t]["zh"])}</a>' for t in topics if t in tby)
    take = f'<p class="take">{bi(cur["takeaway_en"], cur["takeaway_zh"])}</p>' if cur else ""
    return (f'<article class="card" data-id="{esc(x["or"])}" data-t="{esc(" ".join(topics))}" data-k="{" ".join(program_themes_of(x["title"]))}"{" data-c=1" if code else ""}{" data-h=1" if x["sessions"] else ""}>'
            f'<div class="meta">{" ".join(tags)}</div><h3><a href="{esc(url)}" rel="noopener">{esc(x["title"])}</a></h3>'
            + (f'<p class="authors">{esc(au)}</p>' if au else "") + take
            + f'<div class="links">{" · ".join(links)}</div>' + (f'<div class="chips">{chips}</div>' if chips else "") + "</article>")


def program_signals(papers: list[dict], cur_by_id: dict, rec_by_id: dict, n: int = 10) -> str:
    """Most-starred code among the program's papers. '' when there is no data."""
    items = []
    for x in papers:
        cur, rec = cur_by_id.get(str(x.get("arxiv"))), rec_by_id.get(str(x.get("arxiv")))
        code = (cur or {}).get("code") or ((rec or {}).get("code") or [None])[0]
        st = (cur and repo_stat(cur) or {}).get("stars") or (rec or {}).get("stars")
        if code and st:
            items.append((st, x, code))
    rows = []
    for st, x, code in sorted(items, key=lambda i: (-i[0], i[1]["title"]))[:n]:
        slot = x["sessions"][0] if x["sessions"] else x.get("poster")
        num = f' · #{x["poster_no"]}' if slot == x.get("poster") and x.get("poster_no") else ""
        where = f' <a class="muted" href="#s-{esc(slot)}">{esc(slot)}{num}</a>' if slot else ""
        rows.append(f'<li>★ {st:,} <a href="https://arxiv.org/abs/{esc(str(x["arxiv"]))}" rel="noopener">{esc(x["title"])}</a>{where} · <a href="{esc(code)}" rel="noopener">{bi("Code", "代码")}</a></li>')
    if not rows:
        return ""
    return (f'<h2 id="signals">{bi("Most-starred code", "GitHub 星标最多的代码")}</h2>'
            f'<p class="muted">{bi("A public signal, not a quality ranking: a star count can belong to a larger project, and papers without code cannot appear here.", "这只是公开信号，并非质量排名：星标可能属于更大的项目，没有代码的论文也不会出现在这里。")}</p>'
            f'<ol class="tlist">{"".join(rows)}</ol>')


def session_utc(where: str, offset_h: int = 6) -> str:
    """'Mon 11/9, 9:00–9:30 AM · …' → '20261109T150000Z/20261109T153000Z' for calendar files (CoRL 2026: Austin, CST = UTC−6). '' if it does not parse."""
    m = re.search(r"(\d+)/(\d+), (\d+):(\d\d)(?: ([AP]M))?–(\d+):(\d\d) ([AP]M)", where)
    if not m:
        return ""
    mo, day, h1, m1, ap1, h2, m2, ap2 = m.groups()

    def at(h: str, mi: str, ap: str) -> str:
        t = dt.datetime(2026, int(mo), int(day), int(h) % 12 + (12 if ap == "PM" else 0), int(mi)) + dt.timedelta(hours=offset_h)
        return t.strftime("%Y%m%dT%H%M00Z")
    return f"{at(h1, m1, ap1 or ap2)}/{at(h2, m2, ap2)}"


def program_awards(papers: list[dict], extra: dict, cur_by_id: dict) -> str:
    """Award finalists from the hand-kept extras (checked against the official awards page). Empty → ''."""
    aw = extra.get("awards") or {}
    by_or = {x["or"]: x for x in papers}
    rows = [by_or[i] for i in aw.get("finalists") or [] if i in by_or]
    if not rows:
        return ""
    def link(x: dict) -> str:
        cur = cur_by_id.get(str(x.get("arxiv")))
        href = (esc(entry_href(cur["id"], "../")) if cur else f'https://arxiv.org/abs/{esc(str(x["arxiv"]))}' if x.get("arxiv")
                else f'https://openreview.net/forum?id={esc(x["or"])}')
        return f'<li><a href="{href}">{esc(x["title"])}</a></li>'
    note = bi(f"Award finalists ({len(rows)}), as listed on the", f"获奖提名论文（{len(rows)} 篇），见")
    return (f'<h2 id="awards">{bi("Award finalists", "获奖提名")}</h2><p class="muted">{note} <a href="{esc(aw["source"])}" rel="noopener">'
            f'{bi("official awards page", "官方奖项页面")}</a> ({esc(str(aw.get("updated", "")))}). '
            f'{bi("Winners are added here once the official page names them.", "官方页面公布获奖者后会在此更新。")}</p><ul class="tlist">{"".join(map(link, rows))}</ul>')


def program_page(prog: dict, extra: dict, cur_by_id: dict, rec_by_id: dict, tby: dict) -> str:
    name, papers = prog["venue"], prog["papers"]
    n_arxiv = sum(1 for x in papers if x.get("arxiv"))
    n_code = sum(1 for x in papers if has_program_code(x, cur_by_id, rec_by_id))
    n_take = sum(1 for x in papers if str(x.get("arxiv")) in cur_by_id)
    zh = extra.get("session_zh") or {}
    by_sess: dict[str, list[dict]] = {}
    for x in papers:
        for sid in x["sessions"]:
            by_sess.setdefault(sid, []).append(x)
        if x.get("poster"):
            by_sess.setdefault(x["poster"], []).append(x)
    by_sess = {k: sorted(v, key=lambda x: x.get("poster_no", 0) if k.startswith("P") else x["title"].lower()) for k, v in by_sess.items()}
    tn: dict[str, int] = {}
    for x in papers:
        c, r = cur_by_id.get(str(x.get("arxiv"))), rec_by_id.get(str(x.get("arxiv")))
        for t in (c or {}).get("topics") or (r or {}).get("topics") or []:
            tn[t] = tn.get(t, 0) + 1
    topt = "".join(f'<option value="{esc(t)}" data-en="{esc(tby[t]["en"])} ({n})" data-zh="{esc(tby[t]["zh"])} ({n})">{esc(tby[t]["en"])} ({n})</option>'
                   for t, n in sorted(tn.items(), key=lambda v: -v[1]) if t in tby)
    days = "".join(f'<li><a href="#d-{esc(d["id"])}">{esc(d["label"])}</a>: '
                   + " · ".join(f'<a href="#s-{esc(s["id"])}">{esc(s["id"])}</a>' for s in prog["sessions"] if s["day"] == d["id"]) + "</li>" for d in prog["days"])
    parts = [f'<nav class="crumb" aria-label="Breadcrumb"><ol><li><a href="index.html">{bi("Venues", "会议/期刊")}</a></li><li><a href="{PROGRAM}.html">{esc(name)}</a></li><li aria-current="page">{bi("Program", "日程")}</li></ol></nav>',
             f'<h1>{esc(name)} · {bi("program guide", "会议指南")}</h1>',
             f'<p class="lead">{bi(f"All {len(papers)} accepted papers by session and poster number. {n_arxiv} are linked to arXiv, {n_code} have code; the rest link to OpenReview. {n_take} have a one-line takeaway, including every oral and spotlight on arXiv.", f"按日程与海报编号列出全部 {len(papers)} 篇录用论文：{n_arxiv} 篇已关联 arXiv，{n_code} 篇附代码，其余链接至 OpenReview。{n_take} 篇附一句话要点，覆盖 arXiv 上的全部 Oral 与 Spotlight。")}</p>',
             f'<p class="muted">{bi("November 9–12, 2026, Austin, Texas. Orals and spotlights are at the Hilton Austin, posters at the JW Marriott.", "2026 年 11 月 9–12 日，美国得克萨斯州奥斯汀。Oral 与 Spotlight 在 Hilton Austin，海报在 JW Marriott。")} '
             f'{bi("Sessions, titles and poster numbers come from the", "日程、标题与海报编号来自")} <a href="{esc(prog["source"])}" rel="noopener">{bi("official list", "官方列表")}</a> ({esc(prog["updated"])}); '
             f'{bi("arXiv links are matched by title, so check there for last-minute changes. Code links come from arXiv comments, Hugging Face and the authors' project pages.", "arXiv 链接按标题匹配；临时变动请以官方页面为准。代码链接来自 arXiv 备注、Hugging Face 与作者项目页。")}</p>',
             f'<ul class="tlist">{days}<li><a href="#workshops">{bi("Thursday, November 12: workshops", "11 月 12 日（周四）：研讨会")}</a></li></ul>',
             '<div id="pg-now" hidden></div>',
             program_awards(papers, extra, cur_by_id),
             program_numbers(papers, cur_by_id, rec_by_id),
             program_signals(papers, cur_by_id, rec_by_id),
             f'''<p class="muted">{bi("Press ☆ on the papers you want to see: you get your own schedule, sorted by time, with a link to share and a calendar file. The list stays in this browser; nothing is sent anywhere.", "点论文上的 ☆ 即可生成个人日程：按时间排序，可分享链接、导出日历文件。清单只保存在你的浏览器里，不会上传。")}</p>
<div class="filters" id="vf" data-store="{esc(PROGRAM)}"><input id="vf-q" type="search" aria-label="Filter" data-en="Filter by title or author" data-zh="按标题或作者筛选" placeholder="Filter by title or author">
<select id="vf-t" aria-label="Topic"><option value="" data-en="All topics" data-zh="全部主题">All topics</option>{topt}</select>
<select id="vf-k" aria-label="Theme"><option value="" data-en="All title themes" data-zh="全部标题主题">All title themes</option>{"".join(f'<option value="{t[0]}" data-en="{esc(t[1])}" data-zh="{esc(t[2])}">{esc(t[1])}</option>' for t in PROGRAM_THEMES)}</select>
<label><input id="vf-c" type="checkbox"> {bi("Has code", "有代码")}</label> <label><input id="vf-h" type="checkbox"> {bi("Oral / Spotlight", "Oral / Spotlight")}</label> <label><input id="vf-m" type="checkbox"> {bi("My list", "我的清单")}</label> <span class="muted" id="vf-n"></span></div>
<div id="pg-my" data-name="{esc(name)}" hidden></div>''']
    for d in prog["days"]:
        parts.append(f'<h2 id="d-{esc(d["id"])}">{esc(d["label"])}</h2>')
        for s in prog["sessions"]:
            if s["day"] != d["id"] or s["id"] not in by_sess:
                continue
            label = {"oral": "Oral", "spotlight": "Spotlight", "poster": ""}[s["kind"]]
            title = esc(s["name"]) if not zh.get(s["id"]) else bi(s["name"], zh[s["id"]])
            cards = "".join(program_card(x, s, cur_by_id.get(str(x.get("arxiv"))), rec_by_id.get(str(x.get("arxiv"))), tby) for x in by_sess[s["id"]])
            parts.append(f'<section class="pg-sess" data-sid="{esc(s["id"])}" data-name="{esc(s["name"])}" data-kind="{esc(s["kind"])}" data-when="{session_utc(s["where"])}" data-place="{esc(s["where"].split(" · ")[1])}"><h3 id="s-{esc(s["id"])}">{label} {esc(s["id"]) if label else ""} {title}</h3><p class="muted">{esc(s["where"])}</p><div class="cards">{cards}</div></section>')
    if extra.get("workshops"):
        rows = "".join(f'<li><a href="{esc(w["url"])}" rel="noopener">{esc(w["title"])}</a></li>' for w in extra["workshops"])
        parts.append(f'<h2 id="workshops">{bi(f"Workshops, Thursday, November 12 ({len(extra["workshops"])})", f"研讨会，11 月 12 日周四（{len(extra["workshops"])} 场）")}</h2>'
                     f'<p class="muted">{bi("From the", "来自")} <a href="https://www.corl.org/program/workshops" rel="noopener">{bi("official workshop page", "官方研讨会页面")}</a>. {bi("Rooms and times are on each workshop site.", "地点与时间见各研讨会网站。")}</p><ul class="tlist">{rows}</ul>')
    return page(f"{name} Accepted Papers & Code ({len(papers)} Papers) · Embodied AI Radar", "".join(parts), "../",
                f"Browse all {len(papers)} {name} accepted papers with GitHub code, arXiv PDFs, sessions, posters, and topic tags (EN/ZH).",
                f"venues/{PROGRAM}-program.html")


def code_page(by_repo: dict[str, dict], gains: dict[str, int], span: int, topics: list[dict], today: dt.date) -> str:
    """Body of code.html. Rows are static HTML, stars first, so the list works without JS."""
    rows, counts, tcount = [], {}, {}
    recent = (today - dt.timedelta(days=90)).isoformat()
    n_recent = n_arch = 0
    for k, e in sorted(by_repo.items(), key=lambda x: (-STATS[x[0]]["stars"], x[0])):
        st = STATS[k]
        lc = license_class(st.get("license"))
        counts[lc] = counts.get(lc, 0) + 1
        for t in e["topics"]:
            tcount[t] = tcount.get(t, 0) + 1
        g = gains.get(k, 0)
        pushed = st.get("pushed") or ""
        n_recent += pushed >= recent
        n_arch += bool(st.get("archived"))
        rise = f' <span class="badge rise" title="GitHub stars gained in the last {span} days">+{fmt_stars(g)}</span>' if g > 0 else ""
        arch = f' <span class="badge">{bi("archived", "已归档")}</span>' if st.get("archived") else ""
        lab = license_label(st.get("license"))
        org = f' · {esc(e["org"])}' if e.get("org") else ""
        title = title_html(e["title"]) if len(e["title"]) < 90 else title_html(e["title"][:87]) + "…"
        rows.append(f'<li data-t="{esc(" ".join(e["topics"]))}" data-s="{st["stars"]}" data-g="{g}" data-p="{esc(pushed)}" data-l="{lc}">'
                    f'<a class="cr-n" href="{esc(e.get("code") or f"https://github.com/{k}")}" rel="noopener">{esc(k)}</a>'
                    f' <span class="gh">★&nbsp;{fmt_stars(st["stars"])}</span>{rise}{arch}'
                    f'<br><span class="muted"><a href="{esc(entry_href(e["id"]))}">{title}</a>{org}'
                    f'{" · " + lab if lab else ""}{" · " + bi("updated ", "更新于 ") + esc(pushed) if pushed else ""}</span></li>')
    def opt(v: str, en: str, zh: str, n: int | None = None) -> str:
        c = f" ({n})" if n is not None else ""
        return f'<option value="{esc(v)}" data-en="{esc(en + c)}" data-zh="{esc(zh + c)}">{esc(en + c)}</option>'
    topt = opt("", "All topics", "全部主题") + "".join(opt(t["id"], t["en"], t["zh"], tcount[t["id"]]) for t in topics if t["id"] in tcount)
    lic_names = [("perm", "Permissive (MIT, Apache, BSD...)", "宽松（MIT、Apache、BSD 等）"), ("copyleft", "Copyleft (GPL, AGPL, MPL...)", "传染性（GPL、AGPL、MPL 等）"),
                 ("nc", "Non-commercial", "仅限非商业"), ("other", "Custom license", "自定义许可证"), ("none", "No license found", "未检测到许可证")]
    lopt = opt("", "Any license", "任意许可证") + "".join(opt(c, en, zh, counts[c]) for c, en, zh in lic_names if counts.get(c))
    known = sum(n for c, n in counts.items() if c)
    lsel = f'<select id="cf-l" aria-label="License">{lopt}</select>' if known else ""
    sort = (opt("s", "Most stars", "星标最多") + opt("g", f"Most stars gained ({span} days)", f"近 {span} 天新增星标最多") + opt("p", "Recently updated", "最近更新"))
    updated = stats_updated()
    note = (f'<p class="muted">{bi(f"Stars, last push and license come from the GitHub API (data of {updated}). The license is what GitHub detects for the code; model weights and datasets often have their own terms, so read the repo before you ship anything.", f"星标、最后推送与许可证来自 GitHub API（数据日期 {updated}）。许可证是 GitHub 对代码的检测结果；模型权重和数据集往往另有条款，实际使用前请查看仓库原文。")}</p>')
    box = (f'<div class="filters" id="cf"><input type="search" id="cf-q" aria-label="Filter" data-en="Repo, paper or lab" data-zh="仓库、论文或机构" placeholder="Repo, paper or lab">'
           f'<select id="cf-t" aria-label="Topic">{topt}</select>{lsel}<select id="cf-s" aria-label="Sort">{sort}</select>'
           f'<label><input type="checkbox" id="cf-a">{bi("Updated in the last 6 months", "最近 6 个月有更新")}</label>'
           f'<span class="muted" id="cf-n"></span></div>')
    return f'<h1>{bi("Open-source code tracker", "开源代码追踪")}</h1>{box}{note}<ol class="repolist" id="cf-list">{"".join(rows)}</ol>'


SIMILAR_STOP = set("the and for with from that this into than then its their over under via using use used uses based new one two can are was were has have not but more most our we which while when where how what also both each only such".split())


def similar_entries(entries: list[dict], n: int = 6, min_score: float = 0.12) -> dict[str, list[dict]]:
    """Entry id -> up to n most similar entries: TF-IDF cosine over title, takeaway and tags (titles and tags count double)."""
    def words(e: dict) -> list[str]:
        title_tags = e["title"] + " " + " ".join(str(t).replace("-", " ") for t in e.get("tags") or [])
        return [w for w in re.findall(r"[a-z][a-z0-9]+", f'{title_tags} {title_tags} {e["takeaway_en"]}'.lower()) if w not in SIMILAR_STOP]
    tf = {e["id"]: Counter(words(e)) for e in entries}
    df = Counter(w for c in tf.values() for w in c)
    n_docs = len(entries)
    vecs: dict[str, dict[str, float]] = {}
    postings: dict[str, list[tuple[str, float]]] = {}
    for i, c in tf.items():
        v = {w: (1 + math.log(k)) * math.log(n_docs / df[w]) for w, k in c.items() if 1 < df[w] < n_docs / 4}
        norm = math.sqrt(sum(x * x for x in v.values())) or 1.0
        vecs[i] = {w: x / norm for w, x in v.items()}
        for w, x in vecs[i].items():
            postings.setdefault(w, []).append((i, x))
    by_id = {e["id"]: e for e in entries}
    out = {}
    for i, v in vecs.items():
        score: dict[str, float] = {}
        for w, x in v.items():
            for j, y in postings[w]:
                if j != i:
                    score[j] = score.get(j, 0.0) + x * y
        top = sorted(((s, j) for j, s in score.items() if s >= min_score), key=lambda t: (-t[0], t[1]))[:n]
        out[i] = [by_id[j] for _, j in top]
    return out


def entry_page(e: dict, topics_by_id: dict, related: list[dict], authors: list[str],
               published: str | None = None, abstract: str = "") -> str:
    """Body of e/<slug>.html: two-column entry workbench with takeaway callout, action bar, BibTeX and sticky sidebar."""
    t0 = topics_by_id[e["topics"][0]]
    slug = entry_slug(e["id"])
    title_plain = plain_title(e["title"])
    links = links_of(e)
    main = links[0][2]
    en_type, zh_type = TYPE_LABEL[e["type"]]
    st = repo_stat(e)

    crumbs = (
        f'<nav class="crumb" aria-label="Breadcrumb"><ol>'
        f'<li><a href="../">{bi("Home", "首页")}</a></li>'
        f'<li><a href="../topics/index.html">{bi("Topics", "主题")}</a></li>'
        f'<li><a href="../topics/{t0["id"]}.html">{bi(t0["en"], t0["zh"])}</a></li>'
        f'<li aria-current="page">{esc(title_plain[:64])}</li></ol></nav>'
    )

    star = rating_badge(e.get("rating", 0))
    if e.get("added"):
        star += f' <span class="badge new">{bi("new", "新")} {esc(str(e["added"]))}</span>'
    meta_bits = " · ".join(x for x in [esc(str(e["year"])), esc(e.get("org", ""))] if x)
    if e.get("venue"):
        meta_bits += " " + venue_badge(str(e["venue"]), "../")
    if e.get("honor"):
        meta_bits += f' <span class="badge venue">{esc(e["honor"])}</span>'

    callout = (
        f'<section class="take-callout"><div class="take-lbl">{bi("Key Takeaway", "核心要点")}</div>'
        f'<p class="take">{bi(e["takeaway_en"], e["takeaway_zh"])}</p></section>'
    )

    acts = []
    if e.get("arxiv"):
        acts.append(f'<a class="abtn primary" href="https://arxiv.org/pdf/{esc(e["arxiv"])}" rel="noopener">PDF</a>')
    if e.get("code"):
        star_s = f' ★ {fmt_stars(st["stars"])}' if st else ""
        acts.append(f'<a class="abtn code" href="{esc(e["code"])}" rel="noopener">{bi("Code", "代码")}{star_s}</a>')
    if e.get("project"):
        acts.append(f'<a class="abtn" href="{esc(e["project"])}" rel="noopener">{bi("Project", "项目页")}</a>')
    if e.get("arxiv"):
        acts.append(f'<a class="abtn" href="https://arxiv.org/abs/{esc(e["arxiv"])}" rel="noopener">arXiv</a>')
    elif e.get("url"):
        acts.append(f'<a class="abtn primary" href="{esc(e["url"])}" rel="noopener">{bi("Website", "官网")}</a>')
    if e.get("hf") and e.get("arxiv"):
        acts.append(f'<a class="abtn hf" href="https://huggingface.co/papers/{esc(str(e["arxiv"]))}" rel="noopener">▲ {int(e["hf"]["upvotes"])} HF</a>')
    if e.get("bib"):
        acts.append(f'<button type="button" class="abtn" data-act="copy-bib">{bi("Copy BibTeX", "复制 BibTeX")}</button>')
    acts.append(f'<button type="button" class="abtn" data-act="copy-md" data-url="{SITE_URL}e/{slug}.html" data-title="{esc(title_plain)}">{bi("Copy MD", "复制 Markdown")}</button>')
    act_bar = f'<div class="act-bar">{"".join(acts)}</div>'

    au = ""
    if authors:
        au = f'<p class="authors">{bi("Authors (from arXiv): ", "作者（来自 arXiv）：")}{esc(", ".join(authors[:8]))}{" et al." if len(authors) > 8 else ""}</p>'
    abs_html = ""
    if abstract:
        abs_html = f'<details class="abs" open><summary>{bi("Abstract (arXiv)", "论文摘要（arXiv）")}</summary><p>{esc(abstract)}</p></details>'
    bib_html = ""
    if e.get("bib"):
        bib_html = (f'<details class="bib" id="entry-bib"><summary>BibTeX</summary><pre>{esc(e["bib"])}</pre>'
                    f'<button type="button" class="copy">{bi("Copy", "复制")}</button></details>')
    rel = ""
    if related:
        rel = (f'<h2>{bi("Similar entries", "相似条目")}</h2><ul class="tlist">'
               + "".join(f'<li><a href="{esc(entry_slug(r["id"]))}.html">{title_html(r["title"])}</a> '
                         f'<span class="muted">· {esc(str(r["year"]))}{" · " + esc(r["org"]) if r.get("org") else ""}</span></li>'
                         for r in related)
               + f'</ul><p><a class="more" href="../topics/{t0["id"]}.html">{bi("All " + t0["en"] + " entries →", "查看全部" + t0["zh"] + "条目 →")}</a></p>')

    chips = "".join(
        f'<a class="chip topic t-{t}" href="../topics/{t}.html">{bi(topics_by_id[t]["en"], topics_by_id[t]["zh"])}</a>'
        for t in e["topics"])
    tags = emb_chips(e.get("emb", [])) + "".join(f'<span class="chip">{esc(t)}</span>' for t in (e.get("tags") or []))
    dl_rows = [f'<dt>{bi("Year & Type", "年份与类型")}</dt><dd>{esc(str(e["year"]))} · {bi(en_type, zh_type)}</dd>']
    if e.get("venue"):
        hon = f' · {esc(e["honor"])}' if e.get("honor") else ""
        dl_rows.append(f'<dt>{bi("Venue", "会议/期刊")}</dt><dd>{venue_badge(str(e["venue"]), "../")}{hon}</dd>')
    labs = [LAB_PAGES[i] for i in e.get("labs", []) if i in LAB_PAGES]
    if labs:
        lab_links = " · ".join(f'<a href="../labs/{lab["id"]}.html">{bi(lab["en"], lab["zh"])}</a>' for lab in labs)
        dl_rows.append(f'<dt>{bi("Affiliation", "机构")}</dt><dd>{lab_links}</dd>')
    elif e.get("org"):
        dl_rows.append(f'<dt>{bi("Affiliation", "机构")}</dt><dd>{esc(e["org"])}</dd>')
    lic = (st or {}).get("license")
    if lic is not None:
        dl_rows.append(f'<dt><a href="../code.html">{bi("Code license", "代码许可证")}</a></dt><dd>{license_label(lic)}</dd>')
    if st and st.get("archived"):
        dl_rows.append(f'<dt>{bi("Repository", "仓库状态")}</dt><dd><span class="badge">{bi("archived", "已归档")}</span></dd>')
    side_card = f'<div class="side-card"><dl class="side-dl">{"".join(dl_rows)}</dl><div class="chips">{chips}{tags}</div></div>'

    aid = str(e.get("arxiv") or "")
    m_ym = re.match(r"^(\d{4})\.", aid)
    if aid:
        shard_key = m_ym.group(1) if m_ym else "other"
        api_link = f'<a href="../api/v1/by-arxiv/{shard_key}.json">api/v1/by-arxiv/{shard_key}.json</a>'
    else:
        api_link = '<a href="../curated.json">curated.json</a>'
    dev_drawer = (
        f'<details class="dev-drawer"><summary>{bi("Developer & Agent API", "开发者与 Agent 接口")}</summary>'
        f'<p class="muted">{bi("Static JSON shard:", "静态 JSON 分片：")} {api_link}</p>'
        f'<p class="muted">{bi("API catalog:", "接口清单：")} <a href="../api/v1/manifest.json">manifest.json</a> · <a href="../skill/SKILL.md">SKILL.md</a></p>'
        f'<div class="cmd-row"><code>uvx embodied-ai-radar-mcp</code>'
        f'<button type="button" class="cite-btn" data-copy="uvx embodied-ai-radar-mcp">{bi("Copy", "复制")}</button></div>'
        f'</details>'
    )

    article_ld = {
        "@type": SCHEMA_TYPE.get(e["type"], "CreativeWork"),
        "name": title_plain,
        "headline": title_plain,
        "url": f"{SITE_URL}e/{slug}.html",
        "description": f"{e['takeaway_en']} / {e['takeaway_zh']}",
        "sameAs": [u for _, _, u in links],
        "dateCreated": str(e["year"]),
        "datePublished": str(published or e.get("added") or e["year"]),
        "about": [topics_by_id[t]["en"] for t in e["topics"]],
    }
    if e.get("arxiv"):
        article_ld["identifier"] = f"arXiv:{e['arxiv']}"
    if e.get("code"):
        article_ld["codeRepository"] = e["code"]
    if e.get("tags"):
        article_ld["keywords"] = ", ".join(str(t) for t in e["tags"])
    if e.get("venue"):
        article_ld["isPartOf"] = {"@type": "Event", "name": str(e["venue"])}
    if authors:
        article_ld["author"] = [{"@type": "Person", "name": a} for a in authors[:20]]
    crumb_ld = {
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": SITE_URL},
            {"@type": "ListItem", "position": 2, "name": "Topics", "item": f"{SITE_URL}topics/index.html"},
            {"@type": "ListItem", "position": 3, "name": t0["en"], "item": f"{SITE_URL}topics/{t0['id']}.html"},
            {"@type": "ListItem", "position": 4, "name": title_plain, "item": f"{SITE_URL}e/{slug}.html"},
        ],
    }
    ld = {"@context": "https://schema.org", "@graph": [article_ld, crumb_ld]}
    main_col = (
        f'<div class="entry-main">'
        f'<div class="meta"><span class="badge">{bi(en_type, zh_type)}</span> {meta_bits} {star}</div>'
        f'<h1><a href="{esc(main)}" rel="noopener">{title_html(e["title"])}</a></h1>'
        f'{callout}{act_bar}{au}{abs_html}{bib_html}{rel}'
        f'</div>'
    )
    side_col = f'<aside class="entry-side">{side_card}{dev_drawer}</aside>'
    return crumbs + f'<div class="entry-grid">{main_col}{side_col}</div>\n' + ld_script(ld)


def curated_card(e: dict, topics_by_id: dict, root: str, detail: bool = False, include_bib: bool = False) -> str:
    links = links_of(e)
    main = links[0][2]
    en, zh = TYPE_LABEL[e["type"]]
    chips = "".join(
        f'<a class="chip topic t-{t}" href="{root}topics/{t}.html">{bi(topics_by_id[t]["en"], topics_by_id[t]["zh"])}</a>'
        for t in e["topics"])
    tags = emb_chips(e.get("emb", [])) + "".join(f'<span class="chip">{esc(t)}</span>' for t in (e.get("tags") or []))
    star = rating_badge(e.get("rating", 0))
    if e.get("added"):
        star += f' <span class="badge new">{bi("new", "新")} {esc(str(e["added"]))}</span>'
    linkrow = " · ".join(f'<a href="{esc(u)}" rel="noopener">{bi(a, b)}</a>' for a, b, u in links)
    if not detail:
        linkrow += f' · <a class="perma" href="{esc(entry_href(e["id"], root))}">{bi("Details", "详情")}</a>'
    st = repo_stat(e)
    if st:
        linkrow += f' <span class="gh" title="GitHub stars">★&nbsp;{fmt_stars(st["stars"])}</span>'
        if st.get("archived"):
            linkrow += f' <span class="badge">{bi("archived", "已归档")}</span>'
    linkrow += hf_link(e.get("arxiv"), e.get("hf"))
    show_bib = detail or include_bib
    if not show_bib and e.get("bib"):
        linkrow += ' · <button type="button" class="cite-btn">BibTeX</button>'
    bib_html = f"\n{bib_block(e.get('bib'))}" if show_bib and e.get("bib") else ""
    meta = " · ".join(x for x in [esc(str(e["year"])), esc(e.get("org", ""))] if x)
    h = "h1" if detail else "h3"
    if e.get("venue"):
        meta += " " + venue_badge(str(e["venue"]), root)
    if e.get("honor"):
        meta += f' <span class="badge venue">{e["honor"]}</span>'
    return f"""<article class="card" id="{esc(e['id'])}" data-t="{esc(' '.join(e['topics']))}" data-r="{e.get('rating', 0)}" data-y="{esc(str(e['year']))}"{' data-c="1"' if e.get('code') else ''}{' data-h="1"' if e.get('honor') else ''}>
<div class="meta"><span class="badge">{bi(en, zh)}</span> {meta} {star}</div>
<{h}><a href="{esc(main)}" rel="noopener">{title_html(e['title'])}</a></{h}>
<p class="take">{bi(e['takeaway_en'], e['takeaway_zh'])}</p>
<div class="links">{linkrow}</div>{bib_html}
<div class="chips">{chips}{tags}</div>
</article>"""


def feed_card(p: dict, topics_by_id: dict, root: str, include_bib: bool = False) -> str:
    authors = ", ".join(p.get("authors", [])[:4])
    if len(p.get("authors", [])) > 4:
        authors += " et al."
    chips = "".join(
        f'<a class="chip topic t-{t}" href="{root}topics/{t}.html">{bi(topics_by_id[t]["en"], topics_by_id[t]["zh"])}</a>'
        for t in p.get("topics", []) if t in topics_by_id) + emb_chips(p.get("emb", []))
    code = "".join(f' · <a href="{esc(u)}" rel="noopener">{bi("Code", "代码")}</a>' for u in p.get("code", [])[:1])
    if not code and p.get("code_pending"):
        code = (' · <span class="muted" title="' + esc(p["code_pending"][0]) + '">'
                + bi("Code: not public yet", "代码：尚未公开") + "</span>")
    elif code and p.get("stars") is not None:
        code += f' <span class="gh" title="GitHub stars">★&nbsp;{fmt_stars(p["stars"])}</span>'
    proj = "".join(f' · <a href="{esc(u)}" rel="noopener">{bi("Project", "项目页")}</a>' for u in p.get("project", [])[:1])
    has_code = '<span class="badge code">code</span>' if p.get("code") else ""
    v = paper_venue(p)
    if v:
        has_code += " " + venue_badge(v, root)
    honor = paper_honor(p)
    if honor:
        has_code += f' <span class="badge venue">{honor}</span>'
    cite_btn = "" if include_bib else ' · <button type="button" class="cite-btn">BibTeX</button>'
    bib_html = (f'\n{bib_block(bibtex(p["id"], p["title"], p.get("authors", []), p.get("published", ""), p.get("primary", "")))}'
                if include_bib else "")
    return f"""<article class="card feed" id="arxiv-{esc(p['id'])}" data-aid="{esc(p['id'])}" data-pc="{esc(p.get('primary', ''))}" data-pub="{esc(p.get('published', ''))}" data-t="{esc(' '.join(p.get('topics', [])))}"{' data-c="1"' if p.get('code') else ''}{' data-h="1"' if honor else ''}>
<div class="meta"><span class="badge">arXiv {esc(p.get('primary', ''))}</span> {esc(p.get('published', ''))} {has_code}</div>
<h3><a href="https://arxiv.org/abs/{esc(p['id'])}" rel="noopener">{esc(p['title'])}</a></h3>
<p class="authors">{esc(authors)}</p>
<details><summary>{bi("Abstract", "摘要")}</summary><p>{esc(p.get('abstract', ''))}</p></details>
<div class="links"><a href="https://arxiv.org/abs/{esc(p['id'])}" rel="noopener">arXiv</a> · <a href="https://arxiv.org/pdf/{esc(p['id'])}" rel="noopener">PDF</a>{code}{proj}{hf_link(p['id'], p.get('hf'))}{cite_btn}</div>{bib_html}
<div class="chips">{chips}</div>
</article>"""


RATING_LABEL = {3: ("Must-read (one per topic)", "必读（每个主题仅一篇）"), 2: ("Highly recommended", "强烈推荐"), 1: ("Recommended", "推荐")}


def rating_badge(r: int) -> str:
    """Editor's rating ★★★ / ★★ / ★ (no badge for unrated entries)."""
    if not r:
        return ""
    en, zh = RATING_LABEL[r]
    return f' <span class="rate r{r}" title="{esc(en)} · {esc(zh)}">{"★" * r}</span>'


def write_picks_bib(es: list[dict], day: str) -> int:
    """_site/picks-latest.bib: the newest day's agent picks for Zotero/EndNote/Mendeley. Topics and the rating become
    keywords (Zotero tags); the takeaways and the code link become a note. Returns the number of entries written."""
    names = {t["id"]: t["en"].replace(", ", " / ").replace("&", "\\&") for t in load_topics()}  # commas separate keywords
    out, seen = [], set()
    for e in es:
        b = e.get("bib")
        if not b:
            continue
        key = b.split("{", 1)[1].split(",", 1)[0]
        k2, n = key, 1
        while k2 in seen:
            n += 1
            k2 = f"{key}{chr(96 + n)}"
        seen.add(k2)
        b = b.replace(key, k2, 1)
        kw = [names[t] for t in e["topics"] if t in names] + ([f"Rating {e['rating']}"] if e["rating"] else []) + ["Embodied AI Radar"]
        note = " — ".join(x for x in (e["takeaway_en"], e["takeaway_zh"], f"Code: {e['code']}" if e.get("code") else "") if x)
        note = note.replace("\\", "").replace("{", "(").replace("}", ")").replace("%", "\\%").replace("&", "\\&")
        out.append(b[:-1] + f"  keywords = {{{', '.join(kw)}}},\n  note = {{{note}}},\n}}")
    head = f"% Embodied AI Radar: agent picks added on {day} ({len(out)} entries). {SITE_URL}\n\n"
    (OUT / "picks-latest.bib").write_text(head + "\n\n".join(out) + "\n", encoding="utf-8")
    return len(out)


def rated_groups(cur: list[dict], tby: dict, root: str, tid: str) -> str:
    """Topic page: curated cards grouped ★★★ / ★★ / ★ / the rest, so the best entries come first.
    ★★★ belongs to the entry's primary topic; on other topic pages it is shown as ★★, so each page has one must-read."""
    cur = [e if e["rating"] < 3 or e["topics"][0] == tid else {**e, "rating": 2} for e in cur]
    out = []
    for r, en, zh in ((3, "★★★ Must-read", "★★★ 必读"), (2, "★★ Highly recommended", "★★ 强烈推荐"), (1, "★ Recommended", "★ 推荐"), (0, "More", "更多")):
        g = [e for e in cur if e["rating"] == r]
        if g:
            out.append(f'<h3 class="rate-h r{r}">{bi(en, zh)} <span class="muted">({len(g)})</span></h3>'
                       f'<div class="cards">{"".join(curated_card(e, tby, root) for e in g)}</div>')
    return "".join(out)


CONF_LABEL = {"ongoing": ("On now", "正在进行"), "upcoming": ("Upcoming", "即将举行"),
              "finished": ("Finished", "已结束")}
CONF_BADGE = {"ongoing": "conf-b", "upcoming": "conf-u", "finished": "conf-f"}
CONF_HEAD = {"ongoing": ("On now", "正在进行"), "upcoming": ("Upcoming", "即将举行"),
             "finished": ("Recently finished", "近期结束")}


def conf_count(c: dict, venues: dict) -> int:
    """Papers in the radar for this conference (curated + accepted feed papers)."""
    k = c.get("venue")
    return (len(venues[k]["c"]) + len(venues[k]["f"])) if k in venues else 0


def conference_page(confs: list[dict], venues: dict, prog: dict | None) -> str:
    order = {"ongoing": 0, "upcoming": 1, "finished": 2}
    confs = sorted(confs, key=lambda c: (order[c["status"]],
                                         -c["end"].toordinal() if c["status"] != "upcoming" else c["start"].toordinal(),
                                         c["name"]))
    sections = []
    for st in ("ongoing", "upcoming", "finished"):
        group = [c for c in confs if c["status"] == st]
        if not group:
            continue
        rows = []
        for c in group:
            n = conf_count(c, venues)
            links = [f'<a href="{esc(c["url"])}" rel="noopener">{bi("Official site", "官网")}</a>']
            if c.get("program"):
                links.append(f'<a href="{esc(c["program"])}" rel="noopener">{bi("Program and accepted papers", "日程与录用论文")}</a>')
            if n and c.get("venue") in VENUE_PAGES:
                links.append(f'<a href="venues/{venue_slug(c["venue"])}.html">{bi(f"{n} papers in the radar →", f"本站收录 {n} 篇 →")}</a>')
            elif n:
                links.append(f'<a href="venues/index.html">{bi(f"{n} papers in the radar →", f"本站收录 {n} 篇 →")}</a>')
            if prog and c["id"] == PROGRAM:
                links.append(f'<a href="venues/{PROGRAM}-program.html">{bi("Program guide, every accepted paper →", "会议指南，含全部录用论文 →")}</a>')
            note = bi(c.get("note_en", ""), c.get("note_zh", "")) if c.get("note_en") else ""
            label = CONF_LABEL[st]
            rows.append(
                f'<div class="conf st-{st}"><div class="conf-head"><h2>{esc(c["name"])}</h2>'
                f'<span class="badge conf-badge {CONF_BADGE[st]}">{bi(*label)}</span></div>'
                f'<p class="muted">{esc(c["dates"])} · {esc(c["city"])}</p>'
                + (f"<p>{note}</p>" if note else "")
                + f'<p class="conf-links">{" · ".join(links)}</p></div>')
        sections.append(f'<h2>{bi(*CONF_HEAD[st])}</h2>' + "".join(rows))
    lead = bi("What is on now, what comes next, and where the accepted papers are. Dates and cities come "
              "from the official conference pages; paper counts are live from the radar.",
              "哪些会议正在进行、接下来是什么、录用论文在哪里。日期与城市来自会议官网，论文数实时统计自本站收录。")
    tail = (f'<h2>{bi("Browse by venue", "按会议/期刊浏览")}</h2><p class="muted">'
            f'{bi("Every conference and journal with at least", "收录论文不少于")} {VENUE_MIN} '
            f'{bi("papers, newest year first.", "篇的会议与期刊，按年份从新到旧。")} '
            f'<a href="venues/index.html">{bi("Venue index →", "会议索引 →")}</a></p>')
    return f'<h1>{bi("Conferences", "会议日历")}</h1><p class="lead">{lead}</p>' + "".join(sections) + tail


def conf_banner(confs: list[dict], venues: dict) -> str:
    """Home-page strip: the conferences running now (else the next ones), linking to conferences.html."""
    if not confs:
        return ""
    ongoing = [c for c in confs if c["status"] == "ongoing"]
    pick = sorted(ongoing, key=lambda c: c["end"]) or sorted(
        (c for c in confs if c["status"] == "upcoming"), key=lambda c: c["start"])[:1]
    if not pick:
        return ""
    pick = pick[:2]

    def short(c: dict) -> str:
        d = c["dates"]
        return d.replace(f", {c['start'].year}", "") if c["start"].year == c["end"].year else d

    total = sum(conf_count(c, venues) for c in pick)
    en = " and ".join(f"{c['name']} ({c['city'].split(',')[0]}, {short(c)})" for c in pick)
    zh = "、".join(f"{c['name']}（{c['city'].split(',')[0]}，{short(c)}）" for c in pick)
    head = ("On now:", "正在进行：") if ongoing else ("Next up:", "即将举行：")
    tail = (f" — {total} accepted papers in the radar" if total else "",
            f"——本站已收录 {total} 篇录用论文" if total else "")
    return (f'<a class="confb" href="conferences.html"><span class="confb-txt"><b>{bi(*head)}</b> {bi(en, zh)}{bi(*tail)}</span>'
            f'<span class="more">{bi("Conference calendar →", "会议日历 →")}</span></a>')


def collection_ld(name: str, url: str, desc: str, items: list[tuple[str, str]]) -> str:
    """Schema.org CollectionPage + ItemList for topic, venue and robot-type index pages."""
    return "\n" + ld_script({
        "@context": "https://schema.org",
        "@type": "CollectionPage",
        "name": name,
        "url": url,
        "description": desc,
        "mainEntity": {
            "@type": "ItemList",
            "numberOfItems": len(items),
            "itemListElement": [
                {"@type": "ListItem", "position": i + 1, "name": plain_title(t), "url": u}
                for i, (t, u) in enumerate(items[:20])
            ],
        },
    })


def page(title: str, body: str, root: str, desc: str, path: str, alt: str = "", md_alt: str = "",
         noindex: bool = False, og_type: str = "website") -> str:
    def _bi_nav(en: str, zh: str) -> str:
        return f'<span lang=en>{esc(en)}</span><span lang=zh>{esc(zh)}</span>'

    home_href = root or "./"
    sections = [("", "Home", "首页", lambda p: p in ("", "index.html")),
                ("search.html", "Search", "搜索", lambda p: p == "search.html"),
                ("feed.html", "Daily arXiv", "每日 arXiv", lambda p: p == "feed.html" or p.startswith("feed/")),
                ("topics/index.html", "Topics", "主题", lambda p: p.startswith("topics/")),
                ("code.html", "Code", "代码", lambda p: p == "code.html"),
                ("digest/index.html", "Weekly", "周报", lambda p: p.startswith("digest/")),
                ("resources.html", "Learn", "资源", lambda p: p in ("resources.html", "start.html"))]
    on = ' class="on" aria-current="page"'
    nav = "".join(
        f'<a href="{home_href if href == "" else root + href}"{on if hit(path) else ""}>{_bi_nav(en, zh)}</a>'
        for href, en, zh, hit in sections
    )
    own = STATS.get(OWN_REPO, {}).get("stars")
    star_txt = f"★ {fmt_stars(own)}" if isinstance(own, int) and own > 0 else "★"
    header_html = (
        f'<header class="top"><div class="wrap">'
        f'<a class="brand" href="{home_href}">{RADAR_MARK}{_bi_nav("Embodied AI Radar", "具身智能雷达")}</a>'
        f'<nav aria-label="Primary">{nav}</nav>'
        f'<div class="hact">'
        f'<a id="cmdk-btn" class="hb" href="{root}search.html" aria-label="Search"><kbd>⌘K</kbd></a>'
        f'<a class="hb hgh" href="{REPO_URL}" rel="noopener" aria-label="GitHub"><i class="igh"></i><b>{star_txt}</b></a>'
        f'<a class="hb hdy" href="{DY_URL}" rel="noopener" title="抖音 @kian0711"><i class="idy"></i></a>'
        f'<button id="theme" class="hb" type="button" aria-label="Theme"></button>'
        f'<button id="lang" class="hb" type="button" aria-label="Language"></button>'
        f'<button id="nav-open" class="hb" type="button" aria-label="Menu"><i class="im"></i></button>'
        f'</div></div></header>'
    )
    md_tag = f'\n<link rel="alternate" type="text/markdown" title="Markdown" href="{SITE_URL}{esc(md_alt)}">' if md_alt else ""
    robots_tag = '<meta name="robots" content="noindex, follow">' if noindex else f'<link rel="canonical" href="{SITE_URL}{path}">'
    return f"""<!doctype html>
<html lang="en" class="no-js" data-root="{esc(root)}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
{robots_tag}
<link rel="llms-txt" href="{SITE_URL}llms.txt">
<link rel="alternate" type="application/atom+xml" title="Embodied AI Radar" href="{root}feed.xml">{alt}{md_tag}
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:type" content="{esc(og_type)}">
<meta property="og:url" content="{SITE_URL}{path}">
<meta property="og:image" content="{SITE_URL}assets/og.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="{FAVICON_URI}">
<link rel="stylesheet" href="{root}assets/style.css?v={ASSET_V}">
<script>try{{var r=document.documentElement,l=new URLSearchParams(location.search).get('lang')||localStorage.getItem('lang')||((navigator.language||'').startsWith('zh')?'zh':'en'),t=localStorage.getItem('theme'),v=localStorage.getItem('view');r.classList.remove('no-js');if(l==='zh')r.classList.add('zh');if(localStorage.getItem('starbar')==='off')r.classList.add('nostar');if(t==='dark'||t==='light')r.dataset.theme=t;if(v==='compact')r.dataset.view=v;r.lang=l==='zh'?'zh-CN':'en'}}catch(e){{}}</script>
</head>
<body>
<a class="skip" href="#main">{_bi_nav("Skip to content", "跳至正文")}</a>
{header_html}
<main id="main" class="wrap">
{body}
</main>
<footer class="wrap foot">
<p><a href="{REPO_URL}/issues/new">{bi("Suggest a paper or report a problem", "推荐论文或反馈问题")}</a> · <a class="dy-foot" href="{DY_URL}" rel="noopener">抖音@kian0711</a> · <span class="muted">{bi("For AI agents:", "AI Agent 入口：")}</span> <a href="{root}llms.txt">llms.txt</a> · <a href="{root}latest.md">latest.md</a> · <a href="{root}api/v1/manifest.json">JSON API</a> · <a href="{root}skill/SKILL.md">Skill / MCP</a></p>
</footer>
<script src="{root}assets/app.js?v={ASSET_V}" defer></script>
</body>
</html>
"""


def atom(papers: list[dict], title: str, path: str, today: dt.date) -> str:
    items = "".join(f"""<entry><title>{esc(p['title'])}</title><id>https://arxiv.org/abs/{esc(p['id'])}</id>
<link href="https://arxiv.org/abs/{esc(p['id'])}"/><updated>{esc(p.get('published', today.isoformat()))}T00:00:00Z</updated>
<summary>{esc(p.get('abstract', ''))}</summary></entry>""" for p in papers)
    return f"""<?xml version="1.0" encoding="utf-8"?>
<feed xmlns="http://www.w3.org/2005/Atom"><title>{esc(title)}</title>
<link href="{SITE_URL}"/><link rel="self" href="{SITE_URL}{path}"/><id>{SITE_URL}{"" if path == "feed.xml" else path}</id>
<updated>{today.isoformat()}T00:00:00Z</updated><author><name>Embodied AI Radar</name></author>
{items}
</feed>
"""


def picks_atom(entries: list[dict], today: dt.date, limit: int = 60) -> str:
    """Low-volume feed: only agent picks (curated entries with `added:`), newest first, bilingual takeaway."""
    picks = sorted((e for e in entries if e.get("added")), key=lambda e: (str(e["added"]), e["id"]), reverse=True)[:limit]
    items = "".join(f"""<entry><title>{esc(e['title'])}</title><id>{SITE_URL}e/{esc(entry_slug(e['id']))}.html</id>
<link href="{SITE_URL}e/{esc(entry_slug(e['id']))}.html"/><updated>{esc(str(e['added']))}T00:00:00Z</updated>
<summary>{esc(e.get('takeaway_en', ''))}\n\n{esc(e.get('takeaway_zh', ''))}</summary></entry>""" for e in picks)
    latest = str(picks[0]["added"]) if picks else today.isoformat()
    return f"""<?xml version="1.0" encoding="utf-8"?>
<feed xmlns="http://www.w3.org/2005/Atom"><title>Embodied AI Radar — agent picks / 精选</title>
<link href="{SITE_URL}"/><link rel="self" href="{SITE_URL}picks.xml"/><id>{SITE_URL}picks.xml</id>
<updated>{latest}T00:00:00Z</updated><author><name>Embodied AI Radar</name></author>
{items}
</feed>
"""


def week_id(d: dt.date) -> str:
    y, w, _ = d.isocalendar()
    return f"{y}-W{w:02d}"


def md_to_html(md: str) -> str:
    """Tiny Markdown subset for digests: headings, lists, blockquotes, links, bold, italics, paragraphs."""
    out, in_list, in_quote = [], False, False

    def inline(t: str) -> str:
        t = esc(t)
        if len(t) > 2 and t.startswith("_") and t.endswith("_"):  # whole-line italics
            t = f"<em>{t[1:-1]}</em>"
        t = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", t)
        t = re.sub(r"(?<![*A-Za-z0-9])\*(?!\s)([^*]+?)(?<!\s)\*(?![*A-Za-z0-9])", r"<em>\1</em>", t)  # CJK-friendly
        t = re.sub(r"\[([^\]]+)\]\((https?://[^)\s]+)\)", r'<a href="\2" rel="noopener">\1</a>', t)
        return t

    for line in md.splitlines():
        s = line.rstrip()
        if s.startswith(">"):  # blockquote; a bare ">" separates paragraphs inside it
            if in_list:
                out.append("</ul>")
                in_list = False
            if not in_quote:
                out.append('<blockquote class="intro">')
                in_quote = True
            body = s[1:].strip()
            if body:
                out.append(f"<p>{inline(body)}</p>")
            continue
        if in_quote:
            out.append("</blockquote>")
            in_quote = False
        if s.startswith("- "):
            if not in_list:
                out.append("<ul>")
                in_list = True
            out.append(f"<li>{inline(s[2:])}</li>")
            continue
        if in_list:
            out.append("</ul>")
            in_list = False
        m = re.match(r"^(#{1,4}) (.*)", s)
        if m:
            n = len(m.group(1)) + 1
            out.append(f"<h{n}>{inline(m.group(2))}</h{n}>")
        elif s:
            out.append(f"<p>{inline(s)}</p>")
    if in_list:
        out.append("</ul>")
    if in_quote:
        out.append("</blockquote>")
    return "\n".join(out)


def build() -> int:
    topics = load_topics()
    tby = {t["id"]: t for t in topics}
    entries, errs = load_curated(strict=False)
    if errs:
        print(f"warning: {len(errs)} curated data problems (run validate.py); building anyway")
    feed = load_arxiv_feed()
    today = dt.datetime.now(dt.timezone.utc).date()
    embs = load_embodiments()
    labs = load_labs()
    for e in entries:
        e["labs"] = labs_of(e.get("org"), labs)
    by_lab = {lab["id"]: sorted((e for e in entries if lab["id"] in e["labs"]),
                                key=lambda e: (-e["rating"], -int(e["year"]), e["title"])) for lab in labs}
    lab_list = sorted((lab for lab in labs if len(by_lab[lab["id"]]) >= LAB_MIN), key=lambda lab: (-len(by_lab[lab["id"]]), lab["en"]))
    LAB_PAGES.clear()
    LAB_PAGES.update({lab["id"]: lab for lab in lab_list})
    EMB.clear()
    EMB.update({m["id"]: m for m in embs})
    STATS.clear()
    STATS.update(load_stats())
    hf = load_hf()
    feed_ids = {p["id"] for p in feed}
    backfill = [p for p in load_venue_papers() if p["id"] not in feed_ids]  # venue pages + search only, not day pages
    merge_links(feed + backfill, hf)  # code/project links from Hugging Face paper pages when the arXiv comment has none
    merge_project_code(feed + backfill)  # code links found on the authors' project pages
    apply_feed_stats(feed + backfill, load_feed_stats())
    for p in feed + backfill:
        if p["id"] in hf:
            p["hf"] = hf[p["id"]]
    for e in entries:
        e["emb"] = classify(" ".join([e["takeaway_en"], " ".join(e.get("tags") or [])]), embs, title=e["title"], threshold=1)
    for e in entries:
        if e.get("arxiv") and str(e["arxiv"]) in hf:
            e["hf"] = hf[str(e["arxiv"])]
    prog = load_program(PROGRAM)
    prog_by_id = {str(x["arxiv"]): x for x in (prog or {}).get("papers", []) if x.get("arxiv")}
    finalists = set((load_program_extra(PROGRAM).get("awards") or {}).get("finalists") or [])  # OpenReview ids, hand-checked
    for x in prog_by_id.values():
        x["venue"] = prog["venue"]
    for p in feed + backfill:
        if p["id"] in prog_by_id:
            p["prog"] = prog_by_id[p["id"]]
    meta = load_curated_meta()
    for e in entries:
        m = meta.get(e.get("arxiv") or "")
        if m:
            e["bib"] = bibtex(e["arxiv"], e["title"], m["authors"], m.get("published", ""), m.get("primary", ""))
    for p in feed + backfill:
        p["emb"] = classify(p.get("abstract", ""), embs, title=p.get("title", ""), threshold=1)
    venues: dict[str, dict] = {}  # 'CoRL 2026' -> {"c": [curated entries], "f": [feed papers]}
    for e in entries:
        k = venue_key(e.get("venue"))
        if k:
            venues.setdefault(k, {"c": [], "f": []})["c"].append(e)
    cur_ids = {e.get("arxiv") for e in entries if e.get("arxiv")}
    comments = {p["id"]: p.get("comment") for p in feed + backfill}
    for e in entries:  # Oral / Spotlight comes from the arXiv comment, also for curated papers
        c = comments.get(e.get("arxiv"))
        if venue_key(venue_of(c)) == venue_key(e.get("venue")) and honor_of(c):
            e["honor"] = honor_of(c)
        x = prog_by_id.get(e.get("arxiv"))  # the official program wins, and fills in a missing venue
        if x:
            e["venue"] = e.get("venue") or x["venue"]
            h = paper_honor({"prog": x})
            if x["or"] in finalists:
                h = f"{h} · Award finalist" if h else "Award finalist"
            if h:
                e["honor"] = h
    for p in feed + backfill:
        k = venue_key(paper_venue(p))
        if k and p["id"] not in cur_ids:  # agent picks are curated entries already
            venues.setdefault(k, {"c": [], "f": []})["f"].append(p)
    VENUE_PAGES.clear()
    VENUE_PAGES.update(k for k, g in venues.items() if len(g["c"]) + len(g["f"]) >= VENUE_MIN)
    confs, cerrs = load_conferences()
    if cerrs:
        print(f"warning: {len(cerrs)} conference problems (run validate.py); skipping the broken rows")
    for c in confs:
        c["status"] = "upcoming" if today < c["start"] else ("finished" if today > c["end"] else "ongoing")

    if OUT.exists():
        shutil.rmtree(OUT)
    (OUT / "topics").mkdir(parents=True)
    (OUT / "digest").mkdir()
    (OUT / "data").mkdir()
    shutil.copytree(SRC / "assets", OUT / "assets")

    by_topic = {t["id"]: [e for e in entries if t["id"] in e["topics"]] for t in topics}
    feed_by_topic = {t["id"]: [p for p in feed if t["id"] in p.get("topics", [])] for t in topics}
    latest_date = feed[0]["published"] if feed else None
    week_cut = (today - dt.timedelta(days=7)).isoformat()
    feed_week = [p for p in feed if p.get("published", "") >= week_cut]

    # ---- search index
    site_cut = (today - dt.timedelta(days=FEED_DAYS_ON_SITE)).isoformat()
    idx = []
    for e in entries:
        t_plain = plain_title(e["title"])
        m_cur = meta.get(e.get("arxiv") or "") or {}
        au_cur = ", ".join((m_cur.get("authors") or [])[:8])
        al_cur = search_aliases(e["title"])
        idx.append({"k": "c", "id": e["id"], "t": t_plain, "y": e["year"], "ty": e["type"],
                    "o": e.get("org", ""), "au": au_cur, "al": al_cur, "en": e["takeaway_en"], "zh": e["takeaway_zh"],
                    "tp": e["topics"], "em": e["emb"], "tg": e.get("tags") or [], "h": e["rating"],
                    "l": links_of(e)[0][2], "a": e.get("arxiv"), "c": e.get("code"), "p": e.get("project"),
                    "v": str(e["venue"]) if e.get("venue") else None,
                    "s": (repo_stat(e) or {}).get("stars"), "u": (e.get("hf") or {}).get("upvotes")})
        it = idx[-1]  # keep the index small: drop empty fields and a link that app.js rebuilds from the arXiv id
        if it["a"] and it["l"] == f"https://arxiv.org/abs/{it['a']}":
            del it["l"]
        idx[-1] = {k: v for k, v in it.items() if v not in (None, [], "")} | {"k": "c", "id": e["id"], "t": it["t"]}
    ab_cut = (today - dt.timedelta(days=FEED_ABSTRACT_DAYS)).isoformat()
    for p in [p for p in feed if p.get("published", "") >= site_cut] + backfill:
        al_f = search_aliases(p["title"])
        it = {"k": "f", "id": p["id"], "t": p["title"], "d": p.get("published", ""),
              "au": ", ".join(p.get("authors", [])[:4]), "al": al_f, "tp": p.get("topics", []), "em": p["emb"],
              "c": (p.get("code") or [None])[0], "pc": p.get("primary", ""), "v": paper_venue(p),
              "pj": (p.get("project") or [None])[0], "s": p.get("stars") if p.get("code") else None,
              "u": (p.get("hf") or {}).get("upvotes")}
        if it["d"] >= ab_cut:  # keep the index small: older papers are searchable by title/authors only
            it["ab"] = p.get("abstract", "")[:240]
        idx.append({k: v for k, v in it.items() if v not in (None, [], "")} | {"k": "f", "id": p["id"], "t": p["title"]})
    topics_js = {t["id"]: [t["en"], t["zh"]] for t in topics}
    emb_js = {m["id"]: [m["en"], m["zh"]] for m in embs}
    (OUT / "data" / "index.json").write_text(
        json.dumps({"topics": topics_js, "emb": emb_js, "items": idx, "venues": {k: venue_slug(k) for k in sorted(VENUE_PAGES)}, "built": today.isoformat()}, ensure_ascii=False,
                   separators=(",", ":")), encoding="utf-8")

    # ---- index
    stats = (f'<div class="stats mini"><div><b>{len(entries)}</b>{bi("curated", "精选条目")}</div>'
             f'<div><b>{len(feed_week)}</b>{bi("new arXiv papers this week", "本周新 arXiv 论文")}</div>'
             f'<div><b>{esc(latest_date or "—")}</b>{bi("latest intake", "最近收录")}</div></div>')
    topic_opts = "".join(f'<option value="{t["id"]}" data-en="{esc(t["en"])}" data-zh="{esc(t["zh"])}">{esc(t["en"])}</option>' for t in topics)
    emb_opts = "".join(f'<option value="{m["id"]}" data-en="{esc(m["en"])}" data-zh="{esc(m["zh"])}">{esc(m["en"])}</option>' for m in embs)
    venue_n: dict[str, int] = {}
    for it in idx:
        if it.get("v"):
            ser = str(it["v"]).rsplit(" ", 1)[0] if re.search(r" 20\d\d$", str(it["v"])) else str(it["v"])
            venue_n[ser] = venue_n.get(ser, 0) + 1
    venue_opts = ('<option value="*" data-en="Any accepted venue" data-zh="任意已录用会议/期刊">Any accepted venue</option>'
                  + "".join(f'<option value="{esc(v)}">{esc(v)} ({n})</option>'
                            for v, n in sorted(venue_n.items(), key=lambda x: (-x[1], x[0])) if n >= 2))
    search = f"""<section class="search" id="search">
<h1 class="sr-only">{bi("Search", "搜索")}</h1>
<input id="q" type="search" placeholder="Search papers, code, datasets… / 搜索论文、代码（支持中文关键词）…" aria-label="Search" autocomplete="off">
<div class="filters">
<select id="f-topic" aria-label="Topic"><option value="" data-en="All topics" data-zh="全部主题">All topics</option>{topic_opts}</select>
<select id="f-emb" aria-label="Embodiment"><option value="" data-en="Any robot" data-zh="全部机器人形态">Any robot</option>{emb_opts}</select>
<select id="f-kind" aria-label="Source"><option value="" data-en="Curated + daily feed" data-zh="精选 + 每日论文">Curated + daily feed</option><option value="c" data-en="Curated only" data-zh="仅精选">Curated only</option><option value="f" data-en="Daily feed only" data-zh="仅每日论文">Daily feed only</option></select>
<select id="f-venue" aria-label="Venue"><option value="" data-en="Any venue" data-zh="全部会议/期刊">Any venue</option>{venue_opts}</select>
<select id="f-sort" aria-label="Sort"><option value="" data-en="Sort: best match" data-zh="排序：默认">Sort: best match</option><option value="new" data-en="Sort: newest" data-zh="排序：最新">Sort: newest</option><option value="stars" data-en="Sort: GitHub stars" data-zh="排序：GitHub 星标">Sort: GitHub stars</option><option value="hf" data-en="Sort: HF upvotes" data-zh="排序：HF 点赞">Sort: HF upvotes</option></select>
<label><input id="f-code" type="checkbox"> {bi("Has code", "有代码")}</label>
</div>
<p id="count" class="muted"></p>
<div id="results"></div>
</section>"""
    hi = sorted((e for e in entries if e["rating"] >= 2), key=lambda e: (-e["rating"], e["topics"][0], -int(e["year"])))
    recent_picks = sorted((e for e in entries if e.get("added")), key=lambda e: str(e["added"]), reverse=True)[:6]
    quick = (f'<div class="quick"><a class="qbtn" href="start.html">{bi("New to embodied AI? Start with the reading path →", "刚入门具身智能？从入门路线开始 →")}</a>'
             f'<a class="qbtn" href="search.html">{bi("Search and filter everything →", "搜索与筛选全部内容 →")}</a></div>')
    picks_html = f'<div class="sec-head">{quick}</div>'
    pack_btn = ""
    if recent_picks:
        last_day = str(recent_picks[0]["added"])
        todays = [e for e in entries if str(e.get("added")) == last_day]
        n_pack = write_picks_bib(todays, last_day)
        if n_pack:
            pack_btn = (f' <a class="pack" href="picks-latest.bib" download="embodied-ai-radar-picks-{last_day}.bib" '
                        f'title="BibTeX for Zotero / EndNote / Mendeley: File → Import">⬇ {bi(f"Picks of {last_day} ({n_pack}), BibTeX", f"下载 {last_day} 精选（{n_pack} 篇）BibTeX")}</a>')
    if recent_picks:
        picks_html = (f'<div class="sec-head"><h2>{bi("Newly added picks", "最新精选")} <span class="muted">(<a href="picks.xml">{bi("Atom feed", "Atom 订阅")}</a>)</span>{pack_btn}</h2></div>'
                      f'<div class="cards picks-grid">{"".join(curated_card(e, tby, "") for e in recent_picks)}</div>'
                      f'{quick}')
    by_repo: dict[str, dict] = {}  # one row per repo; prefer the non-paper entry (e.g. "LeRobot" over a paper using it)
    for e in entries:
        k = repo_key(e.get("code"))
        if k and k in STATS and (k not in by_repo or (by_repo[k]["type"] == "paper" and e["type"] != "paper")):
            by_repo[k] = e
    popular = sorted(((STATS[k], e) for k, e in by_repo.items()), key=lambda x: -x[0]["stars"])[:10]
    gains, span = star_gains(load_history())

    def gain_badge(k: str) -> str:
        g = gains.get(k, 0)
        return f' <span class="badge rise" title="GitHub stars gained in the last {span} days">+{fmt_stars(g)}</span>' if g > 0 else ""

    def short(t: str) -> str:
        return title_html(t) if len(t) < 70 else title_html(t[:67]) + "…"

    popular_html = ""
    if popular:
        rows = "".join(
            f'<li><span class="poplist-hd"><span class="poplist-rk">{idx:02d}</span>'
            f'<span class="nw"><span class="gh">★&nbsp;{fmt_stars(st["stars"])}</span>{gain_badge(repo_key(e["code"]) or "")}</span></span>'
            f'<a class="poplist-main" href="{esc(e["code"])}" rel="noopener">{esc(e["code"].split("github.com/")[1].rstrip("/"))}</a>'
            f'<span class="muted"><span class="poplist-sep"> · </span><a href="{esc(entry_href(e["id"]))}">{short(e["title"])}</a></span></li>'
            for idx, (st, e) in enumerate(popular, 1))
        popular_html = (f'<h2>{bi("Most-starred open-source code", "最受关注的开源代码")}</h2>'
                        f'<p class="muted">{bi("GitHub stars of curated entries, refreshed weekly.", "精选条目的 GitHub 星标数，每周更新。")}</p>'
                        f'<ol class="poplist">{rows}</ol>')
    # repos that gained the most GitHub stars over the last week (curated code + code of recent feed papers)
    rising_html = ""
    if gains:
        owner_of: dict[str, tuple[str, str, str]] = {}  # repo -> (repo url, title, detail link)
        for p in feed:
            for u in p.get("code") or []:
                k = repo_key(u)
                if k and k not in owner_of:
                    owner_of[k] = (u, p["title"], f'https://arxiv.org/abs/{p["id"]}')
        for k, e in by_repo.items():
            owner_of[k] = (e["code"], e["title"], entry_href(e["id"]))
        top = sorted(((g, k) for k, g in gains.items() if g > 0 and k in owner_of), reverse=True)[:10]
        if top:
            rows = "".join(
                f'<li><span class="poplist-hd"><span class="poplist-rk">{idx:02d}</span>'
                f'<span class="badge rise">+{fmt_stars(g)}</span></span>'
                f'<a class="poplist-main" href="{esc(owner_of[k][0])}" rel="noopener">{esc(k)}</a>'
                f'<span class="muted"><span class="poplist-sep"> · </span><a href="{esc(owner_of[k][2])}">{short(owner_of[k][1])}</a></span></li>'
                for idx, (g, k) in enumerate(top, 1))
            rising_html = (f'<h2>{bi("Rising this week", "本周升温")}</h2>'
                           f'<p class="muted">{bi(f"GitHub stars gained in the last {span} days by code from curated entries and recent arXiv papers.", f"精选条目与近期 arXiv 论文的代码在最近 {span} 天新增的 GitHub 星标。")}</p>'
                           f'<ol class="poplist">{rows}</ol>')
    # papers from the feed / curated data that the community upvoted on Hugging Face Daily Papers recently
    hf_html = ""
    hf_cut = (today - dt.timedelta(days=14)).isoformat()
    cur_by_arxiv = {str(e["arxiv"]): e for e in entries if e.get("arxiv")}
    hf_rows: dict[str, tuple[int, str, str]] = {}  # arxiv id -> (upvotes, title, our link)
    for p in feed:
        if p.get("hf") and str(p["hf"].get("date", "")) >= hf_cut:
            hf_rows[p["id"]] = (p["hf"]["upvotes"], p["title"], f'https://arxiv.org/abs/{p["id"]}')
    for a, e in cur_by_arxiv.items():
        if e.get("hf") and str(e["hf"].get("date", "")) >= hf_cut:
            hf_rows[a] = (e["hf"]["upvotes"], e["title"], entry_href(e["id"]))
    hf_top = sorted(hf_rows.items(), key=lambda x: (-x[1][0], x[0]))[:10]
    if hf_top:
        rows = "".join(
            f'<li><span class="poplist-hd"><span class="poplist-rk">{idx:02d}</span>'
            f'<a class="badge rise" href="https://huggingface.co/papers/{esc(a)}" rel="noopener" title="Hugging Face 点赞 · Upvotes on Hugging Face Daily Papers">▲&nbsp;{n}</a></span>'
            f'<a class="poplist-main" href="{esc(link)}">{short(t)}</a></li>'
            for idx, (a, (n, t, link)) in enumerate(hf_top, 1))
        hf_html = (f'<h2>{bi("Upvoted on Hugging Face", "Hugging Face 热议")}</h2>'
                   f'<p class="muted">{bi("Robotics papers from our feed that made Hugging Face Daily Papers in the last 14 days, by community upvotes.", "最近 14 天登上 Hugging Face Daily Papers 的本站收录论文，按社区点赞数排序。")}</p>'
                   f'<ol class="poplist">{rows}</ol>')
    topic_grid = "".join(
        f'<a class="tile t-{t["id"]}" href="topics/{t["id"]}.html"><h3>{bi(t["en"], t["zh"])}</h3>'
        f'<p>{bi(t["desc_en"], t["desc_zh"])}</p><span class="muted">{len(by_topic[t["id"]])} {bi("curated", "精选")} · '
        f'{len([p for p in feed_by_topic[t["id"]] if p.get("published", "") >= week_cut])} {bi("new this week", "本周新增")}</span></a>'
        for t in topics)
    fresh = "".join(feed_card(p, tby, "") for p in feed[:8])
    # home: row of this year's (and next year's) venue pages, those with the most papers posted in the last 30 days
    # first (the backfill would otherwise put last spring's ICRA above next week's CoRL)
    v_cut = (today - dt.timedelta(days=30)).isoformat()
    cur_v = sorted((k for k in VENUE_PAGES if int(k.rsplit(" ", 1)[1]) >= today.year),
                   key=lambda k: (-sum(p.get("published", "") >= v_cut for p in venues[k]["f"]), -(len(venues[k]["c"]) + len(venues[k]["f"])), k))[:6]
    prog_row = (f'<p class="start-link"><a class="more" href="venues/{PROGRAM}-program.html">{bi(f"{prog['venue']}: program guide with every accepted paper, sessions and posters →", f"{prog['venue']}：会议指南，含全部录用论文、日程与海报 →")}</a></p>'
                if prog and today <= PROGRAM_HOME_UNTIL else "")
    venue_row = (f'<p class="muted">{bi("Accepted at:", "会议/期刊录用：")} '
                 + " · ".join(f'<a href="venues/{venue_slug(k)}.html">{esc(k)}</a> ({len(venues[k]["c"]) + len(venues[k]["f"])})' for k in cur_v)
                 + f' · <a href="venues/index.html">{bi("All venues →", "全部 →")}</a></p>') if cur_v else ""
    tabs = [(k, lbl_en, lbl_zh, h) for k, lbl_en, lbl_zh, h in (
        ("hf", "▲ HF Upvoted", "▲ HF 热议", hf_html),
        ("rise", "↗ Rising 7d", "↗ 本周升温", rising_html),
        ("pop", "★ Most Starred", "★ 开源星标榜", popular_html),
    ) if h]
    if tabs:
        tab_btns = "".join(
            f'<button type="button" class="tseg{" is-on" if i == 0 else ""}" role="tab" '
            f'aria-selected="{"true" if i == 0 else "false"}" data-tk="{k}">{bi(en, zh)}</button>'
            for i, (k, en, zh, _) in enumerate(tabs)
        )
        trend_cols = "".join(
            f'<div class="tcol k-{k}{" is-on" if i == 0 else ""}" role="tabpanel" data-tk="{k}">{h}</div>'
            for i, (k, _, _, h) in enumerate(tabs)
        )
        trend = (
            f'<section class="trend-box" aria-label="Trending">'
            f'<div class="trend-bar"><div class="tseg-track" role="tablist">{tab_btns}</div>'
            f'<div class="trend-act"><div class="tscroll" aria-label="Scroll trending">'
            f'<button type="button" class="tsbtn" data-ts="-1" aria-label="Scroll left">‹</button>'
            f'<button type="button" class="tsbtn" data-ts="1" aria-label="Scroll right">›</button>'
            f'</div><a class="tmore" href="code.html">{bi("All repos →", "全部开源榜 →")}</a></div></div>'
            f'<div class="trend">{trend_cols}</div></section>'
        )
    else:
        trend = ""
    confb = conf_banner(confs, venues)
    desc = (
        f"Embodied AI & robot learning radar: {len(entries)}+ papers, code & daily arXiv "
        f"(VLA, humanoids, world models). 具身智能论文、开源代码与顶会追踪，每日更新。"
    )
    home_ld = ld_script({
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "WebSite",
                "name": "Embodied AI Radar",
                "alternateName": ["具身智能雷达", "具身雷达", "具身智能论文导航"],
                "url": SITE_URL,
                "description": desc,
                "keywords": "Embodied AI, 具身智能, Robot Learning, VLA, Humanoid Robots, World Models, Sim-to-Real, Robotics Papers",
                "inLanguage": ["en", "zh-CN"],
                "potentialAction": {
                    "@type": "SearchAction",
                    "target": f"{SITE_URL}search.html?q={{search_term_string}}",
                    "query-input": "required name=search_term_string",
                },
            },
            {
                "@type": "DataCatalog",
                "name": "Embodied AI Radar Curated Index",
                "url": SITE_URL,
                "description": desc,
                "license": "https://creativecommons.org/licenses/by/4.0/",
                "dataset": [
                    {
                        "@type": "Dataset",
                        "name": "Curated embodied AI index (JSON)",
                        "description": "Structured bilingual (English and Chinese) dataset of 2,000+ curated embodied AI and robot learning papers, open-source code repositories, benchmarks, simulators, and hardware with verified arXiv IDs and takeaways.",
                        "url": f"{SITE_URL}curated.json",
                        "license": "https://creativecommons.org/licenses/by/4.0/",
                        "creator": {"@type": "Organization", "name": "Embodied AI Radar", "url": SITE_URL},
                        "distribution": [{"@type": "DataDownload", "encodingFormat": "application/json", "contentUrl": f"{SITE_URL}curated.json"}],
                    },
                    {
                        "@type": "Dataset",
                        "name": "Agent API v1 manifest (JSON)",
                        "description": "Machine-readable static JSON API catalog indexing daily arXiv cs.RO robotics feeds, per-topic and per-venue paper shards, GitHub star velocity, Hugging Face upvotes, and sharded arXiv ID lookup tables.",
                        "url": f"{SITE_URL}api/v1/manifest.json",
                        "license": "https://creativecommons.org/licenses/by/4.0/",
                        "creator": {"@type": "Organization", "name": "Embodied AI Radar", "url": SITE_URL},
                        "distribution": [{"@type": "DataDownload", "encodingFormat": "application/json", "contentUrl": f"{SITE_URL}api/v1/manifest.json"}],
                    },
                ],
            },
        ],
    })
    home_about = (
        f'<section class="home-about">'
        f'<h2>{bi("About Embodied AI & this radar", "关于具身智能与本站")}</h2>'
        f'<p>{bi("Embodied AI (embodied artificial intelligence) studies intelligent agents that perceive, reason, and act inside physical robots—spanning vision-language-action (VLA) models, dexterous manipulation, humanoid locomotion, world models, tactile sensing, and sim-to-real transfer.", "具身智能（Embodied AI）研究具备物理实体、能够在真实环境中完成感知—推理—行动闭环交互的智能机器人系统，涵盖视觉-语言-动作（VLA）模型、灵巧操作、人形运动控制、世界模型、触觉感知与 Sim-to-Real 迁移。")}</p>'
        f'<p class="muted">{bi(f"Embodied AI Radar tracks {len(entries)}+ curated papers with verified GitHub code, datasets, benchmarks, and daily arXiv updates across 12 topics and major robotics conferences (CoRL, RSS, ICRA, IROS, NeurIPS, CVPR). ", f"具身智能雷达持续追踪 {len(entries)}+ 篇带开源代码、数据集与评测基准的精选论文及每日 arXiv 更新，覆盖 12 大核心方向与 CoRL、RSS、ICRA、IROS、NeurIPS、CVPR 等顶会。")}'
        f'<a href="start.html">{bi("What is Embodied AI? Read the 2026 guide & reading path →", "什么是具身智能？阅读 2026 全景指南与入门路线 →")}</a></p>'
        f'</section>'
    )
    body = f"""<h1 class="sr-only">{bi("Embodied AI Radar: the map of embodied AI & robot learning", "具身智能雷达：具身智能与机器人学习全景图")}</h1>
{confb}
<div class="toprow">{prog_row}{stats}</div>
{trend}
<div id="home-static">
{picks_html}
<h2>{bi("Topics", "主题")}</h2>
<div class="grid">{topic_grid}</div>
<p class="muted">{bi("By robot type:", "按机器人形态：")} {" · ".join(f'<a href="robots/{m["id"]}.html">{bi(m["en"], m["zh"])}</a>' for m in embs)}</p>
{venue_row}
<p class="muted">{bi("By lab:", "按机构：")} {" · ".join(f'<a href="labs/{lab["id"]}.html">{bi(lab["en"], lab["zh"])}</a>' for lab in lab_list[:10])} · <a href="labs/index.html">{bi("All labs →", "全部机构 →")}</a></p>
<h2>{bi("Editor's picks: ★★★ must-read and ★★ highly recommended", "编辑推荐：★★★ 必读 · ★★ 强烈推荐")}</h2>
<div class="cards">{''.join(curated_card(e, tby, '') for e in hi)}</div>
<h2>{bi("Fresh from arXiv", "arXiv 最新")}</h2>
<div class="cards">{fresh or '<p class="muted">' + bi("The daily feed starts with the first scheduled intake.", "每日论文将在首次定时收录后出现。") + '</p>'}</div>
<p><a class="more" href="feed.html">{bi("See the full daily feed →", "查看完整每日论文 →")}</a></p>
{home_about}
</div>
{home_ld}"""
    (OUT / "index.html").write_text(page(
        f"Embodied AI Radar · 具身智能雷达 — {len(entries)}+ Papers, Code & Daily arXiv",
        body, "", desc, "",
        alt='\n<link rel="alternate" type="application/atom+xml" title="Agent picks · Embodied AI Radar" href="picks.xml">',
        md_alt="latest.md"), encoding="utf-8")
    # topic tiles under the search box: shown until the visitor searches or filters (app.js hides #home-static)
    search_grid = "".join(
        f'<a class="tile t-{t["id"]}" href="search.html?topic={t["id"]}"><h3>{bi(t["en"], t["zh"])}</h3>'
        f'<p>{bi(t["desc_en"], t["desc_zh"])}</p><span class="muted">{len(by_topic[t["id"]])} {bi("curated", "精选")} · '
        f'{len([p for p in feed_by_topic[t["id"]] if p.get("published", "") >= week_cut])} {bi("new this week", "本周新增")}</span></a>'
        for t in topics)
    search_page = (search + f'<div id="home-static"><h2>{bi("Browse by topic", "按主题浏览")}</h2>'
                   f'<div class="grid">{search_grid}</div>'
                   f'<p class="muted">{bi("Each tile filters the search to that topic. Topic pages with all curated entries:", "点击主题即可筛选搜索结果。各主题的完整页面：")} '
                   f'<a href="topics/index.html">{bi("all topics →", "全部主题 →")}</a></p></div>')
    (OUT / "search.html").write_text(page("Search · Embodied AI Radar", search_page, "",
                                          "Search every curated embodied AI entry and every new arXiv robotics paper, in English or Chinese, with filters by topic, robot type, venue and code.",
                                          "search.html", noindex=True), encoding="utf-8")

    # ---- topics
    tlist = "".join(f'<li><a href="{t["id"]}.html">{bi(t["en"], t["zh"])}</a> <span class="muted">({len(by_topic[t["id"]])})</span></li>' for t in topics)
    nbib = sum(1 for e in entries if e.get("bib"))
    bibnote = (f'<p><a href="../curated.bib" download>{bi(f"Download BibTeX for all {nbib} curated arXiv papers", f"下载全部 {nbib} 篇精选 arXiv 论文的 BibTeX")}</a></p>'
               if nbib else "")
    bibnote += (f'<p>{bi("Reuse the whole curated index (CC BY 4.0):", "复用全部精选数据（CC BY 4.0）：")} '
                f'<a href="../curated.json">curated.json</a> · <a href="../curated.csv" download>curated.csv</a> · '
                f'<a href="../api/v1/manifest.json">api/v1</a></p>')
    bibnote += f'<p><a href="../venues/index.html">{bi("Browse papers by venue (CoRL, RSS, ICRA, NeurIPS…) →", "按会议/期刊浏览论文（CoRL、RSS、ICRA、NeurIPS…）→")}</a></p>'
    bibnote += f'<p><a href="../labs/index.html">{bi("Browse by lab or company (NVIDIA, Stanford, Shanghai AI Lab…) →", "按机构浏览（英伟达、斯坦福、上海人工智能实验室…）→")}</a></p>'
    bibnote += f'<p><a href="../robots/index.html">{bi("Browse papers by robot type (humanoid, quadruped, dexterous hand…) →", "按机器人形态浏览（人形、四足、灵巧手…）→")}</a></p>'
    (OUT / "topics" / "index.html").write_text(page("Topics · Embodied AI Radar", f'<h1 class="sr-only">{bi("Topics", "主题")}</h1><ul class="tlist">{tlist}</ul>' + bibnote, "../", desc, "topics/index.html"), encoding="utf-8")
    for t in topics:
        cur = sorted(by_topic[t["id"]], key=lambda e: (-e["rating"], -int(e["year"])))
        recent = feed_by_topic[t["id"]][:TOPIC_FEED_MAX]
        in_topic = by_topic[t["id"]] + feed_by_topic[t["id"]]
        robot_links = " · ".join(
            f'<a href="../search.html?topic={t["id"]}&amp;robot={m["id"]}">{bi(m["en"], m["zh"])}</a> <span class="muted">({n})</span>'
            for m in embs if (n := sum(1 for x in in_topic if m["id"] in x.get("emb", []))))
        robot_row = f'<p class="muted">{bi("Search this topic by robot type:", "按机器人形态搜索本主题：")} {robot_links}</p>' if robot_links else ""
        tdesc = f"{len(cur)} curated {t['en']} papers, code & datasets (updated daily). {t['desc_zh']}（具身智能精选论文与代码）"
        tld = collection_ld(f"{t['en']} · {t['zh']}", f"{SITE_URL}topics/{t['id']}.html", tdesc,
                            [(e["title"], f"{SITE_URL}e/{entry_slug(e['id'])}.html") for e in cur[:20]])
        body = f"""<h1>{bi(t["en"], t["zh"])}</h1>
<p class="lead">{bi(t["desc_en"], t["desc_zh"])}</p>
{robot_row}
<h2>{bi("Curated", "精选")} <span class="muted">({len(cur)})</span></h2>
{rated_groups(cur, tby, '../', t['id'])}
<h2>{bi("Recent arXiv papers", "近期 arXiv 论文")} <span class="muted">({bi("auto-tagged", "自动标注")} · <a href="{t['id']}.xml">{bi("Atom feed", "Atom 订阅")}</a>)</span></h2>
<div class="cards">{''.join(feed_card(p, tby, '../') for p in recent) or '<p class="muted">—</p>'}</div>{tld}"""
        (OUT / "topics" / f"{t['id']}.html").write_text(
            page(f"{t['en']} ({len(cur)} Papers) · 具身智能 {t['zh']} · Embodied AI Radar", body, "../",
                 tdesc, f"topics/{t['id']}.html",
                 alt=f'\n<link rel="alternate" type="application/atom+xml" title="{esc(t["en"])} · Embodied AI Radar" href="{t["id"]}.xml">',
                 md_alt=f"topics/{t['id']}.md"),
            encoding="utf-8")

    # ---- one permalink page per curated entry: e/<slug>.html (dotless so EdgeOne never 404s on arXiv IDs)
    (OUT / "e").mkdir()
    similar = similar_entries(entries)
    feed_abs = {str(p["id"]): p["abstract"] for p in feed if p.get("id") and p.get("abstract")}
    for e in entries:
        t0 = e["topics"][0]
        related = similar[e["id"]]
        if len(related) < 6:  # thin text: fill up with the best of the same topic
            seen = {r["id"] for r in related} | {e["id"]}
            related = related + sorted((r for r in by_topic[t0] if r["id"] not in seen),
                                       key=lambda r: (-r.get("rating", 0), -int(r["year"]), r["title"]))[:6 - len(related)]
        m_cur = meta.get(e.get("arxiv") or "") or {}
        authors = m_cur.get("authors") or []
        raw_desc = str(e["takeaway_en"]).strip()
        desc_e = (raw_desc[:157].rstrip() + "…") if len(raw_desc) > 160 else raw_desc
        slug = entry_slug(e["id"])
        abs_text = feed_abs.get(str(e.get("arxiv") or ""), "")
        (OUT / "e" / f"{slug}.html").write_text(
            page(f"{plain_title(e['title'])} · Embodied AI Radar",
                 entry_page(e, tby, related, authors, published=m_cur.get("published"), abstract=abs_text), "../",
                 desc_e, f"e/{slug}.html", og_type="article"), encoding="utf-8")
        if slug != e["id"]:
            # Legacy dot-containing permalink stub for GitHub Pages (excluded from sitemap.xml).
            target_url = f"{SITE_URL}e/{slug}.html"
            stub = (f'<!doctype html><html lang="en"><head><meta charset="utf-8">'
                    f'<meta name="robots" content="noindex">'
                    f'<link rel="canonical" href="{esc(target_url)}">'
                    f'<meta http-equiv="refresh" content="0; url={esc(slug)}.html">'
                    f'<title>Redirecting…</title>'
                    f'<script>location.replace({json.dumps(slug + ".html")}+location.search+location.hash)</script>'
                    f'</head><body><p>Moved to <a href="{esc(slug)}.html">{esc(plain_title(e["title"]))}</a>.</p></body></html>\n')
            (OUT / "e" / f"{e['id']}.html").write_text(stub, encoding="utf-8")

    # ---- feed: feed.html = newest day + archive; feed/<date>.html = one page per day
    all_days = sorted({p["published"] for p in feed if p.get("published")}, reverse=True)
    day_papers = {d: [p for p in feed if p.get("published") == d] for d in all_days}
    (OUT / "feed").mkdir(exist_ok=True)

    def day_summary(ps: list[dict]) -> str:
        n_code = sum(1 for p in ps if p.get("code"))
        n_venue = sum(1 for p in ps if paper_venue(p))
        return (f'<p class="muted">{len(ps)} {bi("papers", "篇论文")} · {n_code} {bi("with code", "附代码")}'
                + (f' · {n_venue} {bi("accepted at a venue", "已被会议/期刊接收")}' if n_venue else "") + "</p>")

    def day_cards(ps: list[dict], root: str) -> str:
        # papers with code first, otherwise keep feed order
        ordered = [p for p in ps if p.get("code")] + [p for p in ps if not p.get("code")]
        return '<div class="cards">' + "".join(feed_card(p, tby, root) for p in ordered) + "</div>"

    def archive(root: str, current: str | None) -> str:
        items = "".join(
            f'<li>{"<b>" if d == current else ""}<a href="{root}feed/{d}.html">{esc(d)}</a>{"</b>" if d == current else ""} '
            f'<span class="muted">({len(day_papers[d])})</span></li>' for d in all_days)
        return f'<h2 id="archive">{bi("All days", "按日期浏览")}</h2><ul class="days">{items}</ul>' if items else ""

    for i, d in enumerate(all_days):
        newer = all_days[i - 1] if i > 0 else None
        older = all_days[i + 1] if i + 1 < len(all_days) else None
        pn = ('<p class="pager">'
              + (f'<a href="{older}.html">← {esc(older)}</a>' if older else "")
              + (f' <a href="{newer}.html">{esc(newer)} →</a>' if newer else "") + "</p>")
        body = f"""<h1>{bi("arXiv papers", "arXiv 论文")} · {esc(d)}</h1>
{day_summary(day_papers[d])}{pn}
{day_cards(day_papers[d], "../")}
{pn}{archive("../", d)}"""
        (OUT / "feed" / f"{d}.html").write_text(
            page(f"Embodied AI & robotics papers on arXiv, {d} · Embodied AI Radar", body, "../",
                 f"{len(day_papers[d])} new embodied AI and robotics papers on arXiv ({d}), tagged by topic; papers with code first.",
                 f"feed/{d}.html"), encoding="utf-8")

    if all_days:
        d0 = all_days[0]
        latest = (f'<h2 id="d{d0}">{bi("Latest", "最新")}: {esc(d0)}</h2>{day_summary(day_papers[d0])}'
                  f'{day_cards(day_papers[d0], "")}'
                  f'<p><a class="more" href="feed/{d0}.html">{bi("Permalink for this day →", "本日固定链接 →")}</a></p>')
    else:
        latest = '<p class="muted">' + bi("The first intake has not run yet.", "首次收录尚未运行。") + "</p>"
    body = f"""<h1 class="sr-only">{bi("Daily arXiv feed", "每日 arXiv 论文")}</h1>
<div class="quick start"><a class="qbtn" href="search.html">{bi("Search and filter all of it →", "搜索与筛选 →")}</a><a class="qbtn" href="#archive">{bi("Earlier days", "往日论文")}</a><a class="qbtn" href="venues/index.html">{bi("By venue", "按会议/期刊")}</a><a class="qbtn" href="robots/index.html">{bi("By robot type", "按机器人形态")}</a></div>
{latest}
{archive("", None)}"""
    (OUT / "feed.html").write_text(page("Daily arXiv feed · Embodied AI Radar", body, "", "New embodied AI and robotics papers from arXiv, every day, tagged by topic.", "feed.html", md_alt="latest.md"), encoding="utf-8")

    # ---- digests
    digests = sorted(DIGEST.glob("*.md"), reverse=True) if DIGEST.exists() else []
    dl = []
    for d in digests:
        md = d.read_text(encoding="utf-8")
        (OUT / "digest" / f"{d.stem}.html").write_text(
            page(f"Weekly digest {d.stem} · Embodied AI Radar", f'<article class="prose">{md_to_html(md)}</article>', "../",
                 f"Embodied AI Radar weekly digest {d.stem}", f"digest/{d.stem}.html",
                 md_alt=f"digest/{d.name}"), encoding="utf-8")
        dl.append(f'<li><a href="{d.stem}.html">{esc(d.stem)}</a></li>')
    (OUT / "digest" / "index.html").write_text(
        page("Weekly digests · Embodied AI Radar",
             f'<h1 class="sr-only">{bi("Weekly digests", "每周精选")}</h1><ul class="tlist">{"".join(dl) or "<li class=muted>—</li>"}</ul>',
             "../", "Weekly bilingual digests of embodied AI research.", "digest/index.html"), encoding="utf-8")

    # ---- related lists & learning resources
    kinds = [("list", "Related lists", "相关列表"), ("course", "Courses & textbooks", "课程与教材"),
             ("docs", "Tool docs", "工具文档"), ("community", "Communities", "社区")]
    res, _ = load_resources()
    rs = []
    for k, en, zh in kinds:
        items = [r for r in res if r["kind"] == k]
        if items:
            rs.append(f'<h2>{bi(en, zh)}</h2><ul class="tlist">' + "".join(
                f'<li><a href="{esc(r["url"])}" rel="noopener">{esc(r["name"])}</a>'
                + (' <span class="badge">中文</span>' if r["lang"] == "zh" else "")
                + f' — {bi(r["note_en"], r["note_zh"])}</li>' for r in items) + "</ul>")
    body = (f'<h1 class="sr-only">{bi("Related lists & learning resources", "相关列表与学习资源")}</h1>'
            f'<p><a class="more" href="start.html">{bi("New here? Follow the reading path through the curated index →", "刚入门？按入门路线阅读精选条目 →")}</a></p>'
            + "".join(rs))
    (OUT / "resources.html").write_text(page("Learning resources · Embodied AI Radar", body, "",
        "Related embodied AI lists, robotics courses, tool docs and communities (EN/中文).", "resources.html"), encoding="utf-8")

    # ---- "start here" reading path
    eby = {e["id"]: e for e in entries}
    steps, _ = load_start(set(eby))
    if steps:
        n_items = sum(len(st["entries"]) for st in steps)
        sh = []
        for st in steps:
            rows = "".join(
                f'<li><a href="{esc(entry_href(i))}">{title_html(eby[i]["title"])}</a> '
                f'<span class="muted">· {esc(str(eby[i]["year"]))}{" · " + esc(eby[i]["org"]) if eby[i].get("org") else ""}</span>'
                f'<br><span class="take">{bi(eby[i]["takeaway_en"], eby[i]["takeaway_zh"])}</span></li>'
                for i in st["entries"])
            sh.append(f'<h3>{bi(st["en"], st["zh"])}</h3><p class="muted">{bi(st["why_en"], st["why_zh"])}</p>'
                      f'<ol class="tlist path">{rows}</ol>')
        topic_map = " · ".join(
            f'<a href="topics/{t["id"]}.html">{bi(t["en"], t["zh"])}</a> <span class="muted">({len(by_topic[t["id"]])})</span>'
            for t in topics
        )
        intro_html = (
            f'<section class="prose">'
            f'<h2>{bi("What is Embodied AI?", "什么是具身智能（Embodied AI）？")}</h2>'
            f'<p>{bi("Embodied AI refers to artificial intelligence grounded in a physical body—such as a robot arm, dexterous hand, quadruped, humanoid, or mobile robot—that perceives its environment through cameras, depth, proprioception, and tactile sensors, reasons about tasks, and executes closed-loop physical actions.", "具身智能（Embodied AI）指拥有物理载体（如机械臂、灵巧手、四足机器人、人形机器人或移动机器人）的人工智能系统：通过视觉、深度、本体感觉与触觉传感器感知真实环境，进行任务规划与推理，并通过执行器完成闭环物理动作与持续学习。")}</p>'
            f'<p>{bi("Unlike purely digital LLMs that learn from text alone or traditional industrial robots programmed for rigid workcells, embodied AI aims to generalize across unstructured, real-world environments by combining foundation models (VLAs), world models, reinforcement and imitation learning, and GPU-parallel simulation.", "与仅在数字世界处理文本的大语言模型（LLM）以及只能在固定工位重复预设程序的传统工业机器人不同，具身智能结合基础模型（VLA）、世界模型、强化学习/模仿学习与大规模物理仿真，目标是在开放、非结构化的真实环境中实现泛化操作与自主决策。")}</p>'
            f'<p class="muted">{bi("Core research areas in this radar: ", "本站覆盖的 12 个具身智能核心方向：")}{topic_map}</p>'
            f'</section>'
        )
        faq_items = [
            (
                "What is Embodied AI?",
                "什么是具身智能（Embodied AI）？",
                "Embodied AI is artificial intelligence embedded in physical robots that learns and operates through a continuous perception-reasoning-action loop in the real world, rather than purely processing digital text or images.",
                "具身智能是嵌入物理机器人中的人工智能系统，通过在真实环境中持续执行“感知—推理—行动”闭环交互来学习和完成物理任务，而不只是停留在屏幕内的文本或图像推理。",
            ),
            (
                "How is Embodied AI different from LLMs and traditional industrial robots?",
                "具身智能与大语言模型（LLM）、传统工业机器人有什么区别？",
                "LLMs reason over digital text without physical actuation, while traditional industrial robots execute fixed scripts in structured cages. Embodied AI bridges both: it connects multimodal reasoning to motor control so robots can adapt to unstructured environments.",
                "大语言模型擅长数字推理但没有物理执行能力；传统工业机器人依赖人工编程，环境一变就失效。具身智能把多模态理解与底层运动控制结合，让机器人能在复杂、动态的真实环境中自适应工作。",
            ),
            (
                "What are the main research directions in Embodied AI in 2026?",
                "2026 年具身智能最核心的研究方向有哪些？",
                "Key 2026 frontiers include Vision-Language-Action (VLA) foundation models, robot-use agents, world-action models (WAM), dexterous and bimanual manipulation, humanoid whole-body loco-manipulation, visuotactile sensing, and scalable sim-to-real transfer.",
                "2026 年最核心的前沿包括：视觉-语言-动作（VLA）基础模型、Robot-Use Agent、世界动作模型（WAM）、双臂与灵巧手操作、人形全身移动操作（Loco-Manipulation）、视触觉感知以及高保真 Sim-to-Real 迁移。",
            ),
            (
                "Do I need physical robot hardware to get started with Embodied AI?",
                "入门和研究具身智能必须要有实体机器人硬件吗？",
                "No. Most newcomers start with open-source GPU simulators (Isaac Lab, MuJoCo, ManiSkill, Genesis) and public robot datasets (Open X-Embodiment, LeRobot, AgiBot World) before moving to low-cost arms or real-robot evaluation.",
                "不需要。大多数研究者和初学者都是先从开源物理仿真器（Isaac Lab、MuJoCo、ManiSkill、Genesis）与公开数据集（Open X-Embodiment、LeRobot、AgiBot World）入手，再逐步过渡到低成本开源机械臂或真机部署。",
            ),
            (
                "How can I track daily Embodied AI papers, benchmarks, and open-source code?",
                "如何高效追踪最新的具身智能论文、顶会与开源代码？",
                f"Embodied AI Radar curates {len(entries)}+ verified papers with GitHub code, datasets, and BibTeX across 12 topics, tracks major conferences (CoRL, RSS, ICRA, IROS, NeurIPS, CVPR), and updates daily from arXiv with RSS/Atom feeds and an MCP server.",
                f"具身智能雷达（Embodied AI Radar）持续维护 {len(entries)}+ 篇经核验的精选论文、开源代码、数据集与 BibTeX，按 12 大方向和 CoRL/RSS/ICRA/IROS/NeurIPS/CVPR 顶会归档，并每日同步 arXiv 最新论文（支持 Atom 订阅与 MCP 接入）。",
            ),
        ]
        faq_html = (
            f'<section class="faq">'
            f'<h2>{bi("Frequently Asked Questions", "具身智能常见问题（FAQ）")}</h2>'
            + "".join(
                f'<details{" open" if idx == 0 else ""}><summary>{bi(q_en, q_zh)}</summary>'
                f'<p>{bi(a_en, a_zh)}</p></details>'
                for idx, (q_en, q_zh, a_en, a_zh) in enumerate(faq_items)
            )
            + "</section>"
        )
        faq_ld = ld_script({
            "@context": "https://schema.org",
            "@type": "FAQPage",
            "mainEntity": [
                {
                    "@type": "Question",
                    "name": f"{q_en} / {q_zh}",
                    "acceptedAnswer": {"@type": "Answer", "text": f"{a_en} {a_zh}"},
                }
                for q_en, q_zh, a_en, a_zh in faq_items
            ],
        })
        body = (
            f'<h1>{bi("What is Embodied AI? 2026 Guide & Reading Path", "什么是具身智能（Embodied AI）？2026 全景指南与入门路线")}</h1>'
            f'<p class="lead">{bi(f"A bilingual introduction to embodied AI plus a {len(steps)}-step, {n_items}-item reading path picked from {len(entries)}+ curated papers, code bases and robots. Skip any step you already know.", f"中英双语具身智能全景导读 + 从 {len(entries)}+ 篇精选库中挑选的 {len(steps)} 阶段、{n_items} 篇必读论文/代码/硬件路线。熟悉的部分可直接跳过。")}</p>'
            + intro_html
            + f'<h2>{bi("Structured reading path", "结构化论文入门路线")}</h2>'
            + "".join(sh)
            + faq_html
            + f'<p class="muted">{bi("Courses and other lists: ", "课程与其他资源列表：")}<a href="resources.html">{bi("Learning resources", "学习资源")}</a> · '
            f'<a href="{REPO_URL}/issues/new">{bi("Suggest a change to this path", "对路线提建议")}</a></p>'
            + faq_ld
        )
        (OUT / "start.html").write_text(page(
            "What is Embodied AI? 2026 Guide & Path · 具身智能入门路线 | Embodied AI Radar",
            body, "",
            "What is Embodied AI (具身智能)? 2026 guide & reading path on VLA, humanoids, world models & sim-to-real. 什么是具身智能？2026 入门路线与必读论文。",
            "start.html"), encoding="utf-8")

    # ---- one .bib with every curated arXiv paper we have metadata for
    bibs = [e["bib"] for e in entries if e.get("bib")]
    (OUT / "curated.bib").write_text(
        "% Embodied AI Radar - curated papers (" + str(len(bibs)) + " entries), built from arXiv metadata (CC0).\n"
        f"% {SITE_URL}\n\n" + "\n\n".join(bibs) + "\n", encoding="utf-8")

    # ---- machine-readable export of the curated index (CC BY 4.0), JSON + CSV
    FIELDS = ["id", "title", "type", "arxiv", "year", "venue", "org", "url", "code", "project", "topics", "tags",
              "robot_types", "highlight", "added", "takeaway_en", "takeaway_zh", "github_stars", "page", "labs", "code_license", "rating"]
    rows = []
    for e in entries:
        st = repo_stat(e) or {}
        rows.append({
            "id": e["id"], "title": e["title"], "type": e.get("type"), "arxiv": e.get("arxiv"),
            "year": e.get("year"), "venue": e.get("venue"), "org": e.get("org"), "url": e.get("url"),
            "code": e.get("code"), "project": e.get("project"), "topics": e["topics"], "tags": e.get("tags") or [],
            "robot_types": e.get("emb") or [], "highlight": bool(e.get("highlight")), "rating": e["rating"],
            "added": str(e["added"]) if e.get("added") else None,
            "takeaway_en": e["takeaway_en"], "takeaway_zh": e["takeaway_zh"],
            "github_stars": st.get("stars"), "page": f"{SITE_URL}e/{entry_slug(e['id'])}.html",
            "labs": [i for i in e.get("labs", []) if i in LAB_PAGES], "code_license": st.get("license")})
    (OUT / "curated.json").write_text(json.dumps({
        "name": "Embodied AI Radar - curated index", "source": SITE_URL,
        "license": "CC BY 4.0 (curated text and data); arXiv metadata CC0",
        "built": today.isoformat(), "count": len(rows), "fields": FIELDS, "items": rows},
        ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(FIELDS)
    for r in rows:
        w.writerow(["; ".join(v) if isinstance(v, list) else ("" if v is None else v) for v in (r[f] for f in FIELDS)])
    # UTF-8 BOM so Excel opens the Chinese takeaways correctly
    (OUT / "curated.csv").write_text("\ufeff" + buf.getvalue(), encoding="utf-8")

    # ---- venue pages: venues/<slug>.html per venue+year with >= VENUE_MIN papers, venues/index.html
    (OUT / "venues").mkdir()
    vkeys = sorted(VENUE_PAGES, key=lambda k: (-int(k.rsplit(" ", 1)[1]), -(len(venues[k]["c"]) + len(venues[k]["f"])), k))
    vnote = bi("arXiv papers are listed when their arXiv comment says they were accepted (e.g. 'Accepted to CoRL 2026'); papers that do not say so are missing, and the list grows as authors post camera-ready versions. Curated entries carry a hand-checked venue. For CoRL 2026 the official program is used as well.",
               "arXiv 论文仅在其 arXiv 备注写明已被接收（如 “Accepted to CoRL 2026”）时列入；未注明的论文不会出现，列表会随作者上传终稿而增加。精选条目的会议/期刊信息经过人工核对。CoRL 2026 另依据官方日程。")
    for k in vkeys:
        g = venues[k]
        cur = sorted(g["c"], key=lambda e: (not e.get("honor"), -e["rating"], e["title"]))
        fp = sorted(g["f"], key=lambda p: p.get("published", ""), reverse=True)
        fp.sort(key=lambda p: (not paper_honor(p), not p.get("code")))  # stable: newest first within each group
        n_code = sum(1 for p in fp if p.get("code")) + sum(1 for e in cur if e.get("code"))
        n_honor = sum(1 for p in fp if paper_honor(p)) + sum(1 for e in cur if e.get("honor"))
        honor_link = (f' <a href="?honor=1">{bi(f"Show the {n_honor} Oral / Spotlight papers →", f"只看 {n_honor} 篇 Oral / Spotlight →")}</a>'
                      if n_honor and len(cur) + len(fp) >= VENUE_FILTER_MIN else "")
        parts = [f'<nav class="crumb" aria-label="Breadcrumb"><ol><li><a href="index.html">{bi("Venues", "会议/期刊")}</a></li><li aria-current="page">{esc(k)}</li></ol></nav>',
                 f'<h1>{esc(k)} · {bi("papers", "论文")}</h1>',
                 f'<p class="lead">{bi(f"{len(cur) + len(fp)} embodied-AI and robotics papers accepted at {k}, {n_code} with code.", f"{len(cur) + len(fp)} 篇被 {k} 接收的具身智能与机器人论文，其中 {n_code} 篇附代码。")}{honor_link}</p>',
                 f'<p class="muted">{vnote}</p>',
                 (f'<p><a class="more" href="{PROGRAM}-program.html">{bi("Program guide: sessions, rooms and all accepted papers →", "会议指南：日程、会场与全部录用论文 →")}</a></p>' if prog and k == prog["venue"] else ""),
                 f'<p><a href="../search.html?venue={esc(k.rsplit(" ", 1)[0])}">{bi("Search within this venue series →", "在该会议/期刊系列中搜索 →")}</a></p>']
        if len(cur) + len(fp) >= VENUE_FILTER_MIN:
            tn: dict[str, int] = {}
            for t in [t for e in cur for t in e["topics"]] + [t for p in fp for t in p.get("topics", [])]:
                tn[t] = tn.get(t, 0) + 1
            topt = "".join(f'<option value="{esc(t)}" data-en="{esc(tby[t]["en"])} ({n})" data-zh="{esc(tby[t]["zh"])} ({n})">{esc(tby[t]["en"])} ({n})</option>'
                           for t, n in sorted(tn.items(), key=lambda x: -x[1]) if t in tby)
            honor_box = (f' <label><input id="vf-h" type="checkbox"> {bi("Oral / Spotlight", "Oral / Spotlight")}</label>'
                         if n_honor else "")
            parts.append(f'''<p class="muted">{bi("Press ☆ on the papers you want to see: you get your own schedule, sorted by time, with a link to share and a calendar file. The list stays in this browser; nothing is sent anywhere.", "点论文上的 ☆ 即可生成个人日程：按时间排序，可分享链接、导出日历文件。清单只保存在你的浏览器里，不会上传。")}</p>
<div class="filters" id="vf" data-store="{esc(PROGRAM)}"><input id="vf-q" type="search" aria-label="Filter" data-en="Filter by title or author" data-zh="按标题或作者筛选" placeholder="Filter by title or author">
<select id="vf-t" aria-label="Topic"><option value="" data-en="All topics" data-zh="全部主题">All topics</option>{topt}</select>
<label><input id="vf-c" type="checkbox"> {bi("Has code", "有代码")}</label>{honor_box} <span class="muted" id="vf-n"></span></div>''')
        if cur:
            parts.append(f'<h2>{bi("Curated", "精选")} ({len(cur)})</h2><div class="cards">{"".join(curated_card(e, tby, "../") for e in cur)}</div>')
        if fp:
            parts.append(f'<h2>{bi("From arXiv", "来自 arXiv")} ({len(fp)})</h2><div class="cards">{"".join(feed_card(p, tby, "../") for p in fp)}</div>')
        n_total = len(cur) + len(fp)
        vdesc = f"Browse {n_total} {k} accepted papers in embodied AI & robotics with GitHub code, arXiv links, topics, and BibTeX (updated daily)."
        v_items = [(e["title"], f"{SITE_URL}e/{entry_slug(e['id'])}.html") for e in cur[:20]] + [
            (p["title"], f"https://arxiv.org/abs/{p['id']}") for p in fp[:max(0, 20 - len(cur))]
        ]
        vld = collection_ld(f"{k} Accepted Papers", f"{SITE_URL}venues/{venue_slug(k)}.html", vdesc, v_items)
        (OUT / "venues" / f"{venue_slug(k)}.html").write_text(
            page(f"{k} Accepted Papers with Code ({n_total}) · Embodied AI Radar", "".join(parts) + vld, "../",
                 vdesc, f"venues/{venue_slug(k)}.html", md_alt=f"venues/{venue_slug(k)}.md"), encoding="utf-8")
    if prog:
        cur_by_id = {str(e["arxiv"]): e for e in entries if e.get("arxiv")}
        rec_by_id = {p["id"]: p for p in feed + backfill}
        (OUT / "venues" / f"{PROGRAM}-program.html").write_text(program_page(prog, load_program_extra(PROGRAM), cur_by_id, rec_by_id, tby), encoding="utf-8")
    vrows = "".join(f'<li><a href="{venue_slug(k)}.html">{esc(k)}</a> <span class="muted">({len(venues[k]["c"]) + len(venues[k]["f"])})</span></li>' for k in vkeys)
    (OUT / "venues" / "index.html").write_text(page("Papers by venue · Embodied AI Radar",
        f'<h1>{bi("Papers by venue", "按会议/期刊浏览")}</h1><p class="lead">{bi(f"Conferences and journals with at least {VENUE_MIN} papers in the radar, newest year first.", f"收录论文不少于 {VENUE_MIN} 篇的会议与期刊，按年份从新到旧排列。")}</p>'
        f'<p><a class="more" href="../conferences.html">{bi("Conference calendar: what is on now, dates and official sites →", "会议日历：正在进行、日期与官网 →")}</a></p>'
        f'<p class="muted">{vnote}</p><ul class="tlist">{vrows or "<li class=muted>—</li>"}</ul>', "../",
        "Embodied AI and robotics papers grouped by venue: CoRL, RSS, ICRA, IROS, NeurIPS, CVPR and more.", "venues/index.html"), encoding="utf-8")

    # ---- conference calendar: conferences.html (status computed from the dates in data/conferences.yaml)
    if confs:
        (OUT / "conferences.html").write_text(page("Conferences · Embodied AI Radar", conference_page(confs, venues, prog), "",
            "Recent and upcoming embodied AI and robotics conferences: dates, cities, official sites, programs and the accepted papers in the radar.",
            "conferences.html"), encoding="utf-8")

    # ---- robot-type pages: robots/<id>.html + robots/<id>.xml per embodiment, robots/index.html
    (OUT / "robots").mkdir()
    by_emb = {m["id"]: sorted((e for e in entries if m["id"] in e["emb"]),
                              key=lambda e: (-e["rating"], -int(e["year"]), e["title"])) for m in embs}
    feed_by_emb = {m["id"]: [p for p in feed if m["id"] in p["emb"]] for m in embs}
    rnote = bi("Robot types are detected by keyword rules from titles, abstracts and tags, so a few papers may be misfiled.",
               "机器人形态由标题、摘要和标签中的关键词自动识别，个别论文可能归类有误。")
    for m in embs:
        cur, fp = by_emb[m["id"]], feed_by_emb[m["id"]]
        recent = fp[:TOPIC_FEED_MAX]
        n_code = sum(1 for e in cur if e.get("code"))
        tcount = " · ".join(
            f'<a href="../search.html?topic={t["id"]}&amp;robot={m["id"]}">{bi(t["en"], t["zh"])}</a> <span class="muted">({n})</span>'
            for t in topics if (n := sum(1 for x in cur + fp if t["id"] in (x.get("topics") or []))))
        rdesc = f"{m['en']}: curated robot-learning papers, code and datasets plus new arXiv papers every day, with EN/中文 takeaways."
        rld = collection_ld(f"{m['en']} · {m['zh']}", f"{SITE_URL}robots/{m['id']}.html", rdesc,
                            [(e["title"], f"{SITE_URL}e/{entry_slug(e['id'])}.html") for e in cur[:20]])
        body = (f'<nav class="crumb" aria-label="Breadcrumb"><ol><li><a href="index.html">{bi("Robot types", "机器人形态")}</a></li><li aria-current="page">{bi(m["en"], m["zh"])}</li></ol></nav>'
                f'<h1>{bi(m["en"], m["zh"])}</h1>'
                f'<p class="lead">{bi(f"{len(cur)} curated papers, code and datasets ({n_code} with code) and {len(fp)} recent arXiv papers tagged “{m["en"]}”.", f"{len(cur)} 个精选论文、代码与数据集（{n_code} 个附代码），以及 {len(fp)} 篇近期 arXiv 论文，均与「{m["zh"]}」相关。")}</p>'
                f'<p class="muted">{rnote}</p>'
                + (f'<p class="muted">{bi("Search by topic:", "按主题搜索：")} {tcount}</p>' if tcount else "")
                + f'<h2>{bi("Curated", "精选")} <span class="muted">({len(cur)})</span></h2>'
                f'<div class="cards">{"".join(curated_card(e, tby, "../") for e in cur) or "<p class=muted>—</p>"}</div>'
                f'<h2>{bi("Recent arXiv papers", "近期 arXiv 论文")} <span class="muted">(<a href="{m["id"]}.xml">{bi("Atom feed", "Atom 订阅")}</a>)</span></h2>'
                f'<div class="cards">{"".join(feed_card(p, tby, "../") for p in recent) or "<p class=muted>—</p>"}</div>'
                + (f'<p><a href="../search.html?robot={m["id"]}&amp;src=f">{bi(f"All {len(fp)} feed papers in search →", f"在搜索中查看全部 {len(fp)} 篇 →")}</a></p>' if len(fp) > len(recent) else "")
                + rld)
        (OUT / "robots" / f"{m['id']}.html").write_text(
            page(f"{m['en']} papers · {m['zh']} · Embodied AI Radar", body, "../",
                 rdesc, f"robots/{m['id']}.html",
                 alt=f'\n<link rel="alternate" type="application/atom+xml" title="{esc(m["en"])} · Embodied AI Radar" href="{m["id"]}.xml">',
                 md_alt=f"robots/{m['id']}.md"),
            encoding="utf-8")
        (OUT / "robots" / f"{m['id']}.xml").write_text(
            atom(fp[:100], f"Embodied AI Radar — {m['en']}", f"robots/{m['id']}.xml", today), encoding="utf-8")
    rrows = "".join(f'<li><a href="{m["id"]}.html">{bi(m["en"], m["zh"])}</a> <span class="muted">({len(by_emb[m["id"]])} + {len(feed_by_emb[m["id"]])})</span></li>' for m in embs)
    (OUT / "robots" / "index.html").write_text(page("Papers by robot type · Embodied AI Radar",
        f'<h1>{bi("Papers by robot type", "按机器人形态浏览")}</h1><p class="lead">{bi("Humanoids, quadrupeds, dexterous hands, arms, drones and more. Counts: curated + recent arXiv papers.", "人形、四足、灵巧手、机械臂、无人机等。数字为：精选 + 近期 arXiv 论文。")}</p>'
        f'<p class="muted">{rnote}</p><ul class="tlist">{rrows}</ul>', "../",
        "Embodied AI and robot learning papers grouped by robot type: humanoid, quadruped, dexterous hand, robot arm, mobile robot, drone, autonomous driving.", "robots/index.html"), encoding="utf-8")

    # ---- lab pages: labs/<id>.html per lab with >= LAB_MIN curated entries (matched from `org`), labs/index.html
    (OUT / "labs").mkdir()
    lnote = bi("Labs are matched from each entry's affiliation field by simple name rules (data/labs.yaml); joint work appears under every lab named. Only curated entries are listed, because daily arXiv papers carry no affiliations.",
               "机构由每个条目的机构字段按名称规则匹配（data/labs.yaml），合作工作会出现在所有署名机构下。仅列出精选条目，因为每日 arXiv 论文不含机构信息。")
    for lab in lab_list:
        cur = by_lab[lab["id"]]
        n_code = sum(1 for e in cur if e.get("code"))
        tcount = " · ".join(f'<a href="../topics/{t["id"]}.html">{bi(t["en"], t["zh"])}</a> <span class="muted">({n})</span>'
                            for t in topics if (n := sum(1 for e in cur if t["id"] in e["topics"])))
        newest = sorted((e for e in cur if e.get("added")), key=lambda e: str(e["added"]), reverse=True)[:6]
        body = (f'<nav class="crumb" aria-label="Breadcrumb"><ol><li><a href="index.html">{bi("Labs", "机构")}</a></li><li aria-current="page">{bi(lab["en"], lab["zh"])}</li></ol></nav>'
                f'<h1>{bi(lab["en"] + " · embodied AI & robot learning", lab["zh"] + " · 具身智能与机器人学习")}</h1>'
                f'<p class="lead">{bi(f"{len(cur)} curated papers, code, datasets and hardware from {lab["en"]} ({n_code} with code), with one-line takeaways.", f"{len(cur)} 个来自{lab["zh"]}的精选论文、代码、数据集与硬件（{n_code} 个附代码），均配一句话要点。")}</p>'
                f'<p class="muted">{lnote}</p>'
                + (f'<p class="muted">{bi("By topic:", "按主题：")} {tcount}</p>' if tcount else "")
                + (f'<h2>{bi("Recently added", "最近加入")}</h2><ul class="tlist">'
                   + "".join(f'<li><a href="{esc(entry_href(e["id"], "../"))}">{title_html(e["title"])}</a> <span class="muted">· {esc(str(e["added"]))}</span></li>' for e in newest)
                   + "</ul>" if newest else "")
                + f'<h2>{bi("All entries", "全部条目")} <span class="muted">({len(cur)})</span></h2>'
                f'<div class="cards">{"".join(curated_card(e, tby, "../") for e in cur)}</div>')
        (OUT / "labs" / f"{lab['id']}.html").write_text(
            page(f"{lab['en']} robot learning papers & code · {lab['zh']} · Embodied AI Radar", body, "../",
                 f"{len(cur)} embodied AI and robot learning papers, code and datasets from {lab['en']}, with EN/中文 takeaways, GitHub stars and BibTeX.",
                 f"labs/{lab['id']}.html"), encoding="utf-8")
    lrows = "".join(f'<li><a href="{lab["id"]}.html">{bi(lab["en"], lab["zh"])}</a> <span class="muted">({len(by_lab[lab["id"]])})</span></li>' for lab in lab_list)
    (OUT / "labs" / "index.html").write_text(page("Embodied AI papers by lab · Embodied AI Radar",
        f'<h1>{bi("Papers by lab or company", "按机构浏览")}</h1><p class="lead">{bi(f"Universities, labs and companies with at least {LAB_MIN} curated entries, most first.", f"精选条目不少于 {LAB_MIN} 个的高校、实验室与公司，按数量排序。")}</p>'
        f'<p class="muted">{lnote}</p><ul class="tlist">{lrows or "<li class=muted>—</li>"}</ul>', "../",
        "Embodied AI and robot learning papers, code and datasets grouped by lab: UC Berkeley, Stanford, NVIDIA, Google DeepMind, Shanghai AI Lab, Tsinghua and more.", "labs/index.html"), encoding="utf-8")

    # ---- code.html: every curated repo, sortable and filterable in the browser
    (OUT / "code.html").write_text(page("Open-source robot learning code tracker · Embodied AI Radar", code_page(by_repo, gains, span, topics, today), "",
        f"{len(by_repo)} open-source embodied AI and robot learning repos with GitHub stars, weekly gain, last update and license.", "code.html"), encoding="utf-8")

    # ---- agent-native static layer: /llms.txt, /latest.md, /topics/*.md, /venues/*.md, /robots/*.md, /api/v1/*, /skill/*
    agent_counts = write_agent_assets(
        out=OUT, today=today, topics=topics, embs=embs, entries=entries, feed=feed,
        by_topic=by_topic, feed_by_topic=feed_by_topic, by_emb=by_emb, feed_by_emb=feed_by_emb,
        venues=venues, vkeys=vkeys, venue_slug_fn=venue_slug, lab_list=lab_list, by_lab=by_lab,
        digests=digests, meta=meta, stats=STATS, by_repo=by_repo, gains=gains, span=span,
        repo_stat_fn=repo_stat, paper_venue_fn=paper_venue, paper_honor_fn=paper_honor,
    )

    # ---- 404, robots, sitemap, atom
    redir_404 = (
        '<script>try{var m=/(\\/e\\/arxiv-\\d{4})\\.(\\d{4,5})(?:\\.html)?$/.exec(location.pathname);'
        'if(m)location.replace(location.pathname.replace(/(\\/e\\/arxiv-\\d{4})\\.(\\d{4,5})(?:\\.html)?$/,"$1-$2.html")+location.search+location.hash)}catch(e){}</script>'
    )
    (OUT / "404.html").write_text(
        page("Not found · Embodied AI Radar",
             f'<h1>404</h1><p><a href="{SITE_URL}">{bi("Back to the radar", "返回首页")}</a></p>{redir_404}',
             SITE_URL, desc, "404.html", noindex=True), encoding="utf-8")
    (OUT / ".nojekyll").write_text("")
    # EdgeOne Pages config (ignored by GitHub Pages): 301 www.embodied-ai-radar.com -> root
    # domain. $wwwhost/$host is the documented www rule, used in reverse
    # (pages.edgeone.ai/document/edgeone-json: "也支持反向重定向（仅对自定义域名生效）").
    (OUT / "edgeone.json").write_text(json.dumps(
        {"redirects": [{"source": "$wwwhost", "destination": "$host", "statusCode": 301}]}, indent=2) + "\n")
    robots_txt = (
        f"# Embodied AI Radar — public research index (MIT code, CC BY 4.0 curated data, CC0 arXiv metadata)\n"
        f"# AI agent guide: {SITE_URL}llms.txt\n"
        f"# Static JSON API: {SITE_URL}api/v1/manifest.json\n\n"
        "User-agent: *\nAllow: /\nDisallow: /search.html?*\n\n"
        "User-agent: OAI-SearchBot\nAllow: /\n\n"
        "User-agent: ChatGPT-User\nAllow: /\n\n"
        "User-agent: Claude-SearchBot\nAllow: /\n\n"
        "User-agent: Claude-User\nAllow: /\n\n"
        "User-agent: PerplexityBot\nAllow: /\n\n"
        "User-agent: Google-Extended\nAllow: /\n\n"
        "User-agent: Applebot-Extended\nAllow: /\n\n"
        f"Sitemap: {SITE_URL}sitemap.xml\n"
    )
    (OUT / "robots.txt").write_text(robots_txt, encoding="utf-8")
    # IndexNow proves ownership with a public key file; see scripts/indexnow.py.
    (OUT / f"{INDEXNOW_KEY}.txt").write_text(INDEXNOW_KEY)
    # Search-engine ownership files the owner drops into site_src/verify/ are served from the site root.
    verify_dir = SRC / "verify"
    if verify_dir.is_dir():
        for f in verify_dir.iterdir():
            if f.is_file():
                shutil.copy(f, OUT / f.name)

    def entry_lastmod(e: dict) -> str:
        if e.get("added"):
            return cap_date(str(e["added"]), today)
        pub = (meta.get(e.get("arxiv") or "") or {}).get("published")
        if pub:
            return cap_date(pub, today)
        return cap_date(f"{e['year']}-01-01", today)

    def digest_lastmod(stem: str) -> str:
        m_w = re.match(r"^(\d{4})-W(\d{2})$", stem)
        if m_w:
            try:
                return cap_date(dt.date.fromisocalendar(int(m_w.group(1)), int(m_w.group(2)), 7).isoformat(), today)
            except ValueError:
                pass
        return cap_date(latest_date, today)

    def max_date(dates: list[str], fallback: str) -> str:
        valid = [d for d in dates if d]
        return max(valid) if valid else fallback

    site_fresh = cap_date(max_date([str(e["added"]) for e in entries if e.get("added")] + ([latest_date] if latest_date else []), today.isoformat()), today)
    url_dates: list[tuple[str, str]] = [
        ("", site_fresh),
        ("feed.html", cap_date(latest_date, today)),
        ("topics/index.html", site_fresh),
        ("digest/index.html", max_date([digest_lastmod(d.stem) for d in digests], site_fresh)),
        ("resources.html", site_fresh),
        ("start.html", site_fresh),
        ("code.html", cap_date(stats_updated() or latest_date, today)),
    ]
    if confs:
        url_dates.append(("conferences.html", site_fresh))
    for t in topics:
        td = max_date([entry_lastmod(e) for e in by_topic[t["id"]]] + [cap_date(p.get("published"), today) for p in feed_by_topic[t["id"]][:1]], site_fresh)
        url_dates.append((f"topics/{t['id']}.html", td))
    for d in digests:
        url_dates.append((f"digest/{d.stem}.html", digest_lastmod(d.stem)))
    for d in all_days:
        url_dates.append((f"feed/{d}.html", cap_date(d, today)))
    for e in entries:
        url_dates.append((f"e/{entry_slug(e['id'])}.html", entry_lastmod(e)))
    url_dates.append(("venues/index.html", site_fresh))
    for k in vkeys:
        vd = max_date([entry_lastmod(e) for e in venues[k]["c"]] + [cap_date(p.get("published"), today) for p in venues[k]["f"]], site_fresh)
        url_dates.append((f"venues/{venue_slug(k)}.html", vd))
    if prog:
        url_dates.append((f"venues/{PROGRAM}-program.html", cap_date(prog.get("updated"), today)))
    url_dates.append(("robots/index.html", site_fresh))
    for m in embs:
        rd = max_date([entry_lastmod(e) for e in by_emb[m["id"]]] + [cap_date(p.get("published"), today) for p in feed_by_emb[m["id"]][:1]], site_fresh)
        url_dates.append((f"robots/{m['id']}.html", rd))
    url_dates.append(("labs/index.html", site_fresh))
    for i in LAB_PAGES:
        ld_date = max_date([entry_lastmod(e) for e in by_lab[i]], site_fresh)
        url_dates.append((f"labs/{i}.html", ld_date))
    (OUT / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "".join(f"<url><loc>{SITE_URL}{u}</loc><lastmod>{lm}</lastmod></url>\n" for u, lm in url_dates)
        + "</urlset>\n", encoding="utf-8")
    (OUT / "feed.xml").write_text(atom(feed[:100], "Embodied AI Radar — daily arXiv", "feed.xml", today), encoding="utf-8")
    (OUT / "picks.xml").write_text(picks_atom(entries, today), encoding="utf-8")
    for t in topics:
        (OUT / "topics" / f"{t['id']}.xml").write_text(
            atom(feed_by_topic[t["id"]][:100], f"Embodied AI Radar — {t['en']}", f"topics/{t['id']}.xml", today), encoding="utf-8")
    n = sum(1 for _ in OUT.rglob("*.html"))
    print(f"built {n} pages into {OUT.relative_to(ROOT)}/ ({len(entries)} curated, {len(feed)} feed, "
          f"{agent_counts['api_json']} api json, {agent_counts['md_files']} md)")
    return 0


if __name__ == "__main__":
    sys.exit(build())
