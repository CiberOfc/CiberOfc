"""Refresh the "From the release journal" block in README.md from ciby.dev.

Reads the public, read-only endpoint https://ciby.dev/api/releases and writes
the newest published entries between the journal markers. Standard library
only, so the workflow needs no install step.

Failure policy: if the fetch or the data is bad, README.md is left exactly as
it is and the script exits non-zero. The profile keeps its last good entries
and the failed run shows up in the Actions tab.
"""

from __future__ import annotations

import json
import re
import sys
import urllib.request
from datetime import date
from pathlib import Path

SOURCE = "https://ciby.dev/api/releases"
README = Path(__file__).resolve().parent.parent / "README.md"
START = "<!-- journal:start -->"
END = "<!-- journal:end -->"
LIMIT = 3
MAX_TITLE = 72


def fetch(url: str = SOURCE, timeout: float = 15.0) -> object:
    request = urllib.request.Request(url, headers={"User-Agent": "profile-readme-journal/1.0", "Accept": "application/json"})
    with urllib.request.urlopen(request, timeout=timeout) as response:  # noqa: S310 (fixed https URL)
        if response.status != 200:
            raise RuntimeError(f"{url} answered {response.status}")
        return json.loads(response.read().decode("utf-8"))


def clean(text: str) -> str:
    """One line of plain text that cannot inject markup into the README."""
    text = re.sub(r"\s+", " ", text).strip()
    if len(text) > MAX_TITLE:
        text = text[: MAX_TITLE - 1].rstrip() + "…"
    text = text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    return re.sub(r"([\\`*_\[\]#|~!])", r"\\\1", text)


def entries(data: object, limit: int = LIMIT) -> list[tuple[date, str]]:
    if not isinstance(data, list):
        raise ValueError("expected a JSON list of releases")
    found: list[tuple[date, str]] = []
    for item in data:
        if not isinstance(item, dict) or item.get("published") is not True:
            continue
        title, day = item.get("title"), item.get("date")
        if not isinstance(title, str) or not title.strip() or not isinstance(day, str):
            continue
        try:
            found.append((date.fromisoformat(day[:10]), clean(title)))
        except ValueError:
            continue
    if not found:
        raise ValueError("no published releases with a title and date")
    found.sort(key=lambda pair: pair[0], reverse=True)
    return found[:limit]


def render(items: list[tuple[date, str]]) -> str:
    lines = [f"- <code>{day:%d %b %Y}</code>&nbsp; {title}" for day, title in items]
    return "\n".join(lines)


def replace_block(readme: str, block: str) -> str:
    if readme.count(START) != 1 or readme.count(END) != 1 or readme.index(START) > readme.index(END):
        raise ValueError("README needs exactly one journal:start marker followed by one journal:end marker")
    head, rest = readme.split(START, 1)
    _, tail = rest.split(END, 1)
    return f"{head}{START}\n{block}\n{END}{tail}"


def main() -> int:
    try:
        block = render(entries(fetch()))
        current = README.read_text(encoding="utf-8")
        updated = replace_block(current, block)
    except Exception as error:  # report and leave README untouched
        print(f"journal not updated: {error}", file=sys.stderr)
        return 1
    if updated == current:
        print("journal unchanged")
        return 0
    README.write_text(updated, encoding="utf-8", newline="\n")
    print("journal updated")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
