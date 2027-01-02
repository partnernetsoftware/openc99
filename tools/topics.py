"""One topic order for /map/ and /gallery/, and the pairing of their cards.

Used by arrange_gallery.py, build_map.py and check_site.py. A new gallery card
needs a row in CARDS; a new application or package needs a card.
"""

# gallery section id: (map room key, en title, zh title); the order is the order of both pages
TOPICS = {
    "topic-compiler": ("compiler", "Compiler", "编译器"),
    "formal-proof": ("proof", "Formal proof", "形式化证明"),
    "topic-concurrency": ("concurrency", "Concurrency", "并发"),
    "topic-libraries": ("runtime", "Libraries", "运行库"),
    "topic-apps": ("apps", "Applications", "应用"),
    "topic-platforms": ("platform", "Platforms", "平台"),
}

# slug: (section, map card id, search words en, search words zh)
CARDS = {}


def _c(section, slug, node, en, zh):
    CARDS[slug] = (section, node, en, zh)


for args in (
    ("topic-compiler", "cx-compiler", "cx-com", "compiler, C99, cx.com", "编译器"),
    ("topic-compiler", "tape-ir", "tape-ir", "Tape, intermediate representation, backend", "中间表示、后端"),
    ("topic-compiler", "cpu-instruction-units", "insn-units", "CPU instructions, SIMD", "指令单元、指令集"),
    ("topic-compiler", "machine-code-libs", "asm-tools", "machine code, encode, decode", "机器码、编码、解码"),
    ("topic-compiler", "cxas", "asm-tools", "assembler", "汇编器"),
    ("topic-compiler", "cxdis", "asm-tools", "disassembler", "反汇编"),
    ("topic-compiler", "memory-safety-checks", "memory-safety", "memory safety, bounds check", "内存安全、越界检查"),
    ("topic-compiler", "adt-frontend", "frontends", "sum types, pattern match, front end", "代数数据类型、模式匹配、前端"),
    ("formal-proof", "proof-cfront", "pf-l1", "formal proof, program verification", "形式化证明、程序验证"),
    ("formal-proof", "lean-check", "pf-lean", "formal proof, mathematics, Lean 4", "形式化证明、数学"),
    ("formal-proof", "lean-kernel", "pf-lean", "formal proof, mathematics, Lean 4", "形式化证明、数学"),
    ("topic-concurrency", "async-multiprocess", "aio", "async, event loop, processes", "异步、事件循环、多进程"),
    ("topic-concurrency", "thread-support", "threads", "threads", "线程、多线程"),
    ("topic-libraries", "http-tls-websocket", "net-http", "HTTP, TLS, WebSocket, HTTPS", "网络、网页服务"),
    ("topic-libraries", "net-protocols", "pub-netlib", "sockets, STUN, URL, HTTP/2 frames", "网络协议、地址解析"),
    ("topic-libraries", "cryptography", "pub-crypto", "cryptography, hash, Noise, certificates", "加密、哈希、证书"),
    ("topic-libraries", "private-network", "privnet", "VPN, private network, tunnel", "私有网络、隧道、组网"),
    ("topic-platforms", "libp2p-ipfs", "libp2p", "libp2p, IPFS, peer to peer", "点对点、分布式文件"),
    ("topic-libraries", "ssh-server", "sshd", "SSH, SFTP, remote login", "远程登录、文件传输"),
    ("topic-libraries", "durable-kv", "kv-store", "key-value store, crash safe", "键值库、断电安全"),
    ("topic-libraries", "sqlite-compat", "sqlite-amalg", "SQLite, database", "数据库"),
    ("topic-libraries", "json-jq", "pub-textfiles", "JSON, jq", "数据格式、过滤器"),
    ("topic-libraries", "pattern-file-discovery", "pub-textfiles", "regex, gitignore, glob, search", "正则表达式、查找文件"),
    ("topic-libraries", "cli-text", "pub-textfiles", "command line, arguments, TOML, TSV, logging", "命令行参数、日志、配置文件"),
    ("topic-libraries", "system-libs", "pub-system", "system calls, paths, files, D-Bus, Windows API", "系统接口、路径、文件"),
    ("topic-libraries", "std-library", "pub-system", "standard library, std, libc", "标准库"),
    ("topic-libraries", "project-tools", "pub-system", "testing, package manifest, tar, mail", "测试、包清单、归档、邮件"),
    ("topic-apps", "cxbox", "cxbox", "coreutils, command line tools", "基础命令、命令行工具"),
    ("topic-apps", "cxsh", "cxsh", "shell, bash, POSIX sh", "命令解释器、脚本"),
    ("topic-apps", "cxbuild", "posix-tools", "make, build", "构建、Makefile"),
    ("topic-apps", "cxawk", "posix-tools", "awk, text processing", "文本处理"),
    ("topic-apps", "cxsed", "posix-tools", "sed, stream editor", "文本编辑"),
    ("topic-apps", "cxgrep", "posix-tools", "grep, search", "搜索文本"),
    ("topic-apps", "cxfind", "posix-tools", "find files", "查找文件"),
    ("topic-apps", "cxsort", "posix-tools", "sort", "排序"),
    ("topic-apps", "cxdiff", "posix-tools", "diff, compare", "比较差异"),
    ("topic-apps", "cxpax", "posix-tools", "tar, pax, archive", "归档、打包"),
    ("topic-apps", "cxserve", "cxserve", "web server, static files", "网页服务器、静态文件"),
    ("topic-libraries", "px", "px-proxy", "proxy, port forwarding, SOCKS", "代理、端口转发"),
    ("topic-libraries", "cxkv", "kv-store", "key-value command line", "键值库、命令行"),
    ("topic-apps", "cxvault", "cxvault", "file encryption, age", "文件加密"),
    ("topic-apps", "cxbun", "cxbun", "Bun, JavaScript tools", "JavaScript 工具"),
    ("topic-apps", "cx-img", "cx-img", "container image, OCI, Docker", "容器镜像"),
    ("topic-apps", "wasm2cx", "pub-langtools", "WebAssembly, wasm", "网页汇编、转换"),
    ("topic-apps", "ujs", "pub-langtools", "UJS, language, WebAssembly", "编程语言"),
    ("topic-apps", "progfuzz", "pub-testing", "fuzzer, random test", "随机测试"),
    ("topic-apps", "toolfuzz", "pub-testing", "fuzzer, random test", "随机测试"),
    ("topic-apps", "shape-acct", "pub-testing", "test program, bookkeeping", "测试程序、记账"),
    ("topic-apps", "shape-trade", "pub-testing", "test program, market data", "测试程序、行情"),
    ("topic-apps", "cxq-runner", "pub-ci", "CI runner, GitHub Actions", "持续集成、运行机"),
    ("topic-apps", "cxq-check", "pub-ci", "CI, Windows check", "持续集成、Windows 检查"),
    ("topic-platforms", "cxemu", "cxemu", "emulator, virtual machine, emulation", "模拟器、虚拟机、模拟"),
    ("topic-platforms", "cx-windows", "cx-win32", "cxsimu, Windows programs, cx-windows, simulation", "仿真、运行 Windows 程序"),
    ("topic-platforms", "cx-darwin", "cx-darwin", "cxsimu, macOS programs, simulation", "仿真、运行 macOS 程序"),
    ("topic-platforms", "cx-linux", "cxsimu", "cxsimu, Linux programs, arm64, simulation", "仿真、运行 Linux 程序"),
    ("topic-platforms", "cx-ctr", "cx-ctr", "container, OCI, Linux", "容器"),
    ("topic-platforms", "desktop-windows", "gui", "GUI, desktop, window", "图形界面、桌面窗口"),
    ("topic-platforms", "rfb-vnc", "pub-screen", "VNC, remote screen", "远程画面"),
    ("topic-platforms", "terminal-core", "pub-screen", "terminal emulator", "终端"),
    ("topic-platforms", "fonts-image-codecs", "pub-screen", "font, PNG, JPEG, image", "字体、图片"),
    ("topic-platforms", "gpu-compute", "gpu", "GPU, Metal, Vulkan, CUDA", "显卡计算"),
    ("topic-platforms", "npu-runtime", "npu", "NPU, neural network, Core ML", "神经网络、推理"),
):
    _c(*args)

# every group in cx-pkgs pkgs/ and the cards that cover it
PKGS = dict(
    archive="project-tools", argx="cli-text", asm="machine-code-libs", bits="cli-text", cli="cli-text",
    col="cli-text", cpu="cpu-instruction-units", crypto="cryptography", ctr="cx-ctr", dbus="system-libs",
    durable="durable-kv", fmt="cli-text", font="fonts-image-codecs", fsx="system-libs", fsxplus="pattern-file-discovery",
    glob="pattern-file-discovery", gpu="gpu-compute", gui="desktop-windows", http="http-tls-websocket",
    ignore="pattern-file-discovery", ipc="async-multiprocess", jpeg="fonts-image-codecs", json="json-jq",
    kv="durable-kv", lang="adt-frontend", lean="lean-kernel", log="cli-text", mail="project-tools",
    net="net-protocols", noise="cryptography", npu="npu-runtime", os="system-libs", p2p="libp2p-ipfs",
    path="system-libs", pki="cryptography", pm="project-tools", png="fonts-image-codecs", posixns="system-libs",
    proc="async-multiprocess", proof="proof-cfront", proxy="px", regex="pattern-file-discovery", rfb="rfb-vnc",
    scan="machine-code-libs", sec="cryptography", sqlite="sqlite-compat", sshd="ssh-server", stream="cli-text",
    stun="net-protocols", sysx="system-libs", testx="project-tools", textx="cli-text", toml="cli-text",
    tsvx="cli-text", url="net-protocols", vm="cxemu", vt="terminal-core", win="system-libs", workspace="pattern-file-discovery",
)

# cards that group packages and had none before: (slug, title en, title zh, desc en, desc zh, packages, source)
TREE = "https://github.com/partnernetsoftware/cx-pkgs/tree/main/"
NEW = (
    ("net-protocols", "Network protocol building blocks", "网络协议基础件",
     "HTTP/2 frames and header compression, WebSocket, a STUN client and server, URL parsing and an address class table.",
     "HTTP/2 帧与头部压缩、WebSocket、STUN 客户端和服务端、URL 解析和地址分类表。", "net, stun, url", TREE + "pkgs/net"),
    ("cryptography", "Cryptography and certificates", "加密与证书",
     "Block ciphers, AEAD, hashes, encodings, the Noise IK handshake, a private IP certificate authority and credential redaction.",
     "分组密码、认证加密、哈希、编码、Noise IK 握手、IP 私有证书签发和凭据打码。", "crypto, noise, pki, sec", TREE + "pkgs/crypto"),
    ("cli-text", "Command line and text", "命令行与文本",
     "Argument tables, terminal tables and colors, hash maps and graphs, bit readers, TOML, TSV, number formats, DEFLATE and logging.",
     "参数表、终端表格与颜色、哈希表与图、按位读取、TOML、TSV、数字格式、DEFLATE 和日志。",
     "argx, bits, cli, col, fmt, log, stream, textx, toml, tsvx", TREE + "pkgs"),
    ("system-libs", "System interfaces", "系统接口",
     "Processes and network interfaces, path text, file helpers, a D-Bus client, and calls into macOS and Windows.",
     "进程与网络接口、路径文本、文件辅助、D-Bus 客户端，以及 macOS 和 Windows 的系统调用。",
     "dbus, fsx, os, path, posixns, sysx, win", TREE + "pkgs/sysx"),
    ("std-library", "Standard library", "标准库",
     "The std layer that programs use: core, memory, text, streams, system access and the embedded libc.",
     "程序使用的 std 层：core、内存、文本、流、系统访问和内置 libc。", "std", TREE + "std"),
    ("project-tools", "Testing, manifests, archives and mail", "测试、清单、归档与邮件",
     "A skeleton for check programs, a package manifest and dependency resolver, a TAR writer and reader, and an SMTP client.",
     "检查程序骨架、包清单与依赖解析、TAR 读写和 SMTP 客户端。", "archive, mail, pm, testx", TREE + "pkgs"),
)

# map cards without a gallery card of their own, and the cards that show them
ALSO = {"multiproc": ["async-multiprocess"], "pf-redo": ["proof-cfront"], "pf-math": ["proof-cfront"],
        "cxsimu": ["cx-windows", "cx-darwin"]}


def gallery_of(node):
    """Gallery card ids paired with a map card."""
    return [slug for slug, row in CARDS.items() if row[1] == node] + ALSO.get(node, [])
