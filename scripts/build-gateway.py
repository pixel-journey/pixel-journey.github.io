#!/usr/bin/env python3
"""Generate the static gateway HTML from gateway/portals.json."""

from __future__ import annotations

import argparse
import html
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = ROOT / "gateway" / "portals.json"
INDEX_PATH = ROOT / "index.html"
PORTALS_ALIAS = ROOT / "portals" / "index.html"

STATUS_LABELS = {
    "live": "Live",
    "beta": "Beta",
    "alpha": "Alpha",
    "development": "In development",
    "soon": "Coming soon",
    "locked": "Locked",
    "legacy": "Archived",
    "paused": "Paused",
}
PHASES = ("concept", "alpha", "beta", "live")
PHASE_NAMES = {
    "concept": "Concept",
    "alpha": "Alpha",
    "beta": "Beta",
    "live": "Live",
}

LEGACY_IDS = [
    "pxj-extractable-upgrade-styles",
    "preloader",
    "preloader-status",
    "pxj-hero-viewport",
    "js-rotating",
    "navigation-connect",
    "navigation",
    "logo",
    "countdown",
    "viewport",
    "wall",
    "pxj-main-stage",
    "pxj-itinerary-section",
    "pxj-pixal-lab-section",
    "pxj-lab-roll-btn",
    "pxj-lab-viewport",
    "pxj-lab-badge",
    "pxj-lab-media",
    "pxj-lab-img",
    "pxj-lab-title",
    "pxj-lab-subtitle",
    "pxj-gen-bar",
    "pxj-gen-seed",
    "pxj-gen-species",
    "pxj-stat-mint",
    "pxj-stat-owner",
    "pxj-stat-market",
    "pxj-stat-status",
    "pxj-lab-note",
    "pxj-lab-buy-link",
    "pxj-lab-explorer-link",
    "pxj-portals-section",
    "pxj-cnt-all",
    "pxj-cnt-live",
    "pxj-cnt-beta",
    "pxj-cnt-alpha",
    "pxj-portals-mount",
    "pxj-art-section",
    "waxrockscouncil",
    "pxj-knowledge-section",
]

ICON = {
    "docs": '<svg viewBox="0 0 24 24" width="22" height="22" aria-hidden="true"><path fill="currentColor" d="M6 4h9a3 3 0 0 1 3 3v13H8a2 2 0 0 0-2 2V4zm2 2v12.2A4 4 0 0 1 8 18h8V7a1 1 0 0 0-1-1H8z"/></svg>',
    "quest": '<svg viewBox="0 0 24 24" width="22" height="22" aria-hidden="true"><path fill="currentColor" d="M12 3 4 7v6c0 5 3.4 7.7 8 9 4.6-1.3 8-4 8-9V7l-8-4zm0 2.2 6 3v4.7c0 3.7-2.4 5.8-6 7-3.6-1.2-6-3.3-6-7V8.2l6-3z"/></svg>',
    "github": '<svg viewBox="0 0 24 24" width="22" height="22" aria-hidden="true"><path fill="currentColor" d="M12 2a10 10 0 0 0-3.2 19.5c.5.1.7-.2.7-.5v-1.8c-2.8.6-3.4-1.2-3.4-1.2-.4-1.1-1.1-1.4-1.1-1.4-.9-.6.1-.6.1-.6 1 .1 1.5 1 1.5 1 .9 1.5 2.3 1.1 2.9.8.1-.7.4-1.1.6-1.4-2.2-.2-4.6-1.1-4.6-5a3.9 3.9 0 0 1 1-2.7 3.6 3.6 0 0 1 .1-2.6s.8-.3 2.8 1a9.6 9.6 0 0 1 5 0c2-1.3 2.8-1 2.8-1a3.6 3.6 0 0 1 .1 2.6 3.9 3.9 0 0 1 1 2.7c0 3.9-2.3 4.8-4.6 5 .4.3.7 1 .7 2v3c0 .3.2.6.7.5A10 10 0 0 0 12 2z"/></svg>',
    "discord": '<svg viewBox="0 0 24 24" width="22" height="22" aria-hidden="true"><path fill="currentColor" d="M19.3 5.2A17 17 0 0 0 15.5 4l-.4.8a15 15 0 0 1 3.3 1.1 12.6 12.6 0 0 0-10.8 0A15 15 0 0 1 10.9 4.8L10.5 4A17 17 0 0 0 6.7 5.2 18 18 0 0 0 4 16.3a16.6 16.6 0 0 0 5 2.5l.6-1a10.7 10.7 0 0 1-1.7-.8l.4-.3a12 12 0 0 0 10.4 0l.4.3a10.7 10.7 0 0 1-1.7.8l.6 1a16.6 16.6 0 0 0 5-2.5 18 18 0 0 0-2.7-11.1zM9.7 14.3c-.8 0-1.5-.8-1.5-1.7s.6-1.7 1.5-1.7 1.5.8 1.5 1.7-.7 1.7-1.5 1.7zm4.6 0c-.8 0-1.5-.8-1.5-1.7s.6-1.7 1.5-1.7 1.5.8 1.5 1.7-.6 1.7-1.5 1.7z"/></svg>',
    "portal": '<svg viewBox="0 0 24 24" width="22" height="22" aria-hidden="true"><path fill="currentColor" d="M12 2 3 8v8l9 6 9-6V8l-9-6zm0 2.3 6.5 4.3v6.8L12 19.7 5.5 15.4V8.6L12 4.3z"/></svg>',
    "hive": '<svg viewBox="0 0 24 24" width="22" height="22" aria-hidden="true"><path fill="currentColor" d="M12 2.5 16.5 5v5L12 12.5 7.5 10V5L12 2.5zm-6.5 8L10 13v5l-4.5 2.5L1 18v-5l4.5-2.5zm13 0L23 13v5l-4.5 2.5L14 18v-5l4.5-2.5zM12 13.5 16.5 16v5L12 23.5 7.5 21v-5L12 13.5z"/></svg>',
}


def e(value: object) -> str:
    return html.escape("" if value is None else str(value), quote=True)


def status_text(entry: dict) -> str:
    if "phase" in entry:
        return PHASE_NAMES[entry["phase"]]
    return STATUS_LABELS[entry["status"]]


def badge(entry: dict) -> str:
    key = entry.get("status") or entry.get("phase")
    return (
        f'<span class="badge badge-{e(key)}">'
        f"{e(status_text(entry))}</span>"
    )


def journey(entry: dict) -> str:
    phase = entry["phase"]
    step = PHASES.index(phase) + 1
    label = f"Phase {step} of 4: {PHASE_NAMES[phase]}"
    if entry.get("locked"):
        label += ", Locked"
    steps = []
    for index, phase_id in enumerate(PHASES, start=1):
        state = "is-done" if index < step else "is-current" if index == step else ""
        steps.append(f'<span class="journey-step {state}"></span>')
    next_line = ""
    if entry.get("next"):
        next_line = f'<span class="journey-next">Next: {e(entry["next"])}</span>'
    progress = ""
    value = entry.get("progress")
    if isinstance(value, (int, float)):
        clamped = max(0, min(100, int(value)))
        progress = (
            f'<span class="journey-progress" aria-hidden="true">'
            f'<span style="width:{clamped}%"></span></span>'
        )
    locked = '<span class="badge badge-locked">Locked</span>' if entry.get("locked") else ""
    return (
        f'<span class="journey" role="img" aria-label="{e(label)}">'
        f'<span class="journey-track" aria-hidden="true">{"".join(steps)}</span>'
        f'<span class="journey-phase">{e(PHASE_NAMES[phase])}</span>'
        f"{next_line}{progress}{locked}</span>"
    )


def load_data() -> dict:
    return json.loads(DATA_PATH.read_text(encoding="utf-8"))


def visible_portals(data: dict) -> list[dict]:
    portals = [p for p in data["portals"] if p.get("visible", True)]
    return sorted(portals, key=lambda p: p.get("order", 0))


def portal_links(entry: dict, discord: str) -> str:
    links = []
    if entry.get("url"):
        links.append(
            f'<a class="btn btn-primary" href="{e(entry["url"])}">Open {e(entry["name"])}</a>'
        )
    if entry.get("existingUrl"):
        label = entry.get("existingLabel") or "Open current version"
        links.append(
            f'<a class="btn btn-secondary" href="{e(entry["existingUrl"])}">{e(label)}</a>'
        )
    if entry.get("docsUrl") and entry.get("docsUrl") != entry.get("url"):
        links.append(
            f'<a class="btn btn-secondary" href="{e(entry["docsUrl"])}">Read the docs</a>'
        )
    if not links:
        return (
            f'<p>Follow updates on '
            f'<a href="{e(discord)}">Discord</a>.</p>'
        )
    return '<div class="portal-links">' + "".join(links) + "</div>"


def render_portal(entry: dict, discord: str, nested: bool = False) -> str:
    nest_class = " nested" if nested else ""
    public = "true" if entry.get("url") or entry.get("existingUrl") else "false"
    locked_attr = ' data-locked="true"' if entry.get("locked") else ""
    milestone_line = ""
    if entry.get("locked") and entry.get("milestone"):
        milestone_line = f'<span class="row-milestone">Unlocks after {e(entry["milestone"])}</span>'
    return f"""
<details class="portal{nest_class}" id="portal-{e(entry["id"])}" data-portal data-phase="{e(entry["phase"])}" data-public="{public}"{locked_attr}>
  <summary>
    <div class="summary-row">
      <div class="summary-main">
        <span class="icon-tile">{ICON["hive"] if entry["id"] == "px-hive" else ICON["portal"]}</span>
        <span>
          <span class="row-title">{e(entry["name"])}</span>
          <span class="row-summary">{e(entry["summary"])}</span>
          {milestone_line}
        </span>
      </div>
      <span style="display:flex;align-items:center;gap:8px;">
        {journey(entry)}
        <svg class="chevron" viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M6.7 9.3 12 14.6l5.3-5.3 1.4 1.4L12 17.4 5.3 10.7z"/></svg>
      </span>
    </div>
  </summary>
  <div class="portal-body">
    <p>{e(entry["details"])}</p>
    {portal_links(entry, discord)}
  </div>
</details>"""


def render_available_row(item: dict, icon_key: str) -> str:
    return f"""
<a class="card wide-row" href="{e(item["url"])}">
  <span class="icon-tile">{ICON[icon_key]}</span>
  <span>
    <span class="row-title">{e(item["name"])}</span>
    <span class="row-summary">{e(item["summary"])}</span>
  </span>
  {badge(item)}
</a>"""


def diamond_svg() -> str:
    return """
<svg viewBox="0 0 220 220" role="img" aria-label="Pixel Journey diamond mark">
  <defs>
    <linearGradient id="pjg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#5eead4"/>
      <stop offset="55%" stop-color="#38bdf8"/>
      <stop offset="100%" stop-color="#1e3a8a"/>
    </linearGradient>
  </defs>
  <polygon points="110,12 198,86 110,208 22,86" fill="url(#pjg)" stroke="#ccfbf1" stroke-width="4"/>
  <rect x="86" y="86" width="48" height="48" rx="6" fill="#04131a" stroke="#5eead4" stroke-width="4"/>
  <rect x="100" y="100" width="20" height="20" fill="#2dd4bf"/>
  <rect x="34" y="40" width="10" height="10" fill="#2dd4bf"/>
  <rect x="176" y="48" width="8" height="8" fill="#38bdf8"/>
  <rect x="168" y="168" width="10" height="10" fill="#a855f7"/>
</svg>"""


def hive_svg() -> str:
    return """
<svg viewBox="0 0 220 220" role="img" aria-label="PxHive honeycomb mark">
  <polygon points="110,18 168,52 168,120 110,154 52,120 52,52" fill="#134e4a" stroke="#5eead4" stroke-width="4"/>
  <polygon points="110,42 148,64 148,108 110,130 72,108 72,64" fill="#0f766e" stroke="#99f6e4" stroke-width="3"/>
  <circle cx="110" cy="86" r="16" fill="#fbbf24"/>
  <rect x="46" y="158" width="18" height="18" fill="#2dd4bf"/>
  <rect x="156" y="162" width="14" height="14" fill="#38bdf8"/>
  <rect x="100" y="176" width="20" height="20" fill="#a855f7"/>
</svg>"""


def build_html(data: dict) -> str:
    site = data["site"]
    portals = visible_portals(data)
    by_id = {p["id"]: p for p in portals}
    featured = by_id[data["featuredId"]]
    hive = by_id[data["featuredGameId"]]
    discord = site["discordUrl"]
    children = {}
    for portal in portals:
        parent = portal.get("parent")
        if parent:
            children.setdefault(parent, []).append(portal)

    available_icons = {
        "docs": "docs",
        "pixel-quest": "quest",
        "github": "github",
        "discord": "discord",
    }
    available_html = "\n".join(
        render_available_row(item, available_icons.get(item["id"], "portal"))
        for item in data["availableNow"]
    )
    existing_html = "\n".join(
        render_available_row(item, "portal") for item in data["existingSites"]
    )

    category_html = []
    for category in data["categories"]:
        members = [
            p
            for p in portals
            if p.get("category") == category["id"] and not p.get("parent")
        ]
        count = sum(1 for p in portals if p.get("category") == category["id"])
        open_attr = " open" if category.get("open") else ""
        body = []
        for member in members:
            block = render_portal(member, discord)
            nested = children.get(member["id"], [])
            if nested:
                block += '<div class="nested">' + "".join(
                    render_portal(child, discord, nested=True) for child in nested
                ) + "</div>"
            body.append(f'<div class="portal-stack">{block}</div>')
        category_html.append(
            f"""
<details class="group" id="group-{e(category["id"])}"{open_attr}>
  <summary>
    <div class="summary-row">
      <span>
        <span class="row-title">{e(category["name"])}</span>
        <span class="row-summary">{e(category["summary"])}</span>
      </span>
      <span style="display:flex;align-items:center;gap:8px;">
        <span class="group-count">{count}</span>
        <svg class="chevron" viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M6.7 9.3 12 14.6l5.3-5.3 1.4 1.4L12 17.4 5.3 10.7z"/></svg>
      </span>
    </div>
  </summary>
  <div class="group-body portal-grid">
    {''.join(body)}
  </div>
</details>"""
        )

    landing_action = (
        f'<a class="btn btn-primary" href="{e(featured["url"])}">Open PxLanding</a>'
        if featured.get("url")
        else '<a class="btn btn-primary" href="#portals">See upcoming PxPortals</a>'
    )

    hive_action = (
        f'<a class="btn btn-primary" href="{e(hive["url"])}">Open PxHive</a>'
        if hive.get("url")
        else '<a class="btn btn-primary" href="#portal-px-hive">Read the PxHive teaser</a>'
    )

    legacy_ids_js = json.dumps(LEGACY_IDS)

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
  <title>{e(site["title"])}</title>
  <meta name="description" content="{e(site["description"])}">
  <link rel="canonical" href="{e(site["canonical"])}">
  <meta property="og:type" content="website">
  <meta property="og:url" content="{e(site["canonical"])}">
  <meta property="og:title" content="{e(site["title"])}">
  <meta property="og:description" content="{e(site["description"])}">
  <meta property="og:image" content="https://pixeljourney.xyz/gateway/assets/social-card.png">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{e(site["title"])}">
  <meta name="twitter:description" content="{e(site["description"])}">
  <meta name="twitter:image" content="https://pixeljourney.xyz/gateway/assets/social-card.png">
  <meta name="theme-color" content="#060b12">
  <link rel="icon" href="/gateway/assets/favicon.svg" type="image/svg+xml">
  <link rel="apple-touch-icon" href="/img/logo.png">
  <link rel="preload" href="/gateway/assets/fonts/inter-latin.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="preload" href="/gateway/gateway.css" as="style">
  <link rel="stylesheet" href="/gateway/gateway.css">
  <script>
    (function () {{
      var legacyIds = {legacy_ids_js};
      var hash = (location.hash || "").replace(/^#/, "");
      if (legacyIds.indexOf(hash) !== -1) {{
        location.replace("/legacy/" + location.search + location.hash);
      }}
    }})();
  </script>
</head>
<body>
  <a class="skip-link" href="#gw-main">Skip to content</a>
  <header class="site-header">
    <div class="wrap header-inner">
      <a class="brand" href="/">
        <img src="/img/logo.png" width="40" height="33" alt="">
        <span>
          <span class="brand-name">Pixel Journey</span>
          <span class="brand-sub">PxPortals</span>
        </span>
      </a>
      <nav class="nav-links" aria-label="Gateway">
        <a href="#portals">Portals</a>
        <a href="#available">Available now</a>
        <a href="#roadmap">Roadmap</a>
      </nav>
      <div class="header-actions">
        <a class="orig-link" href="/legacy/">Original site</a>
        <button class="icon-btn" id="theme-toggle" type="button" aria-pressed="false" aria-label="Switch to light theme">
          <svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true"><path fill="currentColor" d="M12 4.5A7.5 7.5 0 1 0 19.5 12 6 6 0 0 1 12 4.5z"/></svg>
        </button>
      </div>
    </div>
  </header>

  <main id="gw-main">
    <section class="wrap hero">
      <p class="kicker">Pixel Journey · PxPortals</p>
      <h1>Welcome to the next Pixel Journey.</h1>
      <p class="lead">Pixel Journey is a community adventure for learning Web3 by doing. Start with a guide, explore the portals we use today, or see what we are building next.</p>
    </section>

    <section class="wrap" aria-labelledby="featured-landing-title">
      <article class="card featured" id="portal-px-landing">
        <div class="featured-copy">
          <p class="kicker">Next up · PxLanding</p>
          {journey(featured)}
          <h2 id="featured-landing-title">One home for your whole journey.</h2>
          <p>{e(featured["details"])}</p>
          <ul class="feature-rows">
            <li><strong>Start here</strong><span>Guided first steps</span></li>
            <li><strong>Your portals</strong><span>Learn, collect, trade and play</span></li>
            <li><strong>The journey continues</strong><span>News and milestones</span></li>
          </ul>
          <div class="actions">
            {landing_action}
            <a class="btn btn-secondary" href="{e(discord)}">Follow launch updates</a>
          </div>
        </div>
        <div class="featured-art">{diamond_svg()}</div>
      </article>
    </section>

    <section class="wrap" aria-labelledby="featured-hive-title">
      <article class="card featured hive" id="featured-px-hive">
        <div class="featured-copy">
          <p class="kicker">Flagship game · PxHive</p>
          {journey(hive)}
          <h2 id="featured-hive-title">Grow a colony. Gather nectar. Prestige the hive.</h2>
          <p>{e(hive["details"])}</p>
          <ul class="hive-points">
            <li><strong>Meadow colony.</strong> Raise workers, defenders and rarer bees around your queen.</li>
            <li><strong>Nectar to honey.</strong> Flowers appear at random; structures boost production.</li>
            <li><strong>Skill tree and prestige.</strong> Unlock six branches, then ascend for prestige XP and royal jelly.</li>
          </ul>
          <div class="actions">
            {hive_action}
            <a class="btn btn-secondary" href="{e(discord)}">Follow launch updates</a>
          </div>
        </div>
        <div class="featured-art">{hive_svg()}</div>
      </article>
    </section>

    <section class="wrap section" id="available" aria-labelledby="available-title">
      <h2 id="available-title">Available now</h2>
      <p class="section-lead">These destinations are ready to open today.</p>
      <div class="row-list">
        {available_html}
      </div>
      <details class="more" id="more-existing">
        <summary>
          <div class="summary-row">
            <span>
              <span class="row-title">More existing sites</span>
              <span class="row-summary">Staking, leaderboards, the current market preview, and the original homepage.</span>
            </span>
            <svg class="chevron" viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M6.7 9.3 12 14.6l5.3-5.3 1.4 1.4L12 17.4 5.3 10.7z"/></svg>
          </div>
        </summary>
        <div class="more-body row-list">
          {existing_html}
        </div>
      </details>
    </section>

    <section class="wrap section" id="portals" aria-labelledby="portals-title">
      <h2 id="portals-title">Upcoming PxPortals</h2>
      <p class="section-lead">Each portal has a short description and a journey phase. Open a row for more detail.</p>
      <p class="reviewed">Last reviewed: {e(data["reviewedOn"])}</p>
      <details class="legend" id="status-legend">
        <summary>
          <div class="summary-row">
            <span class="row-title">What do these phases mean?</span>
            <svg class="chevron" viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M6.7 9.3 12 14.6l5.3-5.3 1.4 1.4L12 17.4 5.3 10.7z"/></svg>
          </div>
        </summary>
        <div class="legend-body">
          <p><strong>Concept</strong> — idea and design. <strong>Alpha</strong> — in development: core ideas still being shaped, edges being wired up. <strong>Beta</strong> — live testing with the community. <strong>Live</strong> — public release. <strong>Locked</strong> — waiting for a named milestone.</p>
        </div>
      </details>
      <div class="toolbar">
        <button class="ghost-btn" id="expand-all" type="button">Expand all</button>
        <button class="ghost-btn" id="collapse-all" type="button">Collapse all</button>
        <button class="filter-btn" type="button" data-filter="all" aria-pressed="true">All</button>
        <button class="filter-btn" type="button" data-filter="available" aria-pressed="false">Available now</button>
        <button class="filter-btn" type="button" data-filter="soon" aria-pressed="false">Coming soon</button>
      </div>
      <p class="sr-only" id="filter-status" aria-live="polite"></p>
      {''.join(category_html)}
    </section>

    <section class="wrap section" id="roadmap" aria-labelledby="roadmap-title">
      <h2 id="roadmap-title">The journey so far and next</h2>
      <p class="section-lead">Pixel Journey started on WAX in 2023 as a place to learn Web3 by collecting, playing and building together.</p>
      <ol class="timeline">
        <li class="card"><span class="when">2023</span><span>Pixel Journey begins on WAX as a Web3 learning and collecting project.</span></li>
        <li class="card"><span class="when">2024–2025</span><span>Pixals, staking, recycling and crafting, leaderboards and the WaxRocks Council grow the community.</span></li>
        <li class="card"><span class="when">2025–2026</span><span>Experimental mini-apps lead toward shared packages and a new generation of PxPortals.</span></li>
        <li class="card"><span class="when">Now</span><span>Existing portals remain available, and the next generation is in development. PxHive is the flagship game on the way.</span></li>
        <li class="card"><span class="when">Next</span><span>PxLanding, followed by further PxPortals as each one meets its release milestones.</span></li>
      </ol>
      <p class="section-lead" style="margin-top:14px;">We release each portal when it is ready. Plans may change as we build and learn.</p>
    </section>

    <section class="wrap">
      <article class="card legacy-card">
        <h2>Visit the original Pixel Journey site.</h2>
        <p>Our earlier homepage is preserved here, including the Pixal Lab, Season 1 art, WaxRocks Council and resource library. Use it until the new portals are ready.</p>
        <a class="btn btn-primary" href="/legacy/">Open the original site</a>
      </article>
    </section>
  </main>

  <footer class="site-footer">
    <div class="wrap">
      <p>Pixel Journey community</p>
      <nav class="footer-links" aria-label="Community">
        <a href="{e(discord)}">Discord</a>
        <a href="{e(site["xUrl"])}">X</a>
        <a href="{e(site["telegramUrl"])}">Telegram</a>
        <a href="{e(site["githubUrl"])}">GitHub</a>
        <a href="{e(site["docsUrl"])}">Docs</a>
        <a href="mailto:{e(site["supportEmail"])}">{e(site["supportEmail"])}</a>
        <a href="/legacy/">Original site</a>
      </nav>
      <p class="safety">Use only links published by Pixel Journey. Never share a private key or seed phrase.</p>
    </div>
  </footer>
  <script src="/gateway/gateway.js" defer></script>
</body>
</html>
"""


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    html_out = build_html(load_data())
    if args.check:
        current = INDEX_PATH.read_text(encoding="utf-8") if INDEX_PATH.exists() else ""
        alias = PORTALS_ALIAS.read_text(encoding="utf-8") if PORTALS_ALIAS.exists() else ""
        if current != html_out or alias != html_out:
            print("Generated gateway HTML is stale. Run python3 scripts/build-gateway.py")
            return 1
        print("Generated gateway HTML is current.")
        return 0
    INDEX_PATH.write_text(html_out, encoding="utf-8")
    PORTALS_ALIAS.parent.mkdir(parents=True, exist_ok=True)
    PORTALS_ALIAS.write_text(html_out, encoding="utf-8")
    print(f"Wrote {INDEX_PATH} and {PORTALS_ALIAS}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
