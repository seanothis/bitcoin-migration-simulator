"""Builds the redesigned single-file page: python3 app/build.py

Reads the reviewed release in simulator/ and never writes there. The engine, saved-state code, checks and fonts go in unchanged.
The reviewed interface code goes in with app/src/bridge.js appended inside its closing brace and the edits in app/src/gates.json.
Advanced mode and Method and sources reuse the reviewed page's own sections, cut out of simulator/shell.html."""
import base64, json, pathlib, re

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
anchors = '<nav class="x-anchors" aria-label="Sections of the advanced analysis">' + "".join(f'<button class="x-link" data-x-jump="{i}">{n}</button>' for i, n in jumps) + '<button class="x-link" data-x-view="method">Method, limitations and sources</button></nav>'
reversals = '''<section class="band" id="x-reversals"><div class="in"><h2>More reversal examples</h2>
<p>Each moves one control from where you have it now, to the nearest value at which no current leader stays lowest, with the same result at both time-step sizes. A button that changes more than one setting says “Combined change” and names them all. The new leaders can be too close to separate. They aren't forecasts or recommendations.</p>
<div class="x-examples" id="x-examples" aria-live="polite"></div></div></section>'''
doublestone = '''<section class="band" id="x-doublestone"><div class="in"><h2>DoubleStone</h2>
<p>DoubleStone offers two distinguishable address types. One excludes k1-only spending and the other allows it. It matches Hashstone unless you assume public visibility persuades some owners, or that it activates at a different time.</p>
<div class="x-scroll"><table id="x-dbl-now"></table></div>
<h3 style="margin-top:30px">Visibility and timing, fast break</h3>
<p class="soft sm" style="margin-top:6px">DoubleStone with strict defaults against Hashstone with strict defaults, holding your other assumptions.</p>
<div class="x-scroll" tabindex="0" role="region" aria-label="DoubleStone against Hashstone by visibility and activation"><table id="x-dbl-grid"></table></div>
<p class="soft sm" style="margin-top:10px">A consensus-enforced address flag can be explored under the same visibility and timing assumptions. The model doesn't simulate flags separately, or show that their engineering, privacy or political effects would match.</p></div></section>'''

docs = f'''<section class="band alt"><div class="in">
<h2>Documentation and source</h2>
<p>This offline page contains the three frozen v3.2.5 scripts, the input records and the model guide for interface 4.0-rc.5.</p>
<p style="display:flex;flex-wrap:wrap;gap:6px 18px;margin-top:12px">
<button class="x-link" data-x-save="model" data-name="model.js">Save model.js</button>
<button class="x-link" data-x-save="state" data-name="state.js">Save state.js</button>
<button class="x-link" data-x-save="checks-code" data-name="checks.js">Save checks.js</button>
<button class="x-link" data-x-save="x-modeldoc" data-name="MODEL.md">Save MODEL.md</button>
<button class="x-link" data-x-save="x-inputs" data-name="inputs.json">Save inputs.json</button></p>
<p style="display:flex;flex-wrap:wrap;gap:6px 18px;margin-top:12px">
<button class="x-link" data-x-read="x-modeldoc" aria-expanded="false" aria-controls="x-doc">Read how the model works (MODEL.md)</button>
<button class="x-link" data-x-read="x-inputs" aria-expanded="false" aria-controls="x-doc">Read the inputs and their sources (inputs.json)</button></p>
<pre class="x-pre" tabindex="0" id="x-doc" hidden></pre>
</div></section>'''
limits = limits.replace("<section", '<section id="x-limits"', 1)
# The interface brief asks for no claim of validation by AI models. The reviewed files keep their own wording; only this page's copy changes.
sources = once(sources, " Built with Claude, made by Anthropic, and audited with ChatGPT, made by OpenAI.", " Built with Claude, made by Anthropic.")
sources = once(sources, '<details style="margin-top:14px"><summary>Licences and notices', '<details id="x-licences" style="margin-top:14px"><summary>Licences and notices')
sources = sources.replace("<footer", '<footer id="x-sources"', 1)
method = (styles(above) + f'<section class="band"><div class="in">{carter}</div></section>' + limits + measured + docs + sources).replace("@@NOTICES@@", notes)

public = json.loads(rd(app / "src" / "config.json"))["publicUrl"]
assert public == "" or (public.startswith("https://") and not re.search(r"replit\.dev|repl\.co|localhost|[\"<>#]", public)), "publicUrl must be a public https address"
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
           '</script>\n<script id="home-ui">\n' + rd(app / "src" / "home.js") + "</script>")

analysis_html = re.sub(r"<style>.*?</style>", "", analysis, flags=re.S)
method_html = re.sub(r"<style>.*?</style>", "", method, flags=re.S)
page = (head + "\n" + page_styles + "\n<style>\n" + new_css + "</style>\n</head>\n<body>\n"
        '<a class="x-skip" href="#main">Skip to the simulator</a>\n<div id="x-toast" role="status" aria-live="polite"></div>\n' + rd(app / "src" / "secondary.html") +
        '<main id="main">\n' + rd(app / "src" / "home.html") +
        f'<div data-view="analysis" hidden><h1>Advanced analysis</h1>{anchors}<div id="x-warn" role="status" hidden></div>{bar}{reversals}{analysis_html}{doublestone}</div>\n'
        f'<div data-view="method" hidden><h1>Method and sources</h1>{method_html}</div>\n'
        "</main>\n" + scripts + "\n</body>\n</html>\n")
ids = re.findall(r'<[a-z][^<>]*?\sid="([A-Za-z0-9_-]+)"', re.sub(r"<script.*?</script>", "", page, flags=re.S))
assert len(ids) == len(set(ids)), sorted({i for i in ids if ids.count(i) > 1})
assert "@@" not in page.replace("@@ -", "")
for target in (app / "index.html", app.parent / "index.html"):
    target.write_bytes(page.encode("utf-8"))
print(len(page), "characters")
