#!/usr/bin/env python3
"""Build hub/guides.js from catalog.json plus the text of each guide.

Run after adding or editing a guide:  python3 hub/build.py

Each guide lives in hub/g/<slug>/index.html. Its visible text is indexed for
search. For bundled pages whose text is only rendered by JavaScript, put the
plain text in hub/g/<slug>/search.txt and it is used instead.
"""
import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def page_text(slug):
    folder = ROOT / "g" / slug
    txt = folder / "search.txt"
    if txt.exists():
        raw = txt.read_text(encoding="utf-8")
    else:
        page = (folder / "index.html").read_text(encoding="utf-8")
        page = re.sub(r"<(style|script|svg|noscript)\b.*?</\1>", " ", page, flags=re.S | re.I)
        raw = html.unescape(re.sub(r"<[^>]+>", " ", page))
    raw = raw.replace("\u2014", ",").replace("\u2013", "-")
    return re.sub(r"\s+", " ", raw).strip()


def main():
    catalog = json.loads((ROOT / "catalog.json").read_text(encoding="utf-8"))
    cats = {c["id"] for c in catalog["categories"]}
    for g in catalog["guides"]:
        if g["category"] not in cats:
            raise SystemExit(f"Unknown category {g['category']!r} in {g['slug']}")
        if not (ROOT / "g" / g["slug"] / "index.html").exists():
            raise SystemExit(f"Missing hub/g/{g['slug']}/index.html")
        g["text"] = page_text(g["slug"])
    out = "window.GUIDE_DB = " + json.dumps(catalog, ensure_ascii=False, indent=1) + ";\n"
    (ROOT / "guides.js").write_text(out, encoding="utf-8")
    print(f"Wrote guides.js with {len(catalog['guides'])} guides")


if __name__ == "__main__":
    main()
