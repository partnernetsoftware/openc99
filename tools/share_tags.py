#!/usr/bin/env python3
"""Make sure every page of openc99.com carries its share tags.

    python3 tools/share_tags.py            add the tags to every page that lacks them
    python3 tools/share_tags.py --check    fail when any page lacks a tag or an image

The tags are derived from each page's own <title>, <meta name="description">,
canonical link and <html lang>. A page that already has og:title (the gallery
card pages, written by tools/build_gallery_pages.py) is only checked, not
changed. The generators (sync_from_artifact.py, build_map.py, build_docs.cx)
do not write these tags, so run this after them; it is idempotent.
Python standard library only.
"""
import html, pathlib, re, struct, sys

SITE = "https://openc99.com"
ROOT = pathlib.Path(__file__).resolve().parent.parent
SKIP = ("brand/", "gallery/cx-win32/", "zh/gallery/cx-win32/")
# WeChat takes the first <img> of the body as the thumbnail (the square logo), as nomadcraft.app does
WX = '<div hidden aria-hidden="true" style="display:none"><img src="%s/assets/share-square.png" width="500" height="500" alt="" loading="lazy"></div>' % SITE
REQUIRED = ["og:type", "og:site_name", "og:title", "og:description", "og:url", "og:image",
            "twitter:card", "twitter:image"]


def pages():
    for p in sorted(ROOT.rglob("*.html")):
        rel = p.relative_to(ROOT).as_posix()
        if rel.startswith(SKIP) or rel.startswith(".") or "/." in rel:
            continue
        yield p, rel


def url_of(rel):
    if rel.endswith("index.html"):
        rel = rel[: -len("index.html")]
    return SITE + "/" + rel


def get(doc, pat):
    m = re.search(pat, doc, re.S)
    return html.unescape(m.group(1)).strip() if m else ""


def block(doc, rel):
    lang = get(doc, r'<html lang="([^"]*)"') or "en"
    zh = lang.lower().startswith("zh")
    title = get(doc, r"<title>(.*?)</title>")
    desc = get(doc, r'<meta name="description" content="([^"]*)"') or title
    canon = get(doc, r'<link rel="canonical" href="([^"]*)"') or url_of(rel)
    kind = "gallery" if "gallery/" in rel else "home"
    img = "%s/assets/share-%s-%s.png" % (SITE, kind, "zh" if zh else "en")
    sq = SITE + "/assets/share-square.png"
    e = lambda t: html.escape(t, quote=True)
    out = []
    add = out.append
    add('<meta property="og:type" content="website">')
    add('<meta property="og:site_name" content="openc99">')
    add('<meta property="og:locale" content="%s">' % ("zh_CN" if zh else "en_US"))
    add('<meta property="og:title" content="%s">' % e(title))
    add('<meta property="og:description" content="%s">' % e(desc))
    add('<meta property="og:url" content="%s">' % e(canon))
    add('<meta property="og:image" content="%s">' % img)
    add('<meta property="og:image:width" content="1200">')
    add('<meta property="og:image:height" content="630">')
    add('<meta property="og:image:alt" content="openc99">')
    add('<meta property="og:image" content="%s">' % sq)
    add('<meta property="og:image:width" content="500">')
    add('<meta property="og:image:height" content="500">')
    add('<meta property="og:image:alt" content="openc99">')
    add('<meta name="twitter:card" content="summary_large_image">')
    add('<meta name="twitter:title" content="%s">' % e(title))
    add('<meta name="twitter:description" content="%s">' % e(desc))
    add('<meta name="twitter:image" content="%s">' % img)
    if 'rel="apple-touch-icon"' not in doc:
        add('<link rel="apple-touch-icon" href="/apple-touch-icon.png">')
    return "\n".join(out) + "\n"


def png_size(path):
    d = path.read_bytes()[:24]
    if d[:8] != b"\x89PNG\r\n\x1a\n":
        return None
    return struct.unpack(">II", d[16:24])


def missing(doc):
    miss = []
    for k in REQUIRED:
        attr = "name" if k.startswith("twitter:") else "property"
        if not re.search(r'<meta %s="%s" content="[^"]+"' % (attr, re.escape(k)), doc):
            miss.append(k)
    if 'rel="apple-touch-icon"' not in doc:
        miss.append("apple-touch-icon")
    return miss


def main():
    check = "--check" in sys.argv[1:]
    bad = []
    changed = 0
    for p, rel in pages():
        doc = p.read_text(encoding="utf-8")
        if "</head>" not in doc:
            continue
        if "og:title" not in doc:
            if check:
                bad.append("%s: no share tags" % rel)
                continue
            doc = doc.replace("</head>", block(doc, rel) + "</head>", 1)
            p.write_text(doc, encoding="utf-8")
            changed += 1
        m = re.search(r"<body[^>]*>", doc)
        if m and WX not in doc:
            if check:
                bad.append("%s: no square logo image at the top of the body" % rel)
            else:
                doc = doc[: m.end()] + WX + doc[m.end():]
                p.write_text(doc, encoding="utf-8")
                changed += 1
        elif m and doc.find("<img", m.end()) < doc.find(WX):
            bad.append("%s: the square logo is not the first image of the body" % rel)
        for k in missing(doc):
            bad.append("%s: missing %s" % (rel, k))
        for u in re.findall(r'(?:og|twitter):image" content="%s(/[^"]+)"' % re.escape(SITE), doc):
            f = ROOT / u.lstrip("/")
            if not f.is_file():
                bad.append("%s: image %s not in the repo" % (rel, u))
            elif png_size(f) is None:
                bad.append("%s: image %s is not a PNG" % (rel, u))
    if bad:
        sys.exit("share_tags: " + "\n".join(sorted(set(bad))[:40]))
    print("share tags checked" if check else "share tags added to %d pages" % changed)


if __name__ == "__main__":
    main()
