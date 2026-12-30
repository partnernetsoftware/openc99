#!/usr/bin/env python3
"""Reject legacy shell invocations in published HTML."""
import argparse
from html import unescape
from pathlib import Path
import re
import sys

LEGACY = re.compile(r"\bsh\s+(?:\./)?cx\.com(?![\w.-])")
HOME_PAGES = {"index.html", "zh/index.html"}
INSTALL_LINE = '<span class="p">$ </span>sh cx.com --install'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", nargs="?", type=Path,
                        default=Path(__file__).resolve().parents[1])
    root = parser.parse_args().root
    failed = False
    for page in sorted(root.rglob("*.html")):
        relative = page.relative_to(root)
        if relative.parts[0] in {".git", ".cx-pkgs", ".cx-src"}:
            continue
        install_allowed = relative.as_posix() in HOME_PAGES
        for number, line in enumerate(page.read_text(encoding="utf-8").splitlines(), 1):
            if install_allowed and line.strip() == INSTALL_LINE:
                install_allowed = False
            elif LEGACY.search(unescape(line)):
                print(f"{relative}:{number}: {line}", file=sys.stderr)
                failed = True
    return int(failed)


if __name__ == "__main__":
    sys.exit(main())
