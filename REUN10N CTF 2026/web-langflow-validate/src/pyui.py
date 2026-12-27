"""Tiny HTML shell for the Python-backed web challenges.

Keeps the same chrome as shell.php so every app in the set looks deliberate,
without dragging PHP into a Python service. Styles come from /ui/app.css plus
the challenge's own /ui/theme.css.
"""
from html import escape

CHROME = """<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title} · {brand}</title>
<link rel="stylesheet" href="/ui/app.css">
<link rel="stylesheet" href="/ui/theme.css">
<script src="/ui/app.js" defer></script></head><body>
<header class="topbar"><div class="brand"><span class="brand-mark">{mark}</span>
<span>{brand}<small>{sub}</small></span></div>{nav}
<div class="topbar-right">{right}</div></header><main>{body}</main>
<footer class="foot"><span>{foot}</span></footer></body></html>"""


def page(title: str, body: str, *, brand: str = "console", sub: str = "",
         mark: str = "c", nav: list | None = None, active: str = "",
         right: str = "", foot: str = "") -> bytes:
    links = ""
    for label, href in nav or []:
        cur = ' aria-current="page"' if href == active else ""
        links += f'<a href="{escape(href)}"{cur}>{escape(label)}</a>'
    nav_html = f'<nav class="nav">{links}</nav>' if links else ""
    return CHROME.format(title=escape(title), brand=escape(brand), sub=escape(sub),
                         mark=escape(mark), nav=nav_html, right=right, body=body,
                         foot=escape(foot)).encode()
