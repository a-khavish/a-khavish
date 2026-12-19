#!/usr/bin/env python3
"""Fills the generated blocks in README.md from links.ini.

Run after editing links.ini:   python3 scripts/update_readme.py

Everything between a pair of <!--NAME:start--> / <!--NAME:end--> comments in
README.md is generated. Edit links.ini, not the README, or your change is
overwritten the next time this runs.
"""

import configparser
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
README = os.path.join(ROOT, "README.md")

# links.ini key -> how the badge is labelled
LABELS = {"github": "GitHub", "linkedin": "LinkedIn", "reddit": "Reddit", "x": "X"}

cfg = configparser.ConfigParser()
if not cfg.read(os.path.join(ROOT, "links.ini"), encoding="utf-8"):
    raise SystemExit("links.ini not found")


def fill(text, name, block):
    """Replaces whatever sits between the markers named `name`."""
    start, end = f"<!--{name}:start-->", f"<!--{name}:end-->"
    if start not in text:
        raise SystemExit(f"{start} is missing from README.md")
    return re.sub(
        re.escape(start) + r".*?" + re.escape(end),
        lambda _: f"{start}\n{block}\n{end}",
        text,
        flags=re.S,
    )


def social():
    rows = []
    for key, url in cfg.items("social"):
        label = LABELS.get(key, key.title())
        rows.append(
            f'<a href="{url}"><img src="assets/social_{key}.gif" '
            f'width="56" alt="{label}" title="{label}"></a>'
        )
    return "&nbsp;&nbsp;\n".join(rows)


blocks = {
    "SOCIAL": social(),
    "LATEST_REPO": f'[{cfg.get("current", "label")}]({cfg.get("current", "url")})',
    "REPOS": (f'{cfg.get("repos", "blurb", fallback="").strip()}\n\n'
              f'👉 [**{cfg.get("repos", "label", fallback="Browse my projects")}**]({cfg.get("repos", "url")})').strip(),
    "MUSIC": (
        f'<sub>🎧 now playing: <a href="{cfg.get("music", "url")}" target="_blank"'
        f' rel="noopener noreferrer">{cfg.get("music", "title")}</a></sub>'
    ),
}

with open(README, encoding="utf-8") as f:
    before = f.read()

after = before
for name, block in blocks.items():
    after = fill(after, name, block)

if after != before:
    with open(README, "w", encoding="utf-8") as f:
        f.write(after)
    print("README updated from links.ini")
else:
    print("README already matches links.ini")
