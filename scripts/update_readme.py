
"""Updates the latest public repository link in README.md."""

import json
import os
import re
import urllib.request

USER = os.environ.get("GH_USER", "khavishauckaloo")
TOKEN = os.environ.get("GITHUB_TOKEN")

START = "<!--LATEST_REPO:start-->"
END = "<!--LATEST_REPO:end-->"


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

if repos:
    latest = repos[0]
    link = latest["html_url"]
else:
    link = f"https://github.com/{USER}"

# Create the simple clickable link.
block = f"[Latest development]({link})"

# Update README.
readme = os.path.join(
    os.path.dirname(__file__), "..", "README.md"
)

with open(readme, encoding="utf-8") as file:
    content = file.read()

updated = re.sub(
    re.escape(START) + r".*?" + re.escape(END),
    lambda _: f"{START}\n{block}\n{END}",
    content,
    flags=re.S
)

if updated != content:
    with open(readme, "w", encoding="utf-8") as file:
        file.write(updated)

    print(f"Updated latest development: {link}")
else:
    print("README is already up to date.")
