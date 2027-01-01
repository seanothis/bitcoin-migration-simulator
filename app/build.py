"""Builds the two single-file pages: python3 app/build.py
index.html is the wallet-strategy page; original/index.html (and app/index.html) the five-way comparison it replaced.

Reads the reviewed release in simulator/ and never writes there. The engine, saved-state code, checks and fonts go in unchanged.
The reviewed interface code goes in with app/src/bridge.js appended inside its closing brace and the edits in app/src/gates.json.
The method and sources text is the reviewed page's own, cut out of simulator/shell.html."""
import base64, html, json, pathlib, re

app = pathlib.Path(__file__).parent; sim = app.parent / "simulator"
rd = lambda p: p.read_text(encoding="utf-8")
esc = lambda t: t.replace("&", "&amp;").replace("<", "&lt;")

def once(text, old, new):
    assert text.count(old) == 1, f"expected exactly one {old!r}"
    return text.replace(old, new)

shell = rd(sim / "shell.html")
b64 = lambda f: base64.b64encode((sim / "fonts" / f).read_bytes()).decode()
fonts = (f"@font-face{{font-family:Inter;font-weight:100 900;font-display:swap;src:url(data:font/woff2;base64,{b64('inter.woff2')}) format('woff2')}}\n"
         f"@font-face{{font-family:Spectral;font-weight:500;font-display:swap;src:url(data:font/woff2;base64,{b64('spectral.woff2')}) format('woff2')}}")
notes = "".join(f'<pre class="note">{esc(rd((app.parent if f == "LICENSE" else sim) / f)).strip()}</pre>' for f in ("LICENSE", "fonts/OFL-Inter.txt", "fonts/OFL-Spectral.txt"))

# The How it works overview is cut from MODEL.md, the one copy of that text, and turned into HTML here.
def overview(doc):
    start, end = "\n## Mathematical overview\n", "\n## About the detailed sections\n"
    assert doc.count(start) == 1 and doc.count(end) == 1 and doc.index(start) < doc.index(end), "overview boundaries"
    text = doc[doc.index(start) + 1:doc.index(end)]
    assert "](" not in text, "the overview renderer has no links"
    def inline(t):
        parts = html.escape(t, quote=False).split("`")
        assert len(parts) % 2 == 1, t
        return "".join(f"<code>{x}</code>" if i % 2 else re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", x) for i, x in enumerate(parts))
    out, lines, i = [], text.split("\n"), 0
    def run(pattern):
        nonlocal i
        got = []
        while i < len(lines) and re.match(pattern, lines[i]):
            got.append(lines[i]); i += 1
        return got
    while i < len(lines):
        line = lines[i]
        if not line.strip():
            i += 1
        elif line.startswith("## "):
            out.append(f'<h3 id="x-ov-title" tabindex="-1">{inline(line[3:])}</h3>'); i += 1
        elif line.startswith("### "):
            out.append(f"<h4>{inline(line[4:])}</h4>"); i += 1
        elif line.startswith("```"):
            stop = next(j for j in range(i + 1, len(lines)) if lines[j].startswith("```"))
            code = html.escape("\n".join(lines[i + 1:stop]), quote=False)
            out.append(f"<pre><code>{code}</code></pre>"); i = stop + 1
        elif line.startswith("|"):
            rows = [[inline(c.strip()) for c in r.strip("|").split("|")] for r in run(r"\|")]
            tr = lambda r, tag: "<tr>" + "".join(f"<{tag}>{c}</{tag}>" for c in r) + "</tr>"
            out.append(f'<div class="x-ov-table"><table><thead>{tr(rows[0], "th")}</thead><tbody>{"".join(tr(r, "td") for r in rows[2:])}</tbody></table></div>')
        elif re.match(r"(- |\d+\. )", line):
            tag, pattern = ("ul", r"- ") if line.startswith("- ") else ("ol", r"\d+\. ")
            out.append(f"<{tag}>" + "".join(f"<li>{inline(re.sub('^' + pattern, '', x))}</li>" for x in run(pattern)) + f"</{tag}>")
        else:
            assert not line.startswith(("#", ">", " ")), line
            out.append(f"<p>{inline(line)}</p>"); i += 1
    return "".join(out)

# ---- cut the reviewed page into its parts ----
head, body = shell.split("<body>")
head = head.split("</head>")[0]
above, rest = body.split("<main>")
main = rest.split("</main>")[0]
styles = lambda t: "".join(re.findall(r"<style>.*?</style>", t, re.S))
bar = re.search(r'^<div id="bar".*$', above, re.M).group(0)
assert bar.count("<div") == bar.count("</div>")
carter = re.search(r'<p class="soft sm">Nic Carter.*?</p>', above, re.S).group(0)
blocks = re.findall(r"<section.*?</section>|<footer.*?</footer>", main, re.S)

def pick(title):
    found = [b for b in blocks if title in b]
    assert len(found) == 1, title
    return found[0]

analysis_parts = [("play", "Timing", "Which design leaves less bitcoin at risk?"), ("x-dates", "Start dates", "Both start dates at once"),
                  ("x-move", "Migration", "Moving sooner, or losing"), ("x-bare", "Exposure", "Having a bare-k1 path"),
                  ("x-matters", "What matters", "Which assumptions move the answer"), ("x-costs", "Costs", "What moving costs"),
                  ("x-settings", "Settings and downloads", "All the settings")]
limits, measured, sources = pick("What's built in, and what isn't"), pick("What's measured, derived and assumed"), pick("Related tools and sources")
assert len(blocks) == len(analysis_parts) + 3, "the reviewed page has a section this build doesn't place"

def anchored(block, ident):
    return block if ident == "play" else block.replace("<section", f'<section id="{ident}"', 1)

analysis = "".join(anchored(pick(t), i) for i, _, t in analysis_parts)
analysis = once(analysis, "<h3 style=\"margin-top:44px\">Named scenarios</h3>", "<h3 id=\"x-scenarios\" style=\"margin-top:44px\">Named scenarios</h3>")
jumps = [(i, n) for i, n, _ in analysis_parts] + [("x-scenarios", "All scenarios")]
jumps = [("x-reversals", "Reversal examples")] + jumps[:-1] + [("x-doublestone", "DoubleStone"), jumps[-1]]
docs = f'''<section class="band alt"><div class="in">
<h2>Documentation and source</h2>
<p>This offline page contains the three frozen v3.2.5 scripts, the input records and the model guide for interface 4.1.0.</p>
<p style="display:flex;flex-wrap:wrap;gap:6px 18px;margin-top:12px">
<button class="x-link" data-x-read="x-modeldoc" aria-expanded="false" aria-controls="x-doc">Read how the model works (MODEL.md)</button>
<button class="x-link" data-x-read="x-inputs" aria-expanded="false" aria-controls="x-doc">Read the inputs and their sources (inputs.json)</button></p>
<pre class="x-pre" tabindex="0" id="x-doc" hidden></pre>
</div></section>'''
saves = "".join(f'<button class="s-btn" data-x-save="{i}" data-name="{n}">Save {n}</button>' for i, n in (("model", "model.js"), ("state", "state.js"), ("checks-code", "checks.js"), ("x-modeldoc", "MODEL.md"), ("x-inputs", "inputs.json")))
limits = limits.replace("<section", '<section id="x-limits"', 1)
# The interface brief asks for no claim of validation by AI models. The reviewed files keep their own wording; only this page's copy changes.
sources = once(sources, " Built with Claude, made by Anthropic, and audited with ChatGPT, made by OpenAI.", " Built with Claude, made by Anthropic.")
sources = once(sources, '<details style="margin-top:14px"><summary>Licences and notices', '<details id="x-licences" style="margin-top:14px"><summary>Licences and notices')
sources = sources.replace("<footer", '<footer id="x-sources"', 1)
sources = once(sources, "One scenario here uses his two-year timeline", "One scenario in the archived technical simulator uses his two-year timeline")
# One table in the measured section is filled only by the reviewed page's redraw. It stays with that code, out of sight.
freeze = re.search(r"<details><summary>What an address shows.*?</details>", measured, re.S).group(0)
measured = once(measured, freeze, "")
method = (styles(above) + f'<section class="band"><div class="in">{carter}</div></section>' + limits + measured + docs + sources).replace("@@NOTICES@@", notes)

config = json.loads(rd(app / "src" / "config.json"))
public = config["publicUrl"]                  # the original comparison
for address in (public, config["walletUrl"]):
    assert address == "" or (address.startswith("https://") and not re.search(r"replit\.dev|repl\.co|localhost|[\"<>#]", address)), "public addresses must be public https addresses"
base_head = head = once(head, '<meta charset="utf-8">\n', '<meta charset="utf-8">\n<link rel="icon" href="data:,">\n')     # no icon request, so no 404
head = once(head, "<title>", f'<meta name="public-url" content="{public}">\n<title>')
new_css = rd(app / "src" / "app.css")
head = head.replace("@@FONTS@@", fonts)
head = once(head, "<title>Waystone vs Hashstone: Bitcoin migration simulator</title>", "<title>Bitcoin Migration Simulator | Waystone, Hashstone and DoubleStone</title>\n<meta name=\"description\" content=\"Explore how much bitcoin each proposed upgrade would leave at risk, under assumptions you choose. Not a forecast.\">")
head = re.sub(r'<meta name="claude:search"[^>]*>\n?', "", head)
# section styles from the reviewed page, then the new identity on top
page_styles = styles(above) + styles(main)

ui = rd(sim / "ui.js").rstrip()
assert ui.endswith("}")
# Only the reviewed interface is adapted, for display precision and deferred rendering. Engine files are embedded unchanged.
for old, new in json.loads(rd(app / "src" / "gates.json")):
    ui = once(ui, old, new)
ui_bridged = ui[:-1] + rd(app / "src" / "bridge.js") + "}\n"
texts = {"x-modeldoc": rd(app.parent / "MODEL.md"), "x-inputs": rd(sim / "data" / "inputs.json")}
assert not any("</script" in t.lower() for t in texts.values())
kept = "".join(f'<script type="text/plain" id="{i}">{t}</script>\n' for i, t in texts.items())
scripts = (kept + '<script id="model">\n' + rd(sim / "model.js") + '</script>\n<script id="state">\n' + rd(sim / "state.js") +
           '</script>\n<script id="checks-code">\n' + rd(sim / "checks.js") + '</script>\n<script id="reviewed-ui">\n' + ui_bridged +
           '</script>\n<script id="home-ui">\n' + once(once(rd(app / "src" / "home.js"), "/*@@ANALYSIS@@*/", rd(app / "src" / "analysis.js")), "/*@@EARLY@@*/", rd(app / "src" / "early.js")) + "</script>")

analysis_html = re.sub(r"<style>.*?</style>", "", analysis + freeze, flags=re.S)
# One term on this page: the reviewed text's hyphenated form is written as "bare k1". The reviewed files are untouched.
method_html = re.sub(r"<style>.*?</style>", "", method, flags=re.S).replace("bare-k1", "bare k1").replace("Bare-k1", "Bare k1")
home = once(once(rd(app / "src" / "home.html"), "@@METHOD@@", method_html), "@@SAVES@@", saves)
# The reviewed interface code needs its own elements to run, export and open links. They're loaded but never shown:
# the page has no way to reach them, and while they're hidden the code computes nothing for them.
page = (head + "\n" + page_styles + "\n<style>\n" + new_css + "</style>\n</head>\n<body>\n"
        '<a class="x-skip" href="#main">Skip to the simulator</a>\n<div id="x-toast" role="status" aria-live="polite"></div>\n' + once(rd(app / "src" / "secondary.html"), "@@OVERVIEW@@", overview(rd(app.parent / "MODEL.md"))) +
        '<main id="main">\n' + home +
        f'<div id="x-engine" data-view="analysis" hidden inert>{bar}{analysis_html}</div>\n'
        "</main>\n" + scripts + "\n</body>\n</html>\n")
ids = re.findall(r'<[a-z][^<>]*?\sid="([A-Za-z0-9_-]+)"', re.sub(r"<script.*?</script>", "", page, flags=re.S))
assert len(ids) == len(set(ids)), sorted({i for i in ids if ids.count(i) > 1})
assert "@@" not in page.replace("@@ -", "")
(app.parent / "original").mkdir(exist_ok=True)
for target in (app / "index.html", app.parent / "original" / "index.html"):
    target.write_bytes(page.encode("utf-8"))
print(len(page), "characters: original comparison")

# ---- the wallet-strategy page, served at the root. Same frozen engine, its own comparison and view code ----
wallet = app / "src" / "wallet"
title = "How much bitcoin could remain exposed if k1 fails? | Bitcoin Migration Simulator"
about = "Compare three wallet-default strategies under the revised Waystone proposal and see how much bitcoin k1 alone could still spend. Not a forecast."
whead = once(base_head, "<title>", f'<meta name="public-url" content="{config["walletUrl"]}">\n<title>').replace("@@FONTS@@", fonts)
whead = once(whead, "<title>Waystone vs Hashstone: Bitcoin migration simulator</title>", f'<title>{title}</title>\n<meta name="description" content="{about}">')
whead = re.sub(r'<meta name="claude:search"[^>]*>\n?', "", whead)
whead = once(whead, '<meta charset="utf-8">\n', '<meta charset="utf-8">\n<script id="legacy">\n' + rd(wallet / "legacy.js") + '</script>\n')     # first, before anything else
wscripts = "".join(f'<script id="{i}">\n' + rd(f) + '</script>\n' for i, f in (
    ("model", sim / "model.js"), ("state", sim / "state.js"), ("checks-code", sim / "checks.js"), ("wallet-core", wallet / "core.js"), ("wallet-view", wallet / "view.js")))
body = once(rd(wallet / "page.html"), "@@NOTICES@@", notes)
wpage = (whead + "\n" + page_styles + "\n<style>\n" + new_css + rd(wallet / "wallet.css") + "</style>\n</head>\n<body>\n"
         '<a class="x-skip" href="#main">Skip to the simulator</a>\n<noscript><p>This simulator needs JavaScript.</p></noscript>\n' + body + wscripts + "</body>\n</html>\n")
ids = re.findall(r'<[a-z][^<>]*?\sid="([A-Za-z0-9_-]+)"', re.sub(r"<script.*?</script>", "", wpage, flags=re.S))
assert len(ids) == len(set(ids)), sorted({i for i in ids if ids.count(i) > 1})
(app.parent / "index.html").write_bytes(wpage.encode("utf-8"))
print(len(wpage), "characters: wallet strategies")
