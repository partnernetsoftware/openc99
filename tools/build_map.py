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
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))  # also works under python3 -I
import topics

SITE = "https://openc99.com"
REPO = "partnernetsoftware/cx"
SOURCES = re.compile(r"^https://(github\.com/partnernetsoftware/(cx|cx-pkgs|openc99)(/|$)|openc99\.com/)")
# A second net under the allow list: words that must never reach the site.
DENY = re.compile(
    r"unisacc|moltbaby|company-dev-hub|nomad|cxlink|cxsb|cxrb|cxmail|acctbook|cl" "aude|anthropic|cmsg_|channel_private|"
    r"\bcc\b|\bM4\b|\bTH\b|\bpp\b|\b(?:\d{1,3}\.){3}\d{1,3}\b|老板|客户(?!端)|审计|漏洞|账单|费用|"
    r"\bowner\b|\bclient'?s\b|\baudit|vulnerab|billing|[\w.+-]+@[\w-]+\.\w+", re.I)
STATES = ("done", "doing", "planned")
# Keys of the private map that would say more than the public text: the page uses these ids.
IDS = {"cxsshd": "sshd", "tape-default": "tape-ir", "cxsh-win": "cxsh", "longterm": "project"}
L = {
    "en": dict(lang="en", path="/map/", title="openc99 · project map", h1="Project map",
               desc="Modules, status and dependencies of cx and cx-pkgs.",
               done="Done", doing="Now", planned="Next", releases="Releases", needs="Needs:", about="About this room", changed="Last change", released="Released", older="Earlier releases", source="Source", latest="Latest releases",
               all="All releases", release="Latest release %s (%s)", separator=" · ", hint_tail=". Select a card to trace its dependencies."),
    "zh": dict(lang="zh", path="/zh/map/", title="openc99 · 项目地图", h1="项目地图",
               desc="cx 与 cx-pkgs 的模块、状态和依赖关系。",
               done="完成", doing="现在", planned="下一步", releases="版本", needs="依赖：", about="这个房间", changed="最近改动", released="发布于", older="更早的版本", source="来源", latest="最近发布",
               all="全部版本", release="最新版本 %s（%s）", separator="· ", hint_tail="。点选卡片查看上下游依赖。"),
}

# Shown on a card in the accent colour, under its text.
NOTICE = {"cxemu": dict(
    en="For our own internal development and research only, as a parallel alternative to GitHub's CI runners. Not a mature product; not recommended for use by others in products or commercially.",
    zh="仅供内部开发研究，作为我们自己替代 GitHub CI 运行机的并行方案；不是成熟产品，不建议外部用户用于产品化或商业化。")}
# Cards kept next to each other: whole machines first, then the user-program category and its parts.
ORDER = ["cxemu", "cxsimu", "cx-darwin", "cx-win32"]  # keys keep the old name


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


def source(src, where):
    if not SOURCES.match(src) or DENY.search(src):
        fail(where + ": source is not on a public site of this project")
    return src


def fact(f, where):
    """A sourced sentence: {zh, en, src}."""
    for lang in ("en", "zh"):
        if not f.get(lang) or DENY.search(f[lang]):
            fail(where + ": missing or refused public text")
    return dict(en=f["en"], zh=f["zh"], src=source(f.get("src", ""), where))


def load(tree, released):
    rooms = []
    for theme in tree["root"]["ch"]:
        if "pub" not in theme:
            continue
        key, items = theme["key"], []
        planned = [it for it in tree.get("timeline", {}).get("plan", [])
                   if "pub" in it and it["pub"].get("room") == key]
        for it in list(theme.get("ch", [])) + planned:
            if "pub" not in it:
                continue
            p, where = it["pub"], "item " + it["key"]
            if p.get("st") not in STATES:
                fail(where + ": bad st")
            source(p.get("src", ""), where)
            names = re.findall(r"v\d+\.\d+\.\d+", p["en"].get("t", ""))
            if p["st"] != "done" and any(n in released for n in names):
                continue  # announced as coming, now released: the release list shows it
            items.append(dict(key=IDS.get(it["key"], it["key"]), st=p["st"], src=p["src"], needs=[IDS.get(k, k) for k in p.get("needs", [])],
                              next=fact(p["next"], where + " next") if "next" in p else None,
                              en=text(it, "en", where), zh=text(it, "zh", where)))
        items.sort(key=lambda i: ORDER.index(i["key"]) if i["key"] in ORDER else len(ORDER))
        if items:
            where = "theme " + key
            rooms.append(dict(key=IDS.get(key, key), items=items, facts=[fact(f, where) for f in theme["pub"].get("facts", [])], en=text(theme, "en", where), zh=text(theme, "zh", where)))
    if not rooms:
        fail("nothing is marked public")
    # the gallery uses the same topic order; rooms without a gallery section come last
    order = [room for room, _, _ in topics.TOPICS.values()]
    rooms.sort(key=lambda r: order.index(r["key"]) if r["key"] in order else len(order))
    keys = {i["key"] for r in rooms for i in r["items"]}
    for r in rooms:
        for i in r["items"]:
            missing = [k for k in i["needs"] if k not in keys]
            if missing:
                fail("item %s: needs %s, which is not public" % (i["key"], ", ".join(missing)))
    return rooms


# The map inherits the home page's style, header and footer and adds its own layout.
MAP_CSS = """.wrap{max-width:1920px;padding-inline:clamp(16px,3vw,64px)}
.mh{padding:16px 0 4px}.mh h1{font-size:clamp(28px,4vw,38px);font-weight:600;line-height:1.15}
.mh p{margin:4px 0 0;color:var(--muted);max-width:70ch}
.mh .hint{margin:2px 0 6px;max-width:75ch;font-size:14px}
.pal{position:relative;isolation:isolate;padding-bottom:40px}
.ln{position:absolute;left:0;top:0;width:100%;height:100%;pointer-events:none;z-index:1}
.ln path{fill:none;stroke:var(--accent);stroke-width:2.2;stroke-linecap:round;opacity:.68}
@media (max-width:899px){.ln path:not(.hot){stroke-width:1.4;opacity:.4}}
.pal.sel .ln path:not(.hot){opacity:.14}
.ln path.hot{stroke-width:3.2;opacity:1}
.thead{display:none}
.rm{border:1px solid var(--line);border-radius:8px;background:var(--surface);margin-bottom:16px;scroll-margin-top:8px}
.rh,.facts-about{position:relative;z-index:2;background:var(--surface);border-radius:inherit}
.rh{display:flex;gap:12px;align-items:center;padding:14px 16px;border-bottom:1px solid var(--line)}
.rh i{font:500 13px var(--display);font-style:normal;border:1px solid var(--line);border-radius:6px;padding:4px 8px;color:var(--muted)}
.rh h2{font-size:18px;font-weight:600}.rh p{margin:0;max-width:70ch;font-size:13px;color:var(--muted)}
.facts-about{padding:8px 16px;border-bottom:1px solid var(--line);font-size:14px}
summary{cursor:pointer;font:500 12px var(--display);color:var(--muted)}
.facts-about ul{margin:8px 0;max-width:70ch;padding-left:18px}
.slot{display:grid;grid-template-columns:64px minmax(0,1fr);gap:8px;padding:8px 12px;border-top:1px dashed var(--line)}
.slot:first-child{border-top:0}.slot.empty{display:none}
.slot h3{grid-row:1/span 40;font-size:11px;color:var(--muted);margin:14px 0 0}
.slot>.nd,.slot>details{grid-column:2}
.slot h3,.slot summary{position:relative;z-index:2;background:var(--surface)}
.slot summary{width:fit-content}
.nd{position:relative;z-index:2;min-width:0;overflow-wrap:anywhere;border:1px solid var(--line);border-left:3px solid var(--c);border-radius:6px;background:var(--surface);padding:8px 10px;margin:4px 0;--c:var(--ok);scroll-margin-top:40px}
.nd.doing{--c:#a15c00}.nd.planned{--c:var(--muted);border-style:dashed}
@media (prefers-color-scheme:dark){.nd.doing{--c:#e3a44a}}
.nd[id]{cursor:pointer}
.nd b{display:block;font:600 13px var(--display);overflow-wrap:anywhere}
.nd span{display:block;font-size:13px;color:var(--muted);line-height:1.45}
.nd i.alt{display:block;font-style:normal;font-size:12px;color:var(--muted)}
.nd em{display:block;font-size:12px;font-style:normal;color:var(--muted)}.nd em a{margin-right:8px}
.nd strong{display:block;margin:6px 0;padding:6px 8px;border:1px solid #a15c00;border-radius:4px;font-size:12px;font-weight:600;line-height:1.45}
.nd small{display:block;font:400 11px var(--display);color:var(--muted)}
.pal.sel .nd:not(.hot):not(:target)>*{opacity:.3}.pal.sel .nd.hot,.nd:target{box-shadow:0 0 0 2px var(--accent)}
nav a[aria-current=page]{color:var(--ink)}
@media (min-width:900px){
.thead,.slots{display:grid;grid-template-columns:repeat(3,minmax(0,1fr))}
.thead{position:sticky;top:0;z-index:3;background:var(--bg);padding:8px 0;font:500 12px var(--display);color:var(--muted)}.thead span{padding:0 14px}
.slot,.slot:first-child,.slot.empty{display:block;border-top:0;border-left:1px dashed var(--line)}.slot:first-child{border-left:0}
.slot h3{display:none}
}
@media (min-width:1320px){
.slot,.slot:first-child,.slot.empty{display:grid;grid-template-columns:repeat(auto-fill,minmax(190px,1fr));gap:8px 24px;align-items:start;align-content:start}
.slot>.nd,.slot>details{grid-column:auto}
.slot>details{grid-column:1/-1}
}"""
# Without script every dependency is still a written link; the script only adds lines.
SCRIPT = """(function(){
var pal=document.querySelector(".pal"),svg=pal.querySelector("svg.ln"),sel=null;
var edges=[];pal.querySelectorAll(".nd[data-needs]").forEach(function(n){n.dataset.needs.split(" ").forEach(function(k){if(k)edges.push([k,n.id])})});
function draw(){
  var o=pal.getBoundingClientRect(),h="";
  edges.forEach(function(x){
    var A=document.getElementById(x[0]),B=document.getElementById(x[1]);if(!A||!B)return;
    var hot=sel&&sel[x[0]]&&sel[x[1]],r=A.getBoundingClientRect(),q=B.getBoundingClientRect();
    if(!hot&&A.closest(".rm")!==B.closest(".rm"))return;
    var y1=r.top+r.height/2-o.top,y2=q.top+q.height/2-o.top,d;
    if(r.left>=q.right+4){
      var swap=r;r=q;q=swap;var y=y1;y1=y2;y2=y;
    }
    if(q.left>=r.right+4){var x1=r.right-o.left,x2=q.left-o.left,m=(x1+x2)/2;d="M"+x1+" "+y1+"C"+m+" "+y1+" "+m+" "+y2+" "+x2+" "+y2}
    else{var a=r.right-o.left,b=q.right-o.left,c=Math.min(o.width,Math.max(a,b)+14);d="M"+a+" "+y1+"C"+c+" "+y1+" "+c+" "+y2+" "+b+" "+y2}
    h+='<path class="'+(hot?"hot":"")+'" d="'+d+'"/>';
  });
  svg.innerHTML=h;
}
function select(k){
  sel=null;
  if(k){sel={};sel[k]=1;
    [0,1].forEach(function(dir){(function go(k){edges.forEach(function(e){if(e[dir]===k&&!sel[e[1-dir]]){sel[e[1-dir]]=1;go(e[1-dir])}})})(k)})}
  pal.classList.toggle("sel",!!sel);
  pal.querySelectorAll(".nd").forEach(function(n){n.classList.toggle("hot",!!(sel&&sel[n.id]))});
  draw();
}
pal.addEventListener("click",function(ev){
  if(ev.target.closest("a,summary"))return;
  var n=ev.target.closest(".nd[id]");select(n&&!n.classList.contains("hot")?n.id:null);
});
pal.addEventListener("toggle",draw,true);
window.addEventListener("resize",draw);
if(window.ResizeObserver)new ResizeObserver(draw).observe(pal);else draw();
})();"""


def part(doc, pattern, what):
    m = re.search(pattern, doc, re.S)
    if not m:
        fail("%s not found in the home page" % what)
    return m.group(0)


def changed(src):
    """Date of the last public commit under a repository link, or None."""
    m = re.match(r"https://github\.com/(partnernetsoftware/[\w-]+)/(?:blob|tree)/main/(.+)", src)
    if not m:
        return None
    out = json.loads(subprocess.check_output(["gh", "api", "repos/%s/commits?per_page=1&path=%s" % m.groups()]))
    return out[0]["commit"]["committer"]["date"][:10] if out else None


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
    gallery_href = "/gallery/" if lang == "en" else "/zh/gallery/"
    gallery_text = "Gallery" if lang == "en" else "展厅"
    if 'href="%s"' % gallery_href not in header:
        marker = '<span><a href="%s"' % t["path"]
        gallery = '<span><a href="%s">%s</a></span>' % (gallery_href, gallery_text)
        header = header.replace(marker, gallery + "\n    " + marker, 1)
    gallery_href = "/gallery/" if lang == "en" else "/zh/gallery/"
    gallery_doc = (pathlib.Path(__file__).resolve().parent.parent / gallery_href.strip("/") / "index.html").read_text(encoding="utf-8")
    gallery_name = {m[1]: html.unescape(m[2]) for m in re.finditer(
        r'<article class="card[^"]*" id="([a-z0-9-]+)">.*?<h3><a class="card-link" href="[^"]*">(.*?)</a>', gallery_doc, re.S)}
    names = {i["key"]: i[lang][0] for r in rooms for i in r["items"]}
    link = lambda src: '<a class="src" href="%s">%s</a>' % (e(src), t["source"])

    def node(i, date):
        needs = "".join('<a href="#%s">%s</a>' % (e(k), e(names[k])) for k in i["needs"])
        other = i["zh" if lang == "en" else "en"][0]
        words = '<i class="alt" lang="%s">%s</i>' % ("zh" if lang == "en" else "en", e(other)) if other != i[lang][0] else ""
        cards = "".join('<a href="%s#%s">%s</a>' % (gallery_href, e(s), e(gallery_name[s])) for s in topics.gallery_of(i["key"]))
        shown = '<em>%s %s</em>' % ("Gallery:" if lang == "en" else "展厅：", cards) if cards else ""
        return ('<div class="nd %s" id="%s" data-needs="%s"><b>%s</b>%s<span>%s</span>%s%s%s<small>%s%s</small></div>'
                % (i["st"], e(i["key"]), e(" ".join(i["needs"])), e(i[lang][0]), words, e(i[lang][1]),
                   '<strong>%s</strong>' % e(NOTICE[i["key"]][lang]) if i["key"] in NOTICE else "",
                   '<em>%s %s</em>' % (t["needs"], needs) if needs else "", shown, e(date), link(i["src"])))

    body = []
    for n, r in enumerate(rooms):
        cells = {"done": [], "doing": [], "planned": []}
        if r["key"] == "compiler":
            rows = ['<div class="nd done"><b><a href="https://github.com/%s/releases/tag/%s">cx %s</a></b><small>%s %s</small></div>'
                    % (REPO, v, v, t["released"], d) for v, d in rel]
            cells["done"] += rows[:3] + ['<details><summary>%s</summary>%s</details>' % (t["older"], "".join(rows[3:]))]
        for i in r["items"]:
            date = ""
            if i["st"] == "done" and i.get("changed"):
                date = "%s %s · " % (t["changed"], i["changed"])
            cells[i["st"]].append(node(i, date))
            if i["next"]:
                cells["planned"].append('<div class="nd planned"><b>%s</b><span>%s</span><small>%s</small></div>'
                                        % (e(i[lang][0]), e(i["next"][lang]), link(i["next"]["src"])))
        facts = "".join('<li>%s %s</li>' % (e(f[lang]), link(f["src"])) for f in r["facts"])
        slots = "".join('<div class="slot %s%s"><h3>%s</h3>%s</div>' % (s, "" if cells[s] else " empty", t[s], "".join(cells[s]))
                        for s in STATES)
        extra = ""
        for sid, (room, en, zh) in topics.TOPICS.items():
            if room == r["key"]:
                label = "%s in the gallery" % en if lang == "en" else "展厅里的" + zh
                extra = '<div class="facts-about"><a href="%s#%s">%s</a></div>' % (gallery_href, sid, label)
        body.append('<section class="rm" id="room-%s"><div class="rh"><i>%02d</i><div><h2>%s</h2><p>%s</p></div></div>\n'
                    '<details class="facts-about"><summary>%s</summary><ul>%s</ul></details>\n%s<div class="slots">%s</div></section>'
                    % (e(r["key"]), n + 1, e(r[lang][0]), e(r[lang][1]), t["about"], facts, extra, slots))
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
<link rel="stylesheet" href="/assets/linkfx.css">
<script src="/assets/linkfx.js" defer></script>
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
<p>%(desc)s</p>
<p class="hint">%(newest)s%(separator)s<a href="https://github.com/%(repo)s/releases">%(all)s</a>%(hint_tail)s</p>
</div></div>
<div class="wrap">
<div class="pal"><div class="thead"><span>%(done)s</span><span>%(doing)s</span><span>%(planned)s</span></div>
<svg class="ln" aria-hidden="true"></svg>
%(body)s
</div></div>
<script>
%(script)s
</script>
</main>
%(footer)s
</body>
</html>
""" % dict(t, site=SITE, icon=icon, style=style, mapcss=MAP_CSS, header=header, footer=footer,
           script=SCRIPT, repo=REPO, body="\n".join(body), newest=e(t["release"] % rel[0]))


def main(argv):
    if len(argv) < 2:
        fail("usage: build_map.py TREE.json [--releases releases.json]")
    root = pathlib.Path(__file__).resolve().parent.parent
    tree = json.loads(pathlib.Path(argv[1]).read_text(encoding="utf-8"))
    rel = releases(argv[argv.index("--releases") + 1] if "--releases" in argv else None)
    rooms = load(tree, {v for v, _ in rel})
    for r in rooms:
        for i in r["items"]:
            if i["st"] == "done":
                i["changed"] = changed(i["src"])
    out = {name: page(lang, rooms, rel, (root / home).read_text(encoding="utf-8"))
           for lang, name, home in (("en", "map/index.html", "index.html"), ("zh", "zh/map/index.html", "zh/index.html"))}
    for name, doc in out.items():
        (root / name).parent.mkdir(parents=True, exist_ok=True)
        (root / name).write_text(doc, encoding="utf-8")
        print("wrote", name)
    # the generators do not write share tags; add them to the pages just written
    import subprocess
    subprocess.run([sys.executable, str(root / "tools" / "share_tags.py")], check=True)
    subprocess.run([sys.executable, str(root / "tools" / "site_chrome.py")], check=True)
    print("%d rooms, %d cards, newest release %s" % (len(rooms), sum(len(r["items"]) for r in rooms), rel[0][0]))


if __name__ == "__main__":
    main(sys.argv)
