# Gallery share pages

Each of the 55 gallery cards has a permanent URL in English and Chinese. For example, `/gallery/lean-check/` and `/zh/gallery/lean-check/` serve the localized card, its own title and description, and a link back to the card's original gallery anchor. Each language uses one shared gallery preview image across its card pages. Both use the same square logo image.

Gallery titles and Share links point to the permanent pages. A touch device with Web Share support opens the native share sheet. The clipboard path copies the permanent HTTPS URL and displays a localized confirmation for two seconds. The Share link also opens the card when scripts are disabled. Opening a legacy hash URL keeps the browser's anchor scroll and updates the title and three Open Graph fields in the browser. Crawlers receive card-specific metadata directly at the permanent URLs.

## Files

- `gallery/index.html` and `zh/gallery/index.html` are the source for the card content and retain all card IDs.
- `gallery/<id>/index.html` and `zh/gallery/<id>/index.html` are the 110 generated card pages.
- `gallery/share.js` handles sharing, clipboard feedback and hash metadata. `gallery/gallery.css` styles the title links, Share control and card pages.
- `tools/build_gallery_pages.py` generates the pages, gallery links and head snippets. `.github/workflows/docs-sync.yml` runs its check mode alongside the existing command check.
- `assets/share-gallery-en.png`, `assets/share-gallery-zh.png`, `assets/share-home-en.png` and `assets/share-home-zh.png` are opaque 1200×630 preview cards. `assets/share-square.png` is an opaque 500×500 preview. `apple-touch-icon.png` is 180×180. All six use the mark cropped from `brand/openc99-logo-mark.png` with ImageMagick.
- `HOME-HEAD.txt` contains the two head blocks for the home page design. The generated home pages were left untouched.

## Checks

Run `python3 tools/build_gallery_pages.py` after editing either gallery index. Run `python3 tools/build_gallery_pages.py --check` to compare the rendered files byte for byte, check matching English and Chinese card IDs, and read PNG dimensions from their headers. The expected metadata includes the absolute production URLs, with the Apple touch icon using the requested root-relative path.

Both checks passed, including a generation run with no diff and `python3 tools/check_cx_commands.py`. I temporarily renamed the English lean-check Open Graph title property, removed the Chinese lean-check page, and changed the square PNG header to 499×500. Each mutation failed independently. I restored the originals and reran the checks.

I inspected the screenshots and printed the static lean-check head directly from the generated file. Headless Chrome verified the two legacy anchors, metadata updates and reset, the clipboard URL and localized two-second message with a stubbed clipboard, the phone payload with a stubbed Web Share API, and navigation through the Share link with JavaScript disabled. WeChat, Twitter/X, the operating system share sheet and the system clipboard were outside the local test.

## Local screenshots

The files are in the job's `out/` directory. The mobile gallery is scrolled to show its Share control.

| Page | 390 light | 390 dark | 1440 light | 1440 dark |
| --- | --- | --- | --- | --- |
| Gallery | [PNG](../out/share-gallery-390-light.png) | [PNG](../out/share-gallery-390-dark.png) | [PNG](../out/share-gallery-1440-light.png) | [PNG](../out/share-gallery-1440-dark.png) |
| lean-check | [PNG](../out/share-lean-check-390-light.png) | [PNG](../out/share-lean-check-390-dark.png) | [PNG](../out/share-lean-check-1440-light.png) | [PNG](../out/share-lean-check-1440-dark.png) |

The [raw lean-check head](../out/share-lean-check-head.txt), [browser check log](../out/share-browser-check.txt) and [negative check log](../out/share-negative-check.txt) are in the same directory.

## Home page head text

Use the corresponding block in each design-generated home page, replacing its existing canonical and language alternate lines.

```html
<!-- / head: replace existing canonical and hreflang lines with this block. -->
<link rel="canonical" href="https://openc99.com/">
<link rel="alternate" hreflang="en" href="https://openc99.com/">
<link rel="alternate" hreflang="zh-CN" href="https://openc99.com/zh/">
<link rel="alternate" hreflang="x-default" href="https://openc99.com/">
<meta property="og:type" content="website">
<meta property="og:site_name" content="openc99">
<meta property="og:locale" content="en_US">
<meta property="og:title" content="openc99 · cx, a single-file C99 compiler">
<meta property="og:description" content="cx is a single-file C99 compiler that runs your program by default. It writes native executables for six targets and builds itself.">
<meta property="og:url" content="https://openc99.com/">
<meta property="og:image" content="https://openc99.com/assets/share-home-en.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="openc99">
<meta property="og:image" content="https://openc99.com/assets/share-square.png">
<meta property="og:image:width" content="500">
<meta property="og:image:height" content="500">
<meta property="og:image:alt" content="openc99">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="openc99 · cx, a single-file C99 compiler">
<meta name="twitter:description" content="cx is a single-file C99 compiler that runs your program by default. It writes native executables for six targets and builds itself.">
<meta name="twitter:image" content="https://openc99.com/assets/share-home-en.png">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">

<!-- /zh/ head: replace existing canonical and hreflang lines with this block. -->
<link rel="canonical" href="https://openc99.com/zh/">
<link rel="alternate" hreflang="en" href="https://openc99.com/">
<link rel="alternate" hreflang="zh-CN" href="https://openc99.com/zh/">
<link rel="alternate" hreflang="x-default" href="https://openc99.com/">
<meta property="og:type" content="website">
<meta property="og:site_name" content="openc99">
<meta property="og:locale" content="zh_CN">
<meta property="og:title" content="openc99 · cx，单文件 C99 编译器">
<meta property="og:description" content="cx 是单文件 C99 编译器，默认直接运行你的程序，可为六个目标写出原生可执行文件，并能编译自身。">
<meta property="og:url" content="https://openc99.com/zh/">
<meta property="og:image" content="https://openc99.com/assets/share-home-zh.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="openc99">
<meta property="og:image" content="https://openc99.com/assets/share-square.png">
<meta property="og:image:width" content="500">
<meta property="og:image:height" content="500">
<meta property="og:image:alt" content="openc99">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="openc99 · cx，单文件 C99 编译器">
<meta name="twitter:description" content="cx 是单文件 C99 编译器，默认直接运行你的程序，可为六个目标写出原生可执行文件，并能编译自身。">
<meta name="twitter:image" content="https://openc99.com/assets/share-home-zh.png">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
```
