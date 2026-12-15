#!/usr/bin/env python3
"""Add a slim site-navigation bar to standalone blog HTML pages.

The BCA blog posts in blog/ are self-contained HTML exports with no link back
to the main site. Run this after copying in a new export:

    python3 bin/add_blog_nav.py blog/2026/*.html

It is idempotent: an existing bar (between the marker comments) is replaced,
so re-running never duplicates it.
"""
import re
import sys

START = "<!-- site-nav:start -->"
END = "<!-- site-nav:end -->"

NAV = f"""{START}
<style>
.site-nav{{max-width:var(--col,720px);margin:0 auto;padding:18px 20px 0;display:flex;justify-content:space-between;align-items:baseline;gap:16px;font:500 14px/1.4 Inter,system-ui,sans-serif}}
.site-nav a{{color:var(--muted,#555);text-decoration:none}}
.site-nav a:hover{{color:var(--ink,#111)}}
.site-nav .home{{font-weight:600;color:var(--ink,#111)}}
.site-nav .links{{display:flex;gap:18px}}
.site-nav + .hero{{margin-top:36px}}
</style>
<nav class="site-nav" aria-label="Site">
  <a class="home" href="/">Bailin Wang</a>
  <span class="links"><a href="/blog/">blog</a><a href="/publications/">publications</a></span>
</nav>
{END}"""


def add_nav(path: str) -> str:
    with open(path, encoding="utf-8") as f:
        html = f.read()
    block = re.compile(re.escape(START) + r".*?" + re.escape(END), re.S)
    if block.search(html):
        html = block.sub(lambda _: NAV, html, count=1)
        status = "updated"
    else:
        html, n = re.subn(r"(<body[^>]*>)", lambda m: m.group(1) + "\n" + NAV, html, count=1)
        if n != 1:
            return f"skipped (no <body> tag): {path}"
        status = "added"
    with open(path, "w", encoding="utf-8") as f:
        f.write(html)
    return f"{status}: {path}"


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    for p in sys.argv[1:]:
        print(add_nav(p))
