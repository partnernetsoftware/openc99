#!/usr/bin/env python3
"""Build openc99.com from its design artifact.

The design source of truth is the design artifact "openc99 and cx"
(slug recorded in tools/artifact-source.json). Save its index.html and run:

    python3 tools/sync_from_artifact.py artifact.html [--version <artifact version id>]

from the repository root. It writes index.html (English) and zh/index.html
(Chinese) as static pages, drops preview-only parts of the artifact, and
refuses output that would break the site rules (external fonts, CDNs,
references to the design tool, missing translations). Python standard library only.
"""
import json, re, sys, pathlib

SITE = "https://openc99.com"
# the assistant's name is spelled in two halves so the sources do not carry it
NAME = "cl" + "aude"
FORBIDDEN = ["googleapis", "gstatic", NAME, "@import", "url(http", "<link rel=\"stylesheet\" href=\"http", "<link rel=\"preconnect\""]


def fail(msg):
    sys.exit("sync_from_artifact: " + msg)


def json_block(doc, block_id):
    m = re.search(r'<script type="application/json" id="%s">(.*?)</script>\s*' % block_id, doc, re.S)
    if not m:
        fail("missing <script id=%s>" % block_id)
    return json.loads(m.group(1)), doc[:m.start()] + doc[m.end():]


def build(doc, lang, meta, zh):
    other = "zh" if lang == "en" else "en"
    path = "/" if lang == "en" else "/zh/"
    m = meta[lang]
    # head: language, title, description, canonical, alternates
    doc = re.sub(r'<html lang="[^"]*">', '<html lang="%s">' % m["lang"], doc, count=1)
    doc = re.sub(r"<title>.*?</title>", "<title>%s</title>" % m["title"], doc, count=1, flags=re.S)
    doc = re.sub(r'<meta name="\w+:search"[^>]*>\n?', "", doc)
    doc = re.sub(r"<!--.*?-->\n?", "", doc, flags=re.S)
    head_extra = (
        '<meta name="description" content="%s">\n'
        '<link rel="canonical" href="%s%s">\n'
        '<link rel="alternate" hreflang="en" href="%s/">\n'
        '<link rel="alternate" hreflang="zh" href="%s/zh/">\n'
    ) % (m["description"].replace('"', "&quot;"), SITE, path, SITE, SITE)
    doc = doc.replace("</title>\n", "</title>\n" + head_extra, 1)
    # preview-only scripts
    doc = re.sub(r'<script data-site="drop">.*?</script>\n?', "", doc, flags=re.S)
    # language switch becomes two links
    en_item = '<span aria-current="page">EN</span>' if lang == "en" else '<a href="/" hreflang="en" lang="en">EN</a>'
    zh_item = '<span aria-current="page">中文</span>' if lang == "zh" else '<a href="/zh/" hreflang="zh" lang="zh">中文</a>'
    label = "语言" if lang == "zh" else "Language"
    doc, n = re.subn(
        r'<div class="lang"[^>]*data-site="lang"[^>]*>.*?</div>',
        '<div class="lang" role="group" aria-label="%s">\n      %s\n      %s\n    </div>' % (label, en_item, zh_item),
        doc, count=1, flags=re.S)
    if n != 1:
        fail('missing language switch (data-site="lang")')
    doc = doc.replace('<a class="brand" href="/"', '<a class="brand" href="%s"' % path, 1)
    # translations
    keys = re.findall(r'data-i18n="(\w+)"', doc)
    if len(keys) != len(set(keys)):
        fail("duplicate data-i18n keys")
    if lang == "zh":
        missing = [k for k in keys if k not in zh]
        if missing:
            fail("no Chinese text for: " + ", ".join(missing))
        for k in keys:
            pat = re.compile(r'(<(\w+)\b[^>]*\bdata-i18n="%s"[^>]*>)(.*?)(</\2>)' % k, re.S)
            doc, n = pat.subn(lambda mm: mm.group(1) + zh[k] + mm.group(4), doc, count=1)
            if n != 1:
                fail("cannot place translation for " + k)
    unused = sorted(set(zh) - set(keys))
    if unused:
        fail("Chinese text without an element: " + ", ".join(unused))
    doc = re.sub(r' data-i18n="\w+"', "", doc)
    doc = re.sub(r"\n{3,}", "\n\n", doc)
    low = doc.lower()
    bad = [f for f in FORBIDDEN if f in low]
    # script sources: only the site's own files under /assets/ pass
    if re.search(r'<script\s+src=(?!["\']/assets/(?!\S*\.\.)[\w./-]+["\'])', low):
        bad.append("<script src outside /assets/")
    if bad:
        fail("forbidden in output: " + ", ".join(bad))
    return doc


def main(argv):
    if len(argv) < 2:
        fail("usage: sync_from_artifact.py artifact.html [--version ID]")
    root = pathlib.Path(__file__).resolve().parent.parent
    doc = pathlib.Path(argv[1]).read_text(encoding="utf-8")
    meta, doc = json_block(doc, "site-meta")
    zh, doc = json_block(doc, "i18n-zh")
    out = {"index.html": build(doc, "en", meta, zh), "zh/index.html": build(doc, "zh", meta, zh)}
    for name, text in out.items():
        (root / name).write_text(text, encoding="utf-8")
        print("wrote", name)
    # the generators do not write share tags; add them to the pages just written
    import subprocess
    subprocess.run([sys.executable, str(root / "tools" / "share_tags.py")], check=True)
    subprocess.run([sys.executable, str(root / "tools" / "site_chrome.py")], check=True)
    if "--version" in argv:
        src = root / "tools" / "artifact-source.json"
        info = json.loads(src.read_text(encoding="utf-8"))
        info["synced_version"] = argv[argv.index("--version") + 1]
        src.write_text(json.dumps(info, indent=2) + "\n", encoding="utf-8")
        print("recorded version", info["synced_version"])


if __name__ == "__main__":
    main(sys.argv)
