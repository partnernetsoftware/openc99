#!/usr/bin/env python3
"""Build /spec/ and /zh/spec/ from the cx repository's language specification.

    python3 tools/build_spec.py SPEC.md --commit SHA --released v0.5.X [--branch v0.5.Y]

SPEC.md is spec/cx-language-spec.md of the cx commit SHA, and the clauses are
never written by hand here. --released is the public release the import forms
were tried with; --branch names the unreleased branch the commit is on, if any.
The English page is the file as it is. The Chinese page adds the short guide
below (ZH_GUIDE) and shows the same English clauses, which are authoritative;
look at the guide again whenever CX-M changes.
Handles only the Markdown the file uses: headings,
paragraphs, lists, tables, fenced code, inline code and links.
Python standard library only.
"""
import argparse, html, pathlib, posixpath, re, subprocess, sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
BLOB = "https://github.com/partnernetsoftware/cx/blob/"


def inline(text, commit):
    def link(m):
        url = m[2]
        if not re.match(r"(https?:|#)", url):
            url = BLOB + commit + "/" + posixpath.normpath(posixpath.join("spec", url))
        return '<a href="%s">%s</a>' % (url, m[1])

    out = []
    for i, part in enumerate(re.split(r"(`[^`]*`)", text)):
        if i % 2:
            out.append("<code>%s</code>" % html.escape(part[1:-1]))
            continue
        part = html.escape(part, quote=False)
        part = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", link, part)
        out.append(re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", part))
    return "".join(out)


def render(md, commit):
    lines, out, i = md.split("\n"), [], 0
    while i < len(lines):
        line = lines[i]
        if line.startswith("```"):
            j = i + 1
            while j < len(lines) and not lines[j].startswith("```"):
                j += 1
            out.append('<pre class="code"><code>%s</code></pre>' % html.escape("\n".join(lines[i + 1:j])))
            i = j + 1
        elif line.startswith("#"):
            n = len(line) - len(line.lstrip("#"))
            text = line[n:].strip()
            clause = re.match(r"CX-[A-Z]+(-\d+)?", text)
            anchor = ' id="%s"' % clause[0].lower() if clause else ""
            if n > 1:  # the page has its own h1
                out.append("<h%d%s>%s</h%d>" % (n, anchor, inline(text, commit), n))
            i += 1
        elif line.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].startswith("|"):
                cells = [c.strip().replace("\\|", "|") for c in re.split(r"(?<!\\)\|", lines[i].strip().strip("|"))]
                rows.append(cells)
                i += 1
            head, body = rows[0], rows[2:]
            row = lambda cells, tag: "<tr>%s</tr>" % "".join("<%s>%s</%s>" % (tag, inline(c, commit), tag) for c in cells)
            out.append('<div class="table-scroll"><table><thead>%s</thead><tbody>%s</tbody></table></div>'
                       % (row(head, "th"), "".join(row(r, "td") for r in body)))
        elif re.match(r"(- |\d+\. )", line):
            tag = "ul" if line.startswith("- ") else "ol"
            items = []
            while i < len(lines) and re.match(r"(- |\d+\. |  \S)", lines[i]):
                if lines[i].startswith("  "):
                    items[-1] += " " + lines[i].strip()
                else:
                    items.append(re.sub(r"^(- |\d+\. )", "", lines[i]))
                i += 1
            out.append("<%s>%s</%s>" % (tag, "".join("<li>%s</li>" % inline(t, commit) for t in items), tag))
        elif line.strip():
            para = []
            while i < len(lines) and lines[i].strip() and not re.match(r"(#|```|\||- |\d+\. )", lines[i]):
                para.append(lines[i])
                i += 1
            out.append("<p>%s</p>" % inline(" ".join(para), commit))
        else:
            i += 1
    return "\n".join(out)


ZH_GUIDE = """<h2 id="zh-guide">中文说明</h2>
<p>这份规范分三章：<a href="#cx-l">CX-L</a> 语言与执行，<a href="#cx-m">CX-M</a> 模块、接口与根，<a href="#cx-s">CX-S</a> 安全与接口约定。下面只介绍模块部分的要点，条文以英文为准。</p>
<h3>导入的四种写法</h3>
<div class="table-scroll"><table><thead><tr><th>写法</th><th>使用处</th><th>带进来的名字</th></tr></thead><tbody>
<tr><td><code>use mem.heap as heap</code></td><td><code>heap::mm_zalloc(8)</code></td><td>模块的全部公开名字，只能写在 <code>heap::</code> 后面</td></tr>
<tr><td><code>use mem.heap::mm_zalloc</code></td><td><code>mm_zalloc(8)</code></td><td>只有这一个名字</td></tr>
<tr><td><code>use mem.heap::mm_zalloc as heap_new</code></td><td><code>heap_new(8)</code></td><td>这一个名字，换个叫法</td></tr>
<tr><td><code>use mem.heap</code></td><td><code>mm_zalloc(8)</code></td><td>全部公开名字，使用处看不出来自哪个模块</td></tr>
</tbody></table></div>
<p>每行前面写 <code>#pragma cx</code>。新代码和示例用前三种。一行只取一个名字；花括号或方括号里的列表、<code>PREFIX.*</code>、<code>MODULE::*</code> 和 <code>heap.mm_zalloc</code> 都会被拒绝。详见 <a href="#cx-m-1">CX-M-1</a>。</p>
<h3>模块怎么找到</h3>
<p>依次查找：使用它的单元旁边的模块；工作区 <code>cx.toml</code> 的模块表；包（<code>cx.lock</code> 锁定的和 <code>cxroot.tsv</code> 映射的 cx-pkgs 模块，两者同一层）；标准库 <code>std</code>。上一层没有才查下一层；同一层有两个不同的文件则拒绝。详见 <a href="#cx-m-2">CX-M-2</a>。</p>
"""


# From the release notes of v0.5.166; drop it once the specification itself says this.
NOTES = "https://github.com/partnernetsoftware/cx/releases/tag/v0.5.166"
BY_HAND_CODE = """#pragma cx use mid        /* mid uses the module base, which exports pub */
int pub(int x);           /* refused */
int main(void) { return pub(1) + mid(2); }"""
BY_HAND_ERR = 'cx: CXM-declared-by-hand: h.cx:2: pub is defined somewhere else; take it from a module with "#pragma cx use"'
BY_HAND = {
    "en": ("Declarations by hand", "Since v0.5.166 a <code>.cx</code> file that declares by hand a function of a module, without a <code>use</code> of that module, is refused. This also holds when the module comes in only through another one.",
           "Write <code>#pragma cx use base</code> in place of the declaration. A file that has the <code>use</code> and repeats the declaration is still accepted, and so is a declaration of a function that is in no module. Source: <a href=\"%s\">v0.5.166 release notes</a>." % NOTES),
    "zh": ("手写声明", "从 v0.5.166 起，<code>.cx</code> 文件手写声明某个模块的函数而没有 <code>use</code> 那个模块，会被拒绝；模块只是经由另一个模块带进来时也一样。",
           "改法：用 <code>#pragma cx use base</code> 代替声明。已经写了 <code>use</code> 又重复声明的文件照常接受；声明不属于任何模块的函数也照常接受。来源：<a href=\"%s\">v0.5.166 发布说明</a>。" % NOTES),
}


def by_hand(lang):
    head, rule, fix = BY_HAND[lang]
    return '<h2 id="declared-by-hand">%s</h2>\n<p>%s</p>\n<pre class="code"><code>%s</code></pre>\n<pre class="code"><code>%s</code></pre>\n<p>%s</p>\n' % (
        head, rule, html.escape(BY_HAND_CODE), html.escape(BY_HAND_ERR), fix)


def page(lang, body, released, branch, commit):
    zh = lang == "zh"
    path = "/zh/spec/" if zh else "/spec/"
    docs = (ROOT / ("zh/docs/index.html" if zh else "docs/index.html")).read_text(encoding="utf-8")
    part = lambda pattern: re.search(pattern, docs, re.S)[0]
    header = part(r'<header class="top">.*?</header>').replace(' aria-current="page">API', ">API")
    header = header.replace('href="/zh/docs/" hreflang', 'href="/zh/spec/" hreflang').replace('href="/docs/" hreflang', 'href="/spec/" hreflang')
    footer = part(r"<footer>.*?</footer>")
    title = "cx 方言规范 · openc99" if zh else "cx dialect specification · openc99"
    h1 = "cx 方言规范" if zh else "cx dialect specification"
    source = '<a href="%s%s/spec/cx-language-spec.md"><code>spec/cx-language-spec.md</code></a>' % (BLOB, commit)
    if zh:
        note = "本页由 cx 仓库提交 <code>%s</code> 的 %s 生成。" % (commit[:12], source)
        if branch:
            note += "该提交在尚未发布的 %s 分支上；最新发布版是 %s。" % (branch, released)
        note += ("四种导入写法已用发布版 %s 实跑过；其余条款没有逐条对照该版本检查。"
                 "目前没有经过审阅的中文译本，中文只有下面的简要说明，条文以英文为准。") % released
    else:
        note = "Generated from %s at cx commit <code>%s</code>." % (source, commit[:12])
        if branch:
            note += " That commit is on the %s branch, which is not released; the latest release is %s." % (branch, released)
        note += (" The four import forms have been run with the released %s; the other clauses have not been"
                 " checked against it one by one.") % released
    guide = (ZH_GUIDE if zh else "") + by_hand(lang)
    return """<!doctype html>
<html lang="%s">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>%s</title>
<meta name="description" content="%s">
<link rel="canonical" href="https://openc99.com%s">
<link rel="alternate" hreflang="en" href="https://openc99.com/spec/">
<link rel="alternate" hreflang="zh" href="https://openc99.com/zh/spec/">
<link rel="stylesheet" href="/docs/docs.css">
<style>.table-scroll table{min-width:38em}.table-scroll td,.table-scroll th{vertical-align:top}</style>
<link rel="icon" type="image/svg+xml" href="/favicon.svg">
<link rel="stylesheet" href="/assets/linkfx.css">
<script src="/assets/linkfx.js" defer></script>
</head>
<body class="pkg">
%s
<main class="wrap docs-pkg"><article>
<h1>%s</h1>
<p>%s</p>
%s<div lang="en">
%s
</div>
</article></main>
%s
</body>
</html>
""" % ("zh-CN" if zh else "en", title, h1, path, header, h1, note, guide, body, footer)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("spec")
    ap.add_argument("--released", required=True)
    ap.add_argument("--branch")
    ap.add_argument("--commit", required=True)
    a = ap.parse_args()
    if not all(re.fullmatch(r"v\d+\.\d+\.\d+", v) for v in (a.released, a.branch or a.released)) or not re.fullmatch(r"[0-9a-f]{7,40}", a.commit):
        sys.exit("build_spec: bad --released, --branch or --commit")
    body = render(pathlib.Path(a.spec).read_text(encoding="utf-8"), a.commit)
    for lang, name in (("en", "spec/index.html"), ("zh", "zh/spec/index.html")):
        (ROOT / name).parent.mkdir(parents=True, exist_ok=True)
        (ROOT / name).write_text(page(lang, body, a.released, a.branch, a.commit), encoding="utf-8")
        print("wrote", name)
    for tool in ("share_tags.py", "site_chrome.py"):
        subprocess.run([sys.executable, str(ROOT / "tools" / tool)], check=True)


if __name__ == "__main__":
    main()
