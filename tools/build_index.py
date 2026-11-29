#!/usr/bin/env python3
"""Rebuild reports/index.json from reports/YYYY-MM-DD.html and add the
"Past reports" link to every report and to index.html.

Run from the repo root:  python3 tools/build_index.py
Standard library only; safe to run repeatedly.
"""
import json
import re
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REPORTS = ROOT / "reports"
MARK = "<!--archive-link-->"


class Extract(HTMLParser):
    def __init__(self):
        super().__init__()
        self.stack = []
        self.h2, self.h3, self.text = [], [], []
        self.title = ""
        self._buf = None
        self._skip = 0

    def handle_starttag(self, tag, attrs):
        if tag in ("style", "script"):
            self._skip += 1
        if tag in ("h2", "h3", "title"):
            self.stack.append(tag)
            self._buf = []

    def handle_endtag(self, tag):
        if tag in ("style", "script"):
            self._skip -= 1
        if self.stack and tag == self.stack[-1]:
            t = " ".join("".join(self._buf).split())
            self.stack.pop()
            if tag == "h2" and t:
                self.h2.append(t)
            elif tag == "h3" and t:
                self.h3.append(t)
            elif tag == "title":
                self.title = t
            self._buf = None

    def handle_data(self, data):
        if self._skip:
            return
        if self._buf is not None:
            self._buf.append(data)
        if not self.stack or self.stack[-1] != "title":
            self.text.append(data)


def link_html(href):
    return (f'{MARK}<p style="margin:0 0 12px;font-size:.92rem">'
            f'<a href="{href}">&#128269; Past reports &amp; search</a></p>')


def add_link(path, href):
    html = path.read_text(encoding="utf-8")
    if MARK in html:
        return
    new = re.sub(r"(<main[^>]*>)", r"\1\n" + link_html(href).replace("\\", "\\\\"),
                 html, count=1)
    if new == html:  # no <main>: put it right after <body>
        new = re.sub(r"(<body[^>]*>)", r"\1\n" + link_html(href), html, count=1)
    path.write_text(new, encoding="utf-8")


def main():
    entries = []
    for f in sorted(REPORTS.glob("[0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9].html"),
                    reverse=True):
        add_link(f, "../history.html")
        p = Extract()
        p.feed(f.read_text(encoding="utf-8"))
        sections = [h for h in p.h2]
        entries.append({
            "date": f.stem,
            "url": f"reports/{f.name}",
            "title": p.title,
            "sections": sections,
            "items": p.h3,
            "text": " ".join(" ".join(p.text).split()),
        })
    (REPORTS / "index.json").write_text(
        json.dumps(entries, ensure_ascii=False, indent=1), encoding="utf-8")
    index = ROOT / "index.html"
    if index.exists():
        add_link(index, "history.html")
    print(f"Indexed {len(entries)} reports")


if __name__ == "__main__":
    main()
