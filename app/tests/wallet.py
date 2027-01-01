"""Browser check of both pages of 5.0.0. It serves this folder on the loopback address, and every request to the public address is
intercepted and answered from the local files: nothing reaches the website. Checks of the hosted copy are not part of this file
(see test-results/REPORT.md).
    python3 app/tests/wallet.py CHROMIUM [folder for screenshots]"""
import csv, functools, http.server, io, json, re, threading, time
from common import *

SHOTS = pathlib.Path(sys.argv[2]) if len(sys.argv) > 2 else None
if SHOTS: SHOTS.mkdir(parents=True, exist_ok=True)

class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=str(ROOT)))
threading.Thread(target=server.serve_forever, daemon=True).start()
HERE = f"http://127.0.0.1:{server.server_port}/"
SITE = "https://bitcoinmigration.org/"
HOSTED = {SITE: (ROOT / "index.html"), SITE + "original/": (ROOT / "original/index.html")}
CLIP = "Object.defineProperty(navigator,'clipboard',{value:{writeText:async t=>{window.copied=t}}});window.opened=[];window.open=(...a)=>{opened.push(a)};"
READY = "document.documentElement.dataset.x==='done'"
ALL = "()=>Object.fromEntries([...document.querySelectorAll('.v-strat')].map(e=>[e.dataset.strategy,+e.dataset.path]))"
errors, requests = [], []

with sync_playwright() as p:
    b = launch(p)
    def context(w=1366, h=768, scripts="", **kw):
        c = b.new_context(viewport={"width": w, "height": h}, accept_downloads=True, **kw)
        def live(r):
            path = r.request.url.split("#")[0].split("?")[0]
            if r.request.resource_type == "document" and path in HOSTED:
                return r.fulfill(content_type="text/html; charset=utf-8", body=HOSTED[path].read_text(encoding="utf-8"))
            r.abort()
        c.route("https://**/*", live); c.add_init_script(CLIP + scripts); c.set_default_timeout(30000)
        return c
    def watch(g):
        g.on("pageerror", lambda e: errors.append(str(e)))
        g.on("console", lambda m: m.type == "error" and errors.append(m.text + " " + str(m.location.get("url", ""))))
        g.on("request", lambda r: requests.append(r.url))
    def ready(g): g.wait_for_timeout(40); g.wait_for_function(READY); g.wait_for_timeout(40)
    def open_(url=HERE, **kw):
        g = context(**kw).new_page(); watch(g); g.goto(url); ready(g); return g
    def reveal(g, k):     # opens the collapsed section a control lives in
        for panel, button in (("v-timing", "s-tm"), ("s-adv", "s-more")):
            if g.evaluate("([k,p])=>{const e=document.getElementById(p);return !!e&&e.hidden&&e.contains(document.getElementById('s-n-'+k))}", [k, panel]): g.click("#" + button)
    def number(g, k, v): reveal(g, k); x = g.locator("#s-n-" + k); x.fill(str(v)); x.press("Tab"); ready(g)
    def choose(g, k, v): reveal(g, k); g.select_option("#s-n-" + k, str(v)); ready(g)
    def opened(g, ident):
        if not g.evaluate("i=>document.getElementById(i).open", ident): g.click(f"#{ident}>summary")
    def text(g, sel): return " ".join(g.inner_text(sel).split())
    def shot(g, name, **kw):
        if SHOTS: g.screenshot(path=str(SHOTS / f"{name}.png"), **kw)
    def download(g, kind):
        if not g.evaluate("document.getElementById('s-downloads').open"): g.click("#s-downloads>summary")
        with g.expect_download() as d: g.click(f'[data-x-run="{kind}"]')
        return d.value.suggested_filename, open(d.value.path(), encoding="utf-8").read()
    def state(g): return g.evaluate("SIMUI.settings()")
    # path, slow and fast are read from the table on screen; old, moved bare and impaired from the same settings' runs
    def figures(g): return g.evaluate("""()=>{const r=WALLETPAGE.core.run(SIMUI.settings()),v=(m,id)=>+document.querySelector(`.w-matrix tr[data-metric=${m}] td[data-strategy=${id}]`).dataset.v;
        return Object.fromEntries(['A','B','C'].map(id=>[id,[r[id].legB,r[id].bareB,v('path',id),v('slow',id),r[id].stuckB,v('fast',id)].map(Math.round)]))}""")
    def cellof(g, metric, i): return " ".join(g.text_content(f".w-matrix tr[data-metric={metric}] td[data-strategy={i}]").split())
    WANT = {"A": [1794869, 2840864, 4635732, 920851, 1665987, 2586838], "B": [1794869, 1574320, 3369188, 669262, 1564492, 2233754], "C": [1794869, 2371986, 4166855, 827712, 1628413, 2456125]}

    print("Both routes, direct visits and refresh")
    g = open_()
    ok("/ is the wallet page at its starting figures", g.title().startswith("How much bitcoin could remain exposed") and figures(g) == WANT, str(figures(g)))
    g.reload(); ready(g); ok("Refresh at /", figures(g) == WANT)
    ok("Introduction and pinned draft link", g.inner_text("h1") == "How much bitcoin could remain exposed if k1 fails?" and g.get_attribute(".s-lead a", "href") == "https://github.com/BitcoinWaystone/bips/blob/e656aaba7c9838165a531de302e754f3c4307cac/bip-waystone.md")
    scope = "These figures cover the 18.09M BTC modelled pool. A further 2.02M BTC assumed never to move remains publicly exposed under every strategy. Including it increases each strategy’s exposure by the same amount."
    ok("Scope note", text(g, "#v-scope") == scope, text(g, "#v-scope"))
    ok("80% of BTC initially prefers stronger keys", "Owners of 80% of modelled BTC initially prefer stronger keys" in text(g, "#s-s-bare"))
    ok("No old proposal names in the results", not re.search("Waystone|Hashstone|DoubleStone|HX", text(g, "#v-result") + text(g, ".v-time")))
    ok("Reset shows 65% coverage, 90% acceptance, 58.5% of the flexible group", g.input_value("#s-n-cover") == "65" and g.input_value("#s-n-accept") == "90" and "58.5% of the flexible group" in text(g, "#s-s-cover"))
    opened(g, "v-brk"); g.wait_for_function("document.getElementById('v-breakdown').textContent.includes('Activation')")
    ok("Dates in the breakdown", "Activation is December 2027. A and C launch in June 2028 and B in June 2028. B’s default starts at its launch and C’s in June 2029." in text(g, "#v-breakdown"), text(g, "#v-breakdown")[:200])
    ok("Whole figures in the breakdown", all(all(f"{n:,}" in text(g, "#v-breakdown") for n in WANT[i]) for i in "ABC") and "438,885" in text(g, "#v-breakdown") and "−353,084" in text(g, "#v-breakdown"))
    ok("Changes against A are worded", "↓ 1.27M less" in cellof(g, "path", "B") and "↓ 353k less" in cellof(g, "fast", "B") and "353,084 BTC less than A" in cellof(g, "fast", "B"))
    shot(g, "desktop"); shot(g, "desktop-full", full_page=True)
    g.click("#x-other"); ready(g)
    ok("Original Comparison goes to /original/", g.url == HERE + "original/" and g.inner_text("h1") == "Which Bitcoin upgrade leaves the least BTC at risk?")
    old = g.evaluate("['slow','fast'].map(k=>Object.fromEntries([...document.querySelectorAll('.s-card.'+k+' .s-row')].map(e=>[e.dataset.so,Math.round(e.dataset.v)])))")
    ok("Original results unchanged", [old[0][o] for o in ("W", "H", "HX", "D", "DX")] == [475502, 920851, 669262, 920851, 669262] and [old[1][o] for o in ("W", "H", "HX", "D", "DX")] == [2393763, 2586838, 2233754, 2586838, 2233754])
    ok("Warning kept, new link, announcement, early migration", "17 December proposal" in text(g, ".s-notice") and "in development" not in text(g, ".s-notice") and g.inner_text("#s-current") == "Explore the current migration simulator" and g.locator("#s-early").count() == 1)
    shot(g, "original-desktop")
    g.reload(); ready(g); ok("Refresh at /original/", g.url == HERE + "original/")
    g.click("#x-current"); ready(g); ok("Current Simulator returns to /", g.url == HERE and figures(g) == WANT)
    g.go_back(); ready(g); ok("Back", g.url == HERE + "original/"); g.go_forward(); ready(g); ok("Forward", g.url == HERE)
    g.goto(HERE + "original/"); ready(g); g.click("#s-current"); ready(g); ok("The warning's link goes to /", g.url == HERE)
    for path in ("index.html", "original/index.html"):
        links = re.findall(r'href="(https?://[^"]+)"', (ROOT / path).read_text(encoding="utf-8"))
        bad_links = [u for u in links if re.search(r"[?&](utm_|ref=|fbclid|gclid|s=|t=|source=)", u)]
        ok(f"{path}: no tracking parameters in outbound links", links and not bad_links, str(bad_links))
    g.context.close()

    print("Controls, presets and explanations")
    g = open_()
    base = figures(g)
    names = g.evaluate("[...document.querySelectorAll('#s-scenario option:not([disabled])')].map(o=>o.textContent)")
    ok("Six presets", sorted(names) == sorted(["Starting assumptions", "B launches 3 months late", "60% usable fallbacks", "Slower migration · 18 months", "Low bare-k1 preference (5%)", "All new bare-k1 keys exposed"]), str(names))
    ok("Five main controls in order, two timing, seven more", g.evaluate("['#s-controls','#v-timing','#s-adv'].map(s=>[...document.querySelectorAll(s+' .s-ctl')].map(e=>e.id.slice(4)))") == [["ready", "T", "half", "cover", "backup"], ["extra", "delay"], ["bare", "accept", "act", "hold", "later", "barePct", "block"]] and g.locator("#s-adv").is_hidden() and g.locator("#v-timing").is_hidden() and "B launches on time. C adds defaults after 12 months." in text(g, "#v-tmini"))
    for preset, change in (("few", {"bare": 5}), ("known", {"barePct": 100}), ("slip3", {"extra": 3}), ("fallback60", {"backup": 60}), ("slow18", {"half": 18})):
        g.select_option("#s-scenario", preset); ready(g); s = state(g)
        d = g.evaluate("WALLETPAGE.core.DEFAULTS")
        ok(f"Preset {preset} starts from reset and changes only its setting", {k: v for k, v in s.items() if v != d[k]} == change and bool(text(g, "#s-desc")), str(s))
    g.select_option("#s-scenario", "slip3"); ready(g); f = figures(g)
    ok("Three-month preset: B+3 figures, A and C unchanged", f["B"] == [2261393, 1553564, 3814957, 757810, 1936681, 2694492] and f["A"] == base["A"] and f["C"] == base["C"], str(f))
    ok("Signs are right: less path and public, more fast", "↓ 821k less" in cellof(g, "path", "B") and "↓ 163k less" in cellof(g, "slow", "B") and "↑ 108k more" in cellof(g, "fast", "B"))
    g.select_option("#s-scenario", "start"); ready(g); choose(g, "delay", 6); f = figures(g)
    ok("C's delay changes C only", f["A"] == base["A"] and f["B"] == base["B"] and f["C"] != base["C"])
    choose(g, "delay", 0); f = figures(g); ok("Both delays zero: B and C the same, and said so", f["B"] == f["C"] and "B and C are the same policy" in text(g, "#v-why"))
    g.click("#s-reset"); ready(g); number(g, "cover", 40)
    ok("Coverage override applies to B and C", g.evaluate("(()=>{const s=WALLETPAGE.core.settings(SIMUI.settings(),'C');return [s.covS,s.covO]})()") == [40, 40] and figures(g)["A"] == base["A"])
    number(g, "backup", 100)
    ok("The fallback control sets all three backup inputs", g.evaluate("(()=>{const s=WALLETPAGE.core.settings(SIMUI.settings(),'A');return [s.backup,s.backupPub,s.backupPerm]})()") == [100, 100, 100])
    g.click("#s-reset"); ready(g); choose(g, "T", 12)
    why = text(g, "#v-why"); f = figures(g)
    ok("Before wallets: balances shown and explained", "start with the same balances" in why and "June 2028" in text(g, "#v-timeframe") and "no BTC has moved" in text(g, "#v-timeframe") and text(g, "#v-line") == "Wallet defaults have had no effect yet." and "No moves" in text(g, "#v-take") and f["A"] == f["B"] == f["C"] and f["A"][2] > 18000000, why)
    choose(g, "T", 30); ok("Before C's default: explained with its date", "June 2029" in text(g, "#v-why") and figures(g)["C"] == figures(g)["A"])
    choose(g, "T", 1); ok("First date works", figures(g)["A"] == figures(g)["C"]); choose(g, "T", 120); ok("Last date works", "December 2036" in text(g, "#v-snapshot"))
    g.click("#s-reset"); ready(g); number(g, "block", 2); choose(g, "ready", 0)
    ok("Low block space and immediate wallets work", figures(g)["A"][2] > base["A"][2] - 3000000 and "December 2027" in text(g, "#v-timeframe") and "Block space limits" in text(g, "#v-timeframe") and text(g, "#s-hidden") == "1 changed")
    g.click("#s-reset"); ready(g); before = state(g); number(g, "bare", 30); g.click("#s-reset"); ready(g); g.click("#s-undo"); ready(g)
    ok("Reset then Undo", state(g)["bare"] == 30 and state(g) != before); g.click("#s-reset"); ready(g)

    print("Chart, sensitivity, warnings")
    ok("Opens on fast-break differences: B and C, marker, readout, zero line and tie band", g.input_value("#v-measure") == "fast" and g.input_value("#v-view") == "diff" and g.locator("#v-chart path[data-series]").count() == 2 and g.get_attribute("#v-chart .s-selected", "data-month") == "48" and g.locator("#v-chart .w-zero").count() == 1 and g.locator("#v-chart .w-band").count() == 1 and "within 50,000 BTC of A" in text(g, "#v-disclaim") and "353k BTC less" in text(g, "#v-legend"), text(g, "#v-legend"))
    g.select_option("#v-view", "total"); ok("Totals show three series from zero", g.locator("#v-chart path[data-series]").count() == 3 and "0" in g.locator("#v-chart .t-y").all_text_contents() and all(n in text(g, "#v-legend") for n in ("No strong defaults", "Strong defaults from launch", "Strong defaults after 12 months")), text(g, "#v-legend"))
    ok("Overlaps named", "A and B match through June 2028" in g.text_content("#v-overlap") and "A and C match through June 2029" in g.text_content("#v-overlap"), g.text_content("#v-overlap"))
    opened(g, "v-data")
    for k, label, caption in (("slow", "Slow-break", "Slow break"), ("fast", "Fast-break", "Fast break"), ("path", "Spendable with k1 alone", "BTC still spendable")):
        g.select_option("#v-measure", k); ok(f"Measure {k}: chart label and table follow", label in g.get_attribute("#v-chart", "aria-label") and caption in g.text_content("#v-table caption"))
    ok("Chart data has every month, the selected one marked", g.locator("#v-table tbody tr").count() == 121 and "December 2030 (selected)" in g.text_content("#v-table"))
    g.select_option("#v-view", "diff"); ready(g); ok("Chart choices survive a settings change", (number(g, "cover", 40), g.input_value("#v-measure"), g.input_value("#v-view"))[1:] == ("path", "diff")); g.click("#s-reset"); ready(g)
    g.click("#s-revs>summary"); g.wait_for_selector("#v-sens tbody tr")
    sens = g.evaluate("[...document.querySelectorAll('#v-sens tbody tr')].map(r=>[+r.dataset.extra,Math.round(r.dataset.a),Math.round(r.dataset.c)])")
    fast = {0: 2233754, 1: 2375884, 2: 2529166, 3: 2694492}
    ok("Sensitivity 0 to 3 months against A and C", [s[0] for s in sens] == [0, 1, 2, 3] and all(abs(a - (fast[k] - 2586838)) <= 1 and abs(c - (fast[k] - 2456125)) <= 1 for k, a, c in sens), str(sens))
    ok("No rough warning at reset", g.locator(".v-rough.on").count() == 0)
    link = g.evaluate("WALLETPAGE.core.pack({...WALLETPAGE.core.DEFAULTS,hold:9,block:4,extra:2})")
    g.goto(HERE + "#" + link); ready(g)
    ok("A result that changes at 16 steps is marked, monthly figures kept", g.locator(".v-rough.on").count() > 0 and figures(g)["B"][5] == round(g.evaluate("(()=>{const r=WALLETPAGE.core.run(SIMUI.settings()).B;return r.slowB+r.stuckB})()")), text(g, "#v-result .v-rough.on"))
    g.click("#s-reset"); ready(g)
    g.focus("#v-brk>summary"); g.keyboard.press("Enter"); g.wait_for_selector("#v-breakdown table")
    ok("Whole BTC from the keyboard", "4,635,732" in text(g, "#v-breakdown") and "2,233,754" in text(g, "#v-breakdown")); g.keyboard.press("Enter")
    ok("Whole values are also in the accessible text", "4,635,732 BTC" in g.text_content("#v-matrix"))

    print("Help, keyboard")
    reveal(g, "extra"); reveal(g, "bare")
    for i in range(g.locator("[data-xhelp]").count()):
        x = g.locator("[data-xhelp]").nth(i)
        if not x.is_visible(): continue
        x.focus(); g.keyboard.press("Enter")
        if not (g.locator("#s-pop").is_visible() and len(text(g, "#s-poptext")) > 30): ok("Info box " + x.get_attribute("data-xhelp"), False)
        g.keyboard.press("Escape")
    ok("Info boxes open and close from the keyboard", g.locator("#s-pop").is_hidden())
    g.focus("#s-r-bare"); g.keyboard.press("ArrowRight"); ready(g); ok("A slider moves with the arrow keys", state(g)["bare"] == 21); g.click("#s-reset"); ready(g)
    g.focus("#x-other"); seen = []
    for _ in range(90): g.keyboard.press("Tab"); seen.append(g.evaluate("document.activeElement.id"))
    ok("Tab reaches the controls", all(i in seen for i in ("x-how", "x-share", "s-scenario", "s-r-ready", "s-r-T", "s-r-half", "s-r-backup", "s-tm", "s-r-delay", "s-more", "s-r-bare", "v-measure", "v-view")), str(seen))
    g.click("#x-how"); how = text(g, "#x-how-dialog")
    ok("How it works: date, draft and footnote, limits", "30 December 2026" in how and "footnote 7" in how and "draft" in how and "does not predict activation" in how and g.locator('#x-how-dialog a[href="https://github.com/BitcoinWaystone/bips/blob/e656aaba7c9838165a531de302e754f3c4307cac/bip-waystone.md"]').count() == 1)
    ok("40% and 65% contrasted, never-move amount", "136k BTC less" in how and "6.66M for A, 5.39M for B, 6.19M for C" in how, text(g, "#v-how-gap"))
    g.click("#x-ov-open"); worked = text(g, "#v-worked")
    ok("Mathematical overview with a worked example", g.locator("#x-overview").is_visible() and "4,635,732" in worked and "2,233,754" in worked)
    shot(g, "overview"); g.click("#x-ov-back"); ok("Back to How it works", g.locator("#x-how-main").is_visible()); g.keyboard.press("Escape")
    ok("Escape closes it", not g.evaluate("document.getElementById('x-how-dialog').open"))
    ok("Early migration and old reversal helpers are not on the new page", g.locator("#s-early, .s-try, #s-rev-slow").count() == 0)

    print("Downloads")
    g.select_option("#s-scenario", "slip3"); ready(g); choose(g, "delay", 8)
    name, body = download(g, "json"); d = json.loads(body)
    ok("JSON: versions, units, month, delays", (d["version"], d["model"], d["selected_month"], d["release_delay_b_months"], d["default_delay_c_months"]) == ("5.0.0", "3.2.5", 48, 3, 8) and d["units"] and name.endswith(".json"))
    ok("JSON: every month to 120 for three strategies, and the warnings", all(len(d["monthly"][i]) == 121 for i in "ABC") and isinstance(d["numerical_warnings"], list) and [s["strong_default"] for s in d["strategies"]] == [None, "September 2028", "February 2029"], str([s["strong_default"] for s in d["strategies"]]))
    same = g.evaluate("""d=>['A','B','C'].every(id=>{const s=d.strategies.find(x=>x.id===id),r=sim(d.engine_settings[id],s.engine_option,120);
        return d.monthly[id].every((m,t)=>m.k1_only_path===r[t].pathB&&m.old===r[t].legB&&m.migrated_bare===r[t].bareB&&m.fast_break===r[t].slowB+r[t].stuckB)})""", d)
    ok("JSON reproduces the three runs from direct engine calls", same)
    name, body = download(g, "csv"); rows = list(csv.reader(io.StringIO(body)))
    data = [r for r in rows if len(r) == 11 and r[2] in ("A", "B", "C") and r[0].isdigit()]
    at = {r[2]: r for r in data if r[0] == "48"}
    ok("CSV: metadata, settings and all months, equal to the JSON", ["version", "5.0.0"] in rows and ["model", "3.2.5"] in rows and ["setting", "extra", "3"] in rows and ["setting", "delay", "8"] in rows and len(data) == 363 and all(float(at[i][5]) == d["monthly"][i][48]["k1_only_path"] for i in "ABC"), name)

    print("Links, storage, legacy redirect")
    g.click("#x-share"); url = g.input_value("#x-url")
    ok("Preview share link stays in the preview", url.startswith(HERE + "#wallet-v1-") and "works only in this preview" in text(g, "#x-private") and g.is_disabled("#x-post"), url)
    g.click("#x-copyurl"); g.wait_for_function("window.copied")
    ok("Copy gives that link", g.evaluate("window.copied") == url)
    want = state(g); f = figures(g)
    h = open_(url); ok("The copied link restores the settings", state(h) == want and figures(h) == f); h.reload(); ready(h); ok("And survives a refresh", state(h) == want)
    number(h, "bare", 33); ok("An edit replaces the link in the address", "#" not in h.url); h.reload(); ready(h); ok("Saved settings survive a refresh", state(h)["bare"] == 33)
    h.click("#s-reset"); ready(h); h.reload(); ready(h); ok("Reset after a saved link stays reset", state(h) == h.evaluate("WALLETPAGE.core.DEFAULTS"))
    h.goto(url); ready(h); h.evaluate("location.hash='wallet-v1-T-60'"); ready(h)
    ok("A link typed into the open page applies, over stored settings", state(h)["T"] == 60 and state(h)["extra"] == 0)
    ok("Own storage key", h.evaluate("localStorage.getItem('bitcoin-migration-wallet-v1')") == "wallet-v1-T-60" and h.evaluate("localStorage.getItem('sim-v323')") is None)
    h.goto(HERE + "#wallet-v1-T-999-nonsense-1"); h.reload(); ready(h); ok("A damaged link warns", h.locator("#x-badlink").is_visible() and "not the sender" in text(h, "#x-badtext"))
    h.goto(HERE + "#wallet-v9-T-3"); h.reload(); ready(h); ok("A later format warns", h.locator("#x-badlink").is_visible() and "wallet-v9" in text(h, "#x-badtext"))
    h.context.close(); g.context.close()
    for frag in ("s323", "s32-hold-14", "s31-hold-14", "s9-nonsense", "s323-T-24-hold-14p01-defStart-12-bareX-0p2"):
        c = context(); g = c.new_page(); watch(g)
        g.goto(HERE + "original/"); ready(g); g.evaluate("localStorage.clear();localStorage.setItem('sim-v32','keep-v32');localStorage.setItem('bitcoin-migration-wallet-v1','wallet-v1-T-60')")
        g.goto(HERE + "?utm_source=x#" + frag); g.wait_for_url("**/original/**"); ready(g)
        ok(f"#{frag[:24]} goes to /original/ with query and fragment", g.url == HERE + "original/?utm_source=x#" + frag, g.url)
        ok("…without touching new settings", g.evaluate("localStorage.getItem('bitcoin-migration-wallet-v1')") == "wallet-v1-T-60")
        g.reload(); ready(g); ok("…stays there on refresh", g.url.endswith("original/?utm_source=x#" + frag))
        if frag.startswith(("s31", "s9")): ok("…and the original page warns about the old format", "saved by another version" in g.text_content("#x-toast"))
        c.close()
    g = open_(); g.evaluate("localStorage.setItem('sim-v323','keep-323')"); number(g, "bare", 40); g.evaluate("location.hash='s323-T-24'"); g.wait_for_url("**/original/#s323-T-24"); ready(g)
    ok("A legacy fragment arriving on the open page is also routed", g.evaluate("SIMUI.settings().T") == 24)
    g.go_back(); ready(g); ok("Back does not bounce or loop", g.url.startswith(HERE) and "original" not in g.url)
    ok("New settings were not overwritten by it", state(g)["bare"] == 40 and state(g)["T"] == 48)
    g.context.close()
    g = open_(HERE + "original/"); number(g, "accept", 70); g.click("#x-share"); url = g.input_value("#x-url")
    ok("Original page: preview link stays on /original/ in preview", url == HERE + "original/#s323-accept-70" and g.is_disabled("#x-post"), url)
    g.click("#s-reset"); g.goto(url); g.reload(); ready(g); ok("It reopens there", g.evaluate("SIMUI.settings().accept") == 70)
    for kind in ("csv", "json"):
        name, body = download(g, kind); ok(f"Original {kind} export works", len(body) > 200, name)
    g.click("#x-how"); g.click("#x-ov-open"); ok("Original help and overview open", g.locator("#x-overview").is_visible()); g.context.close()

    print("Canonical sharing on the live address (intercepted)")
    for base_url, start in ((SITE, "#wallet-v1"), (SITE + "original/", "#s323")):
        g = open_(base_url); g.click("#x-share")
        ok(f"{base_url}: canonical link, Share on X available", g.input_value("#x-url") == base_url + start and not g.is_disabled("#x-post"), g.input_value("#x-url"))
        g.click("#x-post"); g.wait_for_timeout(100)
        if base_url == SITE:
            post = g.evaluate("new URL(opened[0][0]).searchParams.get('text')")
            ok("X draft: figures and canonical link, within 280", SITE + "#wallet-v1" in post and "3.37M" in post and len(post.replace(SITE + "#wallet-v1", "x" * 23)) <= 280, repr(post))
        g.context.close()

    print("One coverage setting")
    g = open_()
    def stored(g): return g.evaluate("localStorage.getItem('bitcoin-migration-wallet-v1')")
    start = figures(g)
    number(g, "cover", 40); low = figures(g); ok("40%: preset recognised, saved and changed", stored(g) == "wallet-v1-cover-40" and g.input_value("#s-scenario") == "custom" and not g.is_disabled("#s-reset") and low["B"] != start["B"])
    d = json.loads(download(g, "json")[1]); ok("40%: export says overridden", d["settings"]["cover"] == 40 and d["settings"]["coverage_override"] is True and d["engine_settings"]["B"]["covS"] == d["engine_settings"]["B"]["covO"] == 40)
    number(g, "cover", 65)
    ok("Back to 65: the starting state again", stored(g) == "wallet-v1" and g.input_value("#s-scenario") == "start" and g.is_disabled("#s-reset") and figures(g) == start)
    d = json.loads(download(g, "json")[1]); ok("65: export is not overridden", d["settings"]["cover"] == 65 and d["settings"]["coverage_override"] is False)
    g.reload(); ready(g); ok("65 after reload", g.input_value("#s-n-cover") == "65" and figures(g) == start)
    number(g, "cover", 40); g.reload(); ready(g); ok("40 after reload", g.input_value("#s-n-cover") == "40" and figures(g) == low)
    g.click("#s-reset"); ready(g); ok("Reset gives 65", state(g)["cover"] == 65); g.click("#s-undo"); ready(g); ok("Undo gives back 40", state(g)["cover"] == 40 and figures(g) == low)
    number(g, "cover", 0); g.reload(); ready(g); ok("Zero is kept", g.input_value("#s-n-cover") == "0" and stored(g) == "wallet-v1-cover-0" and figures(g)["B"] == figures(g)["A"])
    g.evaluate("localStorage.setItem('bitcoin-migration-wallet-v1','wallet-v1-cover-65')"); g.goto(HERE); g.reload(); ready(g)
    ok("A saved explicit 65 is the starting setting", figures(g) == start and g.input_value("#s-scenario") == "start" and stored(g) == "wallet-v1")
    g.goto(HERE + "#wallet-v1-cover-65"); g.reload(); ready(g); ok("So is a 65 in a link", figures(g) == start and g.is_disabled("#s-reset"))
    ok("No hidden split in the help", not re.search("80% and 50%|each hold half", g.content()))

    print("Precision and links")
    g.click("#s-reset") if not g.is_disabled("#s-reset") else None; ready(g)
    number(g, "backup", "0.0000001")
    ok("0.0000001% fallback is refused with a message and nothing changes", g.is_visible("#v-err-backup") and "two decimal places" in text(g, "#v-err-backup") and g.input_value("#s-n-backup") == "90" and state(g)["backup"] == 90 and stored(g) == "wallet-v1")
    for v in ("0", "0.01", "65.25", "100"):
        for k in ("backup", "cover"):
            number(g, k, v); n = float(v)
            d = json.loads(download(g, "json")[1]); g.click("#x-share"); url = g.input_value("#x-url"); g.click("#x-closeshare")
            rows = list(csv.reader(io.StringIO(download(g, "csv")[1])))
            h = open_(url)
            agree = [float(g.input_value("#s-n-" + k)), float(g.input_value("#s-r-" + k)), state(g)[k], d["settings"][k], d["engine_settings"]["B"]["backup" if k == "backup" else "covS"], float(next(r[2] for r in rows if r[:2] == ["setting", k])), state(h)[k]]
            ok(f"{k} {v}%: field, slider, calculation, JSON, CSV and link agree", all(a == n for a in agree) and figures(h) == figures(g) and stored(g) == g.evaluate("SIMUI.share()") and g.is_hidden("#v-err-" + k), str(agree))
            h.context.close(); g.click("#s-reset") if not g.is_disabled("#s-reset") else None; ready(g)
    number(g, "bare", "20.125"); ok("Three places are refused too", g.is_visible("#v-err-bare") and state(g)["bare"] == 20)
    number(g, "barePct", "1.005"); ok("And on key exposure", g.is_visible("#v-err-barePct") and state(g)["barePct"] is None)
    number(g, "barePct", "1.25"); ok("The message clears on the next change", g.is_hidden("#v-err-barePct") and state(g)["barePct"] == 1.25)
    number(g, "bare", "65.25"); reveal(g, "bare"); g.focus("#s-r-bare"); g.keyboard.press("ArrowRight"); ready(g); ok("The slider returns to whole steps from a finer value", state(g)["bare"] == 66, str(state(g)["bare"]))
    g.goto(HERE + "#wallet-v1-backup-0p0000001"); g.reload(); ready(g); ok("A link with excess precision warns and is not applied", g.is_visible("#x-badlink") and "two decimal places" in text(g, "#x-badtext") and state(g)["backup"] == 90)
    g.goto(HERE + "#wallet-v1-half-9p25"); g.reload(); ready(g)
    shown = g.evaluate("(e=>[e.value,e.selectedOptions[0]?.textContent])(document.getElementById('s-n-half'))")
    ok("A 9.25-month link shows a matching option", shown == ["9.25", "Half in 9.25 months"] and g.input_value("#s-r-half") == "9.25" and state(g)["half"] == 9.25 and stored(g) == "wallet-v1-half-9p25", str(shown))
    d = json.loads(download(g, "json")[1]); g.click("#x-share"); ok("…and exports and shares it", d["settings"]["half"] == 9.25 and g.input_value("#x-url").endswith("#wallet-v1-half-9p25")); g.click("#x-closeshare")
    g.reload(); ready(g); ok("…after reload too", g.input_value("#s-n-half") == "9.25")
    choose(g, "half", 12); ok("Choosing a whole month removes the extra option", g.locator("#s-n-half option").count() == 71)
    g.goto(HERE + "#wallet-v1-half-9p5"); g.reload(); ready(g); ok("Half months are ordinary choices", g.input_value("#s-n-half") == "9.5" and g.locator("#s-n-half option").count() == 71)
    g.context.close()

    print("Finer-step warnings on the delay table")
    g = open_()
    g.evaluate("()=>{window.rowRuns=0;const M=WALLETPAGE.core,real=M.sensitivity;M.sensitivity=(...a)=>{rowRuns++;return real(...a)}}")
    number(g, "accept", 49); g.wait_for_timeout(300)
    ok("Table rows are not run while it is closed", g.evaluate("rowRuns") == 0 and g.locator("#v-sens table").count() == 0)
    def table(g): g.wait_for_selector('#v-sens table[data-checked="true"]'); ready(g)
    def cell(g, row, col): return text(g, f'#v-sens tr[data-extra="{row}"] td:nth-of-type({col})')
    g.click("#s-revs>summary"); table(g)
    ok("Acceptance 49: the one-month B against A cell is marked, in whole BTC", cell(g, 1, 1) == "50,486 less * 49,297 less · tie at 16 steps per month" and g.locator('#v-sens tr[data-extra="1"] td.v-flag').count() == 1, cell(g, 1, 1))
    ok("…while the selected delay is zero and the selected warnings are separate", state(g)["extra"] == 0 and "49,297" not in text(g, "#v-rough-fast") and "Vary B’s release delay and keep the migration pace the same." in text(g, "#s-revs"))
    g.click("#s-reset"); ready(g); number(g, "bare", 26); table(g)
    ok("Preference 26: the three-month row changes from 7 less to 2,833 more", cell(g, 3, 1) == "7 less · tie * 2,833 more · tie at 16 steps per month", cell(g, 3, 1))
    shot(g, "sensitivity-warning", full_page=True)
    for v in (30, 45, 49):
        x = g.locator("#s-n-accept"); x.fill(str(v)); x.press("Tab")     # no waiting between changes
    g.click("#s-reset"); x = g.locator("#s-n-accept"); x.fill("49"); x.press("Tab"); ready(g); table(g); g.wait_for_timeout(400)
    ok("Rapid changes leave only the latest results", cell(g, 1, 1).startswith("50,486 less *") and "*" not in cell(g, 3, 1), cell(g, 1, 1) + " | " + cell(g, 3, 1))
    every = g.evaluate("""()=>{const M=WALLETPAGE.core,w=SIMUI.settings(),a=M.sensitivity(w),b=M.sensitivity(w,16),rows=[...document.querySelectorAll('#v-sens tbody tr')];
        return rows.every((tr,i)=>['vsA','vsC'].every((k,j)=>tr.children[j+1].classList.contains('v-flag')===(M.classify(a[i][k])!==M.classify(b[i][k]))&&+tr.dataset[j?'c':'a']===a[i][k]))}""")
    ok("All eight cells are marked exactly where monthly and 16 steps disagree, with monthly values kept", every)
    g.click("#s-reset"); ready(g); table(g); ok("At reset no row is marked", g.locator("#v-sens td.v-flag").count() == 0 and "No row here changes" in text(g, "#v-sens"))
    g.context.close()

    print("Help wording")
    g = open_(); g.click("#x-how"); how = text(g, "#x-how-dialog"); g.click("#x-how-close")
    ok("Launch timing, acceptance and later upgrades", all(t in how for t in ("Within each strategy, both kinds of key launch together. B can delay its whole release. C delays only the default.", "90% of those reached by a default accept it, equivalent to 58.5% of the flexible group initially preferring bare k1", "later-upgrade rate applies to eligible flexible bare-k1 balances")))
    ok("Effective uptake beside coverage", text(g, "#s-s-cover") == "Wallets preselect stronger keys for 65% of eligible BTC. At 90% acceptance, 58.5% of the flexible group initially preferring bare k1 switches.")
    g.context.close()

    print("The headline and what remains")
    g = open_()
    def headline(g): return text(g, "#v-take")
    ok("Fixed heading and reset result", text(g, "#v-head") == "Fast-break exposure" and text(g, "#v-snapshot") == "December 2030 · 18.09M BTC pool" and headline(g) == "↓ 14% 353k BTC less Strong defaults from launch (B) vs no strong defaults (A) 80% of B’s remaining exposure is on old addresses." and g.get_attribute("#v-take .res-stat", "data-tone") == "less", headline(g))
    for settings, cut, share, where in (("half-18", "4%", "94%", "on old addresses"), ("T-24", "1%", "98%", "on old addresses"), ("T-84", "37%", "78%", "on bitcoin that moved but kept bare k1")):
        g.goto(HERE + "#wallet-v1-" + settings); g.reload(); ready(g)
        ok(f"{settings}: {cut} less and {share} {where}", text(g, "#v-take .res-stat b").endswith(cut) and f"{share} of B’s remaining exposure is {where}." in text(g, "#v-sub"), headline(g))
    g.click("#s-reset"); ready(g); g.select_option("#v-measure", "slow"); ok("The chart choice doesn't change the result", "14%" in headline(g)); g.select_option("#v-measure", "fast")
    ok("Split of B's fast break", [round(float(g.get_attribute(i, "data-v"))) for i in ("#v-left", "#v-right")] == [1794869, 438885] and "80%" in text(g, "#v-left") and "20%" in text(g, "#v-right") and "Of 1,574,320 BTC that moved and kept bare k1, 438,885 count here." in text(g, "#v-source"))
    ok("Migrated part equals bareB minus safeB, at several settings", g.evaluate("""()=>{const M=WALLETPAGE.core;return [{},{backup:0},{backup:100},{T:12},{block:2},{bareX:3},{extra:3}].every(x=>{const r=M.run({...M.DEFAULTS,...x}).B;return Math.abs(r.slowB+r.stuckB-r.legB-(r.bareB-r.safeB))<1e-3})}"""))
    ok("Progress and what it leaves", "30 months to migrate from June 2028. Half the remaining eligible BTC moves every 9 months. The main comparison assumes the same pace after launch." in text(g, "#v-timeframe") and "90.1% moved · 16.30M" in text(g, "#v-progress") and "1.79M" in text(g, "#v-progress"), text(g, "#v-timeframe") + " | " + text(g, "#v-progress"))
    ok("Moved is not the same as protected", "81.4% of the pool has no k1-only path left" in text(g, "#v-bridge") and "1.57M" in text(g, "#v-bridge") and "BTC moved but kept that option." in text(g, "#v-bridge") and "1,574,320 BTC moved" in " ".join(g.text_content("#v-bridge").split()), text(g, "#v-bridge"))
    for backup, extra, want in ((80, 0, -454580), (80, 3, 4495), (60, 0, -657571), (60, 3, -201823)):
        g.goto(HERE + f"#wallet-v1-backup-{backup}" + (f"-extra-{extra}" if extra else "")); g.reload(); ready(g)
        got = round(figures(g)["B"][5]) - round(figures(g)["A"][5])
        ok(f"Fallback {backup}%, B {extra} months late: B minus A {want:+,}", abs(got - want) <= 1 and ((abs(want) <= 50000) == ("Tie" in headline(g))), f"{got:+,} {headline(g)}")
    g.goto(HERE + "#wallet-v1-extra-3"); g.reload(); ready(g)
    ok("Delayed B: 4% more, how late, and the opposing slow result", text(g, "#v-take .res-stat") == "↑ 4% 108k BTC more" and "(B)" in text(g, "#v-line") and "(A)" in text(g, "#v-line") and "B launches 3 months later" in text(g, "#v-line") and "In a slow break, B leaves 163k BTC less exposed than A." == text(g, "#v-sub") and g.locator("#v-take .res-stat").count() == 1, headline(g))
    ok("Two progress bars with dates and time available", g.locator("#v-progress .w-pace").count() == 2 and "A and C · June 2028 · 30 months to migrate" in text(g, "#v-progress") and "B · September 2028 · 27 months to migrate" in text(g, "#v-progress") and "3 months late" in text(g, "#v-late"), text(g, "#v-progress"))
    peak = " ".join(g.text_content("#v-peak").split())
    ok("Delayed B peak and crossings", all(t in peak for t in ("3,525,556", "September 2028", "first falls below A in April 2031", "from February 2031 to May 2031", "more than 50,000 BTC in June 2031")), peak)
    shot(g, "delayed-desktop", full_page=True)
    g.goto(HERE + "#wallet-v1-cover-0"); g.reload(); ready(g); ok("Equal results are said plainly", "same fast-break exposure" in text(g, "#v-line") and g.get_attribute("#v-take .res-stat", "data-tone") == "idle" and cellof(g, "fast", "B").count("Same") >= 1 and g.locator(".w-delta[data-change=equal]").count() == 6)
    g.goto(HERE + "#wallet-v1-cover-100-accept-100"); g.reload(); ready(g); ok("Full coverage works", g.get_attribute("#v-take .res-stat", "data-tone") == "less")
    g.goto(HERE + "#wallet-v1-bare-0-hold-0"); g.reload(); ready(g); ok("Nobody preferring bare k1", "same fast-break exposure" in text(g, "#v-line"))
    for T, phrase in ((18, "first moves count next month"), (10, "no bitcoin has moved")):
        g.goto(HERE + f"#wallet-v1-T-{T}"); g.reload(); ready(g); ok(f"Month {T}: before or at launch", phrase in headline(g) and "-" not in text(g, "#s-s-T") and g.locator("#v-bridge").is_hidden(), headline(g))

    for link, shown in (("accept-49-extra-1", "50,486 BTC less"), ("bare-26-extra-3", "7 BTC less")):
        g.goto(HERE + "#wallet-v1-" + link); g.reload(); ready(g)
        ok(f"{link}: the result says the comparison changes at finer steps", text(g, "#v-line") == "The comparison changes at finer time steps." and g.get_attribute("#v-take .res-stat", "data-tone") == "check" and shown in text(g, "#v-sub") and "*" in cellof(g, "fast", "B") and g.locator("#v-rough-fast.on").count() == 1, headline(g) + " | " + cellof(g, "fast", "B"))
    print("Launch dates")
    g = open_()
    for n, months_, on, late_months, late in ((0, 36, -352740, 33, -59426), (6, 30, -353084, 27, 107654), (12, 24, -342762, 21, 383453)):
        choose(g, "ready", n); a1 = figures(g)
        d1 = a1["B"][5] - a1["A"][5]; t1 = text(g, "#v-timeframe")
        choose(g, "extra", 3); a2 = figures(g); d2 = a2["B"][5] - a2["A"][5]
        launch = {0: "December 2027", 6: "June 2028", 12: "December 2028"}[n]
        ok(f"Ready {n}: {launch}, {months_} months, {on:+,} on time and {late:+,} late", abs(d1 - on) <= 1 and abs(d2 - late) <= 1 and f"{months_} months to migrate from {launch}" in t1 and f"B {late_months} months" in text(g, "#s-s-T") and a2["A"] == a1["A"] and a2["C"] == a1["C"], f"{d1:+,} {d2:+,} {t1}")
        choose(g, "extra", 0)
    g.click("#s-reset"); ready(g)
    ok("Date options read as month and year", g.evaluate("[...document.querySelectorAll('#s-n-ready option,#s-n-T option')].every(o=>/^[A-Z][a-z]+ \\d{4}$/.test(o.textContent))") and g.get_attribute("#s-r-ready", "aria-valuetext") == "June 2028" and g.get_attribute("#s-r-T", "aria-valuetext") == "December 2030" and g.get_attribute("#s-r-half", "aria-valuetext") == "Half in 9 months")
    choose(g, "act", 24); ok("Activation moves the launch and keeps the offset", state(g)["ready"] == 6 and g.get_attribute("#s-r-ready", "aria-valuetext") == "June 2029" and "6 months after activation in December 2028." in text(g, "#s-s-ready") and "to migrate from June 2029" in text(g, "#v-timeframe"))
    g.click("#s-reset"); ready(g); launches = lambda: (text(g, "#s-s-ready"), g.get_attribute("#s-r-ready", "aria-valuetext"), g.locator("#v-progress .w-pace").count())
    before = launches(); choose(g, "delay", 3); ok("C's default delay changes no launch date or window", launches() == before and "30 months to migrate" in text(g, "#v-timeframe"))
    g.focus("#s-r-ready"); g.keyboard.press("ArrowRight"); ready(g); ok("Wallet launch moves with the keyboard", state(g)["ready"] == 7)
    g.focus("#s-r-half"); g.keyboard.press("ArrowRight"); ready(g); ok("Speed moves in half months", state(g)["half"] == 9.5)
    g.context.close()

    print("Out-of-range entries")
    g = open_()
    keep = lambda: (g.evaluate("SIMUI.share()"), g.evaluate("localStorage.getItem('bitcoin-migration-wallet-v1')"), g.url, figures(g), headline(g))
    for k, v, rng in (("cover", "-1", "0 to 100%"), ("cover", "101", "0 to 100%"), ("barePct", "100.01", "0 to 100%"), ("block", "1", "2 to 100%"), ("backup", "", "0 to 100%")):
        reveal(g, k); before = keep(); old = g.input_value("#s-n-" + k); number(g, k, v)
        msg = text(g, "#v-err-" + k)
        ok(f"{k} “{v}” is refused with the range, nothing changes", g.is_visible("#v-err-" + k) and rng in msg and g.input_value("#s-n-" + k) == old and keep() == before and g.get_attribute("#s-n-" + k, "aria-invalid") == "true", msg)
    g.click("#s-reset"); ready(g); ok("Reset clears the message", g.locator(".v-err:visible").count() == 0 and g.locator("[aria-invalid]").count() == 0)
    number(g, "cover", "101"); number(g, "cover", "65"); ok("So does a correction", g.is_hidden("#v-err-cover"))
    for k, v in (("cover", "0"), ("cover", "0.01"), ("cover", "65.25"), ("cover", "100"), ("barePct", "100"), ("block", "2")):
        number(g, k, v); ok(f"{k} {v} is accepted", state(g)[k] == float(v) and g.is_hidden("#v-err-" + k))
    g.context.close()

    print("How fast would bitcoin have to move?")
    g = open_()
    def speeds(g):
        g.wait_for_selector('#v-gout[data-checked="true"]')
        return g.evaluate("[...document.querySelectorAll('#v-gout tbody tr')].map(r=>[parseFloat(r.cells[0].textContent),...[...r.querySelectorAll('.w-mark')].map(m=>Math.round(+m.dataset.v)),...[...r.querySelectorAll('.w-mark')].map(m=>m.dataset.met==='true')])")
    ok("Closed: nothing computed", g.locator("#v-gout table").count() == 0); opened(g, "v-target"); t = speeds(g)
    want = [[5, 282674, 759457, 559598], [6, 565348, 1035417, 836216], [7, 927550, 1388633, 1191506], [9, 1794869, 2233754, 2043632], [18, 5698352, 6033969, 5884721]]
    ok("December 2030 speed figures", [r[:4] for r in t] == want, str([r[:4] for r in t]))
    ok("Ticks are strictly below the target; current speed outlined", all(r[4:] == [v < 1000000 for v in r[1:4]] for r in t) and text(g, "#v-gout tr.w-current th").startswith("9 months") and "✓" in text(g, "#v-gout"))
    ok("What limits improvement", "about 94.5% of the pool must move" in text(g, "#v-gstatus") and "old addresses alone reach or exceed the target" in text(g, "#v-gstatus"), text(g, "#v-gstatus"))
    g.fill("#v-goal", "5884721"); ok("Editing the target asks for Compare", "Select Compare" in text(g, "#v-gstatus") and g.locator("#v-gout table").count() == 0)
    before = (g.evaluate("SIMUI.share()"), g.url); g.click("#v-gform button"); t = speeds(g)
    ok("Compared before rounding, whole BTC near the target", t[4][6] == (g.evaluate("WALLETPAGE.core.speeds(SIMUI.settings()).find(r=>r.half===18).full") < 5884721) and "5,884,7" in text(g, "#v-gout") and (g.evaluate("SIMUI.share()"), g.url) == before)
    for bad in ("0", "1.5", "99999999"):
        g.fill("#v-goal", bad); g.click("#v-gform button"); ok(f"Target {bad} is refused", "Enter a whole number" in text(g, "#v-gstatus") and g.locator("#v-gout table").count() == 0)
    g.fill("#v-goal", "1000000"); g.click("#v-gform button"); speeds(g)
    choose(g, "half", 12); t = speeds(g); ok("The chosen speed joins the list, sorted", [r[0] for r in t] == [5, 6, 7, 9, 12, 18])
    number(g, "cover", 100); t = speeds(g); ok("Identical coverage columns merge", all(len(r) == 5 for r in t) and g.locator("#v-gout thead th").count() == 3)
    g.click("#s-reset"); ready(g); choose(g, "extra", 3); t = speeds(g)
    ok("Uses B's actual launch date", t[3][2] == 2694492, str(t[3]))
    d = json.loads(download(g, "json")[1]); ok("The target is not a setting or an export field", "target" not in json.dumps(d["settings"]) and "goal" not in g.evaluate("SIMUI.share()"))
    g.context.close()

    print("Six widths")
    for w, h in ((320, 640), (390, 740), (768, 900), (900, 700), (1024, 768), (1366, 768)):
        g = open_(w=w, h=h, is_mobile=w < 500, has_touch=w < 500)
        for extra in ("", "-extra-3-cover-100-backup-0"):
            g.goto(HERE + "#wallet-v1" + extra); g.reload(); ready(g)
            for i in ("v-target", "v-brk", "v-data", "s-revs"): opened(g, i)
            g.wait_for_selector('#v-gout[data-checked="true"]'); g.wait_for_selector('#v-sens table[data-checked="true"]')
            over = g.evaluate("[...document.querySelectorAll('.x-top a,.x-top button,#home h1,#home .w-card,#home table,#home .w-mark,#home .w-delta,#home select,#home .s-adjust')].filter(e=>e.getClientRects().length&&!e.closest('#v-table')).filter(e=>{const r=e.getBoundingClientRect();return r.right>document.documentElement.clientWidth+1||r.left<-1}).map(e=>e.tagName+e.id+e.className)")
            clip = g.evaluate("[...document.querySelectorAll('#home .w-matrix th,#home .w-matrix td,#home .s-adjust,#home .w-table th,#home .w-table td')].filter(e=>e.getClientRects().length&&e.scrollWidth>e.clientWidth+1&&e.clientWidth>0&&!e.closest('#v-table')).map(e=>e.textContent)")
            ok(f"{w}x{h}{extra or ' reset'}: no sideways scroll or clipping", g.evaluate("document.documentElement.scrollWidth<=innerWidth") and not over and not clip, str(over[:3] + clip[:3]))
        g.context.close()

    print("Introduction, pace and the separate example")
    g = open_()
    intro = text(g, ".s-intro")
    ok("Compact introduction", all(t in intro for t in ("secp256k1 (k1) signatures alone", "A new address can still allow bare k1. The blockchain alone can’t tell us how much migrated bitcoin keeps that option.", "Only k1 fails in this model.")))
    g.click("#x-how"); how = text(g, "#x-how-dialog")
    ok("How it works: hidden paths, one link to Original Comparison, the timing sensitivity and size limitation", all(t in how for t in ("may still offer bare k1", "does not predict how owners would respond", "Even a spend may leave unused paths hidden", "tests a longer migration half-life for B alone", "Larger outputs moving at a different speed")) and g.locator('#x-how-dialog a[href="original/"]').count() == 1)
    g.keyboard.press("Escape")

    print("New bare-k1 key exposure")
    reveal(g, "barePct"); field, slider = g.locator("#s-n-barePct"), g.locator("#s-r-barePct")
    ok("Starting value shown rounded, stored exactly", field.input_value() == "19.86" and state(g)["barePct"] is None and state(g)["bareX"] == 1 and g.evaluate("WALLETPAGE.core.settings(SIMUI.settings(),'B').bareX") == 1 and "About 19.86%" in text(g, "#s-s-barePct"))
    field.focus(); field.blur(); slider.focus(); slider.blur(); ready(g); ok("Focus and blur change nothing", state(g)["barePct"] is None and state(g)["bareX"] == 1 and g.is_disabled("#s-reset"))
    number(g, "barePct", "19.86"); number(g, "barePct", "19.86")
    g.goto(HERE + "#wallet-v1-bareX-2"); g.reload(); ready(g); reveal(g, "barePct")
    ok("Legacy multiplier shows about 39.73%", field.input_value() == "39.73" and state(g)["bareX"] == 2 and state(g)["barePct"] is None)
    field.focus(); field.blur(); number(g, "hold", 9); ok("…kept exactly after another change", state(g)["bareX"] == 2 and state(g)["barePct"] is None and "bareX-2" in g.evaluate("SIMUI.share()"))
    g.click("#x-share"); url = g.input_value("#x-url"); g.click("#x-closeshare"); g.reload(); ready(g); ok("…through sharing and reloading", "bareX-2" in url and state(g)["bareX"] == 2)
    d = json.loads(download(g, "json")[1]); body = download(g, "csv")[1]
    ok("Exports give percentage and engine multiplier separately", abs(d["new_bare_k1_key_exposure_percent"] - 39.728380131514) < 1e-9 and d["engine_exposure_multiplier"] == 2 and d["settings"]["barePct"] is None and "new_bare_k1_key_exposure_percent,39.7283801315" in body and "engine_exposure_multiplier,2" in body and "setting,barePct" not in body)
    number(g, "barePct", 40); ok("Changing exposure replaces the multiplier", state(g)["barePct"] == 40 and state(g)["bareX"] == 1 and "barePct-40" in g.evaluate("SIMUI.share()") and "bareX" not in g.evaluate("SIMUI.share()"))
    for v in ("0", "0.01", "99.99", "100"):
        number(g, "barePct", v); want = g.evaluate("SIMUI.share()"); f = figures(g); g.reload(); ready(g); reveal(g, "barePct")
        d = json.loads(download(g, "json")[1])
        ok(f"{v}%: link, reload and export agree", state(g)["barePct"] == float(v) and g.input_value("#s-n-barePct") == v and figures(g) == f and d["new_bare_k1_key_exposure_percent"] == float(v) and ("Fallback" in text(g, "#s-s-backup")) is False and ("cannot reduce the exposure" in text(g, "#s-s-backup")) == (v == "100") and g.input_value("#s-n-backup") == "90", want)
    number(g, "barePct", 99); ok("The 100% message goes at once below 100%", "cannot reduce" not in text(g, "#s-s-backup"))
    g.click("#s-reset"); ready(g); g.click("#s-undo"); ready(g); ok("Reset and Undo restore the percentage", state(g)["barePct"] == 99)
    g.goto(HERE + "#wallet-v1-bareX-2-barePct-40"); g.reload(); ready(g); ok("Conflicting values are refused visibly", g.is_visible("#x-badlink") and "conflicting" in text(g, "#x-badtext") and state(g)["bareX"] == 1 and state(g)["barePct"] is None)
    g.context.close()

    print("Chart against the unrounded exports: six scenarios, three measures, both views, 121 months")
    g = open_()
    check = """([d,k,view])=>{const box=document.getElementById('v-chart'),f={path:'k1_only_path',slow:'slow_break',fast:'fast_break'}[k];
      let bad=0,n=0;const num=s=>Number(s.replace(/[^0-9]/g,''));
      box.dispatchEvent(new KeyboardEvent('keydown',{key:'Home',bubbles:true}));
      for(let t=0;t<=120;t++){
        for(const id of ['A','B','C']){const want=d.monthly[id][t][f],cell=document.getElementById('t-'+id);n++;
          if(num(cell.title)!==Math.round(want))bad++;
          if(id!=='A'){const gap=want-d.monthly.A[t][f],e=document.getElementById('td-'+id),tag=e.dataset.msg;
            if(Math.abs(gap)<1e-6?tag!=='equal':tag!=='rough'&&(Math.abs(gap)<=50000?tag!=='tie':tag!==(gap<0?'less':'more')))bad++;
            if(Math.abs(gap)>=1&&num(e.title.split(' · ')[0])!==Math.round(Math.abs(gap)))bad++;}}
        box.dispatchEvent(new KeyboardEvent('keydown',{key:'ArrowRight',bubbles:true}));
      }
      const paths=[...box.querySelectorAll('path[data-series]')].map(p=>[p.dataset.series,(p.getAttribute('d').match(/[ML]/g)||[]).length]);
      box.dispatchEvent(new KeyboardEvent('keydown',{key:'Escape',bubbles:true}));
      return [bad,n,paths]}"""
    for preset in ("start", "slip3", "fallback60", "slow18", "few", "known"):
        g.select_option("#s-scenario", preset); ready(g); d = json.loads(download(g, "json")[1]); wrong = []
        for k in ("path", "slow", "fast"):
            for view in ("diff", "total"):
                g.select_option("#v-measure", k); g.select_option("#v-view", view)
                bad, n, paths = g.evaluate(check, [d, k, view])
                if bad or n != 363 or [p[1] for p in paths] != [121] * (2 if view == "diff" else 3): wrong.append((k, view, bad, n, paths))
        ok(f"{preset}: readout matches the export in every month, measure and view", not wrong, str(wrong[:2]))
    g.context.close()

    print("Exploring the chart with a mouse and keyboard")
    g = open_()
    def at(g, t):     # the screen point of a month in the plot
        return g.evaluate("t=>{const b=document.getElementById('v-chart'),r=b.getBoundingClientRect(),p=b.querySelector('path[data-series]').getAttribute('d').slice(1).split('L')[t].split(',');return [r.left+ +p[0],r.top+r.height*.55]}", t)
    g.locator("#v-chart").scroll_into_view_if_needed()
    untouched = lambda: (g.evaluate("SIMUI.share()"), g.url, g.evaluate("JSON.stringify(localStorage)"), headline(g), text(g, "#v-matrix"), state(g)["T"])
    before = untouched()
    ok("Whole-period takeaway", text(g, "#v-story") == "B drops below A a year before C does. B’s advantage over A peaks at 354k BTC in March 2031. The gap then narrows even as both totals fall.", text(g, "#v-story"))
    ok("December 2030 readout", [g.get_attribute(f"#td-{i}", "title") for i in "BC"] == ["353,084 BTC less", "130,713 BTC less"], str([g.get_attribute(f"#td-{i}", "title") for i in "BC"]))
    g.mouse.move(*at(g, 51)); pop = text(g, "#v-popup")
    ok("Hover snaps to March 2031 with whole figures", g.is_visible("#v-popup") and "March 2031" in pop and "353,939 BTC less" in pop and "137,348 BTC less" in pop and text(g, "#v-when") == "March 2031" and g.locator("#t-active .w-dot").count() == 2, pop)
    ok("Exploring leaves the page alone", untouched() == before)
    inside = lambda: g.evaluate("(()=>{const b=document.getElementById('v-chart').getBoundingClientRect(),p=document.getElementById('v-popup').getBoundingClientRect();return p.left>=b.left-1&&p.right<=b.right+1&&p.top>=b.top-1&&p.bottom<=b.bottom+1})()")
    fits = []
    for t in (0, 1, 48, 119, 120): g.mouse.move(*at(g, t)); fits.append(inside())
    ok("Tooltip stays in bounds at both ends", all(fits), str(fits))
    g.mouse.move(*at(g, 0)); ok("Coincident lines: both listed and both markers visible", len(g.locator("#v-popup .t-tip-row").all()) == 2 and len(set(g.locator("#t-active .w-dot").evaluate_all("x=>x.map(c=>c.getAttribute('r'))"))) == 2)
    shot(g, "hover-check"); g.mouse.move(5, 5); ok("Pointer exit restores the selected date", g.is_hidden("#v-popup") and text(g, "#v-when") == "December 2030")
    g.focus("#v-chart")
    for key, want in (("ArrowRight", "January 2031"), ("ArrowLeft", "December 2030"), ("PageUp", "December 2031"), ("PageDown", "December 2030"), ("End", "December 2036"), ("ArrowRight", "December 2036"), ("Home", "December 2026"), ("ArrowLeft", "December 2026"), ("Escape", "December 2030")):
        g.keyboard.press(key); ok(f"Key {key}: {want}", text(g, "#v-when") == want and g.get_attribute("#v-chart", "aria-valuetext").startswith(want))
    ok("Keyboard exploring leaves the page alone", untouched() == before)
    g.keyboard.press("End"); number(g, "cover", 60); ok("A changed assumption returns the chart to the selected date", text(g, "#v-when") == "December 2030")
    g.click("#s-reset"); ready(g); choose(g, "T", 60); ok("A changed date moves the readout", text(g, "#v-when") == "December 2031")
    g.goto(HERE + "#wallet-v1-extra-3"); g.reload(); ready(g); story = text(g, "#v-story")
    ok("Delayed B story", all(t in story for t in ("Launching 3 months late", "3.53M BTC more", "September 2028", "February to May 2031", "June 2031")), story)
    g.focus("#v-chart")
    def month_(t):
        g.keyboard.press("Home")
        for _ in range(t // 12): g.keyboard.press("PageUp")
        for _ in range(t % 12): g.keyboard.press("ArrowRight")
    month_(21); ok("September 2028 peak", g.get_attribute("#td-B", "title").startswith("3,525,556 BTC more"), g.get_attribute("#td-B", "title"))
    month_(52); ok("April 2031 is lower but a tie", g.get_attribute("#td-B", "title").startswith("12,942 BTC less") and g.get_attribute("#td-B", "data-msg") == "tie")
    month_(54); ok("June 2031 is the first clear lead", g.get_attribute("#td-B", "title") == "59,426 BTC less" and g.get_attribute("#td-B", "data-msg") == "less", g.get_attribute("#td-B", "title"))
    g.goto(HERE + "#wallet-v1-extra-3-barePct-25"); g.reload(); ready(g)
    ok("A finer-step change is explained on the chart", g.get_attribute("#td-B", "data-msg") == "rough" and "B vs A changes at finer time steps" in text(g, "#v-disclaim") and g.get_attribute("#v-take .res-stat", "data-tone") == "check" and "48,152 BTC more" in text(g, "#v-sub") and "50,699 BTC more" in text(g, "#v-sub"), text(g, "#v-disclaim") + " | " + headline(g))
    g.goto(HERE + "#wallet-v1-cover-0"); g.reload(); ready(g); ok("No differences", text(g, "#v-story") == "All three strategies give the same result for every month shown.")
    g.context.close()

    print("Touch, themes and reduced motion")
    for w in (320, 390):
        g = open_(w=w, h=780, is_mobile=True, has_touch=True)
        g.locator("#v-chart").scroll_into_view_if_needed()
        ok(f"{w}px: previous, next and return are shown", g.is_visible("#v-prev") and g.is_visible("#v-next") and g.is_visible("#v-back"))
        x, y = at(g, 24); g.touchscreen.tap(x, y)
        ok(f"{w}px: tap shows whole figures below the plot", text(g, "#v-when") == "December 2028" and g.is_hidden("#v-popup") and re.fullmatch(r"[\d,]+", text(g, "#t-B")) is not None, text(g, "#v-when") + " " + text(g, "#t-B"))
        cdp = g.context.new_cdp_session(g)
        def swipe(a, b):
            cdp.send("Input.dispatchTouchEvent", {"type": "touchStart", "touchPoints": [{"x": a[0], "y": a[1]}]})
            for i in range(1, 9): cdp.send("Input.dispatchTouchEvent", {"type": "touchMove", "touchPoints": [{"x": a[0] + (b[0] - a[0]) * i / 8, "y": a[1] + (b[1] - a[1]) * i / 8}]})
            g.wait_for_timeout(250); cdp.send("Input.dispatchTouchEvent", {"type": "touchEnd", "touchPoints": []}); g.wait_for_timeout(300)     # a held finger: no fling to swallow the next tap
        swipe(at(g, 24), at(g, 96)); ok(f"{w}px: horizontal drag follows the finger", text(g, "#v-when") == "December 2034", text(g, "#v-when"))
        g.tap("#v-next"); ok(f"{w}px: next month", text(g, "#v-when") == "January 2035", text(g, "#v-when")); g.tap("#v-prev"); g.tap("#v-back"); ok(f"{w}px: back to the selected date", text(g, "#v-when") == "December 2030")
        x, y = at(g, 60); top = g.evaluate("scrollY"); swipe((x, y), (x + 3, y - 220))
        ok(f"{w}px: a vertical swipe scrolls the page and leaves the date", g.evaluate("scrollY") > top + 50 and text(g, "#v-when") == "December 2030", f"{g.evaluate('scrollY') - top} {text(g, '#v-when')}")
        g.tap("#s-adjust"); g.wait_for_selector("#s-pin table"); ok(f"{w}px: pinned summary matches the result box", "↓ 14%" in text(g, "#s-pin .mini-answer") and "353k BTC less" in text(g, "#s-pin .mini-answer") and "2.23M" in text(g, "#s-pin"))
        g.select_option("#s-scenario", "slip3"); ready(g); ok(f"{w}px: …and follows a preset", "↑ 4%" in text(g, "#s-pin .mini-answer") and "108k BTC more" in text(g, "#s-pin .mini-answer") and "2.69M" in text(g, "#s-pin") and "2.69M" in text(g, "#v-matrix"))
        g.context.close()
    for scheme in ("light", "dark"):
        for w in (320, 1366):
            g = open_(w=w, h=800, color_scheme=scheme, reduced_motion="reduce")
            number(g, "cover", 40) if w > 800 else None
            ok(f"{scheme} {w}px, reduced motion: no animation, no sideways scroll", g.evaluate("document.getAnimations().length") == 0 and g.evaluate("document.documentElement.scrollWidth<=innerWidth")); shot(g, f"{scheme}-{w}", full_page=True)
            g.context.close()

    print("Slower migration under B, and the shared warning format")
    g = open_()
    Q1, Q2 = "Could slower migration erase B’s advantage?", "What if people migrate more slowly under B?"
    rows = lambda g: g.evaluate("[...document.querySelectorAll('#sp-result tbody tr')].map(r=>[r.cells[0].textContent.trim(),...[...r.querySelectorAll('td')].map(c=>Math.round(+c.dataset.delta))])")
    def timing(g): g.wait_for_selector('#sp-result table[data-ready="true"]'); g.wait_for_selector('#v-sens table[data-checked="true"]')
    def load(g, link): g.goto(HERE + "#wallet-v1" + link); g.reload(); ready(g)
    ok("Closed on load: nothing computed, page at the top", not g.evaluate("document.getElementById('s-revs').open") and g.locator("#sp-result table").count() == 0 and g.evaluate("scrollY") == 0)
    ok("The pace sentence carries the question", "The main comparison assumes the same pace after launch." in text(g, "#v-timeframe") and text(g, "#sp-jump") == Q1)
    before = (g.url, g.evaluate("SIMUI.share()"), g.evaluate("JSON.stringify(localStorage)"), state(g)["T"])
    g.focus("#sp-jump"); g.keyboard.press("Enter"); timing(g)
    ok("Keyboard activation opens the section and focuses the comparison, changing nothing", g.evaluate("document.getElementById('s-revs').open") and g.evaluate("document.activeElement.id") == "sp-title" and (g.url, g.evaluate("SIMUI.share()"), g.evaluate("JSON.stringify(localStorage)"), state(g)["T"]) == before)
    ok("Both tables under their headings", text(g, "#s-revs>summary") == "What if strong defaults delay launch or slow migration?" and all(t in text(g, "#s-revs") for t in ("What if B’s wallets launch later?", "What if people take longer to migrate under B?")))
    ok("Reset rows", rows(g) == [["9 mo (current)", -353084, -251589], ["9.45 mo (+5%)", -149753, -213984], ["9.9 mo (+10%)", 55523, -176030], ["10.8 mo (+20%)", 468026, -99789]], str(rows(g)))
    ok("Directions and words", g.evaluate("[...document.querySelectorAll('#sp-result tbody tr td:nth-child(2)')].map(c=>c.className+' '+c.textContent)") == ["sp-less 353k less", "sp-less 150k less", "sp-more 56k more", "sp-more 468k more"])
    g.mouse.move(5, 5); was = text(g, "#sp-result"); g.locator("#v-chart").scroll_into_view_if_needed(); bb = g.locator("#v-chart").bounding_box(); g.mouse.move(bb["x"] + bb["width"] * .8, bb["y"] + 100)
    ok("Chart hovering leaves the tables alone", text(g, "#sp-result") == was)
    number(g, "cover", 40); timing(g); changed = rows(g)
    g.click("#s-reset"); ready(g); timing(g); g.click("#s-undo"); ready(g); timing(g)
    ok("Follows settings, Reset and Undo", rows(g) == changed and changed[0][1] == -217283, str(rows(g)))
    g.click("#s-reset"); ready(g)
    for v in (40, 90, 0, 55, 65): g.fill("#s-n-cover", str(v)); g.locator("#s-n-cover").press("Tab")
    ready(g); timing(g); ok("Rapid changes end on the last settings", rows(g)[0][1] == -353084 and g.locator("#sp-result td.sp-warn").count() == 0)
    current = lambda g: g.evaluate("(()=>{const r=WALLETPAGE.core.run(SIMUI.settings()),f=x=>x.slowB+x.stuckB;return [Math.round(f(r.B)-f(r.A)),Math.round(r.B.slowB-r.A.slowB)]})()")
    for link, question in (("", Q1), ("-backup-80-extra-3", Q2), ("-extra-3", Q2), ("-extra-3-barePct-25", Q2), ("-T-12", Q2), ("-cover-0", Q2), ("-barePct-100", Q1), ("-block-2", None), ("-half-36", Q1), ("-half-9p5", None), ("-T-84", Q1)):
        load(g, link); q = text(g, "#sp-jump"); g.click("#sp-jump"); timing(g); r = rows(g)
        clear = g.get_attribute("#v-take .res-stat", "data-tone") == "less"
        ok(f"{link or 'reset'}: question follows the result, current row matches it", q == (Q1 if clear else Q2) and (question is None or q == question) and r[0][1:] == current(g), f"{q} {r[0]} {current(g)}")
        if link == "-T-12": ok("Before any migration: repeated rows are explained", all(x[1:] == r[0][1:] for x in r) and "no time to migrate by this date" in text(g, "#sp-result"))
        if link == "-half-36": ok("Beyond the 36-month control: 43.2 months, flagged, input unchanged", r[3] == ["43.2 mo (+20%)", 817659, r[3][2]] and "beyond the 36-month control" in text(g, "#sp-result") and state(g)["half"] == 36)
        if link == "-half-9p5": ok("9.5 months: +5% is 9.975 exactly, no slider step or mutation", r[1][0] == "9.975 mo (+5%)" and state(g)["half"] == 9.5, r[1][0])
        if link == "-T-84": ok("December 2033: 9.9 months", r[2][1] == -229235, str(r[2]))
    load(g, "-extra-1"); g.click("#sp-jump"); timing(g)
    ok("One month late at 9.45 months is a neutral tie", rows(g)[1][1] == 884 and g.locator("#sp-result tbody tr").nth(1).locator("td").first.get_attribute("class") == "sp-tie", str(rows(g)[1]))
    NOTE = "* The direction or tie status changes at 16 steps per month. The monthly result is shown first."
    for w, h, size in ((1366, 768, "11.5px"), (320, 700, "11px")):
        h_ = open_(w=w, h=h)
        for link, main, fine in (("-extra-3-barePct-25", "48,152 more · tie *", "50,699 more at 16 steps per month"), ("-accept-49-extra-1", "50,486 less *", "49,297 less · tie at 16 steps per month")):
            load(h_, link); h_.click("#sp-jump"); timing(h_)
            cells = h_.evaluate("['#v-sens td.v-flag','#sp-result td.sp-warn'].map(s=>{const c=document.querySelector(s),m=c.querySelector('small');return [c.childNodes[0].textContent.trim(),m.textContent,getComputedStyle(m).fontSize,parseFloat(getComputedStyle(c).fontSize)>parseFloat(getComputedStyle(m).fontSize)]})")
            ok(f"{w}px {link}: the same warning in both tables", cells == [[main, fine, size, True]] * 2 and text(h_, "#sp-result").endswith(NOTE) and text(h_, "#v-sens").endswith(NOTE), str(cells))
            chip = h_.text_content(".w-matrix tr[data-metric=fast] td[data-strategy=B] .w-delta [aria-hidden]")
            ok(f"{w}px {link}: the main badge has * and no ≈", "*" in chip and ("≈" not in chip) == (link == "-accept-49-extra-1"), chip)
            ok(f"{w}px {link}: tables fit", h_.evaluate("document.documentElement.scrollWidth<=innerWidth&&[...document.querySelectorAll('#s-revs th,#s-revs td')].every(c=>c.getBoundingClientRect().right<=document.documentElement.clientWidth&&c.scrollWidth<=c.clientWidth+1)"))
            shot(h_, f"timing-{w}{link}", full_page=True)
        h_.context.close()
    g.click("#x-how"); how = text(g, "#x-how-dialog")
    ok("How it works: the new colour key and sensitivity, without the fixed example", "Grey marks a practical tie or no change. Amber and an asterisk (*) flag a change in direction or tie status" in how and "tests a longer migration half-life for B alone" in how and "All output sizes use the same pace" in how and "9.8-month" not in how and "red more and amber a tie" not in how)
    g.context.close()

    print("Sharing and export labels follow the settings")
    def draft(date, k1, fast, b, c, link): return f"If k1 fails in {date}, my scenario in BTC\n\nk1-only path: {k1}\nFast-break exposure: {fast}\n\nStrong defaults\nA none\nB {b}\nC {c}\n\n{link}"
    STUB = "window.opened=[];window.open=(...a)=>{opened.push(a);return null};"
    g = open_(SITE + "#wallet-v1-extra-3-delay-0", scripts=STUB); g.click("#x-share"); g.click("#x-post"); g.wait_for_function("window.opened.length")
    post = g.evaluate("new URL(opened[0][0]).searchParams.get('text')"); link = SITE + "#wallet-v1-extra-3-delay-0"
    ok("Stubbed X on the production origin: the exact draft for B late, C at launch", post == draft("December 2030", "A 4.64M · B 3.81M · C 3.37M", "A 2.59M · B 2.69M · C 2.23M", "at launch (wallets 3 months late)", "at launch", link), repr(post))
    g.context.close()
    g = open_(scripts=STUB)
    B_NAME = lambda n: "Strong defaults from launch" + (f" (wallets {n} month{'' if n == 1 else 's'} late)" if n else "")
    C_NAME = lambda n: f"Strong defaults {n} month{'' if n == 1 else 's'} after launch" if n else "Strong defaults from launch"
    B_POST = lambda n: "at launch" + (f" (wallets {n} month{'' if n == 1 else 's'} late)" if n else "")
    C_POST = lambda n: f"{n} month{'' if n == 1 else 's'} after launch" if n else "at launch"
    N = (0, 1, 12, 24); wrong = []; longest = 0
    pairs = [(x, 12) for x in N] + [(0, y) for y in N] + [(x, y) for x in N for y in N]
    for x, y in pairs:
        g.goto(HERE + f"#wallet-v1-extra-{x}-delay-{y}-T-105"); g.reload(); ready(g)
        d = g.evaluate("WALLETPAGE.data()"); t = g.evaluate("WALLETPAGE.post('L'.repeat(90))"); rows_ = list(csv.reader(io.StringIO(g.evaluate("WALLETPAGE.csv()"))))
        names = [s_["name"] for s_ in d["strategies"]]; want = ["No strong defaults", B_NAME(x), C_NAME(y)]
        weighted = len(t.replace("L" * 90, "x" * 23)); longest = max(longest, weighted)
        if not (names == want and [r[2] for r in rows_ if r and r[0] == "strategy"] == want and [s_["id"] for s_ in d["strategies"]] == ["A", "B", "C"]
                and f"A none\nB {B_POST(x)}\nC {C_POST(y)}\n\n" in t and "in BTC\n" in t and "k1-only path: A " in t and "Fast-break exposure: A " in t and t.endswith("L" * 90) and weighted <= 280): wrong.append((x, y, names, t))
    ok("Delays 0, 1, 12 and 24, alone and together: draft, CSV and JSON labels, within 280", not wrong, f"longest {longest}; {wrong[:1]}")
    d = json.loads(download(g, "json")[1])
    ok("Export fields and unrounded values are kept", d["strategies"][1]["engine_option"] == "HX" and d["release_delay_b_months"] == 24 and d["default_delay_c_months"] == 24 and d["monthly"]["B"][105]["fast_break"] != round(d["monthly"]["B"][105]["fast_break"]))
    g.click("#x-share"); ok("X stays disabled on a local preview", g.is_disabled("#x-post") and g.evaluate("opened.length") == 0); g.click("#x-closeshare")
    g.click("#x-how"); how = text(g, "#x-how-dialog")
    ok("How it works: C's description", "C. Choose when strong defaults begin. Wallets launch on the common schedule and owners can choose stronger keys from the outset. The default begins at launch if the delay is zero, or later if a delay is set. Turning it on does not change the spending conditions of outputs that already exist." in how and "Only the default starts later" not in how)
    g.context.close()

    print("Unstable slow-break sentence")
    CHANGES, CHECKING = "The slow-break comparison changes at finer time steps. See the table below.", "Checking the slow-break comparison at finer time steps…"
    seen = "window.subs=[];new MutationObserver(()=>{const e=document.getElementById('v-sub');if(e&&subs.at(-1)!==e.textContent)subs.push(e.textContent)}).observe(document,{subtree:true,childList:true,characterData:true});"
    for w, h in ((1366, 768), (320, 700)):
        g = open_(HERE + "#wallet-v1-accept-38-extra-2", w=w, h=h, scripts=seen)
        f = g.evaluate("[1,16].map(k=>{const r=WALLETPAGE.core.run(SIMUI.settings(),k);return [r.B.slowB+r.B.stuckB-r.A.slowB-r.A.stuckB,r.B.slowB-r.A.slowB]})")
        ok(f"{w}px: fast 145,183 more; slow 50,155 less monthly, 49,496 less (a tie) at 16 steps", [round(f[0][0]), round(f[0][1]), round(f[1][1])] == [145183, -50155, -49496], str(f))
        ok(f"{w}px: main figure and colour kept, slow sentence qualified", text(g, "#v-take .res-stat") == "↑ 6% 145k BTC more" and g.get_attribute("#v-take .res-stat", "data-tone") == "more" and text(g, "#v-sub") == CHANGES, headline(g))
        subs = g.evaluate("subs")
        ok(f"{w}px: no unqualified advantage was shown while the check ran", subs and all("B leaves" not in t for t in subs) and CHECKING in subs, str(subs))
        ok(f"{w}px: no sideways scroll", g.evaluate("document.documentElement.scrollWidth<=innerWidth"))
        g.goto(HERE + "#wallet-v1-extra-3"); g.reload(); ready(g)
        ok(f"{w}px: three months late still reads 108k more and 163k less", text(g, "#v-take .res-stat") == "↑ 4% 108k BTC more" and text(g, "#v-sub") == "In a slow break, B leaves 163k BTC less exposed than A.", headline(g))
        g.context.close()

    print("Chart timing warning")
    WARN = "The timing changes at finer time steps."
    g = open_(HERE + "#wallet-v1-extra-3-barePct-25")
    story_ = lambda: text(g, "#v-story")
    ok("25% exposure: the monthly tie begins in December 2030 and is flagged", "roughly tied from December 2030 to March 2031" in story_() and story_().endswith(WARN), story_())
    f = g.evaluate("[1,16].map(k=>{const s=SIMUI.settings(),M=WALLETPAGE.core,v=id=>M.series(s,id,k)[48];return v('B').slowB+v('B').stuckB-v('A').slowB-v('A').stuckB})")
    ok("December 2030: 48,152 monthly (tie), 50,699 at 16 steps", [round(x) for x in f] == [48152, 50699], str(f))
    g.focus("#v-chart"); g.keyboard.press("ArrowRight"); ok("The warning stays when the keyboard moves to January 2031", text(g, "#v-when") == "January 2031" and WARN in story_())
    g.keyboard.press("Escape"); g.locator("#v-chart").scroll_into_view_if_needed(); g.mouse.move(*at(g, 49)); ok("…and under the cursor", text(g, "#v-when") == "January 2031" and WARN in story_()); g.mouse.move(5, 5)
    g.select_option("#v-measure", "slow"); ready(g); ok("A measure change leaves no stale warning", WARN not in story_(), story_())
    g.select_option("#v-measure", "fast"); ready(g); ok("Back on fast break the warning returns", WARN in story_())
    reveal(g, "barePct"); g.click("#s-reset"); ready(g); ok("A changed assumption clears it", WARN not in story_(), story_())
    g.goto(HERE + "#wallet-v1-extra-3"); g.reload(); ready(g)
    ok("Three months late alone: tie February to May 2031, first clear lead June 2031, no warning", "roughly tied from February to May 2031" in story_() and "June 2031" in story_() and WARN not in story_(), story_())
    g.context.close()

    print("Usable fallback help")
    g = open_(); g.click('[data-xhelp="backup"]')
    ok("The new wording", text(g, "#s-poptext") == "Of the BTC that moved and kept a bare-k1 path with a hidden key, what share has a stronger spending path the owner can use at the chosen date? The starting 90% is illustrative. Try the ‘60% usable fallbacks’ scenario. This is a second spending path, not ordinary seed recovery. It cannot remove exposure from a bare-k1 key that is already public.", text(g, "#s-poptext"))
    g.context.close()

    print("Fields follow an incoming link")
    less = {65: "353k", 25: "136k", 10: "54,321"}; diff = {65: 353084, 25: 135802, 10: 54321}
    for w, h in ((1366, 768), (320, 700)):
        g = open_(HERE + "#wallet-v1-cover-25", w=w, h=h)
        def go(x): g.evaluate("x=>{location.hash=x}", x); ready(g)
        def all_at(c):
            r = g.evaluate("(()=>{const r=WALLETPAGE.core.run(SIMUI.settings()),f=x=>x.slowB+x.stuckB;return f(r.A)-f(r.B)})()")
            return g.input_value("#s-n-cover") == str(c) and g.input_value("#s-r-cover") == str(c) and state(g)["cover"] == c and round(r) == diff[c] and less[c] + " BTC less" in text(g, "#v-take")
        def focus():
            if not g.is_visible("#s-n-cover"): g.click("#s-adjust")
            g.focus("#s-n-cover")
        ok(f"{w}px: the link opens at 25%", all_at(25))
        go("#wallet-v1"); ok(f"{w}px: same-tab link change to 65%", all_at(65))
        focus(); g.go_back(); ready(g); ok(f"{w}px: Back updates the focused field", all_at(25), g.input_value("#s-n-cover"))
        g.go_forward(); ready(g); ok(f"{w}px: Forward updates the focused field", all_at(65), g.input_value("#s-n-cover"))
        g.fill("#s-n-cover", "101"); g.press("#s-n-cover", "Enter"); ready(g); shown_ = g.is_visible("#v-err-cover")
        g.fill("#s-n-cover", "60"); go("#wallet-v1-cover-10")
        ok(f"{w}px: an uncommitted 60 is discarded and the old message cleared", shown_ and all_at(10) and not g.is_visible("#v-err-cover") and g.get_attribute("#s-n-cover", "aria-invalid") is None, g.input_value("#s-n-cover"))
        if g.is_visible("#s-done"): g.click("#s-done")
        g.click("#x-share"); ready(g); d = json.loads(g.evaluate("JSON.stringify(WALLETPAGE.data())"))
        ok(f"{w}px: after blur, Share, saved settings and exports all use 10%", all_at(10) and g.input_value("#x-url").endswith("#wallet-v1-cover-10") and g.evaluate("localStorage.getItem('bitcoin-migration-wallet-v1')") == "wallet-v1-cover-10"
           and d["settings"]["cover"] == 10 and d["code"] == "wallet-v1-cover-10" and "setting,cover,10" in g.evaluate("WALLETPAGE.csv()") and "cover-10" in g.evaluate("WALLETPAGE.post('L')+location.hash+WALLETPAGE.url()"), g.input_value("#x-url"))
        g.click("#x-closeshare"); focus(); g.fill("#s-n-cover", "42"); g.press("#s-n-cover", "Tab"); ready(g); ok(f"{w}px: typing still commits as before", state(g)["cover"] == 42)
        g.context.close()

    print("Malformed wallet links and repeated settings")
    def saved(url):
        c = context(); c.add_init_script("if(!sessionStorage.seeded){sessionStorage.seeded=1;localStorage.setItem('bitcoin-migration-wallet-v1','wallet-v1-extra-18')}")
        g = c.new_page(); watch(g); g.goto(url); ready(g); return g
    for frag, want in (("#wallet-v1.", {}), ("#wallet-v1-extra-2-extra-18", {}), ("#wallet-v1-extra-2-cover-25-extra-18", {"cover": 25}), ("#wallet-v1-", {}), ("#walletv1", {}), ("#wallet-v1-extra-2-extra-x-T-30", {"T": 30})):
        g = saved(HERE + frag); s_ = state(g); base = g.evaluate("WALLETPAGE.core.clean()")
        ok(f"{frag}: warned, neither the saved nor the last value used", s_ == {**base, **want} and g.is_visible("#x-badlink") and "Rejected:" in text(g, "#x-badtext"), f"{s_['extra']} {text(g, '#x-badlink')[:90]}")
        g.context.close()
    g = saved(HERE + "#wallet-v1-cover-25")
    for frag, check in (("#wallet-v1.", lambda s_: s_["cover"] == 65 and g.is_visible("#x-badlink")), ("#wallet-v1", lambda s_: s_["cover"] == 65 and not g.is_visible("#x-badlink")), ("#wallet-v1-bareX-2", lambda s_: s_["bareX"] == 2 and not g.is_visible("#x-badlink")),
                        ("#timeline", lambda s_: s_["bareX"] == 2 and not g.is_visible("#x-badlink")), ("#wallet-v2-T-3", lambda s_: s_["bareX"] == 2 and "wallet-v2" in text(g, "#x-badtext"))):
        g.evaluate("x=>{location.hash=x}", frag); g.wait_for_timeout(150); ready(g); ok(f"Same tab {frag} behaves correctly", check(state(g)), text(g, "#x-badlink")[:80])
    g.context.close()
    for frag in ("#wallet-v1", "#revs"):
        g = saved(HERE + frag); ok(f"{frag}: no warning" + (", saved settings restored" if frag == "#revs" else ""), not g.is_visible("#x-badlink") and state(g)["extra"] == (18 if frag == "#revs" else 0)); g.context.close()

    print("When C's default starts")
    for delay, switch in ((12, 30), (0, 18), (1, 19)):
        g = open_()
        for T in (switch - 1, switch, switch + 1):
            g.evaluate("x=>{location.hash=x}", f"#wallet-v1-T-{T}" + ("" if delay == 12 else f"-delay-{delay}")); g.wait_for_timeout(150); ready(g)
            m = g.evaluate("(()=>{const s=SIMUI.settings(),M=WALLETPAGE.core,d=M.timing(s,'C').defaults,a=M.series(s,'A'),c=M.series(s,'C'),month=WALLETPAGE.data().monthly.C;return {d,first:c.findIndex((r,t)=>Math.abs(r.pathB-a[t].pathB)>=M.CENT),name:month[d].date}})()")
            why_ = text(g, "#v-why") if g.is_visible("#v-why") else ""
            said = f"C’s default starts in {m['name']}." in why_
            ok(f"Delay {delay}, month {T}: the explanation matches the calculated switch", m["d"] == switch and said == (delay > 0 and 18 < T <= switch) and "starts after" not in why_ and (not delay or m["first"] == switch + 1), f"{m} {why_[:80]}")
        g.context.close()

    print("No negative zero")
    NEG = r"""(()=>{const out=[];for(const e of document.querySelectorAll('#home *, #x-how-dialog *'))for(const t of [e.title,e.getAttribute('aria-label'),e.getAttribute('aria-valuetext'),...[...e.childNodes].filter(n=>n.nodeType===3).map(n=>n.textContent)])if(t&&/(^|[^\d.,])[-−]0(?![.,]?\d)/.test(t))out.push(t.slice(0,80));return out})()"""
    for w, h in ((1366, 768), (320, 700)):
        g = open_(HERE + "#wallet-v1-T-120-half-1", w=w, h=h); opened(g, "v-brk"); opened(g, "v-data"); g.wait_for_timeout(500)
        raw = g.evaluate("WALLETPAGE.data().monthly.B[120].old")
        ok(f"{w}px: the raw balance is a hair below zero and exported unchanged", -1e-8 < raw < 0 and any(r[:3] == ["120", "December 2036", "B"] and float(r[3]) == raw for r in csv.reader(io.StringIO(g.evaluate("WALLETPAGE.csv()")))), str(raw))
        ok(f"{w}px: it reads 0, with no negative zero anywhere", g.evaluate(NEG) == [] and g.text_content("#v-left [aria-hidden=true]") == "0" and "<0.01M" not in text(g, "#v-left"), f"{g.evaluate(NEG)[:3]} {text(g, '#v-left')}")
        ok(f"{w}px: genuine figures and differences are unchanged", g.text_content("#v-right [aria-hidden=true]") == "0.32M" and "−" in text(g, "#v-breakdown"), text(g, "#v-right"))
        g.context.close()

    print("Back keeps the exact value behind a pending edit")
    for w, h in ((1366, 768), (320, 700)):
        for dest in ("#wallet-v1", "#wallet-v1-bareX-2", "#wallet-v1-barePct-19p86"):
            for way in ("Back", "Forward", "direct"):
                g = open_(HERE + dest, w=w, h=h)
                def go(x): g.evaluate("x=>{location.hash=x}", x); g.wait_for_timeout(60); ready(g)
                def field():
                    if not g.is_visible("#s-n-barePct"):
                        if w < 861 and not g.is_visible("#s-done"): g.click("#s-adjust")
                        if not g.is_visible("#s-n-barePct"): g.click("#s-more")
                    g.focus("#s-n-barePct")
                def seen():     # everything that shows or saves the setting
                    return g.evaluate("""()=>{const $=i=>document.getElementById(i),d=WALLETPAGE.data();delete d.generated;return [SIMUI.settings(),SIMUI.share(),$('s-n-barePct').value,$('s-r-barePct').value,$('s-r-barePct').getAttribute('aria-valuetext'),$('s-s-barePct').textContent,$('v-take').innerText,localStorage.getItem('bitcoin-migration-wallet-v1'),WALLETPAGE.url(),WALLETPAGE.csv(),JSON.stringify(d),$('x-badlink').hidden,$('v-err-barePct').hidden]}""")
                field(); want = seen()
                if way == "Forward": go("#wallet-v1-barePct-90"); go(dest); g.go_back(); ready(g)
                else: go("#wallet-v1-barePct-90")
                field(); g.locator("#s-n-barePct").press("Control+a"); g.keyboard.type("60")
                pending = state(g)["barePct"] == 90 and g.input_value("#s-n-barePct") == "60"
                if way == "Back": g.go_back(); ready(g)
                elif way == "Forward": g.go_forward(); ready(g)
                else: go(dest)
                if g.is_visible("#s-done"): g.click("#s-done")
                g.click("#x-share"); g.wait_for_timeout(250); ready(g); got = seen(); url = g.input_value("#x-url"); g.click("#x-closeshare")
                off = [i for i, (a, b_) in enumerate(zip(want, got)) if a != b_]
                ok(f"{w}px {way} to {dest}: nothing changes after the pending 60 is replaced", pending and not off and url.endswith(dest) and g.evaluate("location.hash") == dest, f"differs at {off}; {url}")
                if way == "Back":
                    field(); g.locator("#s-n-barePct").press("Control+a"); g.keyboard.type("61.23"); g.keyboard.press("Tab"); ready(g)
                    ok(f"{w}px {dest}: a new edit of 61.23 commits", state(g)["barePct"] == 61.23 and "barePct-61p23" in g.evaluate("SIMUI.share()"), g.evaluate("SIMUI.share()"))
                    go("#wallet-v1-barePct-90"); go(dest); field(); g.locator("#s-n-barePct").press("Control+a"); g.keyboard.type("19.86"); g.keyboard.press("Tab"); ready(g)
                    ok(f"{w}px {dest}: typing exactly 19.86 is a real edit", state(g)["barePct"] == 19.86, str(state(g)["barePct"]))
                    go("#wallet-v1-barePct-90"); go("#wallet-v1"); field(); g.locator("#s-n-barePct").press("Control+a"); g.keyboard.type("19.86"); g.keyboard.press("Enter"); ready(g)
                    ok(f"{w}px {dest}: and on Enter over the starting rate", state(g)["barePct"] == 19.86 and g.evaluate("SIMUI.share()") == "wallet-v1-barePct-19p86", g.evaluate("SIMUI.share()"))
                    go("#wallet-v1-barePct-90"); go("#wallet-v1"); field(); g.keyboard.press("Tab"); ready(g)
                    ok(f"{w}px {dest}: passing through the field keeps the exact rate", state(g)["barePct"] is None)
                g.context.close()
    g = open_(); d = g.evaluate("WALLETPAGE.data()")
    ok("Starting fast-break totals", [round(d["monthly"][i][48]["fast_break"]) for i in "ABC"] == [2586838, 2233754, 2456125]); g.context.close()

    print("Signed differences below 1 BTC")
    SIGNED = r"""(()=>[...document.querySelectorAll('#v-breakdown td, #v-table td')].map(e=>e.textContent).filter(t=>/^[+−-]0(?![.,]?\d)/.test(t)))()"""
    for link, word in (("T-19-cover-1-accept-1-bare-1", "less"), ("bare-0p01-cover-0p01", None), ("T-19-half-1-bare-27p38-extra-1-barePct-72p55", "more")):
        g = open_(HERE + "#wallet-v1-" + link); opened(g, "v-brk"); opened(g, "v-data"); g.select_option("#v-measure", "slow"); g.select_option("#v-view", "diff"); ready(g)
        r = g.evaluate("(()=>{const s=SIMUI.settings(),M=WALLETPAGE.core,v=WALLETPAGE.data().monthly,T=s.T;return ['slow','fast','path'].map(k=>['B','C'].map(i=>{const f=M.METRICS[k].value;return f(M.series(s,i)[T])-f(M.series(s,'A')[T])}))})()")
        cells = g.evaluate("[...document.querySelectorAll('#v-breakdown table:nth-of-type(2) tbody tr')].map(tr=>[...tr.querySelectorAll('td')].map(c=>c.textContent))")
        by = dict(zip(("slow", "fast", "path"), r)); flat = [(k, j, d) for k in by for j, d in enumerate(by[k])]
        def expect(d): return "Same" if abs(d) < .001 else f"Under 1 {'less' if d < 0 else 'more'}" if abs(d) < 1 else ("−" if d < 0 else "+") + f"{round(abs(d)):,}"
        want = [[expect(by[k][0]), expect(by[k][1])] for k in ("path", "slow", "fast")]
        got = [row[-2:] for row in cells]
        ok(f"{link}: the change table matches the unrounded differences", got == want, f"{got} vs {want}")
        if word: ok(f"{link}: a sub-BTC difference reads Under 1 {word}, also in Chart data", any(.001 <= abs(d) < 1 for _, _, d in flat) and any(f"Under 1 {word}" in x for row in got for x in row) and f"Under 1 {word}" in g.text_content("#v-table"), str(r))
        ok(f"{link}: no signed zero", g.evaluate(SIGNED) == [], str(g.evaluate(SIGNED)[:3]))
        raw = g.evaluate("(()=>{const d=WALLETPAGE.data();return d.monthly.B[d.selected_month].slow_break-d.monthly.A[d.selected_month].slow_break})()")
        ok(f"{link}: exports keep the unrounded values and the tie band", raw == by["slow"][0] and g.evaluate("[WALLETPAGE.core.TIE,WALLETPAGE.core.classify(50000),WALLETPAGE.core.classify(50001)]") == [50000, "tie-more", "more"])
        g.context.close()

    print("Scope of the modelled pool")
    TIP = "Why 18.09M BTC? Bitcoin’s maximum supply is 21M BTC. At our 6 December 2026 snapshot, approximately 20.12M BTC had been mined, with 0.88M still to come. We exclude 0.01M BTC in very small outputs and 2.02M BTC assumed never to move, leaving 18.09M BTC to model. The excluded 2.02M BTC remains exposed under every strategy."
    shown = lambda g: g.is_visible("#s-pop")
    fits = lambda g: g.evaluate("(()=>{const r=document.getElementById('s-pop').getBoundingClientRect(),p=document.getElementById('s-poptext');return r.left>=0&&r.top>=0&&r.right<=innerWidth&&r.bottom<=innerHeight&&p.parentElement.scrollHeight<=p.parentElement.clientHeight+1})()")
    g = open_()
    k = g.evaluate("(()=>{const e=WALLETPAGE.core,S=e.settings(SIMUI.settings(),'A');return {dorm:S.dorm}})()")
    ok("The tooltip is closed to start with", not shown(g) and k["dorm"] == 2.02)
    g.hover("#v-poolq"); ok("Hover opens it", shown(g) and text(g, "#s-poptext") == TIP, text(g, "#s-poptext"))
    ok("Heading and key figures are bold", g.eval_on_selector_all("#s-poptext strong, #s-poptext b", "e=>e.map(x=>x.textContent)") == ["Why 18.09M BTC?", "21M BTC", "20.12M BTC", "0.88M", "0.01M BTC", "2.02M BTC", "18.09M BTC", "2.02M BTC"] and fits(g))
    shot(g, "pool-tooltip-desktop")
    g.hover("#s-poptext"); g.wait_for_timeout(300); ok("It stays while the pointer is inside", shown(g))
    g.mouse.move(2, 2); g.wait_for_timeout(350); ok("…and closes when the pointer leaves", not shown(g))
    g.hover("#v-poolq"); g.click("#v-poolq"); g.mouse.move(2, 2); g.wait_for_timeout(350); ok("A click keeps it open", shown(g))
    g.click("#v-poolq"); ok("A second click closes it", not shown(g)); g.mouse.move(2, 2)
    g.focus("#v-poolq"); g.keyboard.press("Enter"); ok("Keyboard opens it", shown(g)); g.keyboard.press("Escape"); ok("Escape closes it and returns focus", not shown(g) and g.evaluate("document.activeElement.id") == "v-poolq")
    g.click('[data-xhelp="backup"]'); ok("Other information boxes are unchanged", text(g, "#s-poptext").startswith("Of the BTC that moved") and g.eval_on_selector_all("#s-poptext *", "e=>e.length") == 0); g.keyboard.press("Escape")
    ok("Scope note is visible without expanding anything", g.is_visible("#v-scope"))
    g.click("#x-how")
    table = g.eval_on_selector_all(".v-pooltable tr", "r=>r.map(x=>[...x.children].map(c=>c.textContent))")
    ok("How it works: the pool table", table == [["Maximum supply", "21.00M BTC"], ["Yet to be mined at snapshot", "−0.88M BTC"], ["Existing supply", "20.12M BTC"], ["Very small outputs", "−0.01M BTC"], ["Assumed permanently inactive", "−2.02M BTC"], ["Modelled pool", "18.09M BTC"]] and g.eval_on_selector(".v-pooltable tr:last-child td", "e=>getComputedStyle(e).fontWeight") == "700", str(table))
    how = text(g, "#x-how-dialog")
    ok("How it works: explanations and the added-back examples", all(x in how for x in ("uses a fixed snapshot from 6 December 2026.", "approximately 76% of unspent outputs but only 0.05%", "Their age alone does not establish that they are permanently lost.", "although percentage comparisons change.", "All displayed amounts are rounded.", "Adding the fixed 2.02M to the k1-only totals at the starting settings gives about 6.66M for A, 5.39M for B, 6.19M for C")))
    g.context.close()
    for w, h in ((390, 844), (320, 568)):
        g = open_(w=w, h=h, has_touch=True, is_mobile=True)
        g.tap("#v-poolq"); ok(f"{w}px: a tap opens the tooltip, fully on screen", shown(g) and text(g, "#s-poptext") == TIP and fits(g)); shot(g, f"pool-tooltip-{w}")
        g.tap("#s-popclose"); ok(f"{w}px: it closes", not shown(g))
        g.tap("#x-how"); g.locator(".v-pooltable").scroll_into_view_if_needed(); ok(f"{w}px: the table fits", g.evaluate("(()=>{const d=document.querySelector('.x-how-body');return d.scrollWidth<=d.clientWidth})()")); shot(g, f"pool-how-{w}")
        g.context.close()

    print("Mobile and narrow widths")
    for w, h in ((390, 740), (320, 640), (900, 700), (1100, 700)):
        g = open_(w=w, h=h, is_mobile=w < 500, has_touch=w < 500)
        over = g.evaluate("[...document.querySelectorAll('.x-top a,.x-top button,#home h1,.w-card,#v-chart,.s-panel')].filter(e=>e.getClientRects().length).filter(e=>{const r=e.getBoundingClientRect();return r.right>document.documentElement.clientWidth+1||r.left<-1}).map(e=>e.className||e.id)")
        ok(f"{w}px: no sideways scroll, nothing off the edge", g.evaluate("document.documentElement.scrollWidth<=innerWidth") and not over, str(over))
        if w < 500:
            top = g.evaluate("[...document.querySelectorAll('.x-top>a,.x-top>button')].map(e=>e.getBoundingClientRect().top)")
            ok(f"{w}px: header buttons on one row", max(top) - min(top) < 2, str(top))
            g.tap("#s-adjust"); ok(f"{w}px: Adjust assumptions opens with the figures pinned", g.evaluate("document.getElementById('s-sheet').open") and "4.64M" in text(g, "#s-pin"))
            number(g, "accept", 70); ok(f"{w}px: a change in the panel updates the pinned figures", state(g)["accept"] == 70)
            ok(f"{w}px: the panel doesn't scroll sideways", g.evaluate("(e=>e.scrollWidth<=e.clientWidth+1)(document.getElementById('s-sheetbody'))"))
            shot(g, f"mobile-{w}-sheet"); g.tap("#s-done"); g.click("#s-reset") if g.locator("#s-reset").is_visible() else None; g.tap("#v-brk>summary"); g.wait_for_selector("#v-breakdown table")
            ok(f"{w}px: whole BTC by touch, still no sideways scroll", "1,794,869" in text(g, "#v-breakdown") and g.evaluate("document.documentElement.scrollWidth<=innerWidth"))
            g.goto(HERE + "#wallet-v1-accept-49"); g.reload(); ready(g); g.tap("#s-revs>summary"); g.wait_for_selector('#v-sens table[data-checked="true"]')
            ok(f"{w}px: the delay table, with a marked cell, fits", g.evaluate("[...document.querySelectorAll('#v-sens th,#v-sens td')].every(e=>e.getBoundingClientRect().right<=document.documentElement.clientWidth)"))
            shot(g, f"mobile-{w}-table", full_page=True)
            g.reload(); ready(g); shot(g, f"mobile-{w}"); shot(g, f"mobile-{w}-full", full_page=True)
            g.goto(HERE + "original/"); ready(g)
            ok(f"{w}px original: no sideways scroll", g.evaluate("document.documentElement.scrollWidth<=innerWidth")); shot(g, f"original-{w}")
        g.context.close()

    print("Offline copies")
    n = len(requests)
    g = open_((ROOT / "index.html").as_uri()); ok("Offline wallet page calculates", figures(g) == WANT)
    name, body = download(g, "json"); ok("Offline JSON export", json.loads(body)["version"] == "5.0.0"); ok("Offline CSV export", len(download(g, "csv")[1]) > 10000)
    g.click("#x-share"); ok("Offline share text has no file path", g.input_value("#x-url") == SITE + "#wallet-v1")
    g.click("#x-closeshare"); g.click("#x-other"); ready(g); ok("Opens the companion file", g.url == (ROOT / "original/index.html").as_uri(), g.url)
    g.click("#x-share"); ok("Offline original share text has no file path", g.input_value("#x-url") == SITE + "original/#s323")
    g.click("#x-closeshare"); g.click("#x-current"); ready(g); ok("And back", g.url == (ROOT / "index.html").as_uri(), g.url)
    g.goto((ROOT / "index.html").as_uri() + "#s323-T-24"); g.wait_for_url("**/original/index.html#s323-T-24"); ready(g); ok("Offline legacy link is routed", g.evaluate("SIMUI.settings().T") == 24)
    remote = [u for u in requests[n:] if u.startswith("http")]
    ok("Offline pages make no network request", not remote, str(remote[:3])); g.context.close()
    ok("Downloadable pages contain no analytics", all("umami" not in (ROOT / f).read_text(encoding="utf-8") for f in ("index.html", "original/index.html")))

    ok("No console or script errors", not errors, str(errors[:4]))
    b.close()
server.shutdown()
finish()
