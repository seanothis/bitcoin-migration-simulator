"""Quick check for RC5: no hidden Advanced work, nothing stale, and the seven visible corrections.
    python3 app/tests/quick.py [path to browser] [build to count calls in, for comparison]"""
import hashlib, json, re, time, tempfile
from common import *

# Optional screenshots go to a private per-run directory outside the source tree.
shots = pathlib.Path(tempfile.mkdtemp(prefix="migration-rc5-")) if os.getenv("RC5_SCREENSHOTS") else None
def capture(g, name):
    if shots: g.screenshot(path=str(shots / name))
START = time.time()
OTHER = sys.argv[2] if len(sys.argv) > 2 else None
ADV = '[data-view=analysis]'
# Counts sim() calls, and every change made inside the two hidden views. #x-warn only mirrors Simple's own time-step check.
WATCH = """()=>{const real=sim;window.calls=0;window.sim=(...a)=>{calls++;return real(...a)};window.redraws=0;
 const seen=new MutationObserver(l=>{redraws+=l.filter(m=>!(m.target.nodeType===1?m.target:m.target.parentElement).closest('#x-warn')).length});
 for(const e of document.querySelectorAll('[data-view=analysis],[data-view=method]'))seen.observe(e,{subtree:true,childList:true,characterData:true,attributes:true,attributeFilter:['style','value','aria-valuetext','aria-pressed','data-state']})}"""
SHOWN = "()=>['lead','start','barT','vSlow','vFast','meas','cost','step','hs','tor','sc'].map(i=>document.getElementById(i).textContent).concat(document.getElementById('s-accept')?.value)"

print("Frozen files")
listed = {n[2:]: h for h, n in (l.split(None, 1) for l in (ROOT / "simulator/test-results/SHA256.txt").read_text().splitlines())}
page = (ROOT / "app/index.html").read_text()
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
    ok("Loading Simple draws none of the analysis", g.evaluate("document.getElementById('lead').textContent===''&&!document.querySelector('#c1 svg').children.length&&document.documentElement.dataset.advanced==='stale'"))

    print("One settled Simple edit, acceptance 90 to 89, details closed")
    g, (calls, redraws, opened) = counted(APP)
    ok("No hidden Advanced redraws or sweeps, observed 1.5 s past settling", 0 < calls <= 20 and redraws == 0 and not opened, f"sim() calls: {calls}; changes in hidden views: {redraws}")
    if OTHER: o, (c, r, _) = counted(pathlib.Path(OTHER).resolve().as_uri()); print(f"      same edit on {OTHER}: {c} sim() calls, {r} changes in hidden views")
    g.set_viewport_size({"width": 1100, "height": 768}); g.wait_for_timeout(600); ok("Resizing in Simple redraws nothing hidden", g.evaluate("redraws") == 0, str(g.evaluate("redraws")))
    g.click(f".x-modes [data-x-view=analysis]"); P.wait(g); ok("The watcher does see the rebuild when Advanced opens", g.evaluate("redraws") > 0 and g.evaluate("document.documentElement.dataset.advanced") == "current")

    print("Each action straight after its own fresh edit")
    def fresh(v):
        g = P.open(APP, w=1366, h=768); edit(g, v); return g     # no waiting between the edit and the action
    g = fresh(81); g.click("#x-share"); g.click("#x-copyurl"); g.wait_for_function("window.copied"); url = g.evaluate("window.copied"); h = P.open(url)
    ok("Settings link copies and reopens with the edit", url.endswith("#s323-accept-81") and h.evaluate("SIMUI.settings().accept") == 81, url.split("#")[1])
    run = "k=>{document.querySelectorAll('#home details.s-detail:has([data-x-run])').forEach(d=>d.open=true);document.querySelector(`[data-x-run=${k}]`).click()}"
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
    g = fresh(85); g.click(".x-modes [data-x-view=analysis]"); P.wait(g)
    ok("Advanced opens on the edit and matches v3.2.5", g.evaluate(SHOWN)[:-1] == reference("s323-accept-85").evaluate(SHOWN)[:-1] and g.input_value("#s-accept") == "85")

    print("Rapid edits and switching back")
    g = P.open(APP, w=1366, h=768)
    for v in (80, 70, 60): edit(g, v)
    g.click(".x-modes [data-x-view=analysis]"); g.click(".x-modes [data-x-view=home]"); g.evaluate(WATCH); edit(g, 55); P.wait(g); g.wait_for_timeout(1500); P.wait(g)
    ok("Leaving mid-rebuild discards it: nothing hidden runs afterwards", g.evaluate("redraws") == 0, str(g.evaluate("redraws")))
    g.click(".x-modes [data-x-view=analysis]"); P.wait(g); g.wait_for_function("document.getElementById('x-examples').dataset.state==='done'")
    ok("Reopening Advanced shows the latest edit", g.evaluate(SHOWN)[:-1] == reference("s323-accept-55").evaluate(SHOWN)[:-1] and g.input_value("#s-accept") == "55")
    g.click(".x-modes [data-x-view=home]"); g.evaluate("document.querySelector('[data-x-view=method]').click()"); P.wait(g)
    ok("Method opens current too", g.evaluate("document.documentElement.dataset.advanced") == "current")

    for ident, path in (("model","simulator/model.js"),("state","simulator/state.js"),("checks-code","simulator/checks.js"),
                        ("x-modeldoc","MODEL.md"),("x-inputs","simulator/data/inputs.json")):
        # Exercise the actual save action in Method, not just the inline tags.
        with g.expect_download() as grab:
            g.locator(f'[data-x-save="{ident}"]').click()
        item = grab.value
        ok(f"Method downloads {path} byte for byte", item.suggested_filename == pathlib.Path(path).name and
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

    print("1. Input precision")
    for typed_rate, hold, gap, unsettled in (("2.8", 14, 50135, True), ("2.802", 14.01, 49944, False)):
        g = P.open(APP, w=1366, h=768); typed(g, "refuse", typed_rate); link = "s323-hold-" + str(hold).replace(".", "p")
        shown = [field(g, "refuse")]
        g.click(".x-modes [data-x-view=analysis]"); P.wait(g); adv = g.locator("[data-o=hold]").first.text_content(); g.click(".x-modes [data-x-view=home]"); shown.append(field(g, "refuse"))
        h = at(link); shown.append(field(h, "refuse")); v = fast(g)
        ok(f"{typed_rate}% stays distinct after blur, mode change and reload", shown == [typed_rate] * 3 and abs(cfg(g)["hold"] - hold) < 1e-9 and code(g) == link and adv == f"{hold}%", f"{shown} {code(g)} Advanced {adv}")
        ok(f"{typed_rate}%: Waystone against strict Hashstone {gap:,} BTC", round(v["HX"] - v["W"]) == gap and (rough(g, "fast") if unsettled else "Practical tie" in words(g, "#s-cfast")), words(g, "#s-cfast .s-eyebrow"))

    print("2. Feasible minimum preference")
    g = at("s323-stay-2-holdMode-fixed"); typed(g, "bar", 1); s = cfg(g); h = at(code(g)); js = json.loads(saved(h, "json"))
    ok("1% becomes 5/0.98%, refusal stays 5%, possible after reload and in JSON", 0 <= s["bM"] - 5 / .98 < 1e-9 and s["holdFix"] == 5 and h.evaluate("people(SIMUI.settings()).ok") and js["holdouts"]["possible"] and h.locator("#s-warn").is_hidden(), f"{s['bM']!r}")
    exact = str(s["bM"])
    ok("Simple gives the exact fixed-refusal minimum after blur and reload",
       field(g, "bar") == field(h, "bar") == exact and "5.1%" not in words(g, "#s-s-bar")
       and g.get_attribute("#s-r-bar", "aria-valuetext") == exact + "%", exact)
    saved_code = code(g)
    g.click(".x-modes [data-x-view=analysis]"); P.wait(g)
    keys = ("bAll", "bL", "bM", "bS")
    ok("Advanced labels and spoken values preserve the exact preference",
       all(g.locator(f"[data-o={k}]").first.text_content() == exact + "%" and
           g.locator(f"input[data-k={k}]").first.get_attribute("aria-valuetext") == exact + "%" for k in keys))
    g.click(".x-modes [data-x-view=home]"); P.wait(g)
    copy = copied(g)
    ok("All three preferences are exact in the copied text, settings code and JSON",
       all(f"{size} coins preferring bare k1: {exact}%" in copy for size in ("Large","Medium","Small"))
       and "Settings code: " + saved_code in copy and all(js["settings"][k] == s[k] for k in keys[1:]))
    typed(g, "bar", exact)
    ok("Re-entering the shown minimum after a mode switch preserves the scenario",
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
    for c in ("s323-block-3-order-shared", "s323-rot-30"):
        v = at(c).evaluate(cells); ok(f"{c}: Waystone shows 0 and the others stay positive", v[0] == "0" and all(x.endswith("M") for x in v[1:]), str(v))
    v = at("s323-minBand-3").evaluate(cells); ok("With a size cutoff the split is still withheld", v == ["–"] * 5)

    print("4. Scope of sensitivity warnings")
    g = at("s323-hold-31"); flag = words(g, "#s-cfast .s-flag"); summary = words(g, ".s-sum.fast")
    g.evaluate("window.copied=''"); g.evaluate(run, "copy"); g.wait_for_function("window.copied!==''"); text = g.evaluate("window.copied"); js = json.loads(saved(g, "json"))
    ok("hold-31: strict leaders stay settled; card and phone summary name the affected comparison", not rough(g, "fast") and "Not settled" not in words(g, ".s-card.fast") + summary and "Rough without strict defaults" in flag and "Rough without strict defaults" in summary, flag)
    ok("hold-31: copied text says the same", "Not settled" not in text and "comparison without strict defaults as rough" in text)
    ok("hold-31: the JSON warning is preserved", [w["compared"] for w in js["five_option_time_step"]] == ["options without strict defaults"])
    ok("Share text leaves settled leaders unmarked for hold-31", "(rough)" not in g.evaluate("SIMHOME.post('')"))
    g = at("s323-vis-20")
    ok("Share text flags an unsettled overall comparison and posting stays disabled", "(rough)" in g.evaluate("SIMHOME.post('')") and g.is_disabled("#x-post"))
    ok("vis-20: the overall warning remains", rough(g, "fast") and "Not a settled result" in words(g, "#s-cfast") and "Not settled" in words(g, ".s-sum.fast"))

    print("5. Fast-break help")
    g = at("s323"); g.click(".s-card.fast [data-xhelp=def-fast]")
    ok("Exact wording", g.locator("#s-poptext").text_content() == "Adds BTC whose k1 key is already public to BTC whose key is hidden but whose owner has no safe way to spend. Both count equally. Each BTC counts once. Exposure does not mean theft.")

    print("6. Assumptions against availability")
    ok("Nothing is added where both are already available", "Not " not in words(g, "#s-s-accept") + words(g, "#s-s-backup"))
    g = at("s323-T-24-defStart-12"); t = words(g, "#s-s-accept"); ok("Defaults from month 30: not yet offered, rate still shown", t == "Not offered until June 2029; then 58.5% switch." and field(g, "accept") == "90", t)
    g = at("s323-T-24-use-12"); t = words(g, "#s-s-backup"); ok("Backups from month 30: not yet usable, rate still shown", t == "Not usable until June 2029. Assumed: 90%." and field(g, "backup") == "90", t)

    print("7. New preset")
    g = P.open(APP, w=1366, h=768); names = g.evaluate("SIMHOME.presets.map(p=>p[1])")
    g.select_option("#s-scenario", "defaultslate"); P.wait(g); g.wait_for_timeout(300); P.wait(g); v = fast(g)
    ok("Added beside the six, loads defStart=12", len(names) == 7 and "Strict defaults 12 months later" in names and code(g) == "s323-defStart-12")
    ok("Month 48 fast break: Waystone 62,362 BTC below strict Hashstone", round(v["HX"] - v["W"]) == 62362)
    typed(g, "accept", 70); g.click("#s-restore"); P.wait(g); h = at("s323-defStart-12")
    ok("Restore and link reload return the preset", code(g) == "s323-defStart-12" and h.input_value("#s-scenario") == "defaultslate" and fast(h) == v)
    ok("Interface version is 4.0-rc.5", g.evaluate("SIMHOME.version") == "4.0-rc.5")

    print("One desktop and one phone view")
    for c in b.contexts[1:]: c.close()          # the pages above are finished with; keeping them all open can crash Chromium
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
        ok(f"{w}x{h_}: results on screen, no sideways scroll", g.evaluate("document.documentElement.scrollWidth<=innerWidth") and g.locator("#s-cards" if w > 860 else "#s-sums").is_visible())
    ok("No script errors and no network requests", not P.errors and not P.network, str((P.errors + P.network)[:3]))
    b.close()
print(f"      elapsed {time.time() - START:.0f} s")
if shots: print(f"Screenshots: {shots}")
finish()
