#!/usr/bin/env python3
"""Generate dual-theme SVG header/stats cards, README talks section, and Talks.MD from talks.json."""

from __future__ import annotations

import json
import re
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent
TALKS_PATH = ROOT / "talks.json"
ASSETS_DIR = ROOT / "assets"
README_PATH = ROOT / "README.md"
TALKS_MD_PATH = ROOT / "Talks.MD"

FONT_FAMILY = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif"

TALKS_START = "<!-- TALKS:START -->"
TALKS_END = "<!-- TALKS:END -->"

TYPE_LABELS = {
    "talk": "🎙️ Talk",
    "workshop": "🛠️ Workshop",
    "panel": "💬 Panel",
    "podcast": "🎧 Podcast",
}

TYPE_ORDER = ("talk", "workshop", "panel", "podcast")

THEMES = {
    "dark": {
        "bg_start": "#0d1117",
        "bg_end": "#161b22",
        "card_bg": "#161b22",
        "card_border": "#30363d",
        "border": "#30363d",
        "text_primary": "#f0f6fc",
        "text_secondary": "#c9d1d9",
        "text_muted": "#8b949e",
        "accent_gold": "#facc15",
        "accent_gold_end": "#f59e0b",
        "accent_green": "#4ade80",
        "accent_blue": "#58a6ff",
        "accent_blue_end": "#1f6feb",
        "accent_purple": "#bc8cff",
        "pill_bg": "#1f2937",
        "pill_border": "#374151",
        "grid_line": "#21262d",
        "dot": "#30363d",
        "dot_accent": "#facc15",
    },
    "light": {
        "bg_start": "#f8fafc",
        "bg_end": "#eef2f7",
        "card_bg": "#ffffff",
        "card_border": "#d0d7de",
        "border": "#d0d7de",
        "text_primary": "#0f172a",
        "text_secondary": "#334155",
        "text_muted": "#475569",
        "accent_gold": "#ca8a04",
        "accent_gold_end": "#d97706",
        "accent_green": "#16a34a",
        "accent_blue": "#0969da",
        "accent_blue_end": "#218bff",
        "accent_purple": "#8250df",
        "pill_bg": "#fef9c3",
        "pill_border": "#eab308",
        "grid_line": "#e2e8f0",
        "dot": "#cbd5e1",
        "dot_accent": "#ca8a04",
    },
}


def xml_text(value: str) -> str:
    return escape(value, {'"': "&quot;", "'": "&apos;"})


def md_cell(value: str) -> str:
    return value.replace("|", "\\|").strip()


def format_event(talk: dict) -> str:
    event = talk["event"].strip()
    location = talk.get("location", "").strip()
    if location and location.lower() not in event.lower():
        return f"{event} ({location})"
    return event


def format_links(links: list[dict]) -> str:
    if not links:
        return "—"
    return " · ".join(f"[{md_cell(link['label'])}]({link['url']})" for link in links)


def format_breakdown(year_talks: list[dict]) -> str:
    counts = Counter(t["type"] for t in year_talks)
    parts = []
    for key in TYPE_ORDER:
        c = counts.get(key, 0)
        if c:
            label = key if c == 1 else f"{key}s"
            parts.append(f"{c} {label}")
    return ", ".join(parts)


def render_header_svg(theme_name: str) -> str:
    t = THEMES[theme_name]
    dots = []
    for row in range(6):
        for col in range(8):
            cx = 678 + col * 24
            cy = 34 + row * 22
            if (row + col) % 7 == 0:
                fill = t["dot_accent"]
                opacity = "0.55"
                r = "3"
            elif (row * col) % 5 == 0:
                fill = t["accent_green"]
                opacity = "0.35"
                r = "2.2"
            else:
                fill = t["dot"]
                opacity = "0.65"
                r = "1.8"
            dots.append(f'    <circle cx="{cx}" cy="{cy}" r="{r}" fill="{fill}" opacity="{opacity}" />')
    dots_svg = "\n".join(dots)

    pill_text_color = t["accent_gold"] if theme_name == "dark" else "#854d0e"
    pill_opacity = "1" if theme_name == "dark" else "0.85"

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 176" width="900" height="176" role="img" aria-label="Matthias Zax — EngineerByHeart">
  <defs>
    <linearGradient id="bg-{theme_name}" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{t['bg_start']}" />
      <stop offset="100%" stop-color="{t['bg_end']}" />
    </linearGradient>
    <linearGradient id="stripe-{theme_name}" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{t['accent_gold']}" />
      <stop offset="55%" stop-color="{t['accent_green']}" />
      <stop offset="100%" stop-color="{t['accent_blue']}" />
    </linearGradient>
    <linearGradient id="glow-{theme_name}" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{t['accent_gold']}" stop-opacity="0.14" />
      <stop offset="100%" stop-color="{t['accent_green']}" stop-opacity="0.02" />
    </linearGradient>
    <clipPath id="clip-{theme_name}">
      <rect x="1" y="1" width="898" height="174" rx="14" ry="14" />
    </clipPath>
  </defs>

  <g clip-path="url(#clip-{theme_name})">
    <rect x="1" y="1" width="898" height="174" rx="14" ry="14" fill="url(#bg-{theme_name})" />
    <circle cx="840" cy="145" r="140" fill="url(#glow-{theme_name})" />
    <rect x="0" y="0" width="900" height="5" fill="url(#stripe-{theme_name})" />

    <!-- Geometric dot-grid motif -->
{dots_svg}

    <!-- Decorative stage waveform accent -->
    <path d="M 656 150 Q 690 128 724 146 T 792 142 T 860 132" fill="none" stroke="{t['accent_green']}" stroke-width="1.5" stroke-opacity="0.35" />

    <!-- Brand icon mark -->
    <rect x="38" y="34" width="6" height="108" rx="3" fill="url(#stripe-{theme_name})" />

    <!-- Name -->
    <text x="62" y="79" font-family="{FONT_FAMILY}" font-size="40" font-weight="800" fill="{t['text_primary']}" letter-spacing="-0.8">Matthias Zax</text>

    <!-- EngineerByHeart pill -->
    <rect x="328" y="51" width="154" height="28" rx="14" fill="{t['pill_bg']}" fill-opacity="{pill_opacity}" stroke="{t['pill_border']}" stroke-width="1" />
    <text x="405" y="70" font-family="{FONT_FAMILY}" font-size="13" font-weight="700" fill="{pill_text_color}" text-anchor="middle" letter-spacing="0.3">EngineerByHeart</text>

    <!-- Subtitle -->
    <text x="62" y="111" font-family="{FONT_FAMILY}" font-size="17" font-weight="600" fill="{t['text_secondary']}">AI Methodology &amp; Transformation @ Raiffeisen Bank International</text>

    <!-- Tagline -->
    <text x="62" y="139" font-family="{FONT_FAMILY}" font-size="13.5" font-weight="500" fill="{t['text_muted']}">Conference Speaker  •  TAU Instructor  •  Author  •  BBQ Griller</text>
  </g>

  <rect x="1" y="1" width="898" height="174" rx="14" ry="14" fill="none" stroke="{t['border']}" stroke-width="1.2" />
</svg>
'''


def render_stats_svg(talks: list[dict], theme_name: str) -> str:
    t = THEMES[theme_name]
    total = len(talks)
    type_counts = Counter(item["type"] for item in talks)
    years = [int(item["date"][:4]) for item in talks]
    min_year, max_year = min(years), max(years)
    year_counts = Counter(years)
    all_years = list(range(min_year, max_year + 1))

    latest = talks[0]
    latest_dt = datetime.strptime(latest["date"], "%Y-%m-%d")
    latest_month_year = latest_dt.strftime("%b %Y")
    latest_place = latest.get("location", "").strip() or latest["event"].strip()
    subtitle = f"{total} Engagements  •  {min_year}–{max_year}  •  Latest: {latest_place} ({latest_month_year})"

    # KPI cards (2x2 grid on the left)
    kpis = [
        ("TOTAL EVENTS", str(total), t["accent_gold"]),
        ("TALKS", str(type_counts.get("talk", 0)), t["accent_blue"]),
        ("WORKSHOPS", str(type_counts.get("workshop", 0)), t["accent_green"]),
        ("PANELS & PODCASTS", str(type_counts.get("panel", 0) + type_counts.get("podcast", 0)), t["accent_purple"]),
    ]
    kpi_svg_parts = []
    card_w, card_h = 166, 72
    gap_x, gap_y = 14, 14
    start_x, start_y = 32, 68
    for idx, (label, value, accent) in enumerate(kpis):
        col = idx % 2
        row = idx // 2
        x = start_x + col * (card_w + gap_x)
        y = start_y + row * (card_h + gap_y)
        kpi_svg_parts.append(
            f'  <rect x="{x}" y="{y}" width="{card_w}" height="{card_h}" rx="10" fill="{t["card_bg"]}" stroke="{t["card_border"]}" stroke-width="1" />\n'
            f'  <rect x="{x}" y="{y + 14}" width="4" height="{card_h - 28}" rx="2" fill="{accent}" />\n'
            f'  <text x="{x + 18}" y="{y + 27}" font-family="{FONT_FAMILY}" font-size="10.5" font-weight="700" fill="{t["text_muted"]}" letter-spacing="0.8">{xml_text(label)}</text>\n'
            f'  <text x="{x + 18}" y="{y + 56}" font-family="{FONT_FAMILY}" font-size="27" font-weight="800" fill="{t["text_primary"]}">{xml_text(value)}</text>'
        )
    kpi_svg = "\n".join(kpi_svg_parts)

    # Bar chart on the right
    chart_x, chart_y = 408, 68
    chart_w, chart_h = 460, 158
    plot_left, plot_right = chart_x + 22, chart_x + chart_w - 22
    plot_top, plot_bottom = chart_y + 42, chart_y + chart_h - 30
    plot_h = plot_bottom - plot_top
    max_val = max(year_counts.values()) if year_counts else 1
    y_ceil = max(max_val, 4)

    grid_parts = []
    for frac in (0.0, 0.5, 1.0):
        gy = plot_bottom - frac * plot_h
        grid_parts.append(
            f'  <line x1="{plot_left}" y1="{gy:.1f}" x2="{plot_right}" y2="{gy:.1f}" stroke="{t["grid_line"]}" stroke-width="1" />'
        )
    grid_svg = "\n".join(grid_parts)

    n = len(all_years)
    slot_w = (plot_right - plot_left) / n
    bar_w = min(38.0, slot_w * 0.58)
    bar_parts = []
    for i, yr in enumerate(all_years):
        cnt = year_counts.get(yr, 0)
        cx = plot_left + i * slot_w + slot_w / 2
        bx = cx - bar_w / 2
        bh = (cnt / y_ceil) * plot_h if cnt > 0 else 0
        min_bar_h = max(bh, 6.0) if cnt > 0 else 0.0
        by = plot_bottom - min_bar_h
        is_latest = yr == max_year
        fill_id = f"bar-latest-{theme_name}" if is_latest else f"bar-prior-{theme_name}"
        if cnt > 0:
            bar_parts.append(
                f'  <rect x="{bx:.1f}" y="{by:.1f}" width="{bar_w:.1f}" height="{min_bar_h:.1f}" rx="5" fill="url(#{fill_id})" />\n'
                f'  <text x="{cx:.1f}" y="{by - 6:.1f}" font-family="{FONT_FAMILY}" font-size="11.5" font-weight="700" fill="{t["accent_gold"] if is_latest else t["text_secondary"]}" text-anchor="middle">{cnt}</text>'
            )
        else:
            bar_parts.append(
                f'  <line x1="{bx + 4:.1f}" y1="{plot_bottom:.1f}" x2="{bx + bar_w - 4:.1f}" y2="{plot_bottom:.1f}" stroke="{t["text_muted"]}" stroke-width="1.5" stroke-opacity="0.4" />\n'
                f'  <text x="{cx:.1f}" y="{plot_bottom - 6:.1f}" font-family="{FONT_FAMILY}" font-size="11" font-weight="500" fill="{t["text_muted"]}" text-anchor="middle">0</text>'
            )
        label_color = t["accent_gold"] if is_latest else t["text_muted"]
        label_weight = "700" if is_latest else "600"
        bar_parts.append(
            f'  <text x="{cx:.1f}" y="{plot_bottom + 18:.1f}" font-family="{FONT_FAMILY}" font-size="11.5" font-weight="{label_weight}" fill="{label_color}" text-anchor="middle">{yr}</text>'
        )
    bars_svg = "\n".join(bar_parts)

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 250" width="900" height="250" role="img" aria-label="Speaking and Workshop Statistics">
  <defs>
    <linearGradient id="stats-bg-{theme_name}" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{t['bg_start']}" />
      <stop offset="100%" stop-color="{t['bg_end']}" />
    </linearGradient>
    <linearGradient id="bar-latest-{theme_name}" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="{t['accent_gold']}" />
      <stop offset="100%" stop-color="{t['accent_gold_end']}" />
    </linearGradient>
    <linearGradient id="bar-prior-{theme_name}" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="{t['accent_blue']}" />
      <stop offset="100%" stop-color="{t['accent_green']}" />
    </linearGradient>
  </defs>

  <rect x="1" y="1" width="898" height="248" rx="14" ry="14" fill="url(#stats-bg-{theme_name})" stroke="{t['border']}" stroke-width="1.2" />

  <!-- Header bar -->
  <text x="32" y="38" font-family="{FONT_FAMILY}" font-size="13" font-weight="800" fill="{t['text_primary']}" letter-spacing="1">SPEAKING &amp; WORKSHOP STATS</text>
  <text x="868" y="38" font-family="{FONT_FAMILY}" font-size="12" font-weight="500" fill="{t['text_muted']}" text-anchor="end">{xml_text(subtitle)}</text>
  <line x1="32" y1="51" x2="868" y2="51" stroke="{t['grid_line']}" stroke-width="1" />

  <!-- KPI 2x2 Cards -->
{kpi_svg}

  <!-- Events by Year Chart Card -->
  <rect x="{chart_x}" y="{chart_y}" width="{chart_w}" height="{chart_h}" rx="10" fill="{t['card_bg']}" stroke="{t['card_border']}" stroke-width="1" />
  <text x="{chart_x + 22}" y="{chart_y + 24}" font-family="{FONT_FAMILY}" font-size="11" font-weight="700" fill="{t['text_muted']}" letter-spacing="0.8">EVENTS BY YEAR</text>
  <circle cx="{chart_x + chart_w - 88}" cy="{chart_y + 20}" r="4" fill="{t['accent_gold']}" />
  <text x="{chart_x + chart_w - 80}" y="{chart_y + 24}" font-family="{FONT_FAMILY}" font-size="10.5" font-weight="600" fill="{t['text_muted']}">Latest Year</text>
{grid_svg}
{bars_svg}
</svg>
'''


def build_talks_section(talks: list[dict]) -> str:
    by_year: dict[int, list[dict]] = defaultdict(list)
    for talk in talks:
        by_year[int(talk["date"][:4])].append(talk)

    sorted_years = sorted(by_year.keys(), reverse=True)
    featured = next((t for t in talks if t.get("featured")), talks[0])
    featured_links = " · ".join(
        f"[{md_cell(link['label'])}]({link['url']})" for link in featured.get("links", [])
    )
    featured_event = format_event(featured)
    featured_date = datetime.strptime(featured["date"], "%Y-%m-%d").strftime("%b %Y")
    featured_line = f"> **✨ Latest Stage Spotlight ({featured_date})**  \n"
    featured_line += f"> **{featured['title']}**  \n"
    featured_line += f"> {featured_event} · `{featured['displayDate']}`"
    if featured_links:
        featured_line += f" · {featured_links}"

    lines = [
        featured_line,
        "",
        '<p align="center">',
        "  <picture>",
        '    <source media="(prefers-color-scheme: dark)" srcset="./assets/speaking-stats-dark.svg" />',
        '    <source media="(prefers-color-scheme: light)" srcset="./assets/speaking-stats-light.svg" />',
        '    <img src="./assets/speaking-stats-light.svg" alt="Matthias Zax Speaking & Workshop Stats" width="100%" />',
        "  </picture>",
        "</p>",
        "",
    ]

    for idx, year in enumerate(sorted_years):
        year_talks = by_year[year]
        count = len(year_talks)
        noun = "event" if count == 1 else "events"
        breakdown = format_breakdown(year_talks)
        open_attr = " open" if idx < 2 else ""
        lines.append(f"<details{open_attr}>")
        lines.append(
            f"<summary><strong>📅 {year}</strong> &nbsp;·&nbsp; {count} {noun} ({breakdown})</summary>"
        )
        lines.append("")
        lines.append("| Date | Event | Topic | Type | Links |")
        lines.append("| :--- | :--- | :--- | :--- | :--- |")
        for talk in year_talks:
            date_str = md_cell(talk["displayDate"])
            event_str = md_cell(format_event(talk))
            title_str = md_cell(talk["title"])
            type_str = TYPE_LABELS.get(talk["type"], talk["type"].title())
            links_str = format_links(talk.get("links", []))
            lines.append(f"| `{date_str}` | {event_str} | {title_str} | {type_str} | {links_str} |")
        lines.append("")
        lines.append("</details>")
        lines.append("")

    return "\n".join(lines).rstrip()


def build_talks_archive_md(talks: list[dict]) -> str:
    by_year: dict[int, list[dict]] = defaultdict(list)
    for talk in talks:
        by_year[int(talk["date"][:4])].append(talk)

    sorted_years = sorted(by_year.keys(), reverse=True)
    lines = [
        "<!-- Auto-generated from talks.json via scripts/generate_talks.py — do not edit manually -->",
        "",
        "# Talks, Keynotes & Workshops",
        "",
        f"Complete archive of **{len(talks)} speaking engagements** ({sorted_years[-1]}–{sorted_years[0]}).",
        "Update [`talks.json`](./talks.json) and run `python scripts/generate_talks.py` (or let GitHub Actions regenerate automatically).",
        "",
    ]

    for year in sorted_years:
        year_talks = by_year[year]
        count = len(year_talks)
        noun = "event" if count == 1 else "events"
        breakdown = format_breakdown(year_talks)
        lines.append(f"## {year} ({count} {noun} — {breakdown})")
        lines.append("")
        lines.append("| Date | Event | Topic | Type | Links |")
        lines.append("| :--- | :--- | :--- | :--- | :--- |")
        for talk in year_talks:
            date_str = md_cell(talk["displayDate"])
            event_str = md_cell(format_event(talk))
            title_str = md_cell(talk["title"])
            type_str = TYPE_LABELS.get(talk["type"], talk["type"].title())
            links_str = format_links(talk.get("links", []))
            lines.append(f"| `{date_str}` | {event_str} | {title_str} | {type_str} | {links_str} |")
        lines.append("")

    return "\n".join(lines)


def update_readme(talks_block: str) -> None:
    content = README_PATH.read_text(encoding="utf-8")
    pattern = re.compile(
        rf"{re.escape(TALKS_START)}.*?{re.escape(TALKS_END)}",
        re.DOTALL,
    )
    if not pattern.search(content):
        raise ValueError(f"Markers {TALKS_START} / {TALKS_END} not found in {README_PATH}")
    replacement = f"{TALKS_START}\n{talks_block}\n{TALKS_END}"
    updated = pattern.sub(lambda _: replacement, content, count=1)
    if updated != content:
        README_PATH.write_text(updated, encoding="utf-8", newline="\n")


def write_if_changed(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists() and path.read_text(encoding="utf-8") == content:
        return
    path.write_text(content, encoding="utf-8", newline="\n")


def main() -> None:
    data = json.loads(TALKS_PATH.read_text(encoding="utf-8"))
    talks = sorted(data["talks"], key=lambda item: item["date"], reverse=True)

    for theme_name in ("dark", "light"):
        write_if_changed(ASSETS_DIR / f"header-{theme_name}.svg", render_header_svg(theme_name))
        write_if_changed(ASSETS_DIR / f"speaking-stats-{theme_name}.svg", render_stats_svg(talks, theme_name))

    update_readme(build_talks_section(talks))
    write_if_changed(TALKS_MD_PATH, build_talks_archive_md(talks))
    print(f"Generated dashboard assets and Markdown for {len(talks)} talks.")


if __name__ == "__main__":
    main()
