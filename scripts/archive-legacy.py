#!/usr/bin/env python3
"""Copy the current homepage into /legacy/ with archive metadata and root-relative assets."""

from __future__ import annotations

import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "index.html"
DEST_DIR = ROOT / "legacy"
DEST = DEST_DIR / "index.html"
PIXELS_SRC = ROOT / "js" / "pixels.js"
PIXELS_DEST = DEST_DIR / "pixels.js"

ARCHIVE_DATE = "2026-12-30"
BANNER = """  <!-- Archive banner for the preserved October 2026 homepage -->
  <div class="pxj-legacy-banner" role="region" aria-label="Archive notice">
    <p>You're viewing the original Pixel Journey homepage. It is preserved as a historical reference; some information may be outdated.</p>
    <p class="pxj-legacy-banner-links">
      <a href="/">Go to the new gateway</a>
      <a href="https://docs.pixeljourney.xyz">Read current docs</a>
    </p>
  </div>
"""

BANNER_CSS = """
    /* Archive banner: slim, sticky, and kept clear of the original preloader/sidebars */
    .pxj-legacy-banner {
      position: sticky;
      top: 0;
      z-index: 120;
      display: flex;
      flex-wrap: wrap;
      gap: 8px 16px;
      align-items: center;
      justify-content: space-between;
      padding: 10px 16px;
      background: #0c1421;
      color: #e2e8f0;
      border-bottom: 1px solid rgba(45, 212, 191, 0.35);
      font-family: Raleway, sans-serif;
      font-size: 14px;
      line-height: 1.4;
    }
    .pxj-legacy-banner p { margin: 0; }
    .pxj-legacy-banner-links { display: flex; flex-wrap: wrap; gap: 12px; }
    .pxj-legacy-banner a {
      color: #2dd4bf;
      font-weight: 700;
      text-decoration: underline;
    }
    .pxj-legacy-banner a:focus-visible {
      outline: 2px solid #38bdf8;
      outline-offset: 2px;
    }
    @media (max-width: 900px) {
      .pxj-legacy-banner { padding-right: 68px; }
      .burger-menu { top: 86px !important; }
      .mobile-menu { top: 132px !important; }
    }
"""


def git_sha() -> str:
    try:
        return subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True
        ).strip()
    except (subprocess.CalledProcessError, FileNotFoundError):
        return "unknown"


def rewrite_asset_urls(html: str) -> str:
    replacements = [
        (r'(href|src)="img/', r'\1="/img/'),
        (r'(href|src)="css/', r'\1="/css/'),
        (r'(href|src)="js/', r'\1="/js/'),
        (r'(href|src)="ingredients/', r'\1="/ingredients/'),
        (r'(href|src)="the-pixels/', r'\1="/the-pixels/'),
        (r'(href|src)="pixel-no-bg\.png"', r'\1="/pixel-no-bg.png"'),
        ('"img/', '"/img/'),
        ("'img/", "'/img/"),
    ]
    for pattern, repl in replacements:
        html = re.sub(pattern, repl, html)
    html = html.replace('src="/js/pixels.js"', 'src="/legacy/pixels.js"')
    html = html.replace(
        'if (str.indexOf("img/") === 0) return str;',
        'if (str.indexOf("/img/") === 0 || str.indexOf("img/") === 0) return str.indexOf("/") === 0 ? str : "/" + str;',
    )
    return html


def main() -> None:
    html = SOURCE.read_text(encoding="utf-8")
    if "Welcome to the next Pixel Journey." in html:
        raise SystemExit(
            "index.html is already the new gateway. Restore the original homepage before re-archiving."
        )
    sha = git_sha()
    html = rewrite_asset_urls(html)

    comment = (
        f"<!-- Archived from index.html at commit {sha} on {ARCHIVE_DATE}. "
        "Original homepage preserved as a historical reference. -->\n"
    )
    html = html.replace("<!DOCTYPE html>", "<!DOCTYPE html>\n" + comment, 1)

    html = html.replace(
        '<meta property="og:url" content="https://pixeljourney.xyz/" />',
        '<meta property="og:url" content="https://pixeljourney.xyz/legacy/" />',
    )
    html = html.replace(
        '<meta property="twitter:url" content="https://pixeljourney.xyz/" />',
        '<meta property="twitter:url" content="https://pixeljourney.xyz/legacy/" />',
    )
    html = html.replace(
        '<meta content="width=device-width, initial-scale=1.0, minimum-scale=1.0" name="viewport">',
        '<meta content="width=device-width, initial-scale=1.0, minimum-scale=1.0" name="viewport">\n'
        '  <link rel="canonical" href="https://pixeljourney.xyz/legacy/" />\n'
        '  <meta name="robots" content="noindex, follow" />',
    )
    html = html.replace(
        "    }\n  </style>\n</head>",
        "    }\n" + BANNER_CSS + "  </style>\n</head>",
        1,
    )
    html = html.replace("<body>", "<body>\n" + BANNER, 1)

    DEST_DIR.mkdir(parents=True, exist_ok=True)
    DEST.write_text(html, encoding="utf-8")

    pixels = PIXELS_SRC.read_text(encoding="utf-8").replace(
        '"img/toppixals/', '"/img/toppixals/'
    )
    PIXELS_DEST.write_text(pixels, encoding="utf-8")
    print(f"Wrote {DEST} and {PIXELS_DEST} from {sha}")


if __name__ == "__main__":
    main()
