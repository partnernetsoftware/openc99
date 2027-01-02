#!/usr/bin/env python3
"""Check that /map/ and /gallery/ agree, in both languages.

    python3 tools/check_site.py [--cx-pkgs DIR]

With a cx-pkgs checkout it also fails when a public application or package has
no card. Run it after the generators. Python standard library only.
"""
import pathlib, re, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))  # also works under python3 -I
import topics

ROOT = pathlib.Path(__file__).resolve().parents[1]
CARD = re.compile(r'<article class="card[^"]*" id="([a-z0-9-]+)">(.*?)</article>', re.S)
bad = []


def read(name):
    return (ROOT / name).read_text(encoding="utf-8")


for prefix in ("", "zh/"):
    gallery, site_map = read(prefix + "gallery/index.html"), read(prefix + "map/index.html")
    cards = dict(CARD.findall(gallery))
    for slug in sorted(set(cards) ^ set(topics.CARDS)):
        bad.append("%sgallery: %s is in only one of the page and tools/topics.py" % (prefix, slug))
    nodes = set(re.findall(r'<div class="nd [^"]*" id="([^"]+)"', site_map))
    rooms = re.findall(r'<section class="rm" id="room-([^"]+)"', site_map)
    order = [room for room, _, _ in topics.TOPICS.values()]
    if [r for r in rooms if r in order] != order:
        bad.append("%smap: topic order is %s" % (prefix, ", ".join(rooms)))
    sections = re.findall(r'<section class="block" id="([^"]+)"', gallery)
    if sections != list(topics.TOPICS):
        bad.append("%sgallery: topic order is %s" % (prefix, ", ".join(sections)))
    for sid, body in re.findall(r'<section class="block" id="([^"]+)">(.*?)</section>', gallery, re.S):
        for slug, _ in CARD.findall(body):
            row = topics.CARDS.get(slug)
            if not row:
                continue
            _, node, en, zh = row
            room = topics.TOPICS[sid][0]
            if row[0] != sid:
                bad.append("%sgallery: %s is in %s" % (prefix, slug, sid))
            if node not in nodes:
                bad.append("%smap: no card %s (for %s)" % (prefix, node, slug))
            else:
                block = re.search(r'id="room-%s">.*?</section>' % room, site_map, re.S)
                if not block or 'id="%s"' % node not in block[0]:
                    bad.append("%smap: %s is not in the room of gallery card %s" % (prefix, node, slug))
                if '#%s">' % slug not in site_map:
                    bad.append("%smap: no link to gallery card %s" % (prefix, slug))
            card = cards[slug]
            if 'map/#%s"' % node not in card:
                bad.append("%sgallery: %s has no map link" % (prefix, slug))
            if en not in card or zh not in card:
                bad.append("%sgallery: %s lacks search words in one language" % (prefix, slug))
for slug in sorted({s for s in topics.PKGS.values()} - set(topics.CARDS)):
    bad.append("topics.PKGS names a missing card: " + slug)

if "--cx-pkgs" in sys.argv:
    pkgs_root = pathlib.Path(sys.argv[sys.argv.index("--cx-pkgs") + 1])
    for d in sorted((pkgs_root / "apps").iterdir()):
        if d.is_dir() and d.name not in topics.CARDS:
            bad.append("public application without a card: " + d.name)
    for d in sorted((pkgs_root / "pkgs").iterdir()):
        if d.is_dir() and d.name not in topics.PKGS:
            bad.append("package group without a card: " + d.name)

if bad:
    sys.exit("check_site:\n  " + "\n  ".join(bad))
print("check_site: %d gallery cards agree with the map in both languages" % len(topics.CARDS))
