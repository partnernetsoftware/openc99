#!/usr/bin/env python3
"""Build /map/ and /zh/map/ from the public marks of the project map.

    python3 tools/build_map.py TREE.json [--releases releases.json]

TREE.json is the private project map; it is never committed here. Allow list:
only `key` and `pub` of its entries are read, so an entry without `pub` cannot
appear. Releases come from GitHub (partnernetsoftware/cx). The script refuses to
write anything if a public text or source breaks the checks below.
Python standard library only.
"""
import html, json, pathlib, re, subprocess, sys

SITE = "https://openc99.com"
REPO = "partnernetsoftware/cx"
SOURCES = re.compile(r"^https://(github\.com/partnernetsoftware/(cx|cx-pkgs|openc99)(/|$)|openc99\.com/)")
# A second net under the allow list: words that must never reach the site.
DENY = re.compile(
    r"unisacc|moltbaby|company-dev-hub|nomad|cxlink|cxsb|cxrb|cxmail|acctbook|claude|anthropic|cmsg_|channel_private|"
    r"\bcc\b|\bM4\b|\bTH\b|\bpp\b|\b(?:\d{1,3}\.){3}\d{1,3}\b|老板|客户(?!端)|审计|漏洞|账单|费用|"
    r"\bowner\b|\bclient'?s\b|\baudit|vulnerab|billing|[\w.+-]+@[\w-]+\.\w+", re.I)
STATES = ("done", "doing", "planned")
L = {
    "en": dict(lang="en", path="/map/", title="openc99 · project map", h1="Project map",
               desc="What cx and cx-pkgs have released, what is being worked on, and where each part lives.",
               lead="What has shipped and what is being worked on in cx and cx-pkgs. Every card links to its public source.",
               done="Done", doing="In progress", planned="Planned", releases="Releases", latest="Latest releases",
               all="All releases", updated="Latest release: ", foot="."),
    "zh": dict(lang="zh", path="/zh/map/", title="openc99 · 项目地图", h1="项目地图",
               desc="cx 和 cx-pkgs 已发布了什么、正在做什么、各部分在哪里。",
               lead="cx 和 cx-pkgs 已经交付的和正在做的工作。每张卡片都链接到它的公开来源。",
               done="完成", doing="进行中", planned="计划", releases="版本", latest="最近发布",
               all="全部版本", updated="最新版本：", foot="。"),
}


def fail(msg):
    sys.exit("build_map: " + msg)


def text(entry, lang, where):
    v = entry["pub"].get(lang)
    if not isinstance(v, dict) or not v.get("t"):
        fail("%s: no %s title" % (where, lang))
    t, note = v["t"], v.get("note", "")
    for s in (t, note):
        m = DENY.search(s)
        if m:
            fail("%s: refused word %r in public text" % (where, m.group(0)))
    return t, note


def releases(path):
    if path:
        raw = json.loads(pathlib.Path(path).read_text(encoding="utf-8"))
    else:
        raw = json.loads(subprocess.check_output(["gh", "api", "repos/%s/releases?per_page=8" % REPO]))
    out = []
    for r in raw:
        if not r["draft"] and not r["prerelease"] and re.fullmatch(r"v\d+\.\d+\.\d+", r["tag_name"]):
            out.append((r["tag_name"], r["published_at"][:10]))
    if not out:
        fail("no releases")
    return out[:8]


def load(tree, released):
    rooms = []
    for theme in tree["root"]["ch"]:
        if "pub" not in theme:
            continue
        key, items = theme["key"], []
        for it in theme.get("ch", []):
            if "pub" not in it:
                continue
            p, where = it["pub"], "item " + it["key"]
            if p.get("st") not in STATES:
                fail(where + ": bad st")
            if not SOURCES.match(p.get("src", "")) or DENY.search(p["src"]):
                fail(where + ": source is not on a public site of this project")
            names = re.findall(r"v\d+\.\d+\.\d+", p["en"].get("t", ""))
            if p["st"] != "done" and any(n in released for n in names):
                continue  # announced as coming, now released: the release list shows it
            items.append(dict(st=p["st"], src=p["src"], en=text(it, "en", where), zh=text(it, "zh", where)))
        if items:
            where = "theme " + key
            rooms.append(dict(key=key, items=items, en=text(theme, "en", where), zh=text(theme, "zh", where)))
    if not rooms:
        fail("nothing is marked public")
    return rooms


# The map has no look of its own: style, header and footer are taken from the home
# page of the same language, so a change of the site's design carries over on the
# next build. Only the grid below is added, in the site's variables.
MAP_CSS = """.mh{padding:44px 0 8px}.mh h1{font-size:clamp(28px,4vw,38px);font-weight:600}.mh p{color:var(--muted);max-width:60ch}
.rel{display:flex;flex-wrap:wrap;gap:12px;margin-bottom:14px}
.rel a{font:500 13px var(--display);border:1px solid var(--line);border-radius:6px;background:var(--surface);padding:8px 12px;text-decoration:none;color:var(--ink)}
.rel small{display:block;font-weight:400;color:var(--muted)}
.lane+.lane{margin-top:22px}.lane h3{margin:0 0 10px}
.facts a.fact{display:block;color:var(--ink);text-decoration:none}
a.fact:hover{border-color:var(--accent)}a.fact b{display:block;font:600 14px var(--display);margin-bottom:6px;overflow-wrap:anywhere}
a.fact span{font-size:14px;color:var(--muted)}
nav a[aria-current=page]{color:var(--ink)}"""


def part(doc, pattern, what):
    m = re.search(pattern, doc, re.S)
    if not m:
        fail("%s not found in the home page" % what)
    return m.group(0)


def page(lang, rooms, rel, home_doc):
    t, e = L[lang], html.escape
    home = "/" if lang == "en" else "/zh/"
    icon = part(home_doc, r'<link rel="icon"[^>]*>', "icon")
    style = part(home_doc, r"<style>.*?</style>", "style")
    header = part(home_doc, r'<header class="top">.*?</header>', "header")
    footer = part(home_doc, r"<footer>.*?</footer>", "footer")
    # the home page's own section links have to lead back to it
    header = header.replace('href="#', 'href="%s#' % home)
    header = header.replace('<a href="%s">' % t["path"], '<a href="%s" aria-current="page">' % t["path"])
    switch = ('<span aria-current="page">EN</span>\n      <a href="/zh/map/" hreflang="zh" lang="zh">中文</a>' if lang == "en"
              else '<a href="/map/" hreflang="en" lang="en">EN</a>\n      <span aria-current="page">中文</span>')
    header, n = re.subn(r'(<div class="lang"[^>]*>).*?(</div>)', lambda m: m.group(1) + "\n      " + switch + "\n    " + m.group(2), header, flags=re.S)
    if n != 1:
        fail("language switch not found in the home page")
    pill = {"done": "ok", "doing": "wip", "planned": "plan"}
    body = []
    for r in rooms:
        out = ['<section class="block" id="%s"><div class="wrap">\n<h2>%s</h2>\n<p class="sub">%s</p>' % (e(r["key"]), e(r[lang][0]), e(r[lang][1]))]
        for s in STATES:
            cards = "".join('<a class="fact" href="%s"><b>%s</b><span>%s</span></a>' % (e(i["src"]), e(i[lang][0]), e(i[lang][1]))
                            for i in r["items"] if i["st"] == s)
            if cards:
                out.append('<div class="lane"><h3><span class="st %s">%s</span></h3><div class="facts">%s</div></div>' % (pill[s], t[s], cards))
        out.append("</div></section>")
        body.append("\n".join(out))
    strip = "".join('<a href="https://github.com/%s/releases/tag/%s">%s<small>%s</small></a>' % (REPO, v, v, d) for v, d in rel)
    return """<!DOCTYPE html>
<html lang="%(lang)s">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>%(title)s</title>
<meta name="description" content="%(desc)s">
<link rel="canonical" href="%(site)s%(path)s">
<link rel="alternate" hreflang="en" href="%(site)s/map/">
<link rel="alternate" hreflang="zh" href="%(site)s/zh/map/">
%(icon)s
%(style)s
<style>
%(mapcss)s
</style>
</head>
<body>
%(header)s
<main>
<div class="mh"><div class="wrap">
<h1>%(h1)s</h1>
<p>%(lead)s</p>
</div></div>
<section class="block"><div class="wrap">
<h2>%(latest)s</h2>
<p class="sub">%(updated)s%(newest)s%(foot)s</p>
<div class="rel">%(strip)s</div>
<a href="https://github.com/%(repo)s/releases">%(all)s</a>
</div></section>
%(body)s
</main>
%(footer)s
</body>
</html>
""" % dict(t, site=SITE, icon=icon, style=style, mapcss=MAP_CSS, header=header, footer=footer,
           strip=strip, repo=REPO, body="\n".join(body), newest="%s (%s)" % rel[0])


def main(argv):
    if len(argv) < 2:
        fail("usage: build_map.py TREE.json [--releases releases.json]")
    root = pathlib.Path(__file__).resolve().parent.parent
    tree = json.loads(pathlib.Path(argv[1]).read_text(encoding="utf-8"))
    rel = releases(argv[argv.index("--releases") + 1] if "--releases" in argv else None)
    rooms = load(tree, {v for v, _ in rel})
    out = {name: page(lang, rooms, rel, (root / home).read_text(encoding="utf-8"))
           for lang, name, home in (("en", "map/index.html", "index.html"), ("zh", "zh/map/index.html", "zh/index.html"))}
    for name, doc in out.items():
        (root / name).parent.mkdir(parents=True, exist_ok=True)
        (root / name).write_text(doc, encoding="utf-8")
        print("wrote", name)
    print("%d rooms, %d cards, newest release %s" % (len(rooms), sum(len(r["items"]) for r in rooms), rel[0][0]))


if __name__ == "__main__":
    main(sys.argv)
