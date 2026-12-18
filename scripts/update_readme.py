"""Refreshes the 'currently doing' section of README.md with my single latest GitHub project."""
import json, os, re, urllib.error, urllib.request
from datetime import datetime

USER = os.environ.get("GH_USER", "khavishauckaloo")
TOKEN = os.environ.get("GITHUB_TOKEN")
START, END = "<!--RECENT_ACTIVITY:start-->", "<!--RECENT_ACTIVITY:end-->"

def api(path):
    req = urllib.request.Request(f"https://api.github.com{path}",
                                 headers={"Accept": "application/vnd.github+json", "User-Agent": "readme-updater"})
    if TOKEN:
        req.add_header("Authorization", f"Bearer {TOKEN}")
    return json.load(urllib.request.urlopen(req))

repos = api(f"/users/{USER}/repos?sort=pushed&direction=desc&per_page=15&type=owner")
repos = [r for r in repos if not r["fork"] and not r["archived"] and r["name"].lower() != USER.lower()]

if not repos:
    block = "working on something new, stay tuned."
else:
    r = repos[0]
    # latest commit message on the default branch, so the line reflects real activity
    commit = ""
    try:
        c = api(f"/repos/{USER}/{r['name']}/commits?per_page=1")[0]
        msg = c["commit"]["message"].splitlines()[0].strip()
        commit = msg[:70] + ("..." if len(msg) > 70 else "")
    except (urllib.error.HTTPError, IndexError, KeyError):
        pass
    pushed = datetime.strptime(r["pushed_at"], "%Y-%m-%dT%H:%M:%SZ").strftime("%b %d, %Y")
    desc = (r.get("description") or "").strip().rstrip(".")
    line = f"I'm currently working on [**{r['name']}**]({r['html_url']})" + (f": {desc}." if desc else ".")
    meta = []
    if r.get("language"):
        meta.append(f"`{r['language']}`")
    meta.append(f"last pushed {pushed}")
    if commit:
        meta.append(f"latest commit: \u201c{commit}\u201d")
    block = f"{line}<br>\n<sub>{' · '.join(meta)}</sub>"

path = os.path.join(os.path.dirname(__file__), "..", "README.md")
text = open(path, encoding="utf-8").read()
new = re.sub(re.escape(START) + r".*?" + re.escape(END), lambda m: f"{START}\n{block}\n{END}", text, flags=re.S)
if new != text:
    open(path, "w", encoding="utf-8").write(new)
    print("README updated")
else:
    print("No changes")
