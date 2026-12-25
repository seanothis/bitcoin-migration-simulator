"""RC4 regression assertions: the four RC2 audit findings and smaller ones, then the RC4 brief's new behaviour.
    python3 app/tests/rc4.py [path to browser] [audit|dates|ui]"""
import json, re, time
from common import *

PART = sys.argv[2] if len(sys.argv) > 2 else ""
# A counting clipboard. Nothing ever touches the machine's own.
MOCK = """window.clip={value:'KNOWN',reads:0,writes:0,deny:false};Object.defineProperty(navigator,'clipboard',{value:{
 writeText:async t=>{clip.writes++;if(clip.deny)throw new Error('denied');clip.value=t},readText:async()=>{clip.reads++;return clip.value},read:async()=>{clip.reads++;return[]},write:async()=>{clip.writes++}}});"""
STATE = """()=>({set:SIMUI.settings(),code:SIMUI.share(),rows:[...document.querySelectorAll('.s-card .s-row')].map(e=>[e.dataset.so,+e.dataset.v,e.className]),
 eyebrows:[...document.querySelectorAll('.s-concl .s-eyebrow')].map(e=>e.textContent),warn:[...document.querySelectorAll('.s-notes')].map(e=>e.textContent),
 sep:[document.getElementById('s-separate').hidden,document.getElementById('s-separate').disabled]})"""

with sync_playwright() as p:
    b = launch(p); P = Pages(b)
    def page(code="", w=1366, h=768, saved=None, **kw):
        c = b.new_context(viewport={"width": w, "height": h}, accept_downloads=True, **kw); g = c.new_page(); g.add_init_script(MOCK)
        if saved: g.add_init_script(f"if(!sessionStorage.x){{localStorage.setItem('sim-v323',{saved!r});sessionStorage.x=1}}")
        g.on("pageerror", lambda e: P.errors.append(str(e))); g.on("console", lambda m: m.type == "error" and P.errors.append(m.text))
        g.on("request", lambda r: r.url.startswith("http") and P.network.append(r.url))
        g.set_default_timeout(120000); g.goto(APP + ("#" + code if code else "")); P.wait(g); return g
    def settle(g): P.wait(g); g.wait_for_timeout(280); P.wait(g)
    def close(g): g.context.close()
    st = lambda g: g.evaluate(STATE)
    def typed(g, k, v, commit="Tab"): x = g.locator("#s-n-" + k); x.fill(str(v)); x.press(commit); settle(g)
    def slide(g, k, v):
        g.evaluate("([k,v])=>{const r=document.getElementById('s-r-'+k);r.value=v;r.dispatchEvent(new Event('input',{bubbles:true}))}", [k, v]); settle(g)
    def view(g, v): g.click(f".x-modes [data-x-view={v}]"); settle(g)
    def link(g):
        g.click("#x-share"); settle(g); u = g.input_value("#x-url").split("#")[-1]; g.click("#x-closeshare"); return u
    def reset(g): g.evaluate("document.getElementById('s-reset').click()"); settle(g)
    def load(g, code):
        g.evaluate("c=>{document.getElementById('reset').click()}", code); settle(g); g.evaluate("c=>location.hash=c", code); settle(g)
    OTHER = "s323-holdFix-30-holdMode-fixed-accept-10-T-90-bL-55-bM-55-bS-55"     # someone else's earlier settings in the receiving browser

    if PART in ("", "audit"):
        print("Audit 1: the refusal rule survives the edit path")
        def nineteen():
            g = page(); view(g, "analysis"); g.press("#m-bAll", "ArrowLeft"); settle(g); view(g, "home"); return g
        def drag(g, to):
            box = g.locator("#s-r-bar").bounding_box(); at = lambda v: (box["x"] + 11 + (box["width"] - 22) * v / 100, box["y"] + box["height"] / 2)
            g.mouse.move(*at(g.evaluate("+document.getElementById('s-r-bar').value"))); g.mouse.down()
            for v in to: g.mouse.move(*at(v), steps=8)
            g.mouse.up(); settle(g)
        results = {}
        for name, act in (("typed 40", lambda g: typed(g, "bar", 40)), ("typed 20 then 40", lambda g: (typed(g, "bar", 20), typed(g, "bar", 40))),
                          ("dragged", lambda g: drag(g, [40])), ("dragged through 20", lambda g: drag(g, [20, 40])),
                          ("arrow keys through 20", lambda g: [g.press("#s-r-bar", "ArrowRight") for _ in range(21)] and settle(g))):
            g = nineteen(); act(g)
            if name.startswith("dragged"): typed(g, "bar", 40) if st(g)["set"]["bM"] != 40 else None
            s = st(g); results[name] = (s["code"], s["rows"], link(g))
            ok(f"{name}: stays linked, 10% refusal", s["set"]["holdMode"] == "linked" and g.input_value("#s-n-refuse") == "10", s["code"]); close(g)
        ok("Every route gives identical settings, links and both sets of results", len({json.dumps(v) for v in results.values()}) == 1)

        print("Audit 1: a shared link behaves like the original on the next edit")
        g = page(); typed(g, "bar", 2); code = link(g); h = page(code, saved=OTHER)
        ok("Recipient with conflicting saved settings matches", st(h) == st(g), h.evaluate("SIMUI.share()"))
        typed(g, "bar", 20); typed(h, "bar", 20); ok("and after raising preference to 20% in both", st(h) == st(g) and st(g)["code"] == "s323", st(h)["code"]); close(g); close(h)
        g = page("s323-holdFix-5-holdMode-fixed"); ok("A fixed link with the starting numbers stays fixed", st(g)["set"]["holdMode"] == "fixed" and g.input_value("#s-scenario") == "custom")
        typed(g, "bar", 2); s = st(g); ok("Fixed refusal holds preference at its own level and says why", s["set"]["bM"] == 5 and s["set"]["holdFix"] == 5 and "Fixed refusal needs 5%" in g.inner_text("#s-s-bar"))
        typed(g, "bar", 40); h = page(link(g), saved=OTHER); ok("Fixed rule and value survive the link", st(h) == st(g) and st(g)["set"]["holdFix"] == 5)
        typed(g, "bar", 25); typed(h, "bar", 25); ok("and the next edit", st(h) == st(g)); close(g); close(h)
        g = page(); typed(g, "bar", 40); g.select_option("#s-scenario", "waylate"); settle(g); typed(g, "accept", 60); g.click("#s-restore"); settle(g)
        view(g, "analysis"); view(g, "home"); ok("Scenario, Restore and mode switches leave a linked preset linked", st(g)["set"]["holdMode"] == "linked" and st(g)["set"]["xW"] == 7); close(g)

        print("Audit 2: every shared scenario can be read back")
        g = page("s323-bL-90-bM-90-bS-90-hold-90"); before = st(g); url = g.url
        ok("90% x 90%: Set separately is disabled with the reason", before["sep"] == [False, True] and "Over 60%" in g.inner_text("#s-s-refuse") and "can’t exceed 60%" in g.get_attribute("#s-separate", "title"))
        g.click("#s-separate", force=True); settle(g); ok("Forcing a click changes neither settings nor address", st(g) == before and g.url == url)
        code = link(g); h = page(code, saved=OTHER); ok("The linked case shares and reopens exactly", code == "s323-bL-90-bM-90-bS-90-hold-90" and st(h) == before); close(g); close(h)
        for hold, can in ((80, True), (79.99, True), (80.01, False)):
            g = page(f"s323-bL-75-bM-75-bS-75-hold-{str(hold).replace('.', 'p')}"); before = st(g)
            ok(f"75% preference x {hold}% linked: separation {'allowed' if can else 'refused'}", before["sep"] == [False, not can])
            if can:
                g.click("#s-separate"); settle(g); s = st(g); h = page(link(g), saved=OTHER)
                ok(f"  converts exactly and reopens with the same figures ({s['set']['holdFix']}%)", s["set"]["holdMode"] == "fixed" and abs(s["set"]["holdFix"] - 75 * hold / 100) < 1e-9 and st(h) == s and [r[1] for r in s["rows"]] == [r[1] for r in before["rows"]] or all(abs(x[1] - y[1]) < .01 for x, y in zip(s["rows"], before["rows"]))); close(h)
            close(g)
        bad = "s323-bL-90-bM-90-bS-90-hold-90-holdFix-81-holdMode-fixed"
        g = page(bad); ok("An invalid RC2 link names the rejected value and says it isn't the sender's scenario", g.is_visible("#x-badlink") and "holdFix = 81" in g.inner_text("#x-badlink") and "not the sender’s results" in g.inner_text("#x-badlink"), g.inner_text("#x-badlink"))
        view(g, "analysis"); ok("The warning is there in Advanced too", g.is_visible("#x-badlink")); view(g, "home"); reset(g); ok("and goes with Reset", not g.is_visible("#x-badlink")); close(g)
        for good in ("s323-T-24", "s32-T-24", "s323-dbl-1", "s323-T-24-riv-HX-brk-fast"):
            g = page(good); ok(f"Valid older link {good} has no warning", not g.is_visible("#x-badlink")); close(g)

        print("Audit 2: the Share panel is never stale, and copies only on request")
        g = page(); g.click("#x-share"); settle(g)
        for _ in range(12):
            g.keyboard.press("Tab")
            if g.evaluate("document.activeElement.id") == "s-scenario": break
        g.keyboard.press("ArrowDown"); settle(g)
        ok("Scenario changed by keyboard with Share open: the panel shows the new link", g.is_visible("#x-sharebox") and g.input_value("#x-url").endswith("#s323-xW-7"), g.input_value("#x-url")[-20:])
        g.click("#x-copyurl"); g.wait_for_timeout(60); ok("and Copy writes it, once", g.evaluate("clip.value").endswith("#s323-xW-7") and g.evaluate("clip.writes") == 1)
        def current(label):
            settle(g)
            if not g.is_visible("#x-sharebox"): g.click("#x-share"); settle(g)
            n = g.evaluate("clip.writes"); g.click("#x-copyurl"); g.wait_for_timeout(60)
            want = g.evaluate("SIMUI.share()"); ok(f"Copy after {label} gives the current settings", g.evaluate("clip.value").split("#")[-1] == want and g.evaluate("clip.writes") == n + 1, want)
        typed(g, "accept", 66, "Enter"); current("typing and Enter")
        g.fill("#s-n-accept", "55"); g.press("#s-n-accept", "Tab"); current("typing and Tab")
        g.click("#s-restore"); current("Restore")
        g.click("#s-reset"); current("Reset"); g.click("#x-closeshare"); g.click("#s-undo"); current("Undo of Reset")
        g.click("#x-closeshare"); reset(g); g.evaluate("document.getElementById('s-revs').open=true"); settle(g); g.click("#s-rev-fast [data-xtry]"); current("a reversal example"); g.click("#s-rev-fast [data-xundo]"); current("its Undo")
        view(g, "analysis"); g.click("#x-share") if not g.is_visible("#x-sharebox") else None; g.locator("#m-T").focus(); g.keyboard.press("ArrowRight"); current("a change in Advanced")
        g.fill("#s-n-accept", "44") if False else None
        close(g)
        for code in ("s323-xW-7", "s323-backupPerm-0", "s323-vis-20", "s323-holdFix-12-holdMode-fixed", "s323-bL-10-bM-30-bS-60-stay-50"):
            g = page(code); a, c = page(code), page(code, saved=OTHER); ok(f"{code}: fresh and conflicting browsers match, warnings included", st(a) == st(g) == st(c))
            for x in (g, a, c): typed(x, "accept", 63)
            ok(f"{code}: and after the same next edit", st(a) == st(g) == st(c)); close(g); close(a); close(c)

        print("Opening Share has no side effects")
        g = page(); url = g.url; downloads = []; g.on("download", lambda d: downloads.append(d)); g.evaluate("window.opened=0;window.open=()=>{window.opened++};0")
        g.click("#x-share"); settle(g); g.locator("#x-url").focus(); g.keyboard.press("Escape"); g.click("#x-share"); g.click("#x-closeshare"); g.focus("#x-share"); g.keyboard.press("Enter"); settle(g); typed(g, "accept", 70)
        ok("Open, focus, update, dismiss, reopen: no clipboard read or write, download, navigation or window", g.evaluate("[clip.reads,clip.writes,clip.value,opened]") == [0, 0, "KNOWN", 0] and not downloads and g.url == url)
        g.click("#x-share") if not g.is_visible("#x-sharebox") else None; ok("No 'copied' message until asked", g.inner_text("#x-shared") == "")
        g.focus("#x-copyurl"); g.keyboard.press("Enter"); g.wait_for_timeout(60); ok("Keyboard activation writes once and then confirms", g.evaluate("clip.writes") == 1 and g.inner_text("#x-shared") == "Settings code copied." and g.get_attribute("#x-shared", "role") == "status")
        g.evaluate("clip.deny=true;clip.writes=0;0"); typed(g, "accept", 71); g.click("#x-share") if not g.is_visible("#x-sharebox") else None; g.click("#x-copyurl"); g.wait_for_timeout(60)
        ok("A refused copy says so, claims no success and leaves the link selectable", "blocked" in g.inner_text("#x-shared") and "copied" not in g.inner_text("#x-shared").lower().replace("copying", "") and g.input_value("#x-url").endswith("#s323-accept-71") and g.evaluate("(()=>{const e=document.getElementById('x-url');return e.selectionEnd-e.selectionStart===e.value.length})()"))
        close(g)
        g = page(w=390, h=660, has_touch=True); g.tap("#x-share"); settle(g); ok("Touch: opening writes nothing", g.evaluate("clip.writes") == 0); g.tap("#x-copyurl"); g.wait_for_timeout(60); ok("Touch: Copy writes once", g.evaluate("clip.writes") == 1 and g.is_disabled("#x-post")); close(g)

        print("Audit 3: reversal examples say exactly what they change")
        NAMES = {"xW": "Waystone wallet delay", "xH": "Hashstone wallet delay", "bL": "standalone-k1 preference", "bM": "standalone-k1 preference", "bS": "standalone-k1 preference", "hold": "Waystone refusal", "holdFix": "Waystone refusal",
                 "backup": "ordinary backup coverage", "backupPerm": "permanent holdouts’ backup coverage", "accept": "strict-default acceptance", "T": "k1 break date", "vis": "DoubleStone extra uptake", "actD": "DoubleStone activation"}
        LOW = """([s,k,n])=>{const v=['W','H','HX','D','DX'].map(o=>[o,KIND[k](sim(s,o,s.T,undefined,n)[s.T])]),m=Math.min(...v.map(x=>x[1]));return v.filter(x=>x[1]-m<1e-3||x[1]-m<=s.tie*1000).map(x=>x[0])}"""
        total = 0
        for code in ("s323-backupPerm-0", "s323", "s323-xH-1-vis-50", "s323-xW-4-xH-4", "s323-bL-10-bM-30-bS-60", "s323-holdFix-10-holdMode-fixed"):
            g = page(code); view(g, "analysis"); g.wait_for_function("document.getElementById('x-examples').dataset.state==='done'", timeout=120000)
            targets = g.evaluate("[...document.querySelectorAll('#x-examples [data-xtry]')].map(e=>[e.dataset.xk,e.dataset.xtry,e.textContent,e.parentElement.textContent])"); wrong = []
            for k, target, label, sentence in targets:
                g.wait_for_function("document.getElementById('x-examples').dataset.state==='done'", timeout=120000)
                before = g.evaluate("SIMUI.settings()"); g.click(f'#x-ex-{k} [data-xtry="{target}"]'); settle(g); after = g.evaluate("SIMUI.settings()"); total += 1
                diff = [x for x in before if before[x] != after[x]]
                said = {NAMES.get(x, x) for x in diff}
                if "Waystone refusal" not in said and g.evaluate("([a,b])=>Math.abs(people(a).hold-people(b).hold)>1e-6", [before, after]): said.add("Waystone refusal")
                was, now, fine = g.evaluate(LOW, [before, k, 1]), g.evaluate(LOW, [after, k, 1]), g.evaluate(LOW, [after, k, 16])
                who = {"W": "Waystone", "H": "Hashstone", "HX": "Hashstone", "D": "DoubleStone", "DX": "DoubleStone"}
                only_strict = any(o + "X" in now and o not in now for o in ("H", "D"))
                problems = [n for n in said if n not in label]
                problems += [n for n in set(NAMES.values()) - said if n in label]
                if (len(said) > 1) != label.startswith("Combined change"): problems.append("combined label")
                if set(was) & set(now) or now != fine: problems.append("not a stable reversal")
                if any(who[o] not in sentence.split("Change")[0].split("Combined")[0] for o in now): problems.append("leaders")
                if only_strict and "strict" not in sentence.split("Change")[0].split("Combined")[0]: problems.append("strict qualifier")
                g.wait_for_function("document.querySelector('#x-examples [data-xundo]')", timeout=60000); g.click("#x-examples [data-xundo]"); settle(g)
                if g.evaluate("SIMUI.settings()") != before: problems.append("undo")
                if problems: wrong.append((target, label, diff, problems))
            ok(f"{code}: {len(targets)} Advanced examples clicked, checked and undone", not wrong, str(wrong[:3])); close(g)
        print(f"      examples applied by clicking: {total}")
        g = page("s323-backupPerm-0"); view(g, "analysis"); g.wait_for_function("document.getElementById('x-examples').dataset.state==='done'", timeout=120000); t = g.inner_text("#x-examples")
        ok("The audit's case: 90% to 89% is no longer offered as one change", "Reduce usable backup coverage to 89%" not in t and not re.search(r"ordinary backup coverage 90% → 89%(?!.*permanent)", t)); close(g)

        print("Audit 4: each DoubleStone cell is warned about the pair it shows")
        def cell(code, vis, col):
            g = page(code); view(g, "analysis"); g.wait_for_function("document.querySelector('#x-dbl-grid tbody tr')")
            t = g.locator("#x-dbl-grid tbody tr").nth([0, 10, 20, 30, 50].index(vis)).locator("td").nth(col + 1).inner_text(); close(g); return t
        t = cell("s323-T-25-half-1-bL-80-hold-75-come-1-backup-0", 50, 3); ok("Sign reversal at 50%, one month later column set: marked", "(rough)" in cell("s323-T-25-half-1-bL-80-hold-75-come-1-backup-0", 50, 4), t)
        t = cell("s323-backupPerm-0", 20, 2); ok("Gap crossing the tie band at 20%, equal activation: marked", "(rough)" in t, t)

        print("Smaller findings")
        for commit in ("Enter", "Tab", "blur", "view", "share"):
            g = page(); x = g.locator("#s-n-refuse"); x.fill("40")
            if commit == "blur": g.evaluate("document.activeElement.blur()")
            elif commit == "view": view(g, "analysis"); view(g, "home")
            elif commit == "share": g.click("#x-share"); g.click("#x-closeshare")
            else: x.press(commit); x.press("Tab") if commit == "Enter" else None
            settle(g); got = [g.input_value("#s-n-refuse"), g.input_value("#s-r-refuse"), g.evaluate("100*people(SIMUI.settings()).hold/pool(SIMUI.settings()).V"), st(g)["code"]]
            ok(f"40% refusal at 20% preference, committed by {commit}: field, slider, model and code agree on 20%", got[0] == "20" and got[1] == "20" and abs(got[2] - 20) < 1e-9 and got[3] == "s323-hold-100", str(got))
            if commit == "Enter": ok("and the limit is explained", "Above preference. Set to 20%" in g.inner_text("#s-s-refuse"))
            close(g)
        g = page(); typed(g, "accept", 150, "Enter"); ok("150% acceptance is set to 100% and shown", g.input_value("#s-n-accept") == "100" and st(g)["set"]["accept"] == 100 and "Out of range" in g.inner_text("#s-s-accept"))
        reset(g); view(g, "analysis"); g.fill("#fee", "5001"); g.press("#fee", "Tab"); settle(g)
        ok("Fee 5001 is refused: field, settings and code keep 2, with a message", g.input_value("#fee") == "2" and st(g)["set"]["fee"] == 2 and st(g)["code"] == "s323" and "isn’t a fee" in g.inner_text("#x-feenote"), g.input_value("#fee"))
        g.fill("#fee", "12"); g.press("#fee", "Tab"); settle(g); ok("A valid fee is kept", st(g)["set"]["fee"] == 12 and g.inner_text("#x-feenote") == ""); close(g)
        g = page("s323-bL-10-bM-30-bS-60-stay-50"); a = g.input_value("#s-n-bar"); view(g, "analysis"); z = g.input_value("#m-bAll")
        ok("Mixed preferences: both modes use willing BTC", abs(float(a) - 20) < .5 and float(z) == 20, f"Simple {a}, Advanced slider {z}"); close(g)
        for code, needs in (("s323-vis-30", ["DoubleStone, with strict wallet defaults"]), ("s323", ["Hashstone & DoubleStone, with strict wallet defaults", "Waystone"]), ("s323-backup-80-backupPerm-80", ["Practical tie", "Too close to call (within 50,000 BTC)"]), ("s323-vis-20", ["Warning:", "Not settled"])):
            g = page(code); g.evaluate("document.getElementById('copy').click()"); g.wait_for_function("clip.writes>0"); t = g.evaluate("clip.value"); five = t.split("All five options")[1]
            ok(f"Copied summary {code}: five outcomes, qualifiers and warnings", all(n in five for n in needs) and five.count("DoubleStone / flag + strict defaults: ") == 2 and five.count("  Waystone: ") == 2 and "Waystone vs Hashstone" in t, five[:300]); close(g)

        print("Exports are checked against the reviewed decoder")
        g = page(); g.evaluate("SIMUI.set({...START,holdMode:'fixed',holdFix:81,bL:90,bM:90,bS:90});0"); settle(g); g.evaluate("document.getElementById('s-reset') && document.querySelectorAll('#home details.s-detail').forEach(d=>d.open=true)")
        got = []; g.on("download", lambda d: got.append(d))
        for run in ("csv", "json", "copy"): g.click(f"[data-x-run={run}]"); g.wait_for_timeout(200)
        g.click("#x-share"); settle(g)
        ok("A state that can't be saved is refused with a reason, not exported or capped", not got and g.evaluate("clip.writes") == 0 and g.is_disabled("#x-copyurl") and "holdFix" in g.inner_text("#x-shared") and g.evaluate("SIMUI.settings().holdFix") == 81); close(g)

    if PART in ("", "dates"):
        print("The full date range")
        g = page()
        for sel, where in (("#s-n-T", "Simple"),):
            o = g.eval_on_selector_all(sel + " option", "a=>a.map(e=>[+e.value,e.textContent])")
            ok(f"{where}: 120 months, January 2027 to December 2036", len(o) == 120 and o[0] == [1, "January 2027"] and o[-1] == [120, "December 2036"] and [x[0] for x in o] == list(range(1, 121)))
        ok("Simple slider covers the same range and starts at December 2030", g.get_attribute("#s-r-T", "min") == "1" and g.get_attribute("#s-r-T", "max") == "120" and g.input_value("#s-r-T") == "48")
        view(g, "analysis"); ok("Advanced covers the same range", g.get_attribute("#m-T", "min") == "1" and g.get_attribute("#m-T", "max") == "120"); view(g, "home")
        bad = []
        for m in range(1, 121):
            slide(g, "T", m)
            if st(g)["set"]["T"] != m or g.input_value("#s-n-T") != str(m): bad.append(m)
        ok("All 120 months select from the slider", not bad, str(bad[:5]))
        for m in (1, 23, 24, 48, 96, 97, 120):
            g.select_option("#s-n-T", str(m)); settle(g); eng = g.evaluate("s=>['slow','fast'].flatMap(k=>['W','H','HX','D','DX'].map(o=>KIND[k](sim(s,o,s.T)[s.T])))", st(g)["set"])
            rows = [r[1] for r in st(g)["rows"]]; code = link(g); h = page(code); view(h, "analysis")
            ok(f"Month {m}: figures, link and Advanced agree; no 'usual range' wording", rows == eng and h.evaluate("SIMUI.settings().T") == m and h.input_value("#m-T") == str(m) and "usual range" not in g.inner_text("#home"))
            with g.expect_download() as d: g.evaluate("document.getElementById('json').click()")
            ok(f"Month {m}: the settings file holds it", json.loads(open(d.value.path()).read())["settings"]["T"] == m); close(h)
        slide(g, "T", 100); g.click("#s-reset"); settle(g); ok("Reset returns to December 2030", st(g)["set"]["T"] == 48); g.click("#s-undo"); settle(g); ok("Undo returns to the chosen month", st(g)["set"]["T"] == 100)

        print("Before wallets are ready")
        for change in ("s323", "s323-xW-7", "s323-xH-7", "s323-actD-6", "s323-rK-6"):
            load(g, change); s = st(g)["set"]; first = g.evaluate("s=>['W','H','D'].map(o=>dates(s,o).first)", s); wrong = []
            months = sorted({m for f in first for m in (f - 1, f, f + 1) if 1 <= m <= 120} | {1})
            for m in months:
                slide(g, "T", m); t = g.inner_text("#s-avail"); late = [n for n, f in zip(("Waystone", "Hashstone", "DoubleStone"), first) if m < f]
                allsame = g.evaluate("s=>{const v=['slow','fast'].map(k=>['W','H','HX','D','DX'].map(o=>KIND[k](sim(s,o,s.T)[s.T])));return v.every(a=>Math.max(...a)-Math.min(...a)<1e-3)}", st(g)["set"])
                if len(late) == 3: good = t == "No upgrade wallets are available yet in this scenario."
                elif late: good = all(n in t for n in late) and "aren’t ready" in t
                else: good = t == "" or (t.startswith("Wallets are only just ready") and allsame and m == min(first))
                if len(late) == 3: good = good and allsame and st(g)["eyebrows"] == ["No difference"] * 2
                if not good: wrong.append((m, first, t, allsame))
            ok(f"{change}: messages before, at and after each wallet start (months {months})", not wrong, str(wrong[:3]))
        close(g)

    if PART in ("", "ui"):
        print("Info boxes float; nothing moves")
        POS = """()=>({at:[...document.querySelectorAll('#s-panel input[type=range],#s-panel,.s-card,.s-sum,.s-row,#s-adjust')].filter(e=>e.checkVisibility()).map(e=>{const r=e.getBoundingClientRect();return[r.left,r.top,r.width,r.height]}),scroll:[scrollX,scrollY,document.getElementById('s-sheetbody').scrollTop]})"""
        def moved(a, z): return max([abs(x - y) for p_, q in zip(a["at"], z["at"]) for x, y in zip(p_, q)] or [0]), max(abs(x - y) for x, y in zip(a["scroll"], z["scroll"]))
        BOX = "()=>{const r=document.getElementById('s-pop').getBoundingClientRect();return[r.left,r.top,r.right,r.bottom,r.width]}"
        inside = lambda r, w, h: r[0] >= 0 and r[1] >= 0 and r[2] <= w and r[3] <= h + .5
        clear = lambda r, o: r[2] <= o[0] or r[0] >= o[2] or r[3] <= o[1] or r[1] >= o[3]
        rect = lambda g, s: g.evaluate("s=>{const r=document.querySelector(s).getBoundingClientRect();return[r.left,r.top,r.right,r.bottom]}", s)
        for w, h, phone in ((1366, 768, False), (390, 660, True), (375, 667, True)):
            g = page(w=w, h=h, has_touch=phone, is_mobile=phone); act = (lambda s: g.tap(s)) if phone else (lambda s: g.click(s))
            if phone: g.tap("#s-adjust"); g.wait_for_timeout(250)
            else: g.click("#s-more")
            keys = ["T", "wallet", "bar", "refuse", "accept", "backup"]; worst = [0, 0]; bad = []
            for k in keys:
                sel = f"#s-panel [data-xhelp={k}]"; g.locator(sel).scroll_into_view_if_needed(); g.wait_for_timeout(60); a = g.evaluate(POS); act(sel); g.wait_for_timeout(120); z = g.evaluate(POS); r = g.evaluate(BOX)
                d = moved(a, z); worst = [max(worst[0], d[0]), max(worst[1], d[1])]
                over_slider = not clear(r, rect(g, "#s-r-" + k)); over_pin = phone and not clear(r, rect(g, "#s-pin"))
                if not (g.is_visible("#s-pop") and inside(r, w, h) and 250 <= r[4] <= 300 and not over_slider and not over_pin and g.get_attribute(sel, "aria-expanded") == "true" and g.locator("[data-xhelp][aria-expanded=true]").count() == 1):
                    bad.append((k, [round(x) for x in r], over_slider, over_pin))
                act("#s-popclose"); g.wait_for_timeout(60); d = moved(a, g.evaluate(POS)); worst = [max(worst[0], d[0]), max(worst[1], d[1])]
                if g.is_visible("#s-pop"): bad.append((k, "close"))
            ok(f"{w}x{h}: every main info box is on screen, clear of its slider and the pinned figures", not bad, str(bad[:3]))
            ok(f"{w}x{h}: opening and closing help moves controls and scroll by 0 px", worst == [0, 0] or (worst[0] < .5 and worst[1] < .5), f"max control displacement {worst[0]:.1f} px, max scroll change {worst[1]:.1f} px")
            sel = "#s-panel [data-xhelp=bar]"; g.locator(sel).scroll_into_view_if_needed()
            act(sel); act(sel); ok(f"{w}x{h}: tapping or clicking the icon again closes it", not g.is_visible("#s-pop"))
            act(sel); act("#s-scenario + .s-scentext") ; ok(f"{w}x{h}: clicking outside closes it", not g.is_visible("#s-pop")) if not phone else None
            for key in ("Enter", " "):
                g.focus(sel); g.keyboard.press(key); g.wait_for_timeout(80); opened = g.is_visible("#s-pop") and g.evaluate("document.activeElement.id") == "s-popclose"; g.keyboard.press("Escape"); g.wait_for_timeout(80)
                ok(f"{w}x{h}: {'Space' if key == ' ' else key} opens, Escape closes and returns focus", opened and not g.is_visible("#s-pop") and g.evaluate("document.activeElement.dataset.xhelp") == "bar" and (not phone or g.is_visible("#s-sheet")))
            if phone:
                act(sel); act("#s-done"); g.wait_for_timeout(200); ok(f"{w}x{h}: closing the panel closes the box", not g.is_visible("#s-pop"))
                for k in ("def-slow", "def-fast"):
                    s_ = f".s-card [data-xhelp={k}]"; g.locator(s_).scroll_into_view_if_needed(); g.wait_for_timeout(60); a = g.evaluate(POS); g.tap(s_); g.wait_for_timeout(120)
                    ok(f"{w}x{h}: {k} definition floats", g.is_visible("#s-pop") and inside(g.evaluate(BOX), w, h) and max(moved(a, g.evaluate(POS))) < .5 and (("slow break" if k == "def-slow" else "count equally") in g.inner_text("#s-pop").lower())); g.tap("#s-popclose")
                small = g.evaluate("""[...document.querySelectorAll('#home .s-q')].filter(e=>e.checkVisibility()).map(e=>e.getBoundingClientRect().height-2*parseFloat(getComputedStyle(e,'::after').top)).filter(x=>x<44)""")
                ok(f"{w}x{h}: info icons have 44px touch targets", not small, str(small))
            else:
                g.hover("#s-panel [data-xhelp=accept]"); g.wait_for_timeout(150); shown = g.is_visible("#s-pop"); g.hover("#s-pop"); g.wait_for_timeout(400); stays = g.is_visible("#s-pop"); g.mouse.move(1300, 700); g.wait_for_timeout(450)
                ok("Hover previews, the pointer can move into the box, and leaving closes it", shown and stays and not g.is_visible("#s-pop"))
                g.click("#s-panel [data-xhelp=accept]"); g.mouse.move(1300, 700); g.wait_for_timeout(450); ok("A click pins it", g.is_visible("#s-pop"))
                view(g, "analysis"); ok("Changing mode closes it", not g.is_visible("#s-pop"))
            close(g)

        print("Labels and icons stay together")
        for w in (320, 360, 375, 430, 768, 860, 861, 1024, 1199, 1366):
            g = page(w=w, h=800, has_touch=w < 861)
            if w < 861: g.tap("#s-adjust"); g.wait_for_timeout(200)
            off = g.evaluate("[...document.querySelectorAll('#s-controls .s-lab')].filter(e=>{const l=e.querySelector('label').getBoundingClientRect(),q=e.querySelector('button').getBoundingClientRect(),m=q.top+q.height/2;return m<l.top||m>l.bottom}).map(e=>e.textContent)")
            wide = g.evaluate("document.documentElement.scrollWidth-innerWidth"); ok(f"{w}px: icons beside their labels, no sideways scroll", not off and wide <= 0, f"{off} {wide}"); close(g)

        print("Reset and Undo")
        g = page(); ok("Reset is an outlined button, disabled at the untouched start", g.is_disabled("#s-reset") and g.inner_text("#s-reset") == "↺ Reset" and not g.is_visible("#s-undo"))
        for code in ("s323-temp-40", "s323-holdFix-5-holdMode-fixed", "s323-fee-9", "s323-hold-25p01", "s323-riv-HX"):
            load(g, code); ok(f"Enabled when only {code[5:]} differs", g.is_enabled("#s-reset"))
        full = "s323-T-61-bL-30-bM-30-bS-30-temp-40-holdFix-7-holdMode-fixed-vis-20-fee-9-tie-100-riv-HX-brk-fast"
        load(g, "s323"); g.select_option("#s-scenario", "backups"); settle(g); g.goto(APP + "#" + full); P.wait(g); settle(g)
        before, url, scen = st(g), g.url, g.input_value("#s-scenario"); tables = g.inner_text("#s-cards")
        at = g.evaluate("['#s-reset','#s-undo','#s-r-T','#s-scenario'].map(s=>{const r=document.querySelector(s).getBoundingClientRect();return[r.x,r.y+scrollY]})")
        g.click("#s-reset"); settle(g); after = g.evaluate("['#s-reset','#s-undo','#s-r-T','#s-scenario'].map(s=>{const r=document.querySelector(s).getBoundingClientRect();return[r.x,r.y+scrollY]})")
        ok("One click resets everything and stays in Simple", st(g)["code"] == "s323" and g.evaluate("location.hash") == "" and g.is_visible("#home") and g.input_value("#s-scenario") == "start" and g.is_disabled("#s-reset"))
        ok("Undo appears without moving anything, is focused and announced", at == after and g.is_visible("#s-undo") and g.evaluate("document.activeElement.id") == "s-undo" and "Undo is available" in g.locator("#s-live").text_content())
        g.wait_for_timeout(16500); ok("Undo stays while it has focus", g.is_visible("#s-undo"))
        g.click("#s-undo"); settle(g)
        ok("Undo restores settings, rule, view, scenario, address, figures and warnings", st(g) == before and g.url == url and g.input_value("#s-scenario") == scen and g.inner_text("#s-cards") == tables, f"{st(g)['code']} {g.url[-40:]}")
        g.click("#s-reset"); settle(g); g.focus("#s-scenario"); g.wait_for_timeout(16500); ok("Undo is temporary", not g.is_visible("#s-undo"))
        load(g, "s323-temp-40"); g.click("#s-reset"); settle(g); g.click("#s-undo"); settle(g); ok("Identical visible fields, different hidden setting: Undo brings the hidden one back", st(g)["set"]["temp"] == 40)
        g.click("#s-reset"); settle(g); typed(g, "accept", 70); ok("Undo is withdrawn after another change", not g.is_visible("#s-undo")); close(g)

        print("Comparisons")
        g = page()
        def cards(): return g.evaluate("['slow','fast'].map(k=>{const q=s=>document.querySelector('#s-c'+k+' '+s).textContent;return[q('.s-eyebrow'),q('.s-title'),q('.s-margin'),[...document.querySelectorAll('.s-card.'+k+' .s-row')].map(e=>[e.querySelector('.s-tag').textContent,e.className])]})")
        load(g, "s323-bL-0-bM-0-bS-0"); c = cards(); ok("All equal: says so and gives no gap or highlight", all(x[1] == "All five are equal" and x[2] == "All five options have the same exposure." and all(t[0] == "" for t in x[3]) for x in c))
        load(g, "s323-tie-0"); c = cards(); ok("Zero threshold: exact joint lowest is 'Joint lowest', not a close call", c[1][0] == "Joint lowest" and "less than the next lowest" in c[1][2])
        load(g, "s323-tie-250"); c = cards(); ok("Practical tie: every qualifying row marked, no winner, threshold stated", c[0][0].startswith("Practical tie") and c[0][2] == "Too close to call (within 250,000 BTC)" and sum(t[0] in ("Too close", "Rough") for t in c[0][3]) >= 2)
        load(g, "s323-tie-190"); c = cards(); ok("Gap just above the threshold is not shown as the threshold", "≈ 190k BTC less than the next lowest" == c[0][2] or "just over" in c[0][2], c[0][2])
        load(g, "s323-vis-20"); c = cards(); s = st(g)
        ok("A result that changes at finer steps is never shown as settled", c[1][0] == "Not settled" and not any(t[0] == "Lowest" for t in c[1][3]) and g.locator(".s-card.fast.rough").count() == 1 and "Not a settled result" in g.inner_text("#s-cfast") and s["warn"][1].startswith("Treat"))
        g.click("#s-cfast [data-xhelp]"); ok("Its detail is in the info box", "16 steps a month" in g.inner_text("#s-pop")); g.keyboard.press("Escape")
        slide(g, "accept", 63); ok("Warnings are recomputed after an edit", (st(g)["warn"][1] == "") == (g.locator(".s-card.fast.rough").count() == 0)); close(g)

        print("Phones")
        for w, h in ((360, 640), (375, 667), (390, 660), (430, 932)):
            g = page(w=w, h=h, has_touch=True, is_mobile=True)
            y = lambda: g.evaluate("['#s-adjust','.s-card.fast','.s-sum.slow','.s-sum.fast'].map(s=>Math.round(document.querySelector(s).getBoundingClientRect().top+scrollY))")
            bottom = g.evaluate("document.getElementById('s-adjust').getBoundingClientRect().bottom"); ok(f"{w}x{h}: both summaries and Adjust assumptions on the first screen", bottom <= h, f"button ends {bottom:.0f} of {h}")
            a = y(); g.screenshot(path=str(ROOT / f"app/screenshots/phone-{w}x{h}-start.png")); g.evaluate("location.hash='s323-vis-20'"); settle(g); z = y()
            g.screenshot(path=str(ROOT / f"app/screenshots/phone-{w}x{h}-warning.png"))
            ok(f"{w}x{h}: a numerical warning appears without moving the button or the next card", a == z and "Not a settled result" in g.inner_text(".s-sum.fast"), f"{a} {z}")
            for code in ("s323", "s323-vis-20", "s323-backup-80-backupPerm-80", "s323-tie-250"):
                g.evaluate("c=>location.hash=c", code); settle(g)
                pin = g.evaluate("['slow','fast'].map((k,i)=>[...document.querySelectorAll('#s-pin tbody tr')].map(t=>t.children[i+1].textContent))"); full = g.evaluate("['slow','fast'].map(k=>[...document.querySelectorAll('.s-card.'+k+' .s-v')].map(e=>e.textContent))")
                clip = g.evaluate("(()=>{const off=document.head.appendChild(document.createElement('style'));off.textContent='#home .s-q::after,#home .s-link::after{content:none!important}';const out=[...document.querySelectorAll('.s-sum>div,.s-sum,.s-flag,.s-line')].filter(e=>e.checkVisibility()&&e.scrollWidth>e.clientWidth+1).map(e=>e.textContent.slice(0,40));off.remove();return out})()")
                ok(f"{w}x{h} {code}: pinned table equals the full cards, nothing cut off", pin == full and len(pin[0]) == 5 and not clip, str(clip))
            close(g)

        print("Screenshots for the report")
        shot = lambda g, n: g.screenshot(path=str(ROOT / f"app/screenshots/rc4-{n}.png"))
        for w, h, tag in ((1366, 768, "desktop"), (390, 844, "phone")):
            phone = tag == "phone"
            for name, code in (("start", "s323"), ("early-date", "s323-T-12"), ("tie", "s323-backup-80-backupPerm-80"), ("warning", "s323-vis-20")):
                g = page(code, w=w, h=h, has_touch=phone, is_mobile=phone); shot(g, f"{tag}-{name}"); close(g)
            g = page(w=w, h=h, has_touch=phone, is_mobile=phone)
            if phone: g.tap("#s-adjust"); g.wait_for_timeout(250); shot(g, "phone-assumptions")
            g.click("#s-panel [data-xhelp=refuse]"); g.wait_for_timeout(200); shot(g, f"{tag}-info-box"); close(g)
            g = page(w=w, h=h, has_touch=phone, is_mobile=phone); g.click("#x-share"); settle(g); g.evaluate("document.getElementById('x-url').value='[private preview link redacted]'"); shot(g, f"{tag}-share"); close(g)
        ok("Screenshots saved", True)

    ok("No script errors and no network requests", not P.errors and not P.network, str((P.errors + P.network)[:3]))
    b.close()
finish()
