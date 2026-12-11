"""Write tools/preview/standalone.html: one self-contained page (assets inlined as
data: URIs) showing the README as GitHub renders it, with theme and width
switches. Used to send a preview for approval before publishing.
Run render.py first so rendered.html is current."""
import base64
import re
from pathlib import Path

here = Path(__file__).resolve().parent
root = here.parents[1]
body = (here / "rendered.html").read_text(encoding="utf-8")


def data_uri(name: str) -> str:
    return "data:image/svg+xml;base64," + base64.b64encode((root / "assets" / name).read_bytes()).decode("ascii")


uris = {name: data_uri(name) for name in sorted(set(re.findall(r'\./assets/([\w.-]+\.svg)', body)))}
body = re.sub(r'(src|srcset|href)="\./assets/([\w.-]+\.svg)"', lambda m: f'{m.group(1)}="{uris[m.group(2)]}"', body)

page = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>GitHub profile preview</title>
<meta name="claude:search" content="A preview of a redesigned GitHub profile README, rendered the way GitHub renders it. Switch between GitHub's dark and light themes and between desktop and phone widths. Illustrated banner, four project plates and a footer drawn in the style of a personal portfolio's four worlds.">
<link id="md" rel="stylesheet" href="https://cdn.jsdelivr.net/npm/github-markdown-css@5.8.1/github-markdown-dark.css">
<style>
  /* VOICE quiet, a proofing desk  IDEA a printer's proof of the profile  PICTURE the profile itself
     COLOUR GitHub's own grounds  TYPE GitHub's system stack  LAYOUT toolbar, then the page at true width */
  :root{{--bg:#0d1117;--ink:#f0f6fc;--muted:#9198a1;--line:#3d444d;--chip:#151b23}}
  :root.light{{--bg:#fff;--ink:#1f2328;--muted:#59636e;--line:#d1d9e0;--chip:#f6f8fa}}
  *{{box-sizing:border-box;min-width:0}}
  body{{margin:0;background:var(--bg);color:var(--ink);font:14px/1.5 -apple-system,BlinkMacSystemFont,"Segoe UI","Noto Sans",Helvetica,Arial,sans-serif}}
  .bar{{display:flex;flex-wrap:wrap;gap:8px 16px;align-items:center;padding:12px max(4vw,16px);border-bottom:1px solid var(--line);position:sticky;top:0;background:var(--bg);z-index:2}}
  .bar p{{margin:0;color:var(--muted);flex:1 1 260px}}
  .seg{{display:flex;border:1px solid var(--line);border-radius:8px;overflow:hidden}}
  .seg button{{font:inherit;color:var(--ink);background:none;border:0;padding:10px 14px;min-height:44px;cursor:pointer}}
  .seg button[aria-pressed=true]{{background:var(--chip);font-weight:600}}
  .seg button:focus-visible{{outline:2px solid #4493f8;outline-offset:-2px}}
  .stage{{display:flex;justify-content:center;padding:24px 12px 64px}}
  .frame{{width:100%;max-width:930px;border:1px solid var(--line);border-radius:6px;padding:24px;transition:max-width .25s}}
  .frame.phone{{max-width:390px;padding:16px}}
  .fn{{font:12px ui-monospace,SFMono-Regular,Consolas,monospace;color:var(--muted);margin-bottom:16px}}
  .markdown-body{{background:transparent!important}}
  @media (prefers-reduced-motion:reduce){{.frame{{transition:none}}}}
</style>
</head>
<body>
<div class="bar">
  <p>Preview of <strong>CiberOfc / README.md</strong>, rendered by GitHub's Markdown API. Not published.</p>
  <div class="seg" role="group" aria-label="GitHub theme"><button id="dark" aria-pressed="true">Dark</button><button id="light" aria-pressed="false">Light</button></div>
  <div class="seg" role="group" aria-label="Width"><button id="desk" aria-pressed="true">Desktop</button><button id="phone" aria-pressed="false">Phone</button></div>
</div>
<div class="stage"><div class="frame" id="frame"><div class="fn">CiberOfc / README.md</div><article class="markdown-body" id="body">{body}</article></div></div>
<script>
{{
  const css = t => `https://cdn.jsdelivr.net/npm/github-markdown-css@5.8.1/github-markdown-${{t}}.css`;
  const setTheme = t => {{
    document.documentElement.classList.toggle("light", t === "light");
    document.getElementById("md").href = css(t);
    for (const img of document.querySelectorAll("#body picture img")) if (img.dataset[t]) img.src = img.dataset[t];
    for (const id of ["dark", "light"]) document.getElementById(id).setAttribute("aria-pressed", String(id === t));
  }};
  const setWidth = w => {{
    document.getElementById("frame").classList.toggle("phone", w === "phone");
    for (const id of ["desk", "phone"]) document.getElementById(id).setAttribute("aria-pressed", String(id === w));
  }};
  document.getElementById("dark").onclick = () => setTheme("dark");
  document.getElementById("light").onclick = () => setTheme("light");
  document.getElementById("desk").onclick = () => setWidth("desk");
  document.getElementById("phone").onclick = () => setWidth("phone");
  // Stand in for GitHub's <themed-picture>: follow the chosen theme, not the device's.
  for (const pic of document.querySelectorAll("#body picture")) {{
    const img = pic.querySelector("img");
    for (const s of pic.querySelectorAll("source")) {{
      if (img) img.dataset[s.media.includes("dark") ? "dark" : "light"] = s.srcset;
      s.remove();
    }}
  }}
  setTheme("dark");
}}
</script>
</body>
</html>
"""
out = here / "standalone.html"
out.write_text(page, encoding="utf-8", newline="\n")
print(out, f"{len(page.encode()) / 1024:.0f} KiB, {len(uris)} assets")
