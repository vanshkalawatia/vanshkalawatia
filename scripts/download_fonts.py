#!/usr/bin/env python3
"""Ensure retro pixel fonts exist in fonts/ for self-contained SVG embedding."""
import os
import urllib.request

FONTS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "fonts")
os.makedirs(FONTS_DIR, exist_ok=True)

FONTS = {
    "press-start-2p.woff": "https://cdn.jsdelivr.net/fontsource/fonts/press-start-2p@latest/latin-400-normal.woff",
    "silkscreen-400.woff": "https://cdn.jsdelivr.net/fontsource/fonts/silkscreen@latest/latin-400-normal.woff",
    "silkscreen-700.woff": "https://cdn.jsdelivr.net/fontsource/fonts/silkscreen@latest/latin-700-normal.woff",
    "vt323-400.woff": "https://cdn.jsdelivr.net/fontsource/fonts/vt323@latest/latin-400-normal.woff",
}

for name, url in FONTS.items():
    path = os.path.join(FONTS_DIR, name)
    if not os.path.exists(path):
        print(f"Downloading {name}...")
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=15) as resp, open(path, "wb") as out:
            out.write(resp.read())
        print(f"Saved {name} ({os.path.getsize(path)} bytes)")
    else:
        print(f"Already exists: {name}")
