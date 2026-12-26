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
ROOMS = {"compiler": "⚒️", "concurrency": "⚙️", "runtime": "📚", "apps": "🧩", "platform": "🖥️", "longterm": "🔭"}
STATES = ("done", "doing", "planned")
L = {
    "en": dict(lang="en", path="/map/", title="openc99 · project map", h1="Project map",
               desc="What cx and cx-pkgs have released, what is being worked on, and where each part lives.",
               lead="What has shipped and what is being worked on in cx and cx-pkgs. Every card links to its public source.",
               done="Done", doing="In progress", planned="Planned", releases="Releases", latest="Latest releases",
               all="All releases", updated="Latest release: ", foot=".",
               home="Home", map="Map", label="Language", source="Source"),
    "zh": dict(lang="zh", path="/zh/map/", title="openc99 · 项目地图", h1="项目地图",
               desc="cx 和 cx-pkgs 已发布了什么、正在做什么、各部分在哪里。",
               lead="cx 和 cx-pkgs 已经交付的和正在做的工作。每张卡片都链接到它的公开来源。",
               done="完成", doing="进行中", planned="计划", releases="版本", latest="最近发布",
               all="全部版本", updated="最新版本：", foot="。",
               home="首页", map="地图", label="语言", source="来源"),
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


CSS = """:root{--bg:#f4f6f5;--surface:#fff;--ink:#14201c;--muted:#56645f;--line:#d5ddd9;--accent:#1f4fd8;--done:#2a9d62;--doing:#1f6feb;--planned:#7a8494;--mono:ui-monospace,"SF Mono",Menlo,Consolas,monospace;color-scheme:light}
@media (prefers-color-scheme:dark){:root{--bg:#0d1311;--surface:#141c19;--ink:#e6efea;--muted:#9aaba4;--line:#26332e;--accent:#7ea2ff;--done:#5fd08a;--doing:#5aa2ff;--planned:#8d98a8;color-scheme:dark}}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.5 system-ui,-apple-system,"Segoe UI",Roboto,"PingFang SC","Microsoft YaHei",sans-serif}
a{color:var(--accent)}a:focus-visible{outline:2px solid var(--accent);outline-offset:2px}
.wrap{max-width:920px;margin:0 auto;padding:0 16px}
header{border-bottom:1px solid var(--line)}
header .wrap{display:flex;justify-content:space-between;align-items:center;gap:12px;padding-top:14px;padding-bottom:14px;flex-wrap:wrap}
.brand{display:flex;align-items:center;gap:8px;font:700 18px var(--mono);color:var(--ink);text-decoration:none}
.brand svg{width:26px;height:26px}.brand sup{font-size:9px;font-weight:400}
nav{display:flex;gap:16px;align-items:center;font-size:14px}nav>a{color:var(--muted);text-decoration:none}
.lang{display:flex;border:1px solid var(--line);border-radius:6px;overflow:hidden}
.lang a,.lang span{font:500 12px var(--mono);color:var(--muted);padding:5px 10px;text-decoration:none}
.lang span{background:var(--ink);color:var(--bg)}
h1{font:600 30px/1.2 var(--mono);margin:28px 0 8px}
.lead,.foot{color:var(--muted)}
.rel{display:flex;gap:8px;overflow-x:auto;padding:2px 0 8px}
.rel a{flex:none;border:1px solid var(--line);border-top:4px solid var(--done);border-radius:8px;background:var(--surface);padding:6px 10px;text-decoration:none;color:var(--ink);font:600 13px var(--mono)}
.rel small{display:block;font-weight:400;color:var(--muted)}
h2{font-size:14px;margin:22px 0 8px}
.room{border:2px solid var(--c);border-radius:14px;background:var(--surface);margin:14px 0;overflow:hidden}
.rh{display:flex;gap:10px;align-items:center;padding:10px 12px;border-bottom:1px solid var(--c);background:color-mix(in srgb,var(--c) 14%,var(--surface))}
.rh .ic{font-size:24px}.rh h2{margin:0;font-size:16px}.rh p{margin:0;font-size:12.5px;color:var(--muted)}
.cols{display:grid;grid-template-columns:repeat(var(--n),minmax(0,1fr))}
.col{padding:8px 10px;border-left:1px dashed var(--line)}.col:first-child{border-left:0}
.col h3{margin:2px 0 6px;font-size:12px;color:var(--muted)}
.card{display:block;border:1px solid var(--line);border-left:5px solid var(--s);border-radius:7px;padding:6px 9px;margin:6px 0;color:var(--ink);text-decoration:none;overflow-wrap:anywhere}
.card b{display:block;font-size:13.5px}.card span{display:block;font-size:12.5px;color:var(--muted)}
@media (max-width:640px){.cols{grid-template-columns:1fr}.col{border-left:0;border-top:1px dashed var(--line)}.col:first-child{border-top:0}.col:empty{display:none}}
footer{border-top:1px solid var(--line);margin-top:28px;padding:20px 0 40px;color:var(--muted);font-size:13px}"""
COLORS = ["#e4572e", "#1f6feb", "#7c4dcc", "#0a8f7f", "#d4358a", "#b8860b"]


def page(lang, rooms, rel, brand, icon):
    t, e = L[lang], html.escape
    other = "zh" if lang == "en" else "en"
    home = "/" if lang == "en" else "/zh/"
    switch = ('<span aria-current="page">EN</span><a href="/zh/map/" hreflang="zh" lang="zh">中文</a>' if lang == "en"
              else '<a href="/map/" hreflang="en" lang="en">EN</a><span aria-current="page">中文</span>')
    cols = [s for s in STATES if any(i["st"] == s for r in rooms for i in r["items"])]
    body = []
    for n, r in enumerate(rooms):
        out = ['<section class="room" style="--c:%s"><div class="rh"><span class="ic" aria-hidden="true">%s</span><div><h2>%s</h2><p>%s</p></div></div><div class="cols" style="--n:%d">'
               % (COLORS[n % len(COLORS)], ROOMS.get(r["key"], "🚪"), e(r[lang][0]), e(r[lang][1]), len(cols))]
        for s in cols:
            cards = "".join('<a class="card" style="--s:var(--%s)" href="%s"><b>%s</b><span>%s</span></a>'
                            % (s, e(i["src"]), e(i[lang][0]), e(i[lang][1])) for i in r["items"] if i["st"] == s)
            out.append('<div class="col">%s</div>' % ("<h3>%s</h3>%s" % (t[s], cards) if cards else ""))
        out.append("</div></section>")
        body.append("".join(out))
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
<style>
%(css)s
</style>
</head>
<body>
<header><div class="wrap">%(brand)s
<nav><a href="%(home)s">%(homet)s</a><div class="lang" role="group" aria-label="%(label)s">%(switch)s</div></nav>
</div></header>
<main class="wrap">
<h1>%(h1)s</h1>
<p class="lead">%(lead)s</p>
<h2>%(latest)s</h2>
<div class="rel">%(strip)s</div>
<p><a href="https://github.com/%(repo)s/releases">%(all)s</a></p>
%(body)s
<p class="foot">%(updated)s%(newest)s%(foot)s</p>
</main>
<footer><div class="wrap">openc99™ · <a href="https://partnernetsoftware.com">Partnernet Software Pty Ltd</a></div></footer>
</body>
</html>
""" % dict(t, site=SITE, css=CSS, brand=brand.replace('href="/"', 'href="%s"' % home), icon=icon, home=home, homet=t["home"],
           switch=switch, strip=strip, repo=REPO, body="\n".join(body), newest="%s (%s)" % rel[0])


def main(argv):
    if len(argv) < 2:
        fail("usage: build_map.py TREE.json [--releases releases.json]")
    root = pathlib.Path(__file__).resolve().parent.parent
    tree = json.loads(pathlib.Path(argv[1]).read_text(encoding="utf-8"))
    rel = releases(argv[argv.index("--releases") + 1] if "--releases" in argv else None)
    rooms = load(tree, {v for v, _ in rel})
    home = (root / "index.html").read_text(encoding="utf-8")
    brand = re.search(r'<a class="brand".*?</a>', home, re.S)
    icon = re.search(r'<link rel="icon"[^>]*>', home)
    if not brand or not icon:
        fail("brand or icon not found in index.html")
    out = {p: page(lang, rooms, rel, brand.group(0).replace(" <small>/ cx</small>", ""), icon.group(0))
           for lang, p in (("en", "map/index.html"), ("zh", "zh/map/index.html"))}
    for name, doc in out.items():
        (root / name).parent.mkdir(parents=True, exist_ok=True)
        (root / name).write_text(doc, encoding="utf-8")
        print("wrote", name)
    print("%d rooms, %d cards, newest release %s" % (len(rooms), sum(len(r["items"]) for r in rooms), rel[0][0]))


if __name__ == "__main__":
    main(sys.argv)
