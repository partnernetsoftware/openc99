# openc99.com

Source of the static website https://openc99.com, the home of [cx](https://github.com/partnernetsoftware/cx).

- Static HTML and CSS only: no npm/node, no static site generator, no external CDN, no web fonts, no analytics.
- `index.html` and `zh/index.html` are generated from the design artifact named in `tools/artifact-source.json`. Change the design there, then run `python3 tools/sync_from_artifact.py <saved artifact index.html> --version <artifact version>` from the repository root and commit the result. Do not edit the two pages by hand: the next sync overwrites them. The script uses the Python standard library only and refuses output with external fonts, CDNs or missing Chinese text.
- Published by GitHub Pages from the root of `main`; `CNAME` sets the custom domain.
- Every fact on the site must be traceable to the cx README or its GitHub Releases. No performance claims, superlatives or unreleased features.
- Pages generated later by cx tools (for example a package index) are committed here directly.

openc99™ is a trademark of Partnernet Software Pty Ltd (https://partnernetsoftware.com).

## License

Dual-licensed under [MIT](LICENSE-MIT) or [Apache-2.0](LICENSE-APACHE), at your option.
