#!/usr/bin/env python3
"""Put the gallery cards in the map's topic order, with search words and a map link.

    python3 tools/arrange_gallery.py && python3 tools/build_gallery_pages.py

Idempotent: card texts stay hand-written in the two gallery index files.
Python standard library only.
"""
import html, pathlib, re
import topics

ROOT = pathlib.Path(__file__).resolve().parents[1]
CARD = re.compile(r'<article class="card(?: [^"]+)?" id="([a-z0-9-]+)">.*?</article>', re.S)
FIND = re.compile(r'<p class="find">.*?</p>', re.S)


def new_card(lang, slug, ten, tzh, den, dzh, pkgs, src):
    en = lang == "en"
    title, desc = (ten, den) if en else (tzh, dzh)
    prefix = "" if en else "/zh"
    url = "%s/gallery/%s/" % (prefix, slug)
    return ('<article class="card" id="%s"><div class="card-head"><div><p class="kicker">%s</p>'
            '<h3><a class="card-link" href="%s">%s</a></h3><a class="card-share" href="%s">%s</a></div></div>'
            '<p class="desc">%s</p><dl class="meta"><div><dt>%s</dt><dd>%s</dd></div></dl>'
            '<a class="source" href="%s">%s</a></article>'
            % (slug, "Libraries" if en else "库", url, html.escape(title), url, "Share" if en else "分享",
               html.escape(desc), "Packages" if en else "包", pkgs, src, "Public source" if en else "公开来源"))


def find_line(lang, slug):
    _, node, en, zh = topics.CARDS[slug]
    if lang == "en":
        return '<p class="find">Search words: %s · %s · <a href="/map/#%s">On the map</a></p>' % (en, zh, node)
    return '<p class="find">搜索词：%s · %s · <a href="/zh/map/#%s">在地图上看</a></p>' % (zh, en, node)


def arrange(lang, doc):
    cards = {m[1]: m[0] for m in CARD.finditer(doc)}
    for row in topics.NEW:
        cards.setdefault(row[0], new_card(lang, *row))
    unknown = sorted(set(cards) ^ set(topics.CARDS))
    if unknown:
        raise SystemExit("arrange_gallery: cards and tools/topics.py differ: " + ", ".join(unknown))
    proof_sub = re.search(r'id="formal-proof">.*?(<p class="sub">.*?</p>)', doc, re.S)[1]
    proof_sub = re.sub(r' ?<a href="[^"]*#room-proof">[^<]*</a>', "", proof_sub)[len('<p class="sub">'):-len("</p>")]
    sections = []
    for sid, (room, en, zh) in topics.TOPICS.items():
        main, other = (en, zh) if lang == "en" else (zh, en)
        prefix = "" if lang == "en" else "/zh"
        link = '<a href="%s/map/#room-%s">%s</a>' % (prefix, room, "%s on the map" % en if lang == "en" else "地图上的" + zh)
        sub = (proof_sub + " " if sid == "formal-proof" else "") + link
        body = []
        for slug, row in topics.CARDS.items():
            if row[0] != sid:
                continue
            card = FIND.sub("", cards[slug])
            body.append("    " + card.replace('<a class="source"', find_line(lang, slug) + '<a class="source"', 1))
        sections.append('<section class="block" id="%s"><div class="wrap">\n  <h2>%s <small>%s</small></h2><p class="sub">%s</p>\n'
                        '  <div class="gallery-grid">\n%s\n  </div>\n</div></section>' % (sid, main, other, sub, "\n".join(body)))
    toc = '<p class="topics">%s</p>' % " · ".join(
        '<a href="#%s">%s</a>' % (sid, en if lang == "en" else zh) for sid, (_, en, zh) in topics.TOPICS.items())
    doc = re.sub(r'\s*<p class="topics">.*?</p>', "", doc, flags=re.S)
    doc = doc.replace('<div class="cta">', toc + '\n  <div class="cta">', 1)
    out, n = re.subn(r'<section class="block".*</div></section>\n', lambda _: "\n".join(sections) + "\n", doc, flags=re.S)
    if n != 1:
        raise SystemExit("arrange_gallery: sections not found")
    return out


for lang, name in (("en", "gallery/index.html"), ("zh", "zh/gallery/index.html")):
    path = ROOT / name
    path.write_text(arrange(lang, path.read_text(encoding="utf-8")), encoding="utf-8")
    print("arranged", name)
