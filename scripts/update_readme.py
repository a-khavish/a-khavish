
"""Updates the generated blocks in README.md.

Two blocks are kept in sync with GitHub:
  LATEST_REPO  the most recently created public repository
  SOCIAL       the social badge row, taken from the profile links
"""

import json
import os
import re
import urllib.request

USER = os.environ.get("GH_USER", "khavishauckaloo")
TOKEN = os.environ.get("GITHUB_TOKEN")

# Profile link hosts, in the order they should appear, with their badge.
SOCIAL = [
    ("github.com", "social_github.gif", "GitHub"),
    ("linkedin.com", "social_linkedin.gif", "LinkedIn"),
    ("reddit.com", "social_reddit.gif", "Reddit"),
    ("x.com", "social_x.gif", "X"),
    ("twitter.com", "social_x.gif", "X"),
]


def api(path):
    req = urllib.request.Request(
        f"https://api.github.com{path}",
        headers={
            "Accept": "application/vnd.github+json",
            "User-Agent": "readme-updater"
        }
    )

    if TOKEN:
        req.add_header("Authorization", f"Bearer {TOKEN}")

    with urllib.request.urlopen(req) as response:
        return json.load(response)


def host_of(url):
    host = url.split("//", 1)[-1].split("/", 1)[0].lower()
    return host[4:] if host.startswith("www.") else host


def fill(content, name, block):
    """Replaces the text between the <!--name:start--> and <!--name:end--> markers."""
    start, end = f"<!--{name}:start-->", f"<!--{name}:end-->"
    return re.sub(
        re.escape(start) + r".*?" + re.escape(end),
        lambda _: f"{start}\n{block}\n{end}",
        content,
        flags=re.S
    )


def latest_repo_block():
    # Get public repositories, sorted by latest created repo aka most recent one.
    repos = api(
        f"/users/{USER}/repos?sort=created&direction=desc&per_page=100&type=owner"
    )

    # Ignore forks, archived repositories and the profile repository.
    repos = [
        repo for repo in repos
        if not repo["fork"]
        and not repo["archived"]
        and repo["name"].lower() != USER.lower()
    ]

    link = repos[0]["html_url"] if repos else f"https://github.com/{USER}"
    return f"[Latest development]({link})"


def social_block():
    # The profile is the source of truth. GitHub itself is always shown first.
    found = {"github.com": f"https://github.com/{USER}"}

    for account in api(f"/users/{USER}/social_accounts"):
        url = account.get("url") or ""
        if url:
            found.setdefault(host_of(url), url)

    rows = [
        f'<a href="{found[host]}"><img src="assets/{gif}" width="56" alt="{label}" title="{label}"></a>'
        for host, gif, label in SOCIAL
        if host in found
    ]

    # Drop the duplicate when both x.com and twitter.com point at the same place.
    seen, unique = set(), []
    for row in rows:
        if row not in seen:
            seen.add(row)
            unique.append(row)

    return "&nbsp;&nbsp;\n".join(unique)


readme = os.path.join(os.path.dirname(__file__), "..", "README.md")

with open(readme, encoding="utf-8") as file:
    content = file.read()

updated = fill(content, "LATEST_REPO", latest_repo_block())
updated = fill(updated, "SOCIAL", social_block())

if updated != content:
    with open(readme, "w", encoding="utf-8") as file:
        file.write(updated)
    print("README updated.")
else:
    print("README is already up to date.")
