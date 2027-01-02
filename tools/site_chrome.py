#!/usr/bin/env python3
"""One header and one footer for every page of openc99.com.

    python3 tools/site_chrome.py            rewrite the header and footer of every page
    python3 tools/site_chrome.py --check    fail when any page differs from what this script writes

The header is the brand, the ten navigation items (How it works, Modules,
Safety, Targets, Install, Trust, API docs, Blog, Gallery, Map; the first six
link to the home page anchors), and the language switch. The current page is
marked aria-current="page": the Gallery item on gallery and card pages, the
API docs item on documentation pages, the Blog item on blog pages, the Map item
on the map, and the brand on the home page. The footer holds the trademark line,
the website source and licence, cx-pkgs and Get cx.com. Pages that carry a
generated-from note (documentation) keep that note above the footer.
The generators do not write this markup, so run this after them; it is
idempotent. Python standard library only.
"""
import pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
SKIP = ("brand/", "gallery/cx-win32/", "zh/gallery/cx-win32/")  # the last two only redirect
CSS = '<link rel="stylesheet" href="/assets/chrome.css">'

NAV = {
    "en": [("how", "How it works"), ("modules", "Modules"), ("safety", "Safety"), ("targets", "Targets"),
           ("install", "Install"), ("trust", "Trust")],
    "zh": [("how", "原理"), ("modules", "模块"), ("safety", "安全"), ("targets", "目标平台"),
           ("install", "安装"), ("trust", "可信度")],
}
SECTIONS = {
    "en": [("docs", "/docs/", "API docs"), ("blog", "/blog/", "Blog"), ("gallery", "/gallery/", "Gallery"),
           ("map", "/map/", "Map")],
    "zh": [("docs", "/zh/docs/", "API 文档"), ("blog", "/zh/blog/", "博客"), ("gallery", "/zh/gallery/", "展厅"),
           ("map", "/zh/map/", "项目地图")],
}
FOOT = {
    "en": ('openc99™ is a trademark of <a href="https://partnernetsoftware.com">Partnernet Software Pty Ltd</a>.',
           '<a href="https://github.com/partnernetsoftware/openc99">Website source</a> · MIT OR Apache-2.0 · '
           '<a href="https://github.com/partnernetsoftware/cx-pkgs">cx-pkgs</a> · '
           '<a href="https://github.com/partnernetsoftware/cx/releases/latest">Get cx.com</a>'),
    "zh": ('openc99™ 是 <a href="https://partnernetsoftware.com">Partnernet Software Pty Ltd</a> 的商标。',
           '<a href="https://github.com/partnernetsoftware/openc99">网站源代码</a> · MIT OR Apache-2.0 · '
           '<a href="https://github.com/partnernetsoftware/cx-pkgs">cx-pkgs</a> · '
           '<a href="https://github.com/partnernetsoftware/cx/releases/latest">获取 cx.com</a>'),
}


def pages():
    for p in sorted(ROOT.rglob("*.html")):
        rel = p.relative_to(ROOT).as_posix()
        if rel.startswith(SKIP) or rel.startswith(".") or "/." in rel:
            continue
        yield p, rel


def where(rel):
    """(language, section) of a page from its path."""
    lang = "zh" if rel.startswith("zh/") else "en"
    path = rel[3:] if lang == "zh" else rel
    first = path.split("/")[0]
    section = "docs" if first == "spec" else first if first in ("docs", "blog", "gallery", "map") else "home"
    return lang, section


def other_href(doc, rel, lang, section):
    """Where the language switch points: the page's own existing switch, else its hreflang alternate."""
    other = "en" if lang == "zh" else "zh"
    m = re.search(r'<a href="([^"]*)" hreflang="%s"' % other, doc)
    if m and m.group(1).startswith("/"):
        return m.group(1)
    m = re.search(r'<link rel="alternate" hreflang="%s" href="https://openc99\.com([^"]*)"' % other, doc)
    if m:
        return m.group(1)
    if section == "docs":  # package pages exist in one language only: switch to the other language's docs index
        return "/docs/" if lang == "zh" else "/zh/docs/"
    return "/zh/" if lang == "en" else "/"


def header(doc, rel):
    lang, section = where(rel)
    brand = re.search(r'<a class="brand"[^>]*>(.*?)</a>', doc, re.S)
    if not brand:
        return None
    home = "/zh/" if lang == "zh" else "/"
    cur = ' aria-current="page"' if section == "home" else ""
    out = ['<header class="top"><div class="wrap">',
           '  <a class="brand" href="%s"%s>%s</a>' % (home, cur, brand.group(1)),
           '  <nav aria-label="Sections">']
    search = re.search(r'<form class="hsearch".*?</form>', doc, re.S)
    if search:
        out.append("    " + search.group(0))
    for key, label in NAV[lang]:
        out.append('    <a href="%s#%s">%s</a>' % (home, key, label))
    for key, href, label in SECTIONS[lang]:
        cur = ' aria-current="page"' if key == section else ""
        out.append('    <span><a href="%s"%s>%s</a></span>' % (href, cur, label))
    other = other_href(doc, rel, lang, section)
    en = '<span aria-current="page">EN</span>' if lang == "en" else '<a href="%s" hreflang="en" lang="en">EN</a>' % other
    zh = '<span aria-current="page">中文</span>' if lang == "zh" else '<a href="%s" hreflang="zh" lang="zh">中文</a>' % other
    label = "语言" if lang == "zh" else "Language"
    out.append("  </nav>")
    out.append('  <div class="lang" role="group" aria-label="%s">%s%s</div>' % (label, en, zh))
    out.append("</div></header>")
    return "\n".join(out)


def footer(rel):
    lang, _ = where(rel)
    left, right = FOOT[lang]
    return '<footer><div class="wrap">\n  <span>%s</span>\n  <span>%s</span>\n</div></footer>' % (left, right)


def normalize(doc, rel):
    """The page with the shared header, footer and stylesheet; unchanged when it has no header."""
    new = header(doc, rel)
    if new is None or "</head>" not in doc:
        return doc
    doc = re.sub(r'<header class="top">.*?</header>', lambda m: new, doc, count=1, flags=re.S)
    doc = re.sub(r"<footer>.*?</footer>\n?", "", doc, flags=re.S)
    doc = doc.replace("</body>", footer(rel) + "\n</body>", 1) if "</body>" in doc else doc + footer(rel)
    if CSS not in doc:
        doc = doc.replace("</head>", CSS + "\n</head>", 1)
    else:  # keep the stylesheet last in the head
        doc = doc.replace(CSS + "\n", "", 1).replace("</head>", CSS + "\n</head>", 1)
    return doc


def main():
    check = "--check" in sys.argv[1:]
    bad, changed = [], 0
    for p, rel in pages():
        doc = p.read_text(encoding="utf-8")
        new = normalize(doc, rel)
        if new != doc:
            if check:
                bad.append(rel)
            else:
                p.write_text(new, encoding="utf-8")
                changed += 1
    if bad:
        sys.exit("site_chrome: header or footer differs from the shared one (run python3 tools/site_chrome.py):\n  "
                 + "\n  ".join(bad[:40]))
    print("site chrome checked" if check else "site chrome written to %d pages" % changed)


if __name__ == "__main__":
    main()
