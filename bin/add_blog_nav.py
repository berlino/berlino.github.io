#!/usr/bin/env python3
"""Add site integration to standalone blog HTML pages.

The BCA blog posts in blog/ are self-contained HTML exports that bypass the
Jekyll layouts, so they lack (1) a link back to the main site and (2) the
Google Analytics tag. Run this after copying in a new export:

    python3 bin/add_blog_nav.py blog/2026/*.html

It adds a slim nav bar after <body> and, if `enable_google_analytics` is true
in _config.yml, the gtag snippet (using `google_analytics` from _config.yml)
before </head>. It is idempotent: existing blocks (between marker comments)
are replaced, so re-running never duplicates them.
"""
import os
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

GA_START = "<!-- site-analytics:start -->"
GA_END = "<!-- site-analytics:end -->"
CONFIG = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_config.yml")


def ga_block():
    """Build the gtag snippet from _config.yml, or None if analytics is off."""
    with open(CONFIG, encoding="utf-8") as f:
        cfg = f.read()
    enabled = re.search(r"^enable_google_analytics:\s*true\b", cfg, re.M)
    gid = re.search(r"^google_analytics:\s*(G-[A-Z0-9]+)", cfg, re.M)
    if not (enabled and gid):
        return None
    gid = gid.group(1)
    return f"""{GA_START}
<script async src="https://www.googletagmanager.com/gtag/js?id={gid}"></script>
<script>
window.dataLayer = window.dataLayer || [];
function gtag() {{ window.dataLayer.push(arguments); }}
gtag('js', new Date());
gtag('config', '{gid}');
</script>
{GA_END}"""


def upsert(html, start, end, block, anchor, before):
    """Replace the marked block, or insert it next to the first `anchor` match.

    `block=None` removes an existing marked block. Returns (html, status).
    """
    marked = re.compile(re.escape(start) + r".*?" + re.escape(end) + r"\n?", re.S)
    if marked.search(html):
        return marked.sub(lambda _: block + "\n" if block else "", html, count=1), ("updated" if block else "removed")
    if block is None:
        return html, "off"
    sub = (lambda m: block + "\n" + m.group(1)) if before else (lambda m: m.group(1) + "\n" + block)
    html, n = re.subn(anchor, sub, html, count=1)
    return html, ("added" if n else "skipped (anchor not found)")


def process(path, ga):
    with open(path, encoding="utf-8") as f:
        html = f.read()
    html, nav_status = upsert(html, START, END, NAV, r"(<body[^>]*>)", before=False)
    html, ga_status = upsert(html, GA_START, GA_END, ga, r"(</head>)", before=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(html)
    return f"{path}: nav {nav_status}, analytics {ga_status}"


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    ga = ga_block()
    for p in sys.argv[1:]:
        print(process(p, ga))
