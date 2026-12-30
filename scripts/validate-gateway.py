#!/usr/bin/env python3
"""Validate catalog rules, naming, generated HTML, and internal links."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]
DATA = json.loads((ROOT / "gateway" / "portals.json").read_text(encoding="utf-8"))
INDEX = (ROOT / "index.html").read_text(encoding="utf-8")
PUBLIC_FILES = [
    ROOT / "index.html",
    ROOT / "portals" / "index.html",
    ROOT / "gateway" / "portals.json",
    ROOT / "404.html",
]

BANNED = [
    r"PX Market",
    r"PX Portals",
    r"PX Portal",
    r"Px Market",
    r"Px Portals",
    r"Px Portal",
    r"Px Landing",
    r"Px Hive",
    r"Px Swap",
]
STATUSES = {"live", "beta", "alpha", "development", "soon", "locked", "legacy", "paused"}
errors: list[str] = []


def fail(message: str) -> None:
    errors.append(message)


def check_url(url: str, live: bool = False) -> None:
    if url.startswith("/"):
        path = ROOT / url.lstrip("/")
        if url.endswith("/"):
            path = path / "index.html" if path.suffix == "" else path
        if not path.exists() and not (ROOT / url.lstrip("/")).exists():
            fail(f"Missing internal path: {url}")
        return
    parsed = urlparse(url)
    if parsed.scheme != "https":
        fail(f"Release URL must be HTTPS or a root path: {url}")
    if live and not parsed.netloc:
        fail(f"Live URL is invalid: {url}")


for portal in DATA["portals"]:
    if portal["status"] not in STATUSES:
        fail(f"{portal['id']} has unknown status {portal['status']}")
    if portal["status"] == "live" and not portal.get("url"):
        fail(f"{portal['id']} is live without a URL")
    if portal["status"] == "locked" and not portal.get("milestone"):
        fail(f"{portal['id']} is locked without a milestone")
    for key in ("url", "existingUrl", "docsUrl"):
        value = portal.get(key)
        if value:
            check_url(value, live=portal["status"] == "live" and key == "url")
    name = portal["name"]
    if name.startswith("Px") and " " in name and name not in {"Chick & Rich Quant Suite"}:
        fail(f"Product name should be PxWord: {name}")

for item in DATA["availableNow"] + DATA["existingSites"]:
    check_url(item["url"])

for path in PUBLIC_FILES:
    text = path.read_text(encoding="utf-8")
    for pattern in BANNED:
        if re.search(pattern, text):
            fail(f"{path.relative_to(ROOT)} contains banned naming: {pattern}")

if "lorem ipsum" in INDEX.lower():
    fail("Placeholder lorem ipsum found in index.html")

for href in re.findall(r'href="(/[^"]*)"', INDEX):
    check_url(href.split("#")[0] or "/")

legacy = (ROOT / "legacy" / "index.html").read_text(encoding="utf-8")
if 'rel="canonical" href="https://pixeljourney.xyz/legacy/"' not in legacy:
    fail("Legacy canonical is missing")
if "noindex, follow" not in legacy:
    fail("Legacy noindex is missing")
if "original Pixel Journey homepage" not in legacy:
    fail("Legacy archive banner is missing")

if errors:
    print("\n".join(errors))
    sys.exit(1)
print("Gateway validation passed.")
unconfirmed = [p["name"] for p in DATA["portals"] if p.get("visible") and not p.get("confirmed")]
if unconfirmed:
    print("Unconfirmed portal statuses (owner review needed): " + ", ".join(unconfirmed))
