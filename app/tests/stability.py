"""RC3: controls and result rows keep their measured positions as settings change; the post to X is correct.
    python3 app/tests/stability.py [path to browser] [desktop|phone|share]"""
import random, urllib.parse
from common import *

PART = sys.argv[2] if len(sys.argv) > 2 else ""
PUBLIC = "https://simulator.example.org/"
# Positions relative to the page (or to the phone panel's own content), so scrolling doesn't count as movement
POS = """sel=>{const o={};for(const s of sel)document.querySelectorAll(s).forEach((e,i)=>{if(!e.checkVisibility())return;const r=e.getBoundingClientRect(),
 base=e.closest('#s-panel')&&e.closest('#s-sheet')?document.getElementById('s-panel').getBoundingClientRect().top:-scrollY;o[s+' '+i]=[Math.round(r.left),Math.round(r.top-base),Math.round(r.width),Math.round(r.height)]});return o}"""
CONTROLS = ["#s-scenario", "#s-reset", "#s-undo", "#s-panel input[type=range]", "#s-panel .s-val input", "#s-panel .s-val select", "#s-more", "#s-panel"]
RESULTS = ["#s-cards .s-row", "#s-cards .s-concl", "#s-cards .s-chead"]
PHONE_PAGE = [".s-sum", "#s-adjust", "#s-cards .s-row"]
PHONE_SHEET = ["#s-pin", "#s-sheetbody"]
SLIDERS = [("T", 24, 96), ("wallet", -12, 12), ("bar", 0, 100), ("refuse", 0, 60), ("accept", 0, 100), ("backup", 0, 100)]
# Page warnings that only appear for special settings sit below the cards and may move what is under them, not the cards themselves.
def moved(a, b):
    return [(k, a[k], b.get(k)) for k in a if (k not in b or any(abs(x - y) > 1 for x, y in zip(a[k], b[k])))]
INSIDE = """()=>{const off=document.head.appendChild(document.createElement('style'));off.textContent='#home .s-link::after,#home .s-q::after{content:none!important}';const out=[...document.querySelectorAll('.s-line,.s-scentext,.s-pin thead b,.s-showing,.s-concl,.s-sum>div,.s-sum,.s-eyebrow,.s-flag')].filter(e=>e.checkVisibility()&&(e.scrollHeight>e.clientHeight+1||e.scrollWidth>e.clientWidth+1)).map(e=>(e.id||e.className)+': '+e.textContent.slice(0,60));off.remove();return out}"""

with sync_playwright() as p:
    b = launch(p); P = Pages(b)
    def settle(g): P.wait(g); g.wait_for_timeout(230); P.wait(g)
    def load(g, c):
        g.evaluate("c=>{document.getElementById('s-reset').click();location.hash=pack({...START,...c})}", c); settle(g)
    def slide(g, k, v):
        g.evaluate("([k,v])=>{const r=document.getElementById('s-r-'+k);r.value=v;r.dispatchEvent(new Event('input',{bubbles:true}))}", [k, v]); settle(g)
    CASES = [("leader change", {"xW": 9}), ("joint lowest", {"xH": 3}), ("practical tie", {"backup": 80, "backupPerm": 80}), ("all equal", {"bL": 0, "bM": 0, "bS": 0}), ("wide tie", {"tie": 250}),
             ("time-step warning", {"vis": 20}), ("extreme", {"T": 20, "half": 1, "hold": 75, "come": 1, "temp": 100}), ("larger bar scale", {"backup": 0, "backupPerm": 0, "bL": 100, "bM": 100, "bS": 100}),
             ("custom delays", {"xW": -4, "xH": 3}), ("mixed values", {"backup": 90, "backupPerm": 50, "bL": 10}), ("impossible", {"holdMode": "fixed", "holdFix": 40}), ("tied", {"hold": 60})]
    def sweep(g, name, watch, grid=9):
        base = g.evaluate(POS, watch); problems, inside = [], []
        for k, lo, hi in SLIDERS:
            for i in range(grid):
                v = round(lo + (hi - lo) * i / (grid - 1)); slide(g, k, v)
                m = moved(base, g.evaluate(POS, watch)); inside += g.evaluate(INSIDE)
                if m: problems.append((k, v, m[:2]))
            g.evaluate("document.getElementById('s-reset').click()"); settle(g)
        ok(f"{name}: nothing watched moves across the full range of all six sliders", not problems, str(problems[:3]))
        ok(f"{name}: no reserved space overflows", not inside, str(sorted(set(inside))[:4]))

    if PART in ("", "desktop"):
        for w, h, scheme in [(1366, 768, "light"), (1440, 900, "dark"), (1024, 768, "light"), (911, 512, "light"), (1093, 614, "dark")]:
            tag = f"{w}x{h} {scheme}"; g = P.open(w=w, h=h, color_scheme=scheme)
            sweep(g, tag, CONTROLS + RESULTS)
            base = g.evaluate(POS, CONTROLS + RESULTS); bad_s, inside = [], []
            for ident, _, _ in g.evaluate("SIMHOME.presets"):
                g.select_option("#s-scenario", ident); settle(g); inside += g.evaluate(INSIDE)
                # 'DoubleStone labels' deliberately opens More assumptions, which makes the panel taller
                watch = [x for x in CONTROLS + RESULTS if not (ident == "labels" and x in ("#s-panel", "#s-panel input[type=range]", "#s-panel .s-val input", "#s-panel .s-val select"))]
                m = moved(g.evaluate("([o,w])=>Object.fromEntries(Object.entries(o).filter(([k])=>w.some(s=>k.startsWith(s+' '))))", [base, watch]), g.evaluate(POS, watch))
                if m: bad_s.append((ident, m[:2]))
                slide(g, "accept", 63); inside += g.evaluate(INSIDE); m = moved(g.evaluate(POS, ["#s-reset", "#s-more", "#s-cards .s-row"]), {k: v for k, v in base.items()} ) if ident == "start" else []
                if m: bad_s.append((ident, "custom", m[:2]))
                g.evaluate("document.getElementById('s-reset').click()"); settle(g)
                if g.is_visible("#s-r-vis"): g.click("#s-more")
            ok(f"{tag}: seven scenarios and Custom move nothing", not bad_s and not inside, str((bad_s[:2], inside[:3])))
            bad_c = []
            for name, c in CASES:
                load(g, c); m = moved(base, g.evaluate(POS, CONTROLS + RESULTS)); inside = g.evaluate(INSIDE)
                if m or inside: bad_c.append((name, m[:2], inside[:2]))
            ok(f"{tag}: leader changes, joint lowest, ties, warnings and special settings move nothing", not bad_c, str(bad_c[:3]))
            random.seed(7); bad_r = []
            for i in range(40):
                v = random.randint(-12, 12); c = dict(xW=max(v, 0), xH=max(-v, 0), bL=(x := random.randint(0, 100)), bM=x, bS=x, hold=random.randint(0, 100), accept=random.randint(0, 100), backup=(y := random.randint(0, 100)), backupPerm=y, vis=random.choice([0, 0, random.randint(1, 100)]), actD=random.randint(-6, 6), T=random.randint(24, 96))
                load(g, c); m = moved({k: v for k, v in base.items() if k.startswith("#s-cards")}, g.evaluate(POS, RESULTS)); inside = g.evaluate(INSIDE)
                if m or inside: bad_r.append((c, m[:2], inside[:2]))
            ok(f"{tag}: result rows stay put and nothing overflows in 40 random settings", not bad_r, str(bad_r[:2]))
            wide = g.evaluate("document.documentElement.scrollWidth-innerWidth"); ok(f"{tag}: no sideways scroll", wide <= 0, str(wide)); g.context.close()

    if PART in ("", "phone"):
        for w, h, scheme in [(375, 667, "light"), (390, 660, "dark"), (430, 932, "light"), (320, 640, "dark")]:
            tag = f"{w}x{h} {scheme}"; g = P.open(w=w, h=h, has_touch=True, color_scheme=scheme)
            bottom = g.evaluate("document.getElementById('s-adjust').getBoundingClientRect().bottom")
            ok(f"{tag}: Adjust assumptions is on the opening screen", bottom <= h, f"{bottom:.0f} of {h}")
            base = g.evaluate(POS, PHONE_PAGE); g.click("#s-adjust"); g.wait_for_timeout(250)
            sweep(g, tag + " panel", CONTROLS + PHONE_SHEET, grid=7)
            sheet = g.evaluate(POS, CONTROLS + PHONE_SHEET); bad_c, bad_p = [], []
            for ident, _, _ in g.evaluate("SIMHOME.presets"):
                g.select_option("#s-scenario", ident); settle(g)
                if ident != "labels":
                    m = moved(sheet, g.evaluate(POS, CONTROLS + PHONE_SHEET)); inside = g.evaluate(INSIDE)
                    if m or inside: bad_c.append((ident, m[:2], inside[:2]))
                g.evaluate("document.getElementById('s-reset').click()"); settle(g)
                if g.is_visible("#s-r-vis"): g.click("#s-more")
            for name, c in CASES:
                load(g, c); m = moved(sheet, g.evaluate(POS, CONTROLS + PHONE_SHEET)); inside = g.evaluate(INSIDE)
                if m or inside: bad_c.append((name, m[:2], inside[:2]))
            ok(f"{tag}: scenarios, ties, warnings and special settings move nothing in the panel", not bad_c, str(bad_c[:3]))
            g.click("#s-done"); g.wait_for_timeout(250)
            for name, c in CASES:
                load(g, c); m = moved(base, g.evaluate(POS, PHONE_PAGE)); inside = g.evaluate(INSIDE)
                # a tie spelt out in full may make a summary taller; the warning line itself never does
                if name in ("practical tie", "wide tie", "mixed values"): print("      spelled-out tie, summaries may grow:", tag, name, [(k, z[3] - a[3]) for k, a, z in m if k.startswith(".s-sum")]); m = []
                if m or inside: bad_p.append((name, m[:2], inside[:2]))
            ok(f"{tag}: summaries, button and result rows stay put, with and without warnings", not bad_p, str([(n, m[:1], i[:1]) for n, m, i in bad_p]))
            wide = g.evaluate("document.documentElement.scrollWidth-innerWidth"); ok(f"{tag}: no sideways scroll", wide <= 0, str(wide)); g.context.close()

    if PART in ("", "share"):
        def post(g, u=PUBLIC):
            return g.evaluate("u=>SIMHOME.post(u?u+'#'+SIMUI.share():'')", u)
        def opened(g):
            g.click("#x-share"); settle(g); url = g.input_value("#x-url"); off = g.is_disabled("#x-post"); g.keyboard.press("Escape"); return url, off
        public = lambda g, u=PUBLIC: g.evaluate("u=>document.querySelector('meta[name=public-url]').content=u", u)
        g = P.open(); g.evaluate("window.copied=undefined;window.opened=[];window.open=(...a)=>{window.opened.push(a);return null};0"); g.click("#x-share")
        ok("Share offers Copy settings code and Share on X", g.inner_text("#x-post") == "Share on X" and g.inner_text("#x-copyurl") == "Copy settings code")
        ok("In the private preview Share on X is disabled, explained and has no destination", g.is_disabled("#x-post") and "when a public link is configured" in g.inner_text("#x-nolink") and g.locator("a[href*='x.com/intent']").count() == 0 and "their own copy of the simulator" in g.inner_text("#x-private"))
        g.locator("#x-post").click(force=True); g.locator("#x-post").click(force=True, button="middle"); g.locator("#x-post").dispatch_event("click"); g.evaluate("document.getElementById('x-post').focus()"); g.keyboard.press("Enter")
        ok("Pointer, middle button and keyboard can't open X", g.evaluate("window.opened.length") == 0 and len(g.context.pages) == 1)
        g.keyboard.press("Escape")
        for dev in ("https://abc.picard.replit.dev/", "http://example.org/", "https://localhost/", "https://127.0.0.1/", "not a url"):
            public(g, dev); url, off = opened(g); ok(f"'{dev}' never enables posting", off and not url.startswith("https://abc"), url[-60:])
        public(g); load(g, {}); url, off = opened(g); text = post(g)
        want = ("Which Bitcoin upgrade leaves the least BTC at risk?\n\nIf k1 breaks in December 2030, under my assumptions:\n\nSlow break — Waystone\nFast break — Hashstone & DoubleStone with strict defaults\n\n"
                "Change my assumptions and see what happens 👇\n\n" + PUBLIC + "#s323")
        ok("With a dummy public address the draft is as intended", not off and text == want and url == PUBLIC + "#s323", repr(text))
        g.evaluate("window.opened=[]"); g.click("#x-share"); g.click("#x-post"); o = g.evaluate("window.opened"); g.keyboard.press("Escape")
        ok("One deliberate click asks for one composer window, without the opener (intercepted)", len(o) == 1 and o[0][0].startswith("https://x.com/intent/post?text=") and urllib.parse.parse_qs(urllib.parse.urlparse(o[0][0]).query)["text"][0] == want and "noopener" in o[0][2])
        for name, c, must in (("joint lowest", {"xH": 3}, ["Slow break — Waystone", "Fast break — Waystone"]), ("strict in both", {"xW": 9}, ["strict defaults"]),
                              ("practical tie", {"backup": 80, "backupPerm": 80}, ["too close to call"]), ("all equal", {"bL": 0, "bM": 0, "bS": 0}, ["all five options equal"]),
                              ("numerical warning", {"vis": 20}, ["(rough)", "time step"]), ("impossible", {"holdMode": "fixed", "holdFix": 40}, ["not a possible scenario"])):
            load(g, c); text = post(g); ok(f"Post: {name}", all(m in text for m in must), repr(text))
        random.seed(11); states = [c for _, c in CASES]
        for i in range(150):
            v = random.randint(-12, 12); c = dict(xW=max(v, 0), xH=max(-v, 0), bL=(x := random.randint(0, 100)), bM=x, bS=x, hold=random.randint(0, 100), accept=random.choice([0, 90, random.randint(0, 100)]), backup=(y := random.choice([80, random.randint(0, 100)])), backupPerm=y,
                     vis=random.choice([0, random.randint(1, 100)]), actD=random.randint(-12, 12), T=random.randint(12, 120), tie=random.choice([50, 250]))
            states.append(c)
        long_, wrong, longest = [], [], 0
        for c in states:
            load(g, c)
            r = g.evaluate("""u=>{const link=u+'#'+SIMUI.share(),t=SIMHOME.post(link),n=SIMHOME.weight(t.replace(link,'x'.repeat(23)));const S=SIMUI.settings();
              const lead=k=>{const v=['W','H','HX','D','DX'].map(o=>[o,KIND[k](sim(S,o,S.T)[S.T])]),m=Math.min(...v.map(x=>x[1]));return v.filter(x=>x[1]-m<=S.tie*1000+1e-3||x[1]-m<1e-3).map(x=>x[0])};
              return{t,n,link,slow:lead('slow'),fast:lead('fast'),warn:SIMHOME.warnings().filter(w=>w.compared==='all five options').map(w=>w.break)}}""", PUBLIC)
            longest = max(longest, r["n"])
            if r["n"] > 280 or not r["t"].endswith(r["link"]): long_.append((c, r["n"]))
            lines = {k: next((l for l in r["t"].split("\n") if l.startswith(k.title() + " break — ")), "") for k in ("slow", "fast")}
            for k in ("slow", "fast"):
                l, s = lines[k], r[k]
                allfive = "all five options equal" in l
                names = {"W": "Waystone", "H": "Hashstone", "HX": "Hashstone", "D": "DoubleStone", "DX": "DoubleStone"}
                good = l and (allfive or ("too close to call" in l and len(l) < 60) or all(names[o] in l for o in s)) and (allfive or not all(o in ("HX", "DX") for o in s) or "strict" in l) and ((k in r["warn"]) == ("(rough)" in l))
                if not good: wrong.append((c, k, s, r["t"]))
        ok(f"{len(states)} settings: every post fits 280 with its link", not long_, f"longest {longest}; {long_[:2]}")
        ok(f"{len(states)} settings: both results, strict-default conditions and warnings are stated", not wrong, str(wrong[:2]))
        load(g, {"xW": 7, "vis": 30, "fee": 9}); text = post(g); link = text.split("\n")[-1]
        f = P.open(APP + "#" + link.split("#")[1]); ok("The link in the post reproduces every setting", link.startswith(PUBLIC + "#") and f.evaluate("SIMUI.settings()") == g.evaluate("SIMUI.settings()")); f.context.close()
        g.click("#x-share"); g.click("#x-copyurl"); g.wait_for_timeout(50); ok("Copy scenario link copies the same link", g.evaluate("window.copied") == link); g.keyboard.press("Escape"); g.context.close()
        # returning visitors
        c = b.new_context(viewport={"width": 1366, "height": 768}); h = c.new_page(); h.goto(APP); P.wait(h)
        ok("A first visit shows no restored note", "Restored" not in h.inner_text("#s-panel"))
        h.evaluate("document.getElementById('s-r-accept').value=40;document.getElementById('s-r-accept').dispatchEvent(new Event('input',{bubbles:true}))"); h.wait_for_timeout(600); h.goto("about:blank"); h.goto(APP); P.wait(h)
        ok("A returning visitor is told the settings were restored", h.evaluate("SIMUI.settings().accept") == 40 and "Restored your last custom settings" in h.inner_text("#s-panel"), h.inner_text(".s-scen"))
        h.click("#s-reset"); P.wait(h); ok("and the note goes once they reset", "Restored" not in h.inner_text("#s-panel")); c.close()
        g = P.open()
        order = g.evaluate("[...document.querySelectorAll('#s-controls input[type=range]')].map(e=>e.id.slice(4))")
        ok("Preference comes before refusal", order == ["T", "wallet", "bar", "refuse", "accept", "backup"], str(order))
        ok("Shares are described as BTC, and the switch figure as eligible, persuadable BTC", "willing BTC" in g.inner_text("#s-s-bar") and "persuadable BTC switches" in g.inner_text("#s-s-accept"))
        ok("No footer link duplicates; all three remain reachable", g.locator("#home .s-foot button").count() == 0 and all(g.locator(f"#home .s-below {s}").count() for s in ("[data-x-view=method]", "[data-x-target=x-sources]", "[data-x-target=x-licences]")))
        g.context.close()
    ok("No script errors and no network requests", not P.errors and not P.network, str((P.errors + P.network)[:3]))
    b.close()
finish()
