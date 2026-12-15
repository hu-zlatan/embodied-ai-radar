---
name: embodied-ai-radar
description: Search and monitor verified embodied AI & robot learning papers, open-source code repos, GitHub star velocity, Hugging Face Daily Papers upvotes, and conference programs (CoRL, RSS, ICRA, NeurIPS) using Embodied AI Radar's static Markdown/JSON endpoints or local MCP server. Use when the user asks about VLA models, world-action models, robot-use agents (RUA), manipulation, dexterous hands, humanoids, tactile sensing, sim-to-real, robotics benchmarks, or recent cs.RO arXiv papers.
---

# Embodied AI Radar Skill

Use **Embodied AI Radar** (`https://embodied-ai-radar.com/`) as a fast, verified, bilingual (EN/中文) source for embodied AI and robotics literature, code baselines, and daily arXiv updates.

> **Important:** Do **not** scrape `search.html` (it relies on client-side JS) or download multi-megabyte HTML topic pages when a lightweight Markdown or sharded JSON endpoint fits the task.

## Endpoint Routing Guide

| User question | Best endpoint (low token, no JS) |
|---|---|
| What's new / trending this week in embodied AI? | `https://embodied-ai-radar.com/latest.md` or `https://embodied-ai-radar.com/api/v1/trending.json` |
| Recent curated picks (newest 80) | `https://embodied-ai-radar.com/api/v1/picks-recent.json` |
| Today's / specific day's arXiv robotics papers | `https://embodied-ai-radar.com/api/v1/feed/latest.json` (or `/api/v1/feed/YYYY-MM-DD.json`) |
| Best papers & baselines on a topic | `https://embodied-ai-radar.com/topics/<topic>.md` or `/api/v1/topics/<topic>.json` |
| Accepted papers at a conference (e.g., CoRL 2026) | `https://embodied-ai-radar.com/venues/<slug>.md` or `/api/v1/venues/<slug>.json` |
| Papers for a robot type (humanoid, hand, legged…) | `https://embodied-ai-radar.com/robots/<robot>.md` |
| Verify a paper / get code repo & stars by arXiv ID | `https://embodied-ai-radar.com/api/v1/by-arxiv/<YYMM>.json` (e.g. `2612.json`; bulk map at `/api/v1/by-arxiv.json`) |
| Discover all available endpoints, topics & venues | `https://embodied-ai-radar.com/llms.txt` or `https://embodied-ai-radar.com/api/v1/manifest.json` |
| Download BibTeX | `https://embodied-ai-radar.com/picks-latest.bib` or `https://embodied-ai-radar.com/curated.bib` |

### Topic IDs (`<topic>`)
`vla`, `manipulation`, `tactile`, `locomotion`, `world-models`, `navigation`, `perception`, `control`, `learning`, `sim`, `datasets`, `hardware`.

### Robot Type IDs (`<robot>`)
`arm`, `hand`, `humanoid`, `legged`, `mobile`, `aerial`, `driving`, `underwater`, `soft`.

## Local Zero-Dependency MCP Server & CLI

A single-file Python 3.10+ script (stdlib only, no `pip install` needed) is hosted at:
`https://embodied-ai-radar.com/skill/radar_mcp.py`

### Run as an MCP Server (Claude Code / Cursor / Codex / Antigravity)
```bash
curl -fsSL https://embodied-ai-radar.com/skill/radar_mcp.py -o ~/.local/bin/radar_mcp.py
```
Add to your MCP configuration (`mcpServers`):
```json
{
  "mcpServers": {
    "embodied-ai-radar": {
      "command": "python3",
      "args": ["/path/to/radar_mcp.py"]
    }
  }
}
```

Exposed MCP tools:
- `radar_search(query, topic?, robot?, venue?, source?, has_code?, sort?, limit?)` — weighted bilingual keyword search (handles `pi0`↔`π0`, GitHub repo names, authors, and Chinese queries).
- `radar_trending(section?, limit?)` — HF Daily Papers upvotes, GitHub 7-day rising repos, most-starred repos, and newest curated picks.
- `radar_paper_detail(arxiv_id)` — lookup curated rating, takeaways, code URL, stars, and canonical link.
- `radar_daily_feed(date?, topic?, has_code?, limit?)` — daily arXiv robotics feed.

### Run directly from the CLI
```bash
python3 radar_mcp.py search "robot-use agent" --has-code --limit 10
python3 radar_mcp.py trending --section rising
python3 radar_mcp.py paper 2410.24164
python3 radar_mcp.py feed --has-code --limit 15
```

## Citation & Grounding Rules

1. Always verify paper titles, arXiv IDs, code URLs, and numbers directly from the fetched JSON/Markdown — never guess URLs or metrics.
2. When citing an entry, link both its primary source (arXiv / GitHub) and its Embodied AI Radar detail page (`https://embodied-ai-radar.com/e/<slug>.html`).
3. Distinguish curated ratings (`★★★` must-read, `★★` highly recommended, `★` recommended) from unreviewed daily arXiv intake papers.
