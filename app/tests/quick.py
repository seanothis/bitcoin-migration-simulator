"""Quick check for 4.1.0: page behavior, sharing, explainer, credits and responsive layout.
    python3 app/tests/quick.py [path to browser] [build to count calls in, for comparison]"""
import hashlib, json, re, time, tempfile
import atexit
from common import *

# Optional screenshots go to a temporary folder, or to the current release record when requested.
PUBLIC_URL = "https://bitcoinmigration.org/original/"     # the comparison moved here in 5.0.0
shots = (ROOT / "test-results" / "screenshots" if os.getenv("RELEASE_SCREENSHOTS")
         else pathlib.Path(tempfile.mkdtemp(prefix="migration-4.1.0-")) if os.getenv("RC8_SCREENSHOTS") else None)
if shots and os.getenv("RELEASE_SCREENSHOTS"): shots.mkdir(parents=True, exist_ok=True)
def capture(g, name):
    if shots:
        if os.getenv("RELEASE_SCREENSHOTS") and name.startswith("quick-"): name = "v4.1.0-" + name[6:]
        g.screenshot(path=str(shots / name))
START = time.time()
OTHER = sys.argv[2] if len(sys.argv) > 2 else None
# Counts sim() calls, and every change made to the reviewed code's hidden elements or to a section's own output
WATCH = """()=>{const real=sim;window.calls=0;window.sim=(...a)=>{calls++;return real(...a)};window.redraws=0;
 const seen=new MutationObserver(l=>{redraws+=l.length});
 for(const e of document.querySelectorAll('#x-engine,#s-rev-slow,#s-rev-fast,.s-chart,.s-read,#s-exposure,#s-breakdown'))seen.observe(e,{subtree:true,childList:true,characterData:true,attributes:true})}"""
# Opens a section and waits for it to be built from the settings on screen
def section(g, ident):
    g.evaluate("i=>document.getElementById(i).open=true", ident); g.wait_for_function("i=>document.getElementById(i).dataset.state==='done'", arg=ident)
def shut(g, ident): g.evaluate("i=>document.getElementById(i).open=false", ident)
# What the engine itself gives at month m, for every option
ENGINE = "m=>{const S=SIMUI.settings();return Object.fromEntries(['W','H','HX','D','DX'].map(o=>{const r=sim(S,o,120)[m];return [o,{slow:KIND.slow(r),fast:KIND.fast(r),slowB:r.slowB,stuckB:r.stuckB,moved:100*r.movB/r.allB,strong:100*r.strongB/r.allB}]}))}"
READ = "i=>[...document.querySelectorAll('#'+i+'-read li')].map(e=>[e.dataset.set.split(','),+e.dataset.v,e.querySelector('span').textContent])"

print("Frozen files")
listed = {n[2:]: h for h, n in (l.split(None, 1) for l in (ROOT / "simulator/test-results/SHA256.txt").read_text().splitlines())}
page = (ROOT / "app/index.html").read_text()
public_meta = f'<meta name="public-url" content="{PUBLIC_URL}">'
if page.count(public_meta) != 1: sys.exit("STOP: expected the production public URL exactly once in the built page")
page_without_public = page.replace(public_meta, '<meta name="public-url" content="">')
with tempfile.NamedTemporaryFile("w", encoding="utf-8", suffix=".html", delete=False) as fixture:
    fixture.write(page_without_public)
NO_PUBLIC_APP = pathlib.Path(fixture.name).as_uri()
atexit.register(pathlib.Path(fixture.name).unlink, missing_ok=True)
sha = lambda b: hashlib.sha256(b).hexdigest()
for ident, name in (("model", "model.js"), ("state", "state.js"), ("checks-code", "checks.js")):
    got = [sha((ROOT / "simulator" / name).read_bytes()), sha((ROOT / "baseline/v3.2.5" / name).read_bytes()),
           sha(page.split(f'<script id="{ident}">\n', 1)[1].split("</script>", 1)[0].encode())]
    if not all(x == listed[name] for x in got): sys.exit(f"STOP: {name} does not match SHA256.txt: {got}")
    ok(f"{name}: simulator, baseline and the embedded script match SHA256.txt", True, listed[name][:12])

with sync_playwright() as p:
    b = launch(p); P = Pages(b)
    base = P.open(BASE)
    def reference(code):
        base.evaluate("c=>{location.hash=c}", code); base.wait_for_function("c=>pack(unpack(location.hash).S)===c", arg=code); P.wait(base); base.wait_for_timeout(250); P.wait(base); return base
    def edit(g, v): x = g.locator("#s-n-accept"); x.fill(str(v)); x.press("Tab")
    def counted(url):
        g = P.open(url, w=1366, h=768); g.evaluate(WATCH); edit(g, 89); P.wait(g); g.wait_for_timeout(1500); P.wait(g)
        return g, g.evaluate("[calls,redraws,[...document.querySelectorAll('#home details')].some(d=>d.open)]")

    print("Starting figures, month 48, whole BTC")
    g = P.open(APP, w=1366, h=768)
    got = g.evaluate("['slow','fast'].map(k=>Object.fromEntries([...document.querySelectorAll('.s-card.'+k+' .s-row')].map(e=>[e.dataset.so,Math.round(e.dataset.v)])))")
    want = {"W": (475502, 2393763), "H": (920851, 2586838), "D": (920851, 2586838), "HX": (669262, 2233754), "DX": (669262, 2233754)}
    ok("All five slow/fast pairs", g.evaluate("SIMUI.settings().T") == 48 and all((got[0][o], got[1][o]) == v for o, v in want.items()), str(got))
    ok("One page: no mode switch, the reviewed interface out of sight and out of reach", not g.locator("[data-x-view], .x-modes").count() and g.evaluate("(()=>{const e=document.getElementById('x-engine');return e.inert&&!e.getClientRects().length&&!document.querySelector('#c1 svg').children.length})()"))
    ok("Five sections, all closed and unbuilt", g.evaluate("[...document.querySelectorAll('.s-below>details')].map(d=>[d.querySelector('summary').textContent,d.open])") == [[t, False] for t in ("What would change the result?", "Early migration without a soft fork", "How does exposure change over time?", "Methodology and sources", "Downloads")] and not g.locator("#s-sens *, .s-chart *").count())
    ok("Seven presets, More assumptions closed with its eight controls", g.locator("#s-scenario option:not([disabled])").count() == 7 and g.locator("#s-adv").is_hidden() and g.evaluate("[...document.querySelectorAll('#s-adv .s-ctl')].map(e=>e.id.slice(4))") == ["rP", "rK", "paceW", "temp", "covS", "covO", "vis", "actD"] and g.locator("#s-adv .s-q").count() == 8)

    print("One settled edit, acceptance 90 to 89, sections closed")
    g, (calls, redraws, opened) = counted(APP)
    ok("No section or hidden work, observed 1.5 s past settling", 0 < calls <= 20 and redraws == 0 and not opened, f"sim() calls: {calls}; changes: {redraws}")
    if OTHER: o, (c, r, _) = counted(pathlib.Path(OTHER).resolve().as_uri()); print(f"      same edit on {OTHER}: {c} sim() calls")
    g.set_viewport_size({"width": 1100, "height": 768}); g.wait_for_timeout(600); ok("Resizing with sections closed redraws nothing", g.evaluate("redraws") == 0)
    g.evaluate("calls=0"); section(g, "s-time"); ok("Opening the timeline runs each option once", g.evaluate("calls") <= 7 and g.evaluate("redraws") > 0, str(g.evaluate("calls")))
    shut(g, "s-time"); g.evaluate("redraws=0"); edit(g, 70); P.wait(g); g.wait_for_timeout(800)
    ok("A closed section is only marked stale", g.get_attribute("#s-time", "data-state") == "stale" and g.evaluate("redraws") == 0)
    section(g, "s-time"); h = g.evaluate(ENGINE, 48)
    ok("Reopening shows the latest settings", all(abs(v - (h[s[0]]["fast"] - h["W"]["fast"])) < 1e-6 for s, v, _ in g.evaluate(READ, "s-chart-diff")))

    print("Each action straight after its own fresh edit")
    def fresh(v):
        g = P.open(APP, w=1366, h=768); edit(g, v); return g     # no waiting between the edit and the action
    g = fresh(81); g.click("#x-share"); g.click("#x-copyurl"); g.wait_for_function("window.copied"); url = g.evaluate("window.copied")
    ok("Canonical link copies and reopens with the edit", url == PUBLIC_URL + "#s323-accept-81" and P.open(APP + "#" + url.split("#", 1)[1]).evaluate("SIMUI.settings().accept") == 81, url)
    run = "k=>{document.getElementById('s-downloads').open=true;document.querySelector(`[data-x-run=${k}]`).click()}"
    def saved(g, kind):
        with g.expect_download() as d: g.evaluate(run, kind)
        return open(d.value.path(), encoding="utf-8").read()
    g = fresh(82); csv = saved(g, "csv"); ok("CSV equals v3.2.5 for the edited settings", csv == download(reference("s323-accept-82"), "csv") and "s323-accept-82" in csv)
    g = fresh(83); js = json.loads(saved(g, "json")); js.pop("interface_version", None); js.pop("five_option_time_step", None); ref = json.loads(download(reference("s323-accept-83"), "json"))
    ok("JSON equals v3.2.5: every existing field and warning", js == ref and js["settings"]["accept"] == 83, str([k for k in ref if js.get(k) != ref[k]]))
    g = fresh(84); g.evaluate("window.copied=''"); g.evaluate(run, "copy"); g.wait_for_function("window.copied!==''"); text = g.evaluate("window.copied")
    extra = g.evaluate("SIMHOME.copyWarnings()")
    for t in extra: text = text.replace("Warning: " + t + "\n", "", 1)
    ok("Copied summary equals v3.2.5, plus the five-option block", text.split("\n\nAll five options")[0] == copied(reference("s323-accept-84")) and "All five options" in text)

    g = P.open(APP, w=1366, h=768); g.evaluate("document.getElementById('s-downloads').open=true")
    for ident, path in (("model","simulator/model.js"),("state","simulator/state.js"),("checks-code","simulator/checks.js"),
                        ("x-modeldoc","MODEL.md"),("x-inputs","simulator/data/inputs.json")):
        # Exercise the actual save action in Method, not just the inline tags.
        with g.expect_download() as grab:
            g.locator(f'[data-x-save="{ident}"]').click()
        item = grab.value
        ok(f"Downloads gives {path} byte for byte", item.suggested_filename == pathlib.Path(path).name and
           pathlib.Path(item.path()).read_bytes() == (ROOT / path).read_bytes())
    for c in b.contexts[1:]: c.close()
    def at(code, w=1366, h=768, **kw): return P.open(APP + "#" + code, w=w, h=h, **kw)
    def typed(g, k, v): x = g.locator("#s-n-" + k); x.fill(str(v)); x.press("Tab"); P.wait(g); g.wait_for_timeout(250); P.wait(g)
    field = lambda g, k: g.input_value("#s-n-" + k)
    cfg = lambda g: g.evaluate("SIMUI.settings()")
    code = lambda g: g.evaluate("SIMUI.share()")
    fast = lambda g: g.evaluate("Object.fromEntries([...document.querySelectorAll('.s-card.fast .s-row')].map(e=>[e.dataset.so,+e.dataset.v]))")
    words = lambda g, s: re.sub(r"\s+", " ", g.locator(s).text_content()).strip()
    rough = lambda g, k: g.evaluate("k=>document.querySelector('.s-card.'+k).classList.contains('rough')", k)

    print("How it works, footer links and public credits")
    g = P.open(APP, w=1366, h=768); g.evaluate(WATCH)
    state = g.evaluate("JSON.stringify({settings:SIMUI.settings(),rows:[...document.querySelectorAll('.s-row')].map(e=>[e.dataset.so,e.dataset.v]),scroll:scrollY})")
    g.evaluate("calls=0;redraws=0"); g.click("#x-how")
    text = re.sub(r"\s+", " ", g.locator("#x-how-dialog").inner_text())
    required = ("What is being compared?", "What does the simulator do?", "What do the two results mean?", "Slow break", "Fast break",
                "What are strict wallet defaults?", "How should I use it?", "Waystone wallets ready 7 months later", "Hashstone wallets ready 7 months later", "Strict defaults 12 months later",
                "BTC at risk does not mean BTC stolen.", "P-521 and SHRINCS remain secure.")
    ok("How it works contains every requested topic", g.locator("#x-how-dialog").is_visible() and all(s in text for s in required))
    g.keyboard.press("Escape")
    g.wait_for_function("!document.getElementById('x-how-dialog').open")
    ok("Escape closes the dialog, restores focus and changes no settings, results, scroll or calculations",
       g.evaluate("document.activeElement.id==='x-how' && JSON.stringify({settings:SIMUI.settings(),rows:[...document.querySelectorAll('.s-row')].map(e=>[e.dataset.so,e.dataset.v]),scroll:scrollY})") == state
       and g.evaluate("calls===0 && redraws===0"))
    g.click("#x-how"); g.click("#x-how-close")
    ok("The visible Close button closes and restores focus", not g.locator("#x-how-dialog").is_visible() and g.evaluate("document.activeElement.id==='x-how'"))
    g.click("#x-how"); g.mouse.click(4, 300)
    ok("Clicking outside closes the dialog", not g.locator("#x-how-dialog").is_visible())
    g.click("#x-how"); g.click("#x-how-methods")
    ok("The explainer links to the open methodology and sources section",
       not g.locator("#x-how-dialog").is_visible() and g.locator("#s-methods").get_attribute("open") is not None)
    g.evaluate("document.getElementById('s-methods').open=true")
    credits = g.evaluate("""()=>{const e=document.querySelector('.s-credits'),a=[...e.querySelectorAll('a')];return {
      text:e.textContent.replace(/\\s+/g,' ').trim(),gap:getComputedStyle(e).columnGap,wrap:getComputedStyle(e).flexWrap,
      links:a.map(x=>[x.textContent,x.href]),source:[...document.querySelectorAll('#s-methods a')].map(x=>[x.textContent,x.href])}}""")
    ok("Credits use exactly the approved aliases and links with 24px spacing",
       credits["text"] == "Website produced by @block2futureseanothis on GitHub" and credits["gap"] == "24px"
       and credits["links"] == [["@block2future", "https://x.com/block2future"],
                                ["seanothis on GitHub", "https://github.com/seanothis/bitcoin-migration-simulator"]])
    ok("Methodology contains the exact GitHub source link",
       ["View source code on GitHub", "https://github.com/seanothis/bitcoin-migration-simulator"] in credits["source"])

    print("1. Input precision")
    for typed_rate, hold, gap, unsettled in (("2.8", 14, 50135, True), ("2.802", 14.01, 49944, False)):
        g = P.open(APP, w=1366, h=768); typed(g, "refuse", typed_rate); link = "s323-hold-" + str(hold).replace(".", "p")
        shown = [field(g, "refuse")]
        section(g, "s-time"); shut(g, "s-time"); shown.append(field(g, "refuse"))
        h = at(link); shown.append(field(h, "refuse")); v = fast(g)
        ok(f"{typed_rate}% stays distinct after blur, opening a section and reload", shown == [typed_rate] * 3 and abs(cfg(g)["hold"] - hold) < 1e-9 and code(g) == link, f"{shown} {code(g)}")
        ok(f"{typed_rate}%: Waystone against strict Hashstone {gap:,} BTC", round(v["HX"] - v["W"]) == gap and (rough(g, "fast") if unsettled else "Practical tie" in words(g, "#s-cfast")), words(g, "#s-cfast .s-eyebrow"))

    print("2. Feasible minimum preference")
    g = at("s323-stay-2-holdMode-fixed"); typed(g, "bar", 1); s = cfg(g); h = at(code(g)); js = json.loads(saved(h, "json"))
    ok("1% becomes 5/0.98%, refusal stays 5%, possible after reload and in JSON", 0 <= s["bM"] - 5 / .98 < 1e-9 and s["holdFix"] == 5 and h.evaluate("people(SIMUI.settings()).ok") and js["holdouts"]["possible"] and h.locator("#s-warn").is_hidden(), f"{s['bM']!r}")
    exact = str(s["bM"])
    ok("Simple gives the exact fixed-refusal minimum after blur and reload",
       field(g, "bar") == field(h, "bar") == exact and "5.1%" not in words(g, "#s-s-bar")
       and g.get_attribute("#s-r-bar", "aria-valuetext") == exact + "%", exact)
    saved_code = code(g)
    keys = ("bAll", "bL", "bM", "bS")
    copy = copied(g)
    ok("All three preferences are exact in the copied text, settings code and JSON",
       all(f"{size} coins preferring bare k1: {exact}%" in copy for size in ("Large","Medium","Small"))
       and "Settings code: " + saved_code in copy and all(js["settings"][k] == s[k] for k in keys[1:]))
    typed(g, "bar", exact)
    ok("Re-entering the shown minimum preserves the scenario",
       code(g) == saved_code and cfg(g) == s and g.evaluate("people(SIMUI.settings()).ok"))
    invalid = at("s323-bL-5-bM-5-bS-5-stay-2-holdMode-fixed")
    ok("A genuinely infeasible 5% preference identifies 4.9% of the pool",
       invalid.locator("#s-warn").is_visible() and "4.9%" in words(invalid, "#s-warn") and not invalid.evaluate("people(SIMUI.settings()).ok"))
    mixed = at("s323-bL-10p125-bM-20p25-bS-30p375")
    note = copied(mixed)
    ok("Mixed preferences remain distinct in the summary",
       all(f"{size} coins preferring bare k1: {x}%" in note for size, x in zip(("Large","Medium","Small"), ("10.125","20.25","30.375"))))
    ok("A really impossible setting still warns", "isn’t a possible scenario" in words(at("s323-holdMode-fixed-holdFix-40"), "#s-warn"))

    for c in b.contexts[1:]: c.close()
    print("3. Migrated, still exposed")
    cells = "[...document.querySelectorAll('#s-breakdown tbody tr')].map(r=>r.children[2].textContent)"
    def split(c):
        g = at(c); section(g, "s-time"); return g.evaluate(cells)
    for c in ("s323-block-3-order-shared", "s323-rot-30"):
        v = split(c); ok(f"{c}: Waystone shows 0 and the others stay positive", v[0] == "0" and all(x.endswith("M") for x in v[1:]), str(v))
    v = split("s323-minBand-3"); ok("With a size cutoff the split is still withheld", v == ["–"] * 5)

    print("4. Scope of sensitivity warnings")
    g = at("s323-hold-31"); flag = words(g, "#s-cfast .s-flag"); summary = words(g, ".s-sum.fast")
    g.evaluate("window.copied=''"); g.evaluate(run, "copy"); g.wait_for_function("window.copied!==''"); text = g.evaluate("window.copied"); js = json.loads(saved(g, "json"))
    ok("hold-31: strict leaders stay settled; card and phone summary name the affected comparison", not rough(g, "fast") and "Not settled" not in words(g, ".s-card.fast") + summary and "Rough without strict defaults" in flag and "Rough without strict defaults" in summary, flag)
    ok("hold-31: copied text says the same", "Not settled" not in text and "comparison without strict defaults as rough" in text)
    ok("hold-31: the JSON warning is preserved", [w["compared"] for w in js["five_option_time_step"]] == ["options without strict defaults"])
    ok("Share text leaves settled leaders unmarked for hold-31", "(rough)" not in g.evaluate("SIMHOME.post('')"))
    g = at("s323-vis-20")
    g.click("#x-share")
    ok("Share text flags an unsettled comparison and the configured composer is available", "(rough)" in g.evaluate("SIMHOME.post('')") and not g.is_disabled("#x-post"))
    ok("vis-20: the overall warning remains", rough(g, "fast") and "Not a settled result" in words(g, "#s-cfast") and "Not settled" in words(g, ".s-sum.fast"))

    print("5. Fast-break help")
    g = at("s323"); g.click(".s-card.fast [data-xhelp=def-fast]")
    ok("Exact wording", g.locator("#s-poptext").text_content() == "Adds BTC whose k1 key is already public to BTC whose key is hidden but whose owner has no safe way to spend. Both count equally. Each BTC counts once. Exposure does not mean theft.")

    print("6. Assumptions against availability")
    ok("Nothing is added where both are already available", "Not " not in words(g, "#s-s-accept") + words(g, "#s-s-backup"))
    g = at("s323-T-24-defStart-12"); t = words(g, "#s-s-accept"); ok("Defaults from month 30: not yet offered, rate still shown", t == "Strict defaults unavailable until June 2029." and field(g, "accept") == "90", t)
    g = at("s323-T-24-use-12"); t = words(g, "#s-s-backup"); ok("Backups from month 30: not yet usable, rate still shown", t == "Backups unavailable until June 2029." and field(g, "backup") == "90", t)

    print("7. New preset")
    g = P.open(APP, w=1366, h=768); names = g.evaluate("SIMHOME.presets.map(p=>p[1])")
    g.select_option("#s-scenario", "defaultslate"); P.wait(g); g.wait_for_timeout(300); P.wait(g); v = fast(g)
    ok("Added beside the six, loads defStart=12", len(names) == 7 and "Strict defaults 12 months later" in names and code(g) == "s323-defStart-12")
    ok("Month 48 fast break: Waystone 62,362 BTC below strict Hashstone", round(v["HX"] - v["W"]) == 62362)
    typed(g, "accept", 70); g.click("#s-restore"); P.wait(g); h = at("s323-defStart-12")
    ok("Restore and link reload return the preset", code(g) == "s323-defStart-12" and h.input_value("#s-scenario") == "defaultslate" and fast(h) == v)
    ok("Interface version is 4.1.0", g.evaluate("SIMHOME.version") == "4.1.0")

    def tidy_up():                              # finished pages are closed: keeping them all open can crash Chromium
        for c in b.contexts[1:]: c.close()
    tidy_up()
    print("8. Reset")
    LEADERS = "[...document.querySelectorAll('.s-concl')].map(e=>e.textContent.replace(/\\s+/g,' '))"
    ROWS = "[...document.querySelectorAll('.s-row')].map(e=>[e.dataset.so,e.dataset.v,e.className])"
    g = P.open(APP, w=1366, h=768); start = (g.evaluate(ROWS), g.evaluate(LEADERS))
    g = at("s323-xH-7-temp-80"); changed = (g.evaluate(ROWS), g.evaluate(LEADERS), cfg(g))
    ok("The starting point for Reset differs in figures and leaders", changed[0] != start[0] and changed[1] != start[1] and g.evaluate("location.hash") == "#s323-xH-7-temp-80")
    g.click("#s-reset"); P.wait(g); g.wait_for_timeout(300); P.wait(g)
    ok("Reset restores the starting settings and scenario", code(g) == "s323" and g.input_value("#s-scenario") == "start" and g.is_disabled("#s-reset"), code(g))
    ok("Reset restores the displayed figures and leaders", (g.evaluate(ROWS), g.evaluate(LEADERS)) == start)
    ok("The previous scenario fragment is cleared", g.evaluate("location.hash") == "", g.evaluate("location.href.split('#')[1]||''"))
    g.click("#s-undo"); P.wait(g); g.wait_for_timeout(300); P.wait(g)
    ok("Undo Reset restores the settings and figures", cfg(g) == changed[2] and (g.evaluate(ROWS), g.evaluate(LEADERS)) == changed[:2])

    print("9. Canonical public sharing and safe unconfigured fallback")
    folder = str(ROOT); leaks = lambda t: "file:" in t or folder in t or "/app/index.html" in t
    CLIP = "window.copied=undefined"
    for frag in ("s323-defStart-12", "s323-hold-14p01", "s323-stay-2-bL-5p1020408163265305-bM-5p1020408163265305-bS-5p1020408163265305-holdMode-fixed"):
        g = P.open(NO_PUBLIC_APP + "#" + frag); want = "#" + code(g); g.evaluate(CLIP); g.click("#x-share"); P.wait(g)
        shown = g.input_value("#x-url"); panel = g.inner_text("#x-sharebox"); untouched = g.evaluate("window.copied") is None
        g.click("#x-copyurl"); g.wait_for_function("window.copied"); got = g.evaluate("window.copied")
        ok(f"Unconfigured build copies only the code {want[:24]}", shown == got == want and untouched and not leaks(shown + got + panel) and "Settings code copied." in g.inner_text("#x-shared") and "Copy settings code" in panel and "their own copy" in panel and g.is_disabled("#x-post") and "Private preview" not in panel, got[:60])
        f = P.open(NO_PUBLIC_APP + got)
        ok("Appending it to a fresh page restores the settings and results", cfg(f) == cfg(g) and f.evaluate(ROWS) == g.evaluate(ROWS))
    DENY = "navigator.clipboard.writeText=async()=>{throw new Error('blocked')};0"
    g = P.open(NO_PUBLIC_APP + "#s323-accept-71"); g.evaluate(DENY); g.click("#x-share"); g.click("#x-copyurl"); P.wait(g)
    selected = "(()=>{const e=document.getElementById('x-url');return e.value.slice(e.selectionStart,e.selectionEnd)})()"
    ok("A refused copy says so and leaves the code selected", "blocked" in g.inner_text("#x-shared") and g.evaluate(selected) == "#s323-accept-71")
    tidy_up()
    # Both fixture pages are served from memory; no public service is contacted.
    c = b.new_context(); g = c.new_page(); g.add_init_script("Object.defineProperty(navigator,'clipboard',{value:{writeText:async t=>{window.copied=t}}})")
    g.route("**/*", lambda r: r.fulfill(body=page_without_public, content_type="text/html")); g.goto("https://hosted.test/sim/#s323-accept-72"); P.wait(g)
    g.click("#x-share"); g.click("#x-copyurl"); g.wait_for_function("window.copied")
    ok("Unconfigured hosted build uses a settings code, not its preview address", g.evaluate("window.copied") == "#s323-accept-72" and g.inner_text("#x-copyurl") == "Copy settings code" and g.is_disabled("#x-post") and "hosted.test" not in g.input_value("#x-url"))
    c.close()
    c = b.new_context(); g = c.new_page()
    g.add_init_script("window.opened=[];window.open=(...a)=>{window.opened.push(a);return null};Object.defineProperty(navigator,'clipboard',{value:{writeText:async t=>{window.copied=t}}})")
    g.route("**/*", lambda r: r.fulfill(body=page, content_type="text/html")); g.goto("https://hosted.test/sim/#s323-accept-72"); P.wait(g)
    g.click("#x-share")
    ok("Production page advertises one canonical public link", g.input_value("#x-url") == PUBLIC_URL + "#s323-accept-72" and g.locator("#x-private").is_hidden() and not g.is_disabled("#x-post"))
    ok("Opening Share does not post or open a window", g.evaluate("window.opened.length") == 0)
    g.click("#x-post")
    ok("X opens a prepared canonical-link draft only after clicking", g.evaluate("window.opened.length===1 && new URL(window.opened[0][0]).hostname==='x.com' && new URLSearchParams(new URL(window.opened[0][0]).search).get('text').includes('https://bitcoinmigration.org/original/#s323-accept-72')"))
    c.close()
    g = P.open(APP + "#s323-hold-14p01")
    g.evaluate(DENY); g.click("#x-share"); g.click("#x-copyurl"); P.wait(g)
    want = PUBLIC_URL + "#s323-hold-14p01"
    ok("Refused public-link copy selects the canonical URL", g.evaluate(selected) == want and "Select the link" in g.inner_text("#x-shared"))
    tidy_up()

    print("10. Failure assumption")
    g = P.open(APP, w=1366, h=768)
    ok("The introduction states it, and names the proposals in bold", words(g, ".s-defs") == "We assume only k1 (secp256k1) fails. P-521 and SHRINCS remain secure." and g.locator(".s-lead b").all_inner_texts() == ["Bare k1", "Waystone", "Hashstone", "DoubleStone", "address flag"])
    g.click("[data-xhelp=accept]")
    ok("The strict-default requirement is in that setting's information", words(g, "#s-poptext").startswith("With strict defaults, wallets select k1 and P-521 together unless the user opts out."))
    tidy_up()

    print("11. Month 48 fast break, one change from Reset")
    def diff(g, a="HX", b="W"): v = fast(g); return round(v[a] - v[b])
    g = P.open(APP, w=1366, h=768); ok("Start: strict Hashstone lower by 160,009", diff(g) == -160009, str(diff(g)))
    g.click("#s-more")
    for k, v, expected in (("rP", "8", 140608), ("rK", "4", 146439), ("rK", "18", 70328), ("paceW", "-6", 79394)):
        if g.is_enabled("#s-reset"): g.click("#s-reset"); P.wait(g); g.wait_for_timeout(300); P.wait(g)
        if k == "paceW": typed(g, k, v)
        else: g.select_option("#s-n-" + k, v); P.wait(g); g.wait_for_timeout(300); P.wait(g)
        ok(f"{k}={v} from its control: Waystone lower by {expected:,}", diff(g) == expected and cfg(g)[k] == int(v) and words(g, "#s-hidden") == "1 changed", f"{diff(g)} {code(g)}")
    g = at("s323-rK-4"); ok("Early standalone-k1 wallets: no backup yet", "can’t yet include a backup" in g.evaluate("document.getElementById('s-s-rK').textContent"))
    g = at("s323-rK-4-commit-m2"); ok("rK=4, commit=-2: strict Hashstone lower by 156,725, commit disclosed", diff(g) == -156725 and "backup paths can be added 2 months before stronger-key wallets" in words(g, "#s-also"), words(g, "#s-also"))
    g = at("s323-defStart-12"); ok("defStart=12: Waystone lower by 62,362, disclosed", diff(g) == 62362 and words(g, "#s-also") == "Also changed: strict defaults offered 12 months later.", words(g, "#s-also"))
    g = at("s323-vis-30"); section(g, "s-time"); lines = [s for s, _, _ in g.evaluate(READ, "s-chart-diff")]
    ok("vis=30: strict DoubleStone lower by 75,144, on its own line", diff(g, "DX", "HX") == -75144 and ["HX"] in lines and ["DX"] in lines and ["H"] in lines and ["D"] in lines, str(lines))
    tidy_up()

    print("12. Timeline")
    g = P.open(APP, w=1366, h=768); section(g, "s-time"); h = g.evaluate(ENGINE, 48)
    legends = {i: [t for _, _, t in g.evaluate(READ, i)] for i in ("s-chart-diff", "s-chart-moved", "s-chart-strong")}
    ok("Combined legends at the start", legends == {"s-chart-diff": ["Waystone (zero line)", "Hashstone and DoubleStone", "Hashstone and DoubleStone, with strict defaults"],
        "s-chart-moved": ["Waystone", "Hashstone and DoubleStone, with or without strict defaults"], "s-chart-strong": ["Waystone", "Hashstone and DoubleStone", "Hashstone and DoubleStone, with strict defaults"]}, str(legends))
    ok("One line per trajectory", [g.locator(f"#{i} path.s-path").count() for i in legends] == [3, 2, 3])
    def matches(g, m, kind):
        h = g.evaluate(ENGINE, m)
        return all(abs(v - (h[o][kind] - h["W"][kind])) < 1e-6 for s, v, _ in g.evaluate(READ, "s-chart-diff") for o in s) and all(abs(v - h[o][f]) < 1e-9 for i, f in (("s-chart-moved", "moved"), ("s-chart-strong", "strong")) for s, v, _ in g.evaluate(READ, i) for o in s)
    ok("Every readout equals the engine at the selected date", matches(g, 48, "fast"))
    d = {s[0]: v for s, v, _ in g.evaluate(READ, "s-chart-diff")}
    ok("Sign: alternative minus Waystone", round(d["H"]) == 193075 and round(d["HX"]) == -160009)
    g.locator("#s-inspect").fill("80"); ok("Another date is read from the same series", matches(g, 80, "fast") and "selected date" not in words(g, "#s-inspect-when"))
    box = g.locator("#s-chart-diff"); box.scroll_into_view_if_needed(); b_ = box.bounding_box(); g.mouse.move(b_["x"] + b_["width"] * .3, b_["y"] + 60)
    ok("The pointer inspects a date", g.input_value("#s-inspect") not in ("48", "80") and matches(g, int(g.input_value("#s-inspect")), "fast"))
    g.select_option("#s-time-kind", "slow"); g.locator("#s-inspect").fill("48"); ok("Slow break", matches(g, 48, "slow"))
    cells = g.evaluate("[...document.querySelectorAll('#s-exposure tbody tr')].map(r=>[r.dataset.o,...[...r.children].slice(1).map(c=>c.textContent)])")
    ok("Detailed table: whole BTC for all five", len(cells) == 5 and all(c[1:] == [f"{round(h[c[0]]['slowB']):,}", f"{round(h[c[0]]['stuckB']):,}", f"{round(h[c[0]]['slowB'] + h[c[0]]['stuckB']):,}"] for c in cells), str(cells[0]))
    band = lambda g: g.get_attribute("#s-chart-diff .s-tiefill", "data-band")
    t = at("s323-tie-10"); section(t, "s-time"); ok("The tie band follows the threshold", band(g) == "50000" and band(t) == "10000" and "±10,000" in words(t, "#s-band-note") and "practical tie band 10,000 BTC" in words(t, "#s-also"))
    tidy_up()

    print("13. Reversal examples")
    BTN = "[...document.querySelectorAll('#s-revs [data-xtry]')].map(b=>[b.dataset.xk,b.dataset.c,b.dataset.xtry,b.textContent,b.dataset.set])"
    def examples(g): section(g, "s-revs"); return g.evaluate(BTN)
    def settle(g): P.wait(g); g.wait_for_timeout(300); P.wait(g); g.wait_for_function("document.getElementById('s-revs').dataset.state==='done'")
    lowest = lambda g, k: g.evaluate("k=>[...document.querySelectorAll('.s-card.'+k+' .s-row')].filter(e=>e.querySelector('.s-tag').textContent).map(e=>e.dataset.so)", k)
    def apply_undo(g, row, want):
        before = cfg(g); start = lowest(g, row[0]); g.locator(f'#s-rev-{row[0]} [data-xtry="{row[2]}"]').click(); settle(g); s = cfg(g)
        now = lowest(g, row[0]); changed_ = {k: s[k] for k in s if s[k] != before[k]}
        good = changed_ == want and now == row[4].split(",") and not set(now) & set(start)
        g.locator(f"#s-rev-{row[0]} [data-xundo]").click(); settle(g)
        return good and cfg(g) == before and g.evaluate(BTN) == rows, changed_
    g = P.open(APP, w=1366, h=768); g.evaluate(WATCH); rows = examples(g)
    EXPECTED = [("slow", "wallet", {"xW": 7}), ("slow", "paceW", {"paceW": 31}), ("fast", "wallet", {"xH": 2}), ("fast", "rP", {"rP": 8}), ("fast", "rK", {"rK": 4}), ("fast", "rK", {"rK": 18}),
                ("fast", "paceW", {"paceW": -6}), ("fast", "refuse", {"hold": 13}), ("fast", "accept", {"accept": 35}), ("fast", "backup", {"backup": 73, "backupPerm": 73})]
    ok("Ten starting examples, and no others", [(r[0], r[1]) for r in rows] == [(k, c) for k, c, _ in EXPECTED], str([(r[0], r[2]) for r in rows]))
    ok("Outcomes: strict pair lowest in the slow break, Waystone in the fast", all(r[4] == ("HX,DX" if r[0] == "slow" else "W") for r in rows))
    ok("Refusal names both denominators", any(r[3] == "Initial Waystone refusal: 5% → 2.6% of modelled BTC (25% → 13% of those preferring bare k1)" for r in rows), str([r[3] for r in rows if r[1] == "refuse"]))
    ok("The introduction", "Each example gives the same conclusion at both numerical time steps. Other changes may also reverse the result." in words(g, "#s-revs") and not g.locator("#s-sens-kind, .s-srow").count())
    for row, (_, c, want) in zip(rows, EXPECTED):
        good, got_ = apply_undo(g, row, want); ok(f"{row[0]} {c}: applies exactly, changes the leader, undoes", good, str(got_))
    tidy_up()
    g = at("s323-T-24-holdMode-fixed"); other = examples(g)
    ok("Another scenario gives its own examples; fixed refusal stays fixed", other != rows and any(r[2].startswith("holdFix:") and "(fixed share)" in r[3] for r in other) and not any(r[2].startswith("hold:") for r in other), str([(r[0], r[2]) for r in other]))
    r = next(r for r in other if r[1] == "refuse"); rows_, rows = rows, other
    good, got_ = apply_undo(g, r, {"holdFix": float(r[2].split(":")[1])}); ok("and applies as a fixed share", good and cfg(g)["holdMode"] == "fixed", str(got_))
    frac = "s323-hold-24p123456789"; g = at(frac); rows = examples(g)
    r = next(r for r in rows if r[1] == "refuse"); v = float(r[2].split(":")[1])
    good, got_ = apply_undo(g, r, {"hold": v}); ok("A fractional linked rate steps by whole points, keeps its digits and stays linked", good and abs((24.123456789 - v) - round(24.123456789 - v)) < 1e-8 and cfg(g)["holdMode"] == "linked" and code(g) == frac, f"{r[2]} {got_}")
    g = at("s323-xW-3-xH-3-backupPerm-0"); rows = examples(g)
    ok("Custom wallet delays and split backups are not offered", not {r[1] for r in rows} & {"wallet", "backup"} and "custom wallet delays" in words(g, "#s-rev-omit") and "coverage differ" in words(g, "#s-rev-omit"))
    r = rows[0]; k_, v = r[2].split(":"); good, got_ = apply_undo(g, r, {k_: float(v)}); ok("and applying another example keeps them", good, str(got_))
    for c, msg in (("s323-hold-14p01", "already too close to call"), ("s323-vis-20", "differs between monthly and 16-step")):
        g = at(c); rows = examples(g)
        ok(f"{c}: no fast reversal is shown, with the reason", not [r for r in rows if r[0] == "fast"] and msg in words(g, "#s-rev-fast"), words(g, "#s-rev-fast"))
    tidy_up()
    g = P.open(APP, w=1366, h=768); g.evaluate("document.getElementById('s-revs').open=true"); g.wait_for_function("document.getElementById('s-revs').dataset.state==='working'")
    edit(g, 70); P.wait(g)
    ok("Settings changing mid-search: nothing from the old ones is shown", not [r for r in g.evaluate(BTN) if "90% →" in r[3]])
    settle(g); ref_ = at("s323-accept-70"); ok("and the finished examples are for the new settings", g.evaluate(BTN) == examples(ref_))
    edit(g, 60); g.wait_for_function("document.getElementById('s-revs').dataset.state==='working'"); shut(g, "s-revs"); g.wait_for_timeout(200);
    g.evaluate(WATCH); g.wait_for_timeout(800)
    ok("Closing mid-search cancels it", g.evaluate("calls") == 0 and not g.locator("#s-revs [data-xtry]").count() and g.get_attribute("#s-revs", "data-state") == "stale")
    section(g, "s-revs"); ok("Reopening searches the current settings", g.evaluate(BTN) == examples(at("s323-accept-60")))
    tidy_up()

    print("Desktop: results stay in view with More assumptions open")
    # Pinning starts where the results' own place in the page, less the sticky inset, reaches the top, and ends when their
    # column runs out. Both come from the layout, so anything added above the results (such as a notice) moves them with it.
    STICK = """()=>{const q=e=>document.querySelector(e),R=e=>q(e).getBoundingClientRect(),res=q('.s-results');scrollTo(0,0);
     const max=document.documentElement.scrollHeight-innerHeight,end=R('#s-slot').bottom+scrollY;
     res.style.position='static';const flow=R('.s-results').top+scrollY,height=R('.s-results').height;res.style.position='';
     const inset=parseFloat(getComputedStyle(res).top)||0,from=Math.ceil(flow-inset),to=Math.min(max,Math.floor(end-Math.max(height+inset,innerHeight)));
     const at=new Set([0,max,from,to]);for(let y=0;y<=max;y+=40)at.add(y);
     let overlap=0,hidden=0,n=0,early=0;
     for(const y of [...at].filter(y=>y>=0&&y<=max).sort((a,b)=>a-b)){scrollTo(0,y);const c=R('.s-results'),k=R('#s-cards');overlap=Math.max(overlap,c.bottom-R('.s-below').top);
      if(y<from&&Math.abs(c.top-(flow-y))>1)early++;
      if(y>=from&&y<=to){n++;if(k.top<0||k.bottom>innerHeight)hidden++}}
     scrollTo(0,0);const top=R('#home h1').top>=0;
     return [q('.s-grid').classList.contains('s-stick'),Math.round(overlap),hidden,n,from,early,top]}"""
    BOXES = "JSON.stringify(['#s-slot','.s-results','.s-below'].map(e=>{const r=document.querySelector(e).getBoundingClientRect();return [r.x,r.y+scrollY,r.width,r.height]}))"
    for w, h_ in ((1366, 768), (900, 700), (1366, 480)):
        g = P.open(APP, w=w, h=h_); closed = g.evaluate(BOXES); g.click("#s-more"); g.evaluate("document.querySelectorAll('.s-below>details').forEach(d=>d.open=true)")
        g.wait_for_function("['s-revs','s-time'].every(i=>document.getElementById(i).dataset.state==='done')"); g.wait_for_timeout(300); r = g.evaluate(STICK)
        if h_ >= 700: ok(f"{w}x{h_}: cards in view down the whole panel, sections never covered", r[0] and r[1] <= 0 and r[2] == 0 and r[3] > 5 and r[5] == 0 and r[6], str(r))
        else: ok(f"{w}x{h_}: too short, so the page scrolls normally", not r[0] and r[1] <= 0, str(r))
        g.evaluate("document.querySelectorAll('.s-below>details').forEach(d=>d.open=false)"); g.click("#s-more"); g.evaluate("scrollTo(0,0)"); g.wait_for_timeout(300)
        ok(f"{w}x{h_}: closed again, the layout is as before", g.evaluate(BOXES) == closed and not g.evaluate("document.querySelector('.s-grid').classList.contains('s-stick')"))
    tidy_up()

    print("14. Settings without a control")
    g = at("s323-block-3-order-shared"); t = words(g, "#s-also"); ok("Disclosed by name and value", t == "Also changed: block space 3%, shared allocation.", t)
    typed(g, "accept", 70); s = cfg(g); ok("Editing a control keeps them", s["block"] == 3 and s["order"] == "shared" and words(g, "#s-also") == t and "block-3" in code(g))
    g.click("#s-reset"); P.wait(g); g.wait_for_timeout(300); ok("Reset restores them and hides the line", code(g) == "s323" and g.locator("#s-also").is_hidden())
    t = words(at("s323-fee-10-target-80"), "#s-also"); ok("Reporting-only settings are named as such", t == "Reporting only: fee 10 sat/vB, milestone target 80%.", t)
    t = words(at("s323-bL-10-bM-30-bS-60-backupPerm-0-xW-18"), "#s-also"); ok("Mixed preferences, separate backups and long delays", all(w in t for w in ("large 10%, medium 30%, small 60%", "ordinary 90%, permanent holdouts 0%", "Waystone 18 months later")), t)
    t = words(at("s323-holdMode-fixed-holdFix-8"), "#s-also"); ok("A fixed holdout share", "fixed holdouts: 8%" in t and "linked refusal" not in t, t)
    ok("An older link still opens with its settings", cfg(at("s32-accept-71"))["accept"] == 71)
    t = words(at("s323-strictUse-20"), "#s-also"); ok("strictUse is reporting only", t == "Reporting only: 20% of stronger-key BTC placed on DoubleStone’s strict address.", t)
    t = words(at("s323-expMode-free"), "#s-also"); ok("A chosen public-key rate shows its value, even at 20%", t == "Also changed: one chosen public-key rate, 20% of keys public.", t)
    bad = at("s323-accept-500"); ok("A rejected value is still reported", bad.locator("#x-badlink").is_visible())
    tidy_up()

    print("15. Headline margin and the comparison without strict defaults")
    CARD = "w=>['slow','fast'].map(k=>{const e=document.querySelector(w?'.s-card.'+k+' .s-concl':'.s-sum.'+k);return [e.querySelector(w?'.s-margin':'.s-m').textContent,e.querySelector('.s-alt').textContent]})"
    norm = lambda t: re.sub(r"\s+", " ", t)
    def cards(g, wide=True): return [[norm(t) for t in c] for c in g.evaluate(CARD, wide)]
    # exact figures from the engine: the lead over another proposal, and among W, H and D alone
    GAPS = """()=>{const S=SIMUI.settings(),P={W:'W',H:'H',HX:'H',D:'D',DX:'D'};return ['slow','fast'].map(k=>{const v=Object.fromEntries(Object.keys(P).map(o=>[o,KIND[k](sim(S,o,S.T)[S.T])]));
     const min=Math.min(...Object.values(v)),lead=Object.keys(P).filter(o=>v[o]-min<CENT),mine=lead.map(o=>P[o]),plain=['W','H','D'].map(o=>v[o]).sort((a,b)=>a-b);
     return [Math.round(Math.min(...Object.keys(P).filter(o=>!mine.includes(P[o])).map(o=>v[o]))-min),Math.round(plain.find(y=>y-plain[0]>=CENT)-plain[0])]})}"""
    PAIR, W_ = "Hashstone & DoubleStone (strict)", "Waystone"
    CASES = [("s323", [193760, 160009], [(f"≈ 190k BTC less at risk than {PAIR}", ""), (f"≈ 160k BTC less at risk than {W_}", "Without strict defaults, Waystone leads by ≈ 190k BTC.")], [None, 193075]),
        ("s323-xW-7", [59295, 1433936], [("≈ 59k BTC less at risk than Waystone", "Without strict defaults, Waystone leads by ≈ 190k BTC."), ("≈ 1.43M BTC less at risk than Waystone", "Without strict defaults, Hashstone and DoubleStone still lead by ≈ 1.08M BTC.")], [192294, 1080851]),
        ("s323-vis-30", [140217, 75144], [("≈ 140k BTC less at risk than DoubleStone (strict)", ""), ("≈ 75k BTC less at risk than Hashstone (strict)", "Without strict defaults, it’s too close to call.")], [None, None])]
    for c, gaps, text, plain in CASES:
        g = at(c); e = g.evaluate(GAPS); got = cards(g)
        ok(f"{c}: exact margins, and exact figures without strict defaults", [r[0] for r in e] == gaps and all(p_ is None or e[i][1] == p_ for i, p_ in enumerate(plain)), str(e))
        ok(f"{c}: desktop cards name the comparator", got == [list(t) for t in text], str(got))
        phone = P.open(APP + "#" + c, w=390, h=660, has_touch=True, is_mobile=True)
        ok(f"{c}: phone summaries say the same, concisely", cards(phone, False) == [[m.replace(" at risk", ""), a_] for m, a_ in text], str(cards(phone, False)))
        live = norm(words(g, "#s-live")); note = norm(copied(g))
        ok(f"{c}: announced and copied with the same words", all(m in live and m in note and (not a_ or (a_ in live and a_ in note)) for m, a_ in text), live[:300])
        ok(f"{c}: no other comparison line", (note.count("Without strict defaults") == sum(bool(a_) for _, a_ in text)))
    tidy_up()
    g = at("s323-hold-31"); got = cards(g)
    ok("hold-31: without strict defaults is reported as not settled, with no winner", "isn’t settled" in got[1][1] and "lead" not in got[1][1] and "isn’t settled" in norm(copied(g)) and not rough(g, "fast"), got[1][1])
    g = at("s323-vis-20"); ok("vis-20: the headline stays unsettled, with no second line", rough(g, "fast") and cards(g)[1][1] == "")
    g = at("s323-vis-90"); ok("vis-90: practical tie, no margin or second line", "Practical tie" in words(g, "#s-cfast") and cards(g)[1] == ["Too close to call (within 50,000 BTC)", ""], str(cards(g)))
    g = at("s323-T-6"); ok("T-6: all equal, unchanged", all("All five are equal" in words(g, i) for i in ("#s-cslow", "#s-cfast")) and [c[1] for c in cards(g)] == ["", ""])
    g = P.open(APP, w=1366, h=768); g.evaluate(WATCH); edit(g, 89); P.wait(g); g.wait_for_timeout(1000)
    ok("The second line adds no work to a settled edit", g.evaluate("calls") <= 20, str(g.evaluate("calls")))
    ok("The approved 4.0.1 introduction", words(g, ".s-lead") == "Bare k1 (standalone k1) means you can spend with k1 signatures alone. Waystone excludes it from new addresses, which may slow migration. Hashstone allows it, which may leave more BTC exposed. Strict wallet defaults could help. DoubleStone models two address types, as proposed in Stonecover. One allows bare k1 and the other excludes it. A consensus-enforced address flag could do the same.", words(g, ".s-lead"))
    tidy_up()

    print("One desktop and one phone view")
    for w, h_, extra_ in ((1366, 768, {}), (390, 660, {"has_touch": True, "is_mobile": True})):
        g = P.open(APP, w=w, h=h_, **extra_); capture(g, f"quick-{w}x{h_}.png")
        precise = at(saved_code, w, h_, **extra_)
        if w <= 860: precise.click("#s-adjust"); precise.wait_for_timeout(200)
        box = precise.locator("#s-n-bar"); box.scroll_into_view_if_needed()
        ok(f"{w}x{h_}: the full preference fits the field",
           box.input_value() == exact and box.evaluate("e=>e.scrollWidth<=e.clientWidth+1 && document.documentElement.scrollWidth<=innerWidth"))
        capture(precise, f"quick-{w}-preference.png")
        precise.context.close()
        one_line = []
        for c in ("s323-T-24-defStart-12", "s323-T-24-use-12", "s323-hold-31"):
            x = at(c, w, h_, **extra_)
            if w <= 860: x.click("#s-adjust"); x.wait_for_timeout(200)
            one_line += x.evaluate("['accept','backup'].map(k=>document.getElementById('s-s-'+k)).filter(e=>e.getBoundingClientRect().height>20).map(e=>e.textContent)")
            capture(x, f"quick-{w}-{c[5:]}.png"); x.context.close()
        ok(f"{w}x{h_}: the new status lines fit on one line", not one_line, str(one_line))
        o = P.open(APP, w=w, h=h_, **extra_)
        for ident in ("s-revs", "s-time"): section(o, ident)
        o.evaluate("document.querySelectorAll('#home .s-below details').forEach(d=>d.open=true)"); o.wait_for_timeout(300)
        ok(f"{w}x{h_}: every section open, no sideways scroll", o.evaluate("document.documentElement.scrollWidth<=innerWidth")); o.context.close()
        g.click("#x-share"); P.wait(g)
        ok(f"{w}x{h_}: the Share panel fits, its controls are reachable, and the private-preview warning stays hidden",
           g.evaluate("['x-url','x-copyurl','x-closeshare','x-post'].every(i=>{const r=document.getElementById(i).getBoundingClientRect();return r.width>0&&r.left>=0&&r.right<=innerWidth&&r.top>=0&&r.bottom<=innerHeight})") and g.locator("#x-private").is_hidden())
        capture(g, f"quick-{w}-share.png"); g.click("#x-closeshare")
        ok(f"{w}x{h_}: results on screen, no sideways scroll", g.evaluate("document.documentElement.scrollWidth<=innerWidth") and g.locator("#s-cards" if w > 860 else "#s-sums").is_visible())
    print("16. Header, explainer and credits at release viewports")
    for w, h_, extra_ in ((1366, 768, {}), (390, 660, {"has_touch": True, "is_mobile": True}), (320, 640, {"has_touch": True, "is_mobile": True})):
        g = P.open(APP, w=w, h=h_, **extra_)
        metrics = g.evaluate("""()=>{const top=document.querySelector('.x-top'),how=document.querySelector('#x-how'),share=document.querySelector('#x-share'),
          intro=document.querySelector('.s-intro'),title=intro.querySelector('h1'),a=top.getBoundingClientRect(),b=how.getBoundingClientRect(),c=share.getBoundingClientRect(),
          before=intro.getBoundingClientRect().height,head=top.getBoundingClientRect().height,display=how.style.display;
          how.style.display='none';const without=top.getBoundingClientRect().height;how.style.display=display;
          return {sameRow:Math.abs(b.top-c.top)<1&&b.right<=c.left,fit:a.left>=0&&a.right<=innerWidth&&document.documentElement.scrollWidth<=innerWidth,
            unchanged:Math.abs(head-without)<1&&before===intro.getBoundingClientRect().height,
            noOverlap:innerWidth<1200?a.bottom<=intro.getBoundingClientRect().top+1:b.left>=title.getBoundingClientRect().right-parseFloat(getComputedStyle(title).paddingRight),
            gap:getComputedStyle(document.querySelector('.s-credits')).columnGap,wrap:getComputedStyle(document.querySelector('.s-credits')).flexWrap}}""")
        ok(f"{w}x{h_}: the two header buttons stay on one row without widening or pushing the introduction",
           metrics["sameRow"] and metrics["fit"] and metrics["unchanged"] and metrics["noOverlap"], str(metrics))
        g.click("#x-how")
        dlg = g.evaluate("""()=>{const d=document.querySelector('#x-how-dialog'),r=d.getBoundingClientRect(),body=d.querySelector('.x-how-body');
          return {modal:d.matches(':modal'),fit:r.left>=0&&r.right<=innerWidth&&r.top>=0&&r.bottom<=innerHeight,
            noOverflow:d.scrollWidth<=d.clientWidth+1&&document.documentElement.scrollWidth<=innerWidth,
            bodyScrollable:body.scrollHeight>=body.clientHeight}}""")
        ok(f"{w}x{h_}: the accessible explainer fits the viewport and scrolls internally",
           dlg["modal"] and dlg["fit"] and dlg["noOverflow"] and dlg["bodyScrollable"], str(dlg))
        capture(g, f"quick-{w}-how.png")
        g.click("#x-how-close"); ok(f"{w}x{h_}: Close works", not g.locator("#x-how-dialog").is_visible())
        if w == 320:
            credits_box = g.evaluate("""()=>{const a=[...document.querySelectorAll('.s-credits a')].map(x=>x.getBoundingClientRect());
              return {stacked:a[1].top>a[0].top,wrap:getComputedStyle(document.querySelector('.s-credits')).flexWrap,
                gap:getComputedStyle(document.querySelector('.s-credits')).columnGap,overflow:document.documentElement.scrollWidth>innerWidth}}""")
            ok("320px credits stack naturally without overflow",
               credits_box == {"stacked": True, "wrap": "wrap", "gap": "24px", "overflow": False}, str(credits_box))
        g.context.close()
    print("17. 4.0.1 wording: information boxes, terminology, status lines, scenarios")
    OLD = re.compile(r"standalone[- ]k1 (preference|wallets|path)|k1-only|bare-k1|willing BTC|persuadable|eligible BTC|Everything else is at the start", re.I)
    KEYS_ = ["T", "wallet", "bar", "refuse", "accept", "bareX", "backup", "rP", "rK", "paceW", "temp", "covS", "covO", "vis", "actD"]
    FIRST = {"T": "The hypothetical date when k1 becomes insecure.", "wallet": "When wallets can create addresses, sign and recover funds.", "bareX": "Share of BTC moving to new bare k1 addresses", "bar": "The share of BTC whose owners would choose bare k1 if allowed",
             "refuse": "The share of all modelled BTC whose owners initially refuse", "accept": "With strict defaults", "backup": "The share of qualifying bare k1 BTC", "rP": "How many months after activation",
             "rK": "How many months after activation", "paceW": "How quickly owners migrate under Waystone", "temp": "The share of initial Waystone refusers", "covS": "Of the BTC in single-signer wallets",
             "covO": "Of the BTC in multisignature", "vis": "The share of owners, weighted by BTC", "actD": "How much earlier or later DoubleStone"}
    def boxes(g):
        g.click("#s-more"); got = {}
        for k in KEYS_:
            g.click(f"#s-c-{k} .s-q"); got[k] = g.locator("#s-poptext").text_content(); g.click("#s-popclose")
        return got
    g = P.open(APP, w=1366, h=768); plain = boxes(g)
    other = boxes(at("s323-T-24-defStart-12-use-12-covS-20-accept-35-hold-13-bL-10-xW-3"))
    ok("All 15 information boxes show their definition", all(plain[k].startswith(v) for k, v in FIRST.items()), str([k for k, v in FIRST.items() if not plain[k].startswith(v)]))
    ok("The boxes are static: identical under different settings, dates and availability", plain == other, str([k for k in KEYS_ if plain[k] != other[k]]))
    ok("Bare k1 is defined in the introduction, its information box and the explainer", "Bare k1 (standalone k1)" in words(g, ".s-lead") and "Bare k1 means standalone k1." in plain["bar"] and "Bare k1 means standalone k1." in words(g, "#x-how-dialog"))
    ok("The assumptions line says BTC weighting", "Owner preferences and decisions are weighted by BTC." in words(g, "#s-panel"))
    for i in ("s-revs", "s-time"): section(g, i)
    g.evaluate("document.querySelectorAll('#home details').forEach(d=>d.open=true)")
    current = g.evaluate("()=>{const c=document.getElementById('home').cloneNode(true);c.querySelectorAll('#s-fullmethod details').forEach(d=>{if(d.textContent.includes('now says N/A instead of month 0'))d.remove()});return c.textContent}")   # past release notes are history
    visible = current + words(g, "#x-how-main") + " ".join(plain.values()) + g.evaluate("[...document.querySelectorAll('#home [aria-label],#home [title],#home option')].map(e=>(e.getAttribute('aria-label')||'')+' '+e.title+' '+(e.tagName==='OPTION'?e.textContent:'')).join(' ')") + words(g, "#s-live")
    found = [m.group(0) for m in OLD.finditer(visible)]
    ok("No replaced terminology in the page, labels, charts, methods or explainer", not found, str(found[:8]))
    status = lambda g, k: words(g, "#s-s-" + k)
    g = P.open(APP, w=1366, h=768)
    ok("Starting status lines", [status(g, k) for k in ("wallet", "bar", "refuse", "accept", "backup")] == ["When wallet software is available.", "Before wallet defaults.", "Linked at 25% of bare k1 preference.", "Wallets offer it for 65% of this group’s BTC.", "A separate, stronger way to spend."])
    ok("58.5% is not on the main interface", "58.5" not in words(g, "#s-panel") + words(g, ".s-results"))
    g = at("s323-hold-13-covS-20"); ok("Linked rate and combined coverage follow the settings", status(g, "refuse") == "Linked at 13% of bare k1 preference." and status(g, "accept") == "Wallets offer it for 35% of this group’s BTC.", status(g, "refuse") + status(g, "accept"))
    g.click("#s-separate"); P.wait(g); ok("Set separately gives the fixed description", status(g, "refuse") == "Fixed share of all modelled BTC." and cfg(g)["holdMode"] == "fixed")
    g = at("s323-T-6"); ok("Nothing available: both date warnings", status(g, "accept").startswith("Strict defaults unavailable until ") and status(g, "backup").startswith("Backups unavailable until "), status(g, "accept") + status(g, "backup"))
    g = at("s323-T-24-xW-7"); ok("Where only some proposals are affected they are named", "not yet available: Waystone" in status(g, "backup"), status(g, "accept") + " | " + status(g, "backup"))
    g = at("s323-T-24-use-12-backupPerm-50"); ok("Differing backup coverage is kept beside the date warning", status(g, "backup") == "Backups unavailable until June 2029. Ordinary 90%, permanent 50%.", status(g, "backup"))
    g = at("s323-rK-4"); ok("Early bare k1 wallet note", words(g, "#s-s-rK") == "Early outputs can’t yet include a backup.")
    for ident, name, want, desc in (("waylate", "Waystone wallets ready 7 months later", "s323-xW-7", "Assume Waystone wallet support starts seven months later. The subsequent migration speed is unchanged."),
                                    ("hashlate", "Hashstone wallets ready 7 months later", "s323-xH-7", "Assume Hashstone and DoubleStone wallet support starts seven months later. Migration speed is unchanged.")):
        g = P.open(APP, w=1366, h=768); g.select_option("#s-scenario", ident); P.wait(g); g.wait_for_timeout(300); P.wait(g); h = at(want)
        ok(f"{name}: same settings code, name and description", code(g) == want and g.locator("#s-scenario option:checked").text_content() == name == h.locator("#s-scenario option:checked").text_content() and words(g, "#s-desc") == desc, code(g))
    tidy_up()
    for w, h_ in ((1366, 768), (390, 660), (320, 640)):
        extra_ = {} if w > 860 else {"has_touch": True, "is_mobile": True}
        CLIP_ = """()=>[...document.querySelectorAll('#s-panel .s-lab label,#s-panel .s-status,#s-panel .s-scentext p,#s-panel .s-link,#s-panel .s-hint')].filter(e=>e.getClientRects().length).filter(e=>{const r=e.getBoundingClientRect(),p=e.closest('#s-panel').getBoundingClientRect(),s=e.closest('.s-scentext'),c=e.closest('.s-ctl'),n=c&&c.querySelector('.s-val');
          const a=n&&e.tagName==='LABEL'?n.getBoundingClientRect():null;return r.left<p.left-1||r.right>p.right+1||(e.tagName!=='LABEL'&&e.scrollWidth>e.clientWidth+1&&e.clientWidth>0)||(s&&r.bottom>s.getBoundingClientRect().bottom+1)||(a&&r.right>a.left+1&&r.top<a.bottom&&r.bottom>a.top)}).map(e=>e.textContent)"""
        bad_ = []
        for c in ("s323", "s323-xW-7", "s323-xH-7", "s323-defStart-12", "s323-vis-30", "s323-T-24-use-12-backupPerm-50"):
            x = at(c, w, h_, **extra_)
            if w <= 860: x.click("#s-adjust"); x.wait_for_timeout(200)
            x.click("#s-more"); bad_ += x.evaluate(CLIP_)
            if not x.evaluate("document.documentElement.scrollWidth<=innerWidth && [...document.querySelectorAll('#s-sheetbody')].every(e=>e.scrollWidth<=e.clientWidth+1)"): bad_.append("sideways " + c)
            x.context.close()
        ok(f"{w}x{h_}: labels, hints and scenario descriptions are not clipped or overlapping", not bad_, str(bad_[:6]))
        x = P.open(APP, w=w, h=h_, **extra_); x.click("#x-how")
        r = x.evaluate("()=>{const b=document.querySelector('.x-how-body');const long=b.scrollHeight>b.clientHeight;b.scrollTop=b.scrollHeight;return [long,b.scrollTop>0,b.scrollWidth<=b.clientWidth+1]}")
        x.click("#x-how-close"); ok(f"{w}x{h_}: the explainer opens, scrolls to the end and closes", all(r) and not x.locator("#x-how-dialog").is_visible(), str(r))
        x.context.close()
    print("18. Mathematical overview, bar scale, links and overview scenarios")
    doc = (ROOT / "MODEL.md").read_text(encoding="utf-8")
    part = doc.split("\n## Mathematical overview\n")[1].split("\n## About the detailed sections\n")[0]
    plainly = lambda t: re.sub(r"[\s*`#|]+|(?m:^- |^\d+\. )|:?-{3,}:?", "", t)
    for w, h_ in ((1366, 768), (390, 660), (320, 640)):
        extra_ = {} if w > 860 else {"has_touch": True, "is_mobile": True}
        g = P.open(APP, w=w, h=h_, **extra_); g.evaluate(WATCH); g.context.set_offline(True)
        before = g.evaluate("JSON.stringify([location.hash,SIMUI.settings(),[...document.querySelectorAll('.s-row')].map(e=>e.dataset.v)])")
        g.click("#x-how"); g.focus("#x-ov-open"); g.keyboard.press("Enter")
        r = g.evaluate("""()=>{const o=document.getElementById('x-overview'),b=document.querySelector('.x-how-body'),h=document.getElementById('x-ov-title');
          return {start:o.firstElementChild===h&&h.textContent==='Mathematical overview'&&b.scrollTop===0&&h.getBoundingClientRect().top>=b.getBoundingClientRect().top,
            focus:document.activeElement===h,tables:o.querySelectorAll('table').length,formula:o.querySelector('pre').textContent,end:!o.textContent.includes('About the detailed sections'),
            flat:b.scrollWidth<=b.clientWidth+1&&document.documentElement.scrollWidth<=innerWidth&&[...o.querySelectorAll('table,pre')].every(e=>e.scrollWidth<=e.parentElement.clientWidth+1),text:o.textContent}}""")
        capture(g, f"quick-{w}-overview.png")
        ok(f"{w}x{h_}: the overview opens offline at its heading with focus there", r["start"] and r["focus"], str(r["start"]) + str(r["focus"]))
        ok(f"{w}x{h_}: both tables and the P and U equations, ending before the detailed sections", r["tables"] == 2 and "P = e × (old + bare)" in r["formula"] and "U = (1 − e) × (old + 0.10 × bare)" in r["formula"] and r["end"])
        ok(f"{w}x{h_}: the overview needs no sideways scrolling", r["flat"])
        if w == 1366: ok("The overview is MODEL.md's text between the two headings, nothing lost or added", plainly(r["text"]) == plainly("Mathematical overview" + part.replace("```text", "")))
        g.focus("#x-ov-back"); g.keyboard.press("Enter")
        ok(f"{w}x{h_}: keyboard return to How it works, settings and results unchanged, no calculations",
           g.evaluate("document.activeElement.id==='x-ov-open' && !document.getElementById('x-how-main').hidden && calls===0") and
           g.evaluate("JSON.stringify([location.hash,SIMUI.settings(),[...document.querySelectorAll('.s-row')].map(e=>e.dataset.v)])") == before)
        ok(f"{w}x{h_}: the scale label is visible and readable", g.locator("#s-scale").is_visible() and words(g, "#s-scale") == "Both cards use a 0–3M BTC scale" and g.evaluate("parseFloat(getComputedStyle(document.getElementById('s-scale')).fontSize)>=11"))
        g.context.close()
    g = P.open((ROOT / "index.html").as_uri() + "#s323-defStart-12", w=1366, h=768); g.evaluate(WATCH)
    snap = lambda g: g.evaluate("JSON.stringify([location.href,SIMUI.share(),SIMUI.settings(),[...document.querySelectorAll('.s-row')].map(e=>[e.dataset.so,e.dataset.v])])")
    before = snap(g)
    g.click("#x-how"); g.click("#x-ov-open"); g.click("#x-ov-back"); g.click("#x-ov-open"); g.click("#x-how-close")
    g.click("#x-how")
    ok("Reopening How it works starts on its first view", g.locator("#x-how-main").is_visible() and g.locator("#x-overview").is_hidden())
    source = g.locator('#x-how-dialog a[href*="github.com"]')
    ok("Source link: the tagged engine, new tab", source.get_attribute("href") == "https://github.com/seanothis/bitcoin-migration-simulator/blob/v4.0.0/simulator/model.js" and source.get_attribute("target") == "_blank" and source.get_attribute("rel") == "noopener noreferrer"
       and g.locator("#x-how-dialog").get_by_text("Methodology and sources").count() == 1)
    g.click("#x-how-methods"); g.wait_for_timeout(400)
    ok("Methodology opens with focus on it, not thrown back to the header", g.evaluate("document.getElementById('s-methods').open && document.activeElement===document.querySelector('#s-methods>summary') && document.querySelector('#s-methods>summary').getBoundingClientRect().top<innerHeight"))
    g.evaluate("document.getElementById('s-fullmethod').open=true"); g.click('[data-x-read="x-modeldoc"]')
    g.click("#s-backhow button")
    ok("Methodology returns to How it works", g.locator("#x-how-dialog").is_visible() and g.evaluate("document.activeElement.id==='x-how-methods'"))
    g.click("#x-how-close"); g.click("#s-methods>summary"); P.wait(g)
    ok("#s323-defStart-12: exact fragment, settings and results kept through overview and methodology", snap(g) == before and before.count("#s323-defStart-12") == 1 and g.evaluate("SIMUI.settings().defStart") == 12)
    ok("No calculations for any of it", g.evaluate("calls") == 0, str(g.evaluate("calls")))
    g.reload(); P.wait(g); ok("The link reloads to the same settings and results", snap(g) == before)
    g.context.close()
    widths = lambda g, k: g.evaluate("k=>[...document.querySelectorAll('.s-card.'+k+' .s-fill')].map(e=>parseFloat(e.style.width))", k)
    values = lambda g, k: g.evaluate("k=>Object.fromEntries([...document.querySelectorAll('.s-card.'+k+' .s-row')].map(e=>[e.dataset.so,+e.dataset.v]))", k)
    lead = lambda g, k: g.evaluate("k=>[...document.querySelectorAll('.s-card.'+k+' .s-row.lead')].map(e=>e.dataset.so).sort()", k)
    scale = lambda g: words(g, "#s-scale")
    g = P.open(APP, w=1366, h=768); g.click("#s-reset") if g.locator("#s-reset").is_enabled() else None
    slow, wide = values(g, "slow"), widths(g, "slow")
    ok("Reset at month 48 uses 0–3M", g.evaluate("SIMUI.settings().T") == 48 and "0–3M" in scale(g), scale(g))
    typed(g, "backup", 60)
    ok("Backup coverage 60%: 0–6M, identical slow amounts in bars half as wide, Waystone leads both",
       "0–6M" in scale(g) and values(g, "slow") == slow and all(abs(a - 2 * b) < 1e-3 for a, b in zip(wide, widths(g, "slow"))) and lead(g, "slow") == lead(g, "fast") == ["W"], scale(g) + str(lead(g, "fast")))
    g.click("#s-reset"); P.wait(g); ok("Reset restores 0–3M", "0–3M" in scale(g) and widths(g, "slow") == wide)
    ok("Month 6 uses 0–24M", "0–24M" in scale(at("s323-T-6")))
    g = P.open(APP, w=1366, h=768); g.select_option("#s-scenario", "waylate"); P.wait(g); g.wait_for_timeout(300); P.wait(g)
    ok("Waystone wallets 7 months later: strict Hashstone and strict DoubleStone lowest on both cards", lead(g, "slow") == lead(g, "fast") == ["DX", "HX"], str((lead(g, "slow"), lead(g, "fast"))))
    gaps = []
    for c in ("s323-vis-30", "s323-vis-30-actD-1"):
        v = values(at(c), "fast"); gaps.append(round(v["DX"] - v["HX"]))
    ok("Visibility 30%: strict DoubleStone minus strict Hashstone, fast, without and with a month's delay", gaps == [-75144, 67165], str(gaps))
    print("19. 4.1.0: exposed keys on new bare k1 addresses")
    g = P.open(APP, w=1366, h=768)
    order = g.evaluate("[...document.querySelectorAll('#s-controls .s-ctl')].map(e=>e.id.slice(4))")
    ok("New slider immediately above Usable backup coverage; preference and refusal adjacent; eight More controls", order == ["T", "wallet", "bar", "refuse", "accept", "bareX", "backup"] and g.locator("#s-adv .s-ctl").count() == 8, str(order))
    g.click("#s-c-bareX .s-q")
    ok("Static help text", g.locator("#s-poptext").text_content() == "Share of BTC moving to new bare k1 addresses whose k1 public key is already known, for example through reuse or disclosure. This rate has not been measured for the proposed P2MR address type. Lower values favour Hashstone and DoubleStone relative to Waystone. Higher values favour Waystone. Both results can change.")
    g.click("#s-popclose")
    read = lambda g: words(g, "#s-n-bareX")
    bx = lambda g: cfg(g)["bareX"]
    def gap(g, k): v = g.evaluate("k=>Object.fromEntries([...document.querySelectorAll('.s-card.'+k+' .s-row')].map(e=>[e.dataset.so,+e.dataset.v]))", k); return v["HX"] - v["W"]
    title = lambda g, k: words(g, f"#s-c{k} .s-title")
    margin = lambda g, k: words(g, f"#s-c{k} .s-margin")
    ST = "Hashstone & DoubleStone"
    CASES = [(1.0, "s323", "≈20%", ("Waystone", "190k"), (ST, "160k")), (0.2, "s323-bareX-0p2", "≈4%", (ST, "56k"), (ST, "390k")),
             (0.6, "s323-bareX-0p6", "≈12%", ("Waystone", "69k"), (ST, "270k")), (1.4, "s323-bareX-1p4", "≈28%", ("Waystone", "320k"), None),
             (1.8, "s323-bareX-1p8", "≈36%", ("Waystone", "440k"), ("Waystone", "65k"))]
    def shows(g, shown, slow, fast):
        good = read(g) == shown and title(g, "slow") == slow[0] and slow[1] in margin(g, "slow")
        if fast is None: return good and "Too close to call" in margin(g, "fast") and rough(g, "fast") and abs(-gap(g, "fast") - 47428) < 1
        return good and title(g, "fast") == fast[0] and fast[1] in margin(g, "fast")
    moved = P.open(APP, w=1366, h=768)
    for value, c, shown, slow, fast in CASES:
        x = at(c)
        ok(f"Link {c}: readout and both results", shows(x, shown, slow, fast) and code(x) == c, f"{read(x)} | {title(x,'slow')} {margin(x,'slow')} | {title(x,'fast')} {margin(x,'fast')}")
        moved.focus("#s-r-bareX"); want = round(value * 10); now = round(bx(moved) * 10)
        for _ in range(abs(want - now)): moved.keyboard.press("ArrowRight" if want > now else "ArrowLeft")
        P.wait(moved); moved.wait_for_timeout(500); P.wait(moved)
        ok(f"Slider moved to {value}: same results and settings code", bx(moved) == value and code(moved) == c and shows(moved, shown, slow, fast), f"{bx(moved)} {code(moved)} {read(moved)}")
    x = at("s323-bareX-1p4")
    fine = x.evaluate("()=>{const S=SIMUI.settings(),f=o=>KIND.fast(sim(S,o,48,undefined,16)[48]);return f('W')-f('HX')}")
    ok("1.4: fast HX advantage 47,428 monthly and 51,089 at 16 steps, with the time-step note", abs(fine - 51089) < 1 and "time step" in x.evaluate("document.getElementById('s-notes-fast').textContent"), f"{fine:.1f}")
    x = at("s323-bareX-0p2"); x.click("#x-share"); x.click("#x-copyurl"); x.wait_for_function("window.copied")
    ok("Share keeps bareX-0p2", x.evaluate("window.copied") == PUBLIC_URL + "#s323-bareX-0p2")
    x = at("s323-exp-40-expMode-free-bareX-0p5")
    ok("Chosen 40% rate at ×0.5 shows 20% and keeps the old rate", read(x) == "20%" and cfg(x)["exp"] == 40 and cfg(x)["expMode"] == "free" and "chosen public-key rate" in words(x, "#s-also"), read(x))
    x = at("s323-expMode-size-bareX-1p4")
    ok("By size: says it varies and gives the multiplier", read(x) == "×1.4" and "Varies by coin size" in words(x, "#s-s-bareX") and "Varies by coin size" in x.get_attribute("#s-r-bareX", "aria-valuetext"))
    long_ = "s323-bareX-1p2585461535175484"; x = at(long_)
    typed(x, "accept", 80); x.reload(); P.wait(x)
    ok("A between-stops value shows 25% and survives an unrelated edit and reload", bx(x) == 1.2585461535175484 and read(x) == "25%" and "Custom multiplier" in words(x, "#s-s-bareX") and "25.00%" in x.get_attribute("#s-r-bareX", "aria-valuetext") and "bareX-1p2585461535175484" in code(x), f"{bx(x)} {read(x)}")
    steps = []
    for key in ("ArrowRight", "ArrowLeft"):
        y = at(long_); y.focus("#s-r-bareX"); y.keyboard.press(key); P.wait(y); steps.append(bx(y))
    ok("Only moving the slider snaps it, to the next stop in that direction", steps == [1.3, 1.2], str(steps))
    x = at("s323-exp-50-expMode-free-bareX-3"); z = at("s323-exp-0-expMode-free-bareX-2")
    ok("Capped at 100%, and a zero old rate, show the multiplier", read(x) == "100%" and "×3" in words(x, "#s-s-bareX") and read(z) == "0%" and "×2" in words(z, "#s-s-bareX"), f"{read(x)} {read(z)}")
    x = P.open(APP, w=1366, h=768); x.focus("#s-r-bareX")
    for _ in range(4): x.keyboard.press("ArrowLeft")
    P.wait(x); x.click("#s-more")
    ok("Not counted under More assumptions or listed as Also changed", x.locator("#s-hidden").is_hidden() and x.locator("#s-also").is_hidden() and code(x) == "s323-bareX-0p6")
    csv = saved(x, "csv"); js = json.loads(saved(x, "json"))
    ok("CSV and JSON carry it", "s323-bareX-0p6" in csv and js["settings"]["bareX"] == 0.6)
    x.click("#s-reset"); P.wait(x); a = bx(x); x.click("#s-undo"); P.wait(x)
    ok("Reset and Undo include it", a == 1 and bx(x) == 0.6 and code(x) == "s323-bareX-0p6")
    x.select_option("#s-scenario", "waylate"); P.wait(x); ok("A preset starts it at 1", bx(x) == 1)
    x.focus("#s-r-bareX"); x.keyboard.press("ArrowRight"); P.wait(x); x.click("#s-restore"); P.wait(x)
    ok("Restore scenario includes it", bx(x) == 1 and code(x) == "s323-xW-7")

    print("20. 4.1.0: reference tables and timing links")
    x = P.open(APP, w=1366, h=768); x.evaluate(WATCH); x.click("#s-revs>summary"); x.wait_for_function("document.getElementById('s-revs').dataset.state==='done'")
    tables = lambda g, s: g.evaluate("s=>[...document.querySelectorAll(s+' tbody tr')].map(r=>[...r.cells].map(c=>c.textContent.replace(/ \\(.*opens in a new tab\\)/,'')))", s)
    ok("Exposure table", tables(x, "#s-ref-exposure") == [["0–4%", "Strict Hashstone", "Strict Hashstone"], ["5–10%", "Too close to call", "Strict Hashstone"], ["11–27%", "Waystone", "Strict Hashstone"], ["28–34%", "Waystone", "Too close to call"], ["35% and above", "Waystone", "Waystone"]])
    bands = x.evaluate("""()=>{const out={slow:[],fast:[]};for(let p=0;p<=60;p++){const s={...START,bareX:p/(100*pool(START).rate)},W=sim(s,'W',48)[48],H=sim(s,'HX',48)[48];
      for(const k of ['slow','fast']){const d=KIND[k](H)-KIND[k](W);out[k].push(Math.abs(d)<=50000?'T':d>0?'W':'H')}}return out}""")
    ok("Exposure table matches the frozen engine at every whole percentage to 60", "".join(bands["slow"]) == "H" * 5 + "T" * 6 + "W" * 50 and "".join(bands["fast"]) == "H" * 28 + "T" * 7 + "W" * 26, str(bands)[:80])
    calc = x.evaluate("""()=>{const rows=[];for(const m of [24,48])for(const w of [{},{xW:1},{xH:1}]){const s={...START,T:m,...w},W=sim(s,'W',m)[m],H=sim(s,'HX',m)[m];
      rows.push(['slow','fast'].map(k=>KIND[k](H)-KIND[k](W)))}return rows}""")
    say = lambda d: "Too close to call" if abs(d) <= 50000 else f"{'Waystone' if d > 0 else 'Strict Hashstone'} by {int(abs(d) / 1000 + .5)}k"
    shown = tables(x, "#s-ref-wallet")
    ok("Wallet table: all 12 entries match the engine, both dates, both breaks", [r[1:] for r in shown] == [[say(d) for d in r] for r in calc], str(shown))
    ok("Delayed Hashstone, month 48 fast: 17,879 BTC, inside the tie band", round(abs(calc[5][1])) == 17879 and shown[5][2] == "Too close to call")
    links = x.evaluate("[...document.querySelectorAll('#s-ref-wallet a')].map(a=>[a.getAttribute('href'),a.target,a.rel])")
    codes = ["s323-T-24", "s323-T-24-xW-1", "s323-T-24-xH-1", "s323", "s323-xW-1", "s323-xH-1"]
    ok("Six relative timing links, new tab, noopener", links == [["#" + c, "_blank", "noopener"] for c in codes], str(links))
    typed(x, "accept", 80); mine = code(x)
    for i, c in enumerate(codes):
        with x.context.expect_page() as popped: x.locator("#s-ref-wallet a").nth(i).click()
        y = popped.value; P.wait(y); month_ = 24 if "T-24" in c else 48
        opened = y.evaluate("[SIMUI.share(),SIMUI.settings().T]"); got = [gap(y, "slow"), gap(y, "fast")]
        ok(f"Link {c} opens offline with those settings and results; this page keeps its own", opened == [c, month_] and all(abs(a_ - b_) < .5 for a_, b_ in zip(got, calc[i])) and code(x) == mine, str(opened))
        y.close()
    x.evaluate("calls=0"); typed(x, "accept", 90)
    ok("The fixed tables need no simulations", tables(x, "#s-ref-wallet") == shown)
    x.focus("#s-r-wallet"); x.keyboard.press("ArrowRight"); P.wait(x); one = [x.input_value("#s-r-wallet"), code(x)]; x.keyboard.press("ArrowLeft"); P.wait(x)
    ok("Wallet slider still moves and restores", one == ["1", "s323-xW-1"] and x.input_value("#s-r-wallet") == "0" and code(x) == "s323", str(one))

    print("21. 4.1.0: early migration without a soft fork")
    snapshot = lambda g: g.evaluate("JSON.stringify([location.hash,SIMUI.share(),SIMUI.settings(),[...document.querySelectorAll('.s-row')].map(e=>e.dataset.v),document.getElementById('s-undo').classList.contains('on')])")
    cells = lambda g: g.evaluate("[...document.querySelectorAll('#s-e-rows tr')].map(r=>[...r.querySelectorAll('td [aria-hidden]')].map(e=>e.textContent))")
    whole_ = lambda g: g.evaluate("[...document.querySelectorAll('#s-e-rows tr')].map(r=>[...r.querySelectorAll('td')].map(e=>+e.title.replace(/\\D/g,'')))")
    heads = lambda g: g.evaluate("[...document.querySelectorAll('#s-e-rows th')].map(e=>e.childNodes[0].textContent+' | '+e.querySelector('small').textContent)")
    notice = lambda g: g.locator("#s-e-notice").is_visible()
    x = P.open(APP, w=1366, h=768); x.evaluate(WATCH)
    ok("Title visible with every section closed; one instance", x.locator("#s-early>summary").is_visible() and x.locator("#s-early").count() == 1 and x.locator("#s-early-go").count() == 1 and x.evaluate("![...document.querySelectorAll('.s-below>details')].some(d=>d.open)"))
    typed(x, "accept", 80); typed(x, "accept", 90); x.evaluate("calls=0"); typed(x, "accept", 89); closed = x.evaluate("calls"); typed(x, "accept", 90)
    ok("Closed: a settled ordinary edit uses at most 20 sim() calls and draws nothing here", 0 < closed <= 20 and x.evaluate("!document.getElementById('s-e-rows').children.length"), str(closed))
    before = snapshot(x); x.evaluate("calls=0"); x.click("#s-early>summary"); x.wait_for_timeout(150)
    ok("First opening runs four simulations", x.evaluate("calls") == 4, str(x.evaluate("calls")))
    want = [["2.39M", "2.27M", "120k"], ["2.23M", "2.12M", "112k"], ["3.44M", "3.27M", "172k"], ["3.27M", "3.11M", "164k"], ["18.09M", "17.19M", "905k"]]
    ok("All 15 example cells", cells(x) == want, str(cells(x)))
    ok("Rows, one no-upgrade row, delay wording and headers", heads(x) == ["Waystone | On time", "Hashstone | On time", "Waystone | 6 months late", "Hashstone | 6 months late", "No upgrade | by December 2030"] and words(x, "#s-e-with") == "5% early" and words(x, "#s-e-h") == "BTC at risk in a fast break in December 2030")
    ok("Summary sentence", words(x, "#s-e-story") == "Without an upgrade, early moves reduce the amount at risk by about 905,000 BTC. With an on-time upgrade the reduction is about 112,000–120,000 BTC. Most of the BTC moved early would have been protected by the upgrade anyway.", words(x, "#s-e-story"))
    w = whole_(x)
    ok("Exact figures: protected, reductions, no-upgrade remainder", words(x, "#s-e-amount").startswith("904,557 of 18.09 million") and [r[2] for r in w] == [119688, 111688, 172133, 163637, 904557] and w[4][1] == 17186584, str(w))
    ok("Delay adds 996,443 / 987,031; thresholds 30.5% / 31.7%", "adds 996,443 BTC" in words(x, "#s-e-cost") and "987,031 BTC" in words(x, "#s-e-cost") and "30.5%" in words(x, "#s-e-threshold") and "31.7%" in words(x, "#s-e-threshold"))
    body = x.locator("#s-early").text_content()
    ok("Calendar dates, no month numbers or winner labels", all(s in body for s in ("June 2028", "December 2027", "activation June 2028, wallets December 2028")) and not re.search(r"\bmonth \d|winner|lowest|\bT[-+ ]?\d", body, re.I))
    x.evaluate("calls=0"); x.focus("#s-e-q"); x.keyboard.press("ArrowRight")
    ok("Keyboard moves the share by 0.1 without new runs", words(x, "#s-e-rate") == "5.1%" and x.evaluate("calls") == 0)
    x.click("#s-e-fivem"); w = whole_(x); r5 = words(x, "#s-e-result")
    ok("5 million BTC: exact, marked 27.6%, no-upgrade 13,091,141", words(x, "#s-e-rate") == "≈ 27.6%" and words(x, "#s-e-amount").startswith("5,000,000 of") and w[4] == [18091141, 13091141, 5000000] and x.get_attribute("#s-e-fivem", "aria-pressed") == "true", str(w[4]))
    ok("5 million, 9 months: delayed case 97,413 / 134,467 above on-time", "97,413 BTC more" in r5 and "134,467 BTC more" in r5, r5)
    x.select_option("#s-e-pace", "18"); r5 = words(x, "#s-e-result")
    ok("5 million kept through pace and delay; 18 months: 659,244 / 618,620 below", "659,244 BTC less" in r5 and "618,620 BTC less" in r5 and words(x, "#s-e-amount").startswith("5,000,000 of"), r5)
    bad_ = []
    for half in (9, 18, 36):
        x.select_option("#s-e-pace", str(half))
        for delay in (1, 3, 6, 12):
            x.select_option("#s-e-delay", str(delay))
            ref = x.evaluate("""([h,d])=>{const V=pool(START).V,f=5e6/V,go=x=>['W','HX'].map(o=>KIND.fast(sim({...START,half:h,act:START.act+x},o,48)[48])),out=[...go(0),...go(d),V];return out.map(F=>[F,(1-f)*F,f*F].map(Math.round))}""", [half, delay])
            if whole_(x) != ref or words(x, "#s-e-amount")[:9] != "5,000,000" or heads(x)[2] != f"Waystone | {delay} month{'' if delay == 1 else 's'} late": bad_.append((half, delay))
    ok("Every pace and delay matches the frozen engine; singular '1 month late'", not bad_, str(bad_))
    x.click("#s-e-reset"); x.select_option("#s-e-pace", "36")
    ok("36 months: 'Some', not 'Most'", "Some of the BTC moved early" in words(x, "#s-e-story") and "Most of" not in words(x, "#s-e-story"))
    x.click("#s-e-reset"); x.click("#s-e-fivem"); x.focus("#s-e-q"); x.keyboard.press("ArrowRight")
    ok("A slider edit replaces the exact 5 million", words(x, "#s-e-rate") == "27.7%" and not words(x, "#s-e-amount").startswith("5,000,000"))
    x.click("#s-e-none")
    ok("At 0% every reduction is zero", [r[2] for r in whole_(x)] == [0] * 5 and words(x, "#s-e-story").startswith("With no early moves, there is no reduction"))
    x.fill("#s-e-q", "100"); ok("At 100% every remaining amount is zero", [r[1] for r in whole_(x)] == [0] * 5 and "zero BTC at risk" in words(x, "#s-e-cost"))
    x.click("#s-e-five"); ok("Main settings, results, link and undo untouched throughout", snapshot(x) == before)
    ok("No notice at Reset", not notice(x))
    typed(x, "backup", 60); ok("Main change shows the notice; the example is unchanged", notice(x) and cells(x) == want)
    x.click("#s-e-reset"); ok("Reset example neither creates nor dismisses the notice", notice(x))
    x.click("#s-reset"); P.wait(x); ok("Main Reset clears the notice", not notice(x))
    x.click("#s-undo"); P.wait(x); ok("Undo reset brings it back with the settings", notice(x))
    x.click("#s-reset"); P.wait(x); x.click("#s-revs>summary"); x.wait_for_function("document.getElementById('s-revs').dataset.state==='done'")
    x.locator("#s-revs [data-xtry]").first.click(); P.wait(x); a_ = notice(x); x.locator("#s-revs [data-xundo]").first.click(); P.wait(x)
    ok("Undoing an applied change clears the notice", a_ and not notice(x))
    x.select_option("#s-scenario", "defaultslate"); P.wait(x); a_ = notice(x); typed(x, "accept", 70); x.click("#s-restore"); P.wait(x); b_ = notice(x); x.click("#s-reset"); P.wait(x)
    ok("Preset and Restore show the notice", a_ and b_ and not notice(x))
    x.click("#s-e-fivem"); x.click("#s-early>summary"); typed(x, "backup", 60); x.click("#s-early>summary"); x.wait_for_timeout(150)
    ok("Reopened after a main edit: notice shown, local choice kept", notice(x) and words(x, "#s-e-amount").startswith("5,000,000"))
    x.click("#s-reset"); P.wait(x); ok("Main Reset leaves the local choices", not notice(x) and words(x, "#s-e-amount").startswith("5,000,000"))
    ok("Links with custom settings show the notice on opening", all([(lambda y: (y.click("#s-early>summary"), y.wait_for_timeout(150), notice(y))[2])(at(c)) for c in ("s323-backup-60-backupPerm-60", "s323-defStart-12")]))

    def arrived(g):
        g.wait_for_timeout(400)
        return g.evaluate("""()=>{const d=document.getElementById('s-early'),s=d.querySelector('summary'),r=s.getBoundingClientRect();
          return d.open&&document.activeElement===s&&r.top>=0&&r.bottom<=innerHeight&&s.contains(document.elementFromPoint(r.left+30,r.top+r.height/2))&&!document.getElementById('s-sheet').open}""")
    for w_, h_ in ((1366, 768), (390, 660), (320, 640)):
        extra_ = {} if w_ > 860 else {"has_touch": True, "is_mobile": True}
        for route in ("direct", "shortcut"):
            y = at("s323-defStart-12", w_, h_, **extra_); y.evaluate(WATCH); before = snapshot(y); files = (saved(y, "csv"), json.loads(saved(y, "json"))["settings"])
            y.evaluate("document.getElementById('s-downloads').open=false")
            if route == "direct": y.locator("#s-early>summary").click(); y.wait_for_timeout(150); there = y.evaluate("document.getElementById('s-early').open")
            else:
                if w_ <= 860: y.click("#s-adjust")
                y.click("#s-more"); capture(y, f"quick-{w_}-shortcut.png"); y.focus("#s-early-go"); y.keyboard.press("Enter"); there = arrived(y)
            ok(f"{w_}x{h_} {route}: the section opens" + (" with focus, in view, nothing covering it" if route == "shortcut" else ""), there)
            y.focus("#s-e-q"); y.keyboard.press("ArrowRight"); y.select_option("#s-e-delay", "12"); y.select_option("#s-e-pace", "18"); y.click("#s-e-reset")
            y.fill("#s-e-q", "20"); y.click("#s-early>summary"); y.click("#x-how"); y.click("#x-ov-open"); y.click("#x-how-close"); P.wait(y)
            same_ = snapshot(y) == before and files == (saved(y, "csv"), json.loads(saved(y, "json"))["settings"])
            y.reload(); P.wait(y)
            ok(f"{w_}x{h_} {route}: defStart=12 link, cards, settings, exports and undo unchanged, also after reload", same_ and snapshot(y) == before and y.evaluate("location.hash") == "#s323-defStart-12")
            y.context.close()
        y = P.open(APP, w=w_, h=h_, **extra_)
        if w_ > 860: y.click("#s-more"); y.click("#s-early-go"); ok("With More assumptions open the sticky cards don't cover it, twice over", arrived(y) and (y.click("#s-early-go"), arrived(y))[1])
        y.evaluate("document.querySelectorAll('.s-below>details').forEach(d=>d.open=true);document.querySelector('.s-e-how').open=true"); y.wait_for_function("document.getElementById('s-revs').dataset.state==='done'"); y.wait_for_timeout(300)
        clip = y.evaluate("""()=>[...document.querySelectorAll('#s-early label,#s-early output,#s-early button,#s-early select,#s-early table,#s-ref-exposure table,#s-ref-wallet table')].filter(e=>{const r=e.getBoundingClientRect();return r.width&&(r.left<-.5||r.right>innerWidth+.5)}).map(e=>e.id||e.textContent.slice(0,30))""")
        ok(f"{w_}x{h_}: tables and the section open with no clipping or sideways scroll", not clip and y.evaluate("document.documentElement.scrollWidth<=innerWidth"), str(clip))
        if w_ > 320 and shots:
            for sel, name in (("#s-ref-exposure", "ref-exposure"), ("#s-ref-wallet", "ref-wallet"), ("#s-early", "early")):
                y.locator(sel).screenshot(path=str(shots / f"v4.1.0-{w_}-{name}.png"))
            if w_ <= 860: y.click("#s-adjust"); y.wait_for_timeout(200)
            y.locator("#s-c-bareX").scroll_into_view_if_needed(); capture(y, f"quick-{w_}-control.png")
        y.context.close()
    ok("No script errors and no network requests", not P.errors and not P.network, str((P.errors + P.network)[:3]))
    b.close()
print(f"      elapsed {time.time() - START:.0f} s")
if shots:
    print(f"Screenshots: {shots.relative_to(ROOT) if shots.is_relative_to(ROOT) else 'temporary directory'}")
finish()
