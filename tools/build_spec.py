#!/usr/bin/env python3
"""Build /spec/ and /zh/spec/ from the cx repository's language specification.

    python3 tools/build_spec.py SPEC.md --version v0.5.X --commit SHA

SPEC.md is spec/cx-language-spec.md of that release; nothing is written by hand
here. There is no reviewed Chinese translation, so the Chinese page shows the
English text and says so. Handles only the Markdown the file uses: headings,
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


def page(lang, body, version, commit):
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
    note = ("生成自 cx %s 的 %s（提交 <code>%s</code>）。" if zh else "Generated from %s at commit <code>%s</code>, cx %s.")
    note = note % ((version, source, commit[:12]) if zh else (source, commit[:12], version))
    if zh:
        note += "目前没有经过审阅的中文译本，下面是英文原文。"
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
<link rel="icon" type="image/svg+xml" href="/favicon.svg">
<link rel="stylesheet" href="/assets/linkfx.css">
<script src="/assets/linkfx.js" defer></script>
</head>
<body class="pkg">
%s
<main class="wrap docs-pkg"><article>
<h1>%s %s</h1>
<p>%s</p>
<div lang="en">
%s
</div>
</article></main>
%s
</body>
</html>
""" % ("zh-CN" if zh else "en", title, h1 + " " + version, path, header, h1, version, note, body, footer)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("spec")
    ap.add_argument("--version", required=True)
    ap.add_argument("--commit", required=True)
    a = ap.parse_args()
    if not re.fullmatch(r"v\d+\.\d+\.\d+", a.version) or not re.fullmatch(r"[0-9a-f]{7,40}", a.commit):
        sys.exit("build_spec: bad --version or --commit")
    body = render(pathlib.Path(a.spec).read_text(encoding="utf-8"), a.commit)
    for lang, name in (("en", "spec/index.html"), ("zh", "zh/spec/index.html")):
        (ROOT / name).parent.mkdir(parents=True, exist_ok=True)
        (ROOT / name).write_text(page(lang, body, a.version, a.commit), encoding="utf-8")
        print("wrote", name)
    for tool in ("share_tags.py", "site_chrome.py"):
        subprocess.run([sys.executable, str(ROOT / "tools" / tool)], check=True)


if __name__ == "__main__":
    main()
