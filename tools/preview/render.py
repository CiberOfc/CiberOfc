"""Render README.md exactly as GitHub does for repository documents (mode=markdown)."""
import json, urllib.request
from pathlib import Path
here = Path(__file__).parent
body = json.dumps({"text": (here.parents[1] / "README.md").read_text(encoding="utf-8"), "mode": "markdown"}).encode()
req = urllib.request.Request("https://api.github.com/markdown", data=body, headers={"Accept": "application/vnd.github+json", "User-Agent": "profile-preview", "Content-Type": "application/json"})
html = urllib.request.urlopen(req, timeout=20).read().decode()
(here / "rendered.html").write_text(html, encoding="utf-8")
print(len(html), "bytes;", html.count("<br>"), "br")
