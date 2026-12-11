"""Refresh the "Recently shipped" block in README.md with the latest pushed public repos."""
import json
import os
import re
import urllib.request

USER = os.environ.get("GH_USER", "fabiobanyu")
LIMIT = 5
START, END = "<!-- RECENT-REPOS:START -->", "<!-- RECENT-REPOS:END -->"

req = urllib.request.Request(
    f"https://api.github.com/users/{USER}/repos?sort=pushed&per_page=30&type=owner",
    headers={"Accept": "application/vnd.github+json", "User-Agent": "profile-readme-updater"},
)
token = os.environ.get("GITHUB_TOKEN")
if token:
    req.add_header("Authorization", f"Bearer {token}")

repos = json.load(urllib.request.urlopen(req))
repos = [r for r in repos if not r["fork"] and not r["archived"] and r["name"] != USER][:LIMIT]

lines = ["| Repository | About | Language | Last push |", "|---|---|---|---|"]
for r in repos:
    about = (r["description"] or "—").replace("|", "/")
    if len(about) > 90:
        about = about[:87].rstrip() + "..."
    lines.append(f"| [{r['name']}]({r['html_url']}) | {about} | {r['language'] or '—'} | {r['pushed_at'][:10]} |")

with open("README.md", encoding="utf-8") as f:
    readme = f.read()
block = f"{START}\n" + "\n".join(lines) + f"\n{END}"
new = re.sub(re.escape(START) + r".*?" + re.escape(END), lambda _: block, readme, flags=re.S)
with open("README.md", "w", encoding="utf-8", newline="\n") as f:
    f.write(new)
print("\n".join(lines))
