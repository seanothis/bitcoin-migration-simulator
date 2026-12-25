"""Simple mode, the two modes together, sharing, resetting and layouts. Figures and wording are checked against a separate
engine calculation (verify.js). Saves app/screenshots/.
    python3 app/tests/ui.py [path to browser] [behaviour|light|dark]"""
import random, re, json
from common import *

PART = sys.argv[2] if len(sys.argv) > 2 else ""            # "", behaviour, light or dark
SCHEMES = (PART,) if PART in ("light", "dark") else ("light", "dark")
here = pathlib.Path(__file__).parent; shots = ROOT / "app" / "screenshots"; shots.mkdir(exist_ok=True)
ALL = ["W", "H", "HX", "D", "DX"]
def fmt(x): return "0" if x == 0 else "<0.01M" if x < 5000 else f"{x/1e6:.2f}M"
READ = """()=>Object.fromEntries(['slow','fast'].map(k=>{const c=document.querySelector('.s-card.'+k),r=[...c.querySelectorAll('.s-row')],q=s=>document.querySelector('#s-c'+k+' '+s).textContent;
 return[k,{n:r.filter(e=>e.checkVisibility()).length,order:r.map(e=>e.dataset.so).join(),v:r.map(e=>+e.dataset.v),text:r.map(e=>e.querySelector('.s-v').textContent),
  lead:r.filter(e=>e.classList.contains('lead')).map(e=>e.dataset.so),close:r.filter(e=>e.classList.contains('close')).map(e=>e.dataset.so),w:r.map(e=>e.querySelector('.s-fill').getBoundingClientRect().width/e.querySelector('.s-plot').clientWidth),
  eyebrow:q('.s-eyebrow'),cond:q('.s-cond'),title:q('.s-title'),at:q('.s-at'),margin:q('.s-margin'),note:document.getElementById('s-notes-'+k).textContent,rev:document.getElementById('s-rev-'+k).innerText,
  pin:[...document.querySelectorAll('#s-pin tbody tr')].map(t=>t.children[k==='slow'?1:2].textContent),sum:document.querySelector('.s-sum.'+k).textContent}]}))"""
CONTRAST = """sel=>{const rgb=c=>{const x=document.createElement('canvas').getContext('2d',{willReadFrequently:true});x.fillStyle=c;x.fillRect(0,0,1,1);return[...x.getImageData(0,0,1,1).data]};
  const L=c=>{const a=rgb(c).slice(0,3).map(v=>{v/=255;return v<=.03928?v/12.92:((v+.055)/1.055)**2.4});return .2126*a[0]+.7152*a[1]+.0722*a[2]};
  const bg=e=>{for(;e;e=e.parentElement){const c=getComputedStyle(e).backgroundColor;if(rgb(c)[3]>127)return c}return 'white'};
  const out=[];for(const e of document.querySelectorAll(sel)){if(!e.checkVisibility()||e.closest('.s-sr,svg,select')||['SCRIPT','STYLE','OPTION'].includes(e.tagName)||![...e.childNodes].some(n=>n.nodeType===3&&n.textContent.trim()))continue;
    const a=L(getComputedStyle(e).color),b=L(bg(e)),r=(Math.max(a,b)+.05)/(Math.min(a,b)+.05);if(r<4.5)out.push(e.textContent.slice(0,30)+' '+r.toFixed(2))}return out}"""
# does the chosen option of every select fit inside it?
CLIPPED = """()=>[...document.querySelectorAll('#s-panel select')].filter(e=>e.checkVisibility()).filter(e=>{const c=document.createElement('canvas').getContext('2d'),s=getComputedStyle(e);c.font=s.fontWeight+' '+s.fontSize+' '+s.fontFamily;
  return c.measureText(e.selectedOptions[0].text).width+24>e.clientWidth}).map(e=>e.id+': '+e.selectedOptions[0].text+' '+e.clientWidth)"""
NAMES = """[...document.querySelectorAll('input,button,select,summary')].filter(e=>e.checkVisibility()).filter(e=>!(e.getAttribute('aria-label')||e.labels?.length&&[...e.labels].some(l=>l.textContent.trim())||e.textContent.trim())).map(e=>e.outerHTML.slice(0,80))"""

with sync_playwright() as p:
    b = launch(p); P = Pages(b)
    def page(w=1366, h=768, code="", **kw):
        return P.open(APP + ("#" + code if code else ""), w=w, h=h, **kw)
    def settle(g): P.wait(g); g.wait_for_timeout(290); P.wait(g)
    def S(g): return g.evaluate("SIMUI.settings()")
    def pack(g): return g.evaluate("pack(SIMUI.settings())")
    def load(g, change):
        g.evaluate("c=>{document.getElementById('s-reset').click();location.hash=pack({...START,...c})}", change); settle(g)
    def slide(g, k, v):
        g.evaluate("([k,v])=>{const r=document.getElementById('s-r-'+k);r.value=v;r.dispatchEvent(new Event('input',{bubbles:true}))}", [k, v]); settle(g)
    def choose(g, v): g.select_option("#s-scenario", v); settle(g)
    def openrevs(g): g.evaluate("document.getElementById('s-revs').open=true"); settle(g)
    text = lambda g, i: re.sub(r"\s+", " ", g.inner_text("#" + i)).strip()
    scen = lambda g: g.input_value("#s-scenario")
    ENGINE = "s=>['slow','fast'].map(k=>['W','H','HX','D','DX'].map(o=>KIND[k](sim(s,o,s.T)[s.T])))"
    def figures(g): d = g.evaluate(READ); return [d["slow"]["v"], d["fast"]["v"]]
    matches = lambda g: figures(g) == g.evaluate(ENGINE, S(g))

    if PART in ("", "behaviour"):
        print("Figures, highlighting and wording against a separate calculation")
        random.seed(45)
        fixed = [{}, {"xH": 1}, {"xH": 2}, {"xW": 7}, {"accept": 0}, {"vis": 30}, {"vis": 30, "actD": 1}, {"bL": 0, "bM": 0, "bS": 0}, {"backup": 80, "backupPerm": 80},
                 {"T": 20, "half": 1, "hold": 75, "come": 1, "temp": 100}, {"backup": 70, "backupPerm": 70}, {"vis": 20}, {"xW": 12}, {"accept": 35}, {"xH": 7}, {"xW": 9},
                 {"actD": -12}, {"actD": 24}, {"vis": 100, "actD": -24}, {"T": 12}, {"T": 110}, {"backup": 90, "backupPerm": 50}, {"tie": 0}, {"tie": 250}]
        states = list(fixed)
        for i in range(30):
            v = random.randint(-12, 12); bar = random.randint(0, 60); back = random.randint(40, 100)
            s = dict(xW=max(v, 0), xH=max(-v, 0), bL=bar, bM=bar, bS=bar, hold=random.randint(0, 80), accept=random.randint(0, 100), backup=back, backupPerm=back, T=random.randint(24, 96))
            if i % 2: s.update(vis=random.randint(0, 100), actD=random.randint(-24, 24))
            states.append(s)
        want = json.loads(subprocess.run(["node", str(here / "verify.js")], input=json.dumps(states), capture_output=True, text=True, check=True).stdout)
        wrong = {k: [] for k in ("five rows", "figures", "highlights", "bars", "conclusions", "reversal examples", "time-step warnings", "phone table and summaries")}
        g = page(); openrevs(g); rough_states = ties = 0
        for i, (s, w) in enumerate(zip(states, want)):
            load(g, s); d = g.evaluate(READ)
            top = max(max(w[k]["v"].values()) for k in ("slow", "fast"))
            scale = next(x for x in (3e6, 6e6, 12e6, 24e6) if top <= x)
            for k in ("slow", "fast"):
                e, c = w[k], d[k]; tie = e["distinct"] > 1; equal = len(e["set"]) == 5 and not tie; ties += tie
                if c["n"] != 5 or c["order"] != ",".join(ALL): wrong["five rows"].append((i, k))
                if any(abs(x - e["v"][o]) > .01 for o, x in zip(ALL, c["v"])) or c["text"] != [fmt(e["v"][o]) for o in ALL]: wrong["figures"].append((i, k))
                if (c["close"], c["lead"]) != (([], []) if equal else (e["set"], []) if tie else ([], e["set"])): wrong["highlights"].append((i, k, c["lead"], c["close"], e["set"]))
                if any(abs(x - e["v"][o] / scale) > .006 for o, x in zip(ALL, c["w"])): wrong["bars"].append((i, k))
                vals = [e["v"][o] for o in e["set"]]
                at = fmt(min(vals)) if fmt(min(vals)) == fmt(max(vals)) else f"{fmt(min(vals))}–{fmt(max(vals))}"
                good = c["at"] == f"{at} BTC at risk" and (c["eyebrow"].startswith("Practical tie")) == tie and (c["title"] == "All five are equal") == equal and " 0 BTC less" not in c["margin"] and "undefined" not in c["margin"] + c["title"]
                if not tie and not equal and e["next"] is not None:
                    gap = e["next"] - e["min"]; r = float(f"{gap:.2g}")
                    about = f"{r/1e6:.2g}M" if r >= 1e6 else f"{r/1e3:.2g}k" if r >= 1e3 else f"{r:.0f}"
                    if r >= 1e4 and r < 1e6: about = f"{r/1e3:.0f}k"
                    good = good and c["margin"] == (f"just over 50k BTC less than the next lowest" if s.get("tie", 50) == 50 and gap > 5e4 >= r else f"≈ {about} BTC less than the next lowest")
                if not tie and not equal and all(o in ("HX", "DX") for o in e["set"]): good = good and c["cond"] == "With strict wallet defaults"
                if not good: wrong["conclusions"].append((i, k, c["eyebrow"], c["at"], c["margin"], e["set"]))
                rough = e["rough"] or bool(e["warn"]); rough_states += rough
                if ("Treat" in c["note"]) != rough: wrong["time-step warnings"].append((i, k, rough, c["note"][:90]))
                if c["pin"] != c["text"] or c["title"] not in c["sum"] or c["at"] not in c["sum"]: wrong["phone table and summaries"].append((i, k))
                # reversal buttons: offered values are exactly those the separate search finds nearest
                btns = g.evaluate("k=>[...document.querySelectorAll('#s-rev-'+k+' [data-xtry]')].map(b=>[b.dataset.xtry,b.textContent])", k)
                got = {t.split(":")[0]: (int(t.split(":")[1]), label) for t, label in btns}
                for key in ("wallet", "accept"):
                    x = None if tie or equal or (key == "accept" and not any(o in ("HX", "DX") for o in e["set"])) else e[key]
                    if x is None or not x["set"]:
                        # verify.js only searches for distinct leads, so nothing may be offered here
                        if key in got and not (e["distinct"] == 1 and x is None): wrong["reversal examples"].append((i, k, key, "shown but none exists", got[key]))
                        continue
                    if key not in got: wrong["reversal examples"].append((i, k, key, "missing", x)); continue
                    val, label = got[key]; xW, xH = s.get("xW", 0), s.get("xH", 0)
                    cur = s.get("accept", 90) if key == "accept" else xW - xH
                    if val not in x["set"] or abs(val - cur) != x["dist"]: wrong["reversal examples"].append((i, k, key, val, x))
                    if key == "accept": ok_label = label == f"Change strict-default acceptance {cur}% → {val}%"
                    else:
                        who = "Waystone" if val > 0 else "Hashstone" if val < 0 else "Waystone" if cur > 0 else "Hashstone"
                        ok_label = f"{who} wallet delay" in label and f"{abs(val)} month" in label and label.startswith("Change" if not (val and cur and (val > 0) != (cur > 0)) else "Combined change:")
                    if not ok_label: wrong["reversal examples"].append((i, k, "label", cur, val, label))
        for k, v in wrong.items(): ok(f"{k} match the separate calculation in {len(states)} settings", not v, str(v[:3]))
        print(f"      practical ties among the comparisons: {ties}; comparisons with a time-step warning: {rough_states}")

        print("Named checks (slow / fast, BTC at risk: Waystone, Hashstone, strict, DoubleStone, DoubleStone strict)")
        for name, i in (("Starting assumptions", 0), ("Hashstone wallets 1 month later", 1), ("Hashstone wallets 2 months later", 2), ("Waystone wallets 7 months later", 3), ("Zero strict-default acceptance", 4),
                        ("DoubleStone 30%, no delay", 5), ("DoubleStone 30%, 1 month later", 6), ("Nobody prefers k1 (all equal)", 7), ("Backup 80% (practical tie)", 8), ("Extreme time-step settings", 9)):
            load(g, states[i]); d = g.evaluate(READ)
            print(f"      {name}:")
            for k in ("slow", "fast"):
                c = d[k]; print(f"        {k}: {' '.join(c['text'])} | {c['eyebrow']}: {c['title']} | {c['margin']}" + (" | time-step warning" if c["note"] else ""))
        load(g, states[0]); d = g.evaluate(READ)
        ok("Starting table and conclusions match the brief", [d[k]["text"] for k in ("slow", "fast")] == [["0.48M", "0.92M", "0.67M", "0.92M", "0.67M"], ["2.39M", "2.59M", "2.23M", "2.59M", "2.23M"]]
           and (d["slow"]["title"], d["slow"]["at"], d["slow"]["margin"]) == ("Waystone", "0.48M BTC at risk", "≈ 190k BTC less than the next lowest")
           and (d["fast"]["eyebrow"], d["fast"]["cond"], d["fast"]["title"], d["fast"]["at"], d["fast"]["margin"]) == ("Joint lowest", "With strict wallet defaults", "Hashstone & DoubleStone", "2.23M BTC at risk", "≈ 160k BTC less than the next lowest"))
        ok("The starting settings are the reviewed ones, unchanged", (load(g, {}), pack(g))[1] == "s323" and S(g) == g.evaluate("({...START})"))
        load(g, states[7]); d = g.evaluate(READ); ok("All five equal is shown as a neutral state", all(d[k]["title"] == "All five are equal" and not d[k]["lead"] and not d[k]["close"] for k in ("slow", "fast")))
        load(g, states[9]); ok("Extreme settings raise the scoped time-step warning beside the results", "Rough without strict defaults" in g.inner_text("#s-cards") and "Treat" in g.locator("#s-notes-fast").text_content() + g.locator("#s-notes-slow").text_content() and not g.locator(".s-card.rough .s-tag", has_text="Lowest").count())
        load(g, {"vis": 20}); d = g.evaluate(READ); ok("The five-option warning (20% visibility) is beside the fast break only", "fast-break comparison as rough" in d["fast"]["note"] and not d["slow"]["note"])
        load(g, {}); openrevs(g); slide(g, "bar", 20)
        # the earlier release candidate's fault: leaders overtaken by options that are too close to each other
        found = None
        for s, w in zip(states, want):
            if found: break
            load(g, s); t = g.evaluate("[...document.querySelectorAll('#s-revs .s-ex p')].map(p=>p.textContent).filter(t=>t.includes('too close'))")
            if t: found = (s, t[0])
        ok("A lead that is overtaken by options too close to separate is reported, not called 'no reversal'", bool(found), str(found))

        print("Scenarios")
        g.context.close(); g = page()
        ok("The page opens on Starting assumptions", scen(g) == "start" and not g.is_visible("#s-based") and S(g) == g.evaluate("({...START})"))
        presets = g.evaluate("SIMHOME.presets")
        ok("Seven scenarios and Custom", len(presets) == 7 and g.locator("#s-scenario option").count() == 8)
        for ident, name, change in presets:
            choose(g, ident); s = S(g)
            good = s == g.evaluate("c=>({...START,...c})", change) and matches(g) and scen(g) == ident and len(g.inner_text("#s-desc")) > 10
            ok(f"'{name}' loads its complete configuration and the figures follow", good)
            d = g.evaluate(READ); print("        slow", " ".join(d["slow"]["text"]), "| fast", " ".join(d["fast"]["text"]))
        choose(g, "start"); choose(g, "waylate"); ok("Changed inputs are highlighted briefly", g.locator(".s-ctl.s-flash").count() >= 1 and "s-flash" in g.get_attribute("#s-c-wallet", "class"))
        ok("The wallet control shows the scenario", g.input_value("#s-r-wallet") == "7" and g.input_value("#s-n-wallet") == "7")
        slide(g, "accept", 70); ok("A manual change makes it Custom and keeps the change", scen(g) == "custom" and S(g)["accept"] == 70 and S(g)["xW"] == 7 and "Based on Waystone wallets 7 months later" in text(g, "s-basedon"))
        g.click("#s-restore"); settle(g); ok("Restore scenario returns to the preset", scen(g) == "waylate" and S(g)["accept"] == 90 and S(g)["xW"] == 7 and not g.is_visible("#s-based"))
        slide(g, "accept", 70); slide(g, "accept", 90); ok("Returning by hand to an exact preset is recognised", scen(g) == "waylate")
        slide(g, "wallet", 0); ok("Back at the start by hand shows Starting assumptions", scen(g) == "start")
        slide(g, "bar", 30); slide(g, "bar", 20); ok("Also after preference was moved and moved back", scen(g) == "start" and matches(g), pack(g))
        choose(g, "labels"); ok("DoubleStone scenario opens More assumptions", g.is_visible("#s-r-vis") and g.input_value("#s-n-vis") == "30")
        choose(g, "start"); g.click("#s-more") if not g.is_visible("#s-r-temp") else None; slide(g, "temp", 40)
        ok("Matching the six visible controls isn't enough: a hidden difference shows Custom and says so", scen(g) == "custom" and g.inner_text("#s-hidden") == "1 changed" and "(1 differs" in g.get_attribute("#s-more", "title") and g.input_value("#s-r-accept") == "90")
        slide(g, "accept", 70); ok("Changing a homepage input leaves the advanced one alone", S(g)["temp"] == 40 and S(g)["accept"] == 70)
        f = page(code="s323-half-12"); ok("A link that differs only in a hidden assumption opens as Custom with that indication", scen(f) == "custom" and f.inner_text("#s-hidden") == "1 changed" and not f.is_visible("#s-based")); f.context.close()
        f = page(code="s323-xW-7"); ok("A link equal to a preset is recognised", scen(f) == "waylate"); f.context.close()

        print("Holdouts: the rule in force is never changed by editing a value")
        load(g, {}); slide(g, "bar", 40); ok("At the linked start, refusal follows preference", S(g)["holdMode"] == "linked" and S(g)["hold"] == 25 and g.input_value("#s-n-refuse") == "10")
        slide(g, "bar", 20); ok("and back again", scen(g) == "start" and pack(g) == "s323")
        slide(g, "refuse", 8); ok("Editing refusal while linked keeps it linked", S(g)["holdMode"] == "linked" and S(g)["hold"] == 40 and g.input_value("#s-n-refuse") == "8")
        slide(g, "refuse", 40); ok("Refusal can't be set above preference, and the field says why", S(g)["hold"] == 100 and g.input_value("#s-n-refuse") == "20" and "Above preference" in text(g, "s-s-refuse"))
        before = figures(g); load(g, {"hold": 60}); ok("A link that ties them stays tied", "Linked: 60% of preference" in text(g, "s-s-refuse") and g.is_enabled("#s-separate"))
        before = figures(g); g.click("#s-separate"); settle(g); ok("Setting it separately changes no figure", all(abs(x - y) < .01 for a, z in zip(figures(g), before) for x, y in zip(a, z)) and S(g)["holdMode"] == "fixed")
        slide(g, "bar", 30); ok("A fixed refusal stays put", S(g)["holdFix"] == 12 and S(g)["holdMode"] == "fixed")
        slide(g, "bar", 3); ok("Preference can't drop below a fixed refusal", S(g)["bM"] == 12 and S(g)["holdFix"] == 12 and "Fixed refusal" in text(g, "s-s-bar"))

        print("Advanced mode and switching")
        g.context.close(); g = page()
        ok("Simple is the default", g.get_attribute(".x-modes [data-x-view=home]", "aria-pressed") == "true" and g.is_visible("#home") and not g.is_visible("[data-view=analysis]"))
        choose(g, "waylate"); slide(g, "accept", 70); before = pack(g); simple_fig = figures(g)
        g.click(".x-modes [data-x-view=analysis]"); settle(g)
        ok("Advanced shows the same settings", pack(g) == before and g.input_value("#s-accept") == "70" and g.get_attribute(".x-modes [data-x-view=analysis]", "aria-pressed") == "true")
        keys = g.evaluate("Object.keys(RANGE).concat(Object.keys(MODES)).filter(k=>k!=='fee'&&k!=='bAll').filter(k=>!document.querySelector(`[data-view=analysis] [data-k=${k}],[data-view=analysis] [data-m=${k}]`))")
        ok("Every reviewed assumption has a control there", not keys and g.locator("#fee").count() == 1, str(keys))
        ok("The 22 named scenarios are there", g.locator("#sc [data-sc]").count() == 22)
        missing = [i for i in ("bar", "play", "x-dates", "x-move", "x-bare", "x-matters", "x-costs", "x-settings", "x-doublestone", "x-reversals", "x-scenarios", "csv", "json", "copy", "link") if not g.is_visible("#" + i)]
        ok("Breakdowns, sensitivity, timing, costs, settings, downloads and examples are all present", not missing, str(missing))
        g.click(".x-modes [data-x-view=home]"); settle(g); ok("Back in Simple nothing has changed", pack(g) == before and figures(g) == simple_fig and scen(g) == "custom")
        g.click(".x-modes [data-x-view=analysis]"); settle(g)
        g.evaluate("(()=>{const e=document.querySelector('#sets input[data-k=block]');e.value=12;e.dispatchEvent(new Event('input',{bubbles:true}));const f=document.getElementById('fee');f.value=20;f.dispatchEvent(new Event('input',{bubbles:true}));f.dispatchEvent(new Event('change',{bubbles:true}))})()"); settle(g)
        g.click(".x-modes [data-x-view=home]"); settle(g); ok("A change made in Advanced appears in Simple", S(g)["block"] == 12 and matches(g) and g.is_visible("#s-hidden"))
        slide(g, "accept", 60); ok("A change in Simple doesn't write over Advanced settings", S(g)["block"] == 12 and S(g)["fee"] == 20)
        bad_sc = []
        for i in range(22):
            g.click(".x-modes [data-x-view=analysis]"); settle(g); g.click(f"#sc [data-sc='{i}']"); settle(g); g.click(".x-modes [data-x-view=home]"); settle(g)
            if not matches(g) or scen(g) != ("start" if i == 0 else scen(g)): bad_sc.append(i)
        ok("Each of the 22 named scenarios shows engine figures in Simple", not bad_sc, str(bad_sc))
        load(g, {"vis": 20}); g.click(".x-modes [data-x-view=analysis]"); settle(g); ok("Advanced shows the five-option warning too", "fast-break comparison as rough" in g.inner_text("#x-warn"))
        g.click("#reset"); settle(g); g.click(".x-modes [data-x-view=home]"); settle(g); ok("Reset everything in Advanced returns Simple to the start", S(g) == g.evaluate("({...START})") and scen(g) == "start")
        g.click(".x-modes [data-x-view=analysis]"); P.wait(g); g.wait_for_function("document.getElementById('x-examples').dataset.state==='done'", timeout=60000)
        n = g.locator("#x-examples [data-xtry]").count()
        checks = g.evaluate("""[...document.querySelectorAll('#x-examples [data-xtry]')].map(b=>{const[k,v]=b.dataset.xtry.split(':'),sc=b.dataset.xk,n=+v,S=SIMUI.settings();
          const set={wallet:{xW:Math.max(n,0),xH:Math.max(-n,0)},bar:{bL:n,bM:n,bS:n},refuse:{hold:100*n/(100*people(S).pref/pool(S).V)},backup:{backup:n,backupPerm:n},backupOrdinary:{backup:n}}[k]||{[k]:n};
          const low=(s,res)=>{const v=['W','H','HX','D','DX'].map(o=>KIND[sc](sim(s,o,s.T,undefined,res)[s.T])),m=Math.min(...v);return['W','H','HX','D','DX'].filter((o,i)=>v[i]-m<=s.tie*1000+1e-3)};
          const a=low(S,1),x=low({...S,...set},1);return !x.some(o=>a.includes(o))&&JSON.stringify(x)===JSON.stringify(low({...S,...set},16))})""")
        ok("Every further example in Advanced changes the lead, at both step sizes", n >= 4 and all(checks), f"{n} examples {checks}")
        g.click("#x-examples [data-xtry]"); settle(g); ok("Applying one stays in Advanced and offers Undo", g.is_visible("#x-examples") and g.locator("#x-examples [data-xundo]").count() == 1 and pack(g) != "s323")
        g.click("#x-examples [data-xundo]"); settle(g); ok("and Undo restores the settings", S(g) == g.evaluate("({...START})"))
        g.click("[data-x-view=analysis]"); g.wait_for_timeout(100); g.evaluate("scrollTo(0,0)")

        print("Reset, Restore, Undo and Share, each on its own")
        g.context.close(); g = page()
        load(g, {"xW": -4, "vis": 30, "fee": 9}); g.click("#s-reset"); settle(g)
        ok("Reset restores every assumption and clears the link", S(g) == g.evaluate("({...START})") and g.evaluate("location.hash") == "" and scen(g) == "start")
        choose(g, "backups"); slide(g, "T", 60); g.click("#s-restore"); settle(g); ok("Restore scenario", scen(g) == "backups" and S(g) == g.evaluate("({...START,backup:50,backupPerm:50})"))
        load(g, {"fee": 9}); openrevs(g); before = S(g); g.click("#s-rev-fast [data-xtry^=wallet]"); settle(g)
        ok("A reversal button applies its change, updates scenario and inputs, and offers Undo", S(g) != before and scen(g) == "custom" and g.input_value("#s-r-wallet") != "0" and g.evaluate("document.activeElement.textContent") == "Undo" and matches(g))
        g.click("#s-rev-fast [data-xundo]"); settle(g); ok("Undo restores the settings exactly", S(g) == before)
        g.click("#s-rev-fast [data-xtry^=wallet]"); settle(g); slide(g, "accept", 60); ok("Undo is withdrawn once something else changes", g.locator("#s-revs [data-xundo]").count() == 0)
        load(g, {"vis": 30, "actD": 1, "fee": 7}); g.click("#x-share"); settle(g); url = g.input_value("#x-url")
        ok("Opening Share shows the link and copies nothing", url.endswith("#" + pack(g)) and g.evaluate("window.copied") is None and text(g, "x-shared") == "")
        g.click("#x-copyurl"); g.wait_for_timeout(50); ok("Copy settings code copies it", g.evaluate("window.copied") == url and url.startswith("#") and "Settings code copied." in text(g, "x-shared"))
        f = P.open(APP + url); ok("A fresh browser shows the same settings, rows and conclusions", S(f) == S(g) and figures(f) == figures(g) and [f.evaluate(READ)[k]["margin"] for k in ("slow", "fast")] == [g.evaluate(READ)[k]["margin"] for k in ("slow", "fast")])
        f.click(".x-modes [data-x-view=analysis]"); settle(f); g.click(".x-modes [data-x-view=analysis]"); settle(g)
        ok("and the same Advanced results", S(f) == S(g) and f.inner_text("#lead") == g.inner_text("#lead") and f.inner_text("#bar") == g.inner_text("#bar") and f.input_value("#fee") == "7")
        g.click("#x-share"); settle(g); ok("Share from Advanced gives the same settings", g.input_value("#x-url").split("#")[1] == url.split("#")[1])
        g.keyboard.press("Escape"); ok("Escape closes Share and returns focus to it", not g.is_visible("#x-sharebox") and g.evaluate("document.activeElement.id") == "x-share")
        o = P.open(BASE + "#" + url.split("#")[1]); ok("The same link opens in the untouched v3.2.5", o.input_value("#fee") == "7" and o.input_value("input[data-k=vis]") == "30"); o.context.close(); f.context.close()

        print("Embedded preview where the address bar, clipboard and storage are unavailable")
        # (this Chromium build crashes on large sandboxed srcdoc frames with per-frame isolation on, so it is off for this one check)
        sb = p.chromium.launch(**({"executable_path": BROWSER} if BROWSER else {}), args=["--no-sandbox", "--disable-features=IsolateSandboxedIframes"])
        c = sb.new_context(viewport={"width": 1366, "height": 768}); h = c.new_page(); errs = []
        h.on("pageerror", lambda e: errs.append(str(e))); h.on("console", lambda m: m.type == "error" and errs.append(m.text))
        h.set_content("<iframe sandbox='allow-scripts' style='width:1340px;height:750px;border:0'></iframe>")
        h.evaluate("t=>document.querySelector('iframe').srcdoc=t", (ROOT / "app/index.html").read_text())
        h.wait_for_timeout(1500); fr = h.frames[1]; fr.wait_for_function(READY, timeout=120000)
        blocked = fr.evaluate("(()=>{try{history.replaceState(null,'',location.pathname);return false}catch(e){return e.name}})()")
        ok("This frame really does refuse history.replaceState", blocked == "SecurityError", str(blocked))
        fw = lambda: (h.wait_for_timeout(350), fr.wait_for_function(READY))
        fr.select_option("#s-scenario", "waylate"); fw(); fr.click("#s-reset"); fw()
        ok("Reset works there", fr.evaluate("pack(SIMUI.settings())") == "s323" and fr.input_value("#s-scenario") == "start")
        fr.select_option("#s-scenario", "backups"); fw(); fr.evaluate("document.getElementById('s-r-T').value=60;document.getElementById('s-r-T').dispatchEvent(new Event('input',{bubbles:true}))"); fw(); fr.click("#s-restore"); fw()
        ok("Restore works there", fr.input_value("#s-scenario") == "backups" and fr.evaluate("SIMUI.settings().T") == 48)
        fr.click("#s-reset"); fw(); fr.evaluate("document.getElementById('s-revs').open=true"); fw(); fr.click("#s-rev-fast [data-xtry]"); fw(); fr.click("#s-rev-fast [data-xundo]"); fw()
        ok("Undo works there", fr.evaluate("pack(SIMUI.settings())") == "s323")
        fr.select_option("#s-scenario", "waylate"); fw(); fr.click("#x-share"); fw()
        ok("Share still shows the settings link there", fr.input_value("#x-url").endswith("#s323-xW-7"), fr.input_value("#x-url")[-30:])
        fr.click("[data-x-view=analysis]"); fw(); fr.click("#reset"); fw(); ok("Reset everything works there too", fr.evaluate("pack(SIMUI.settings())") == "s323")
        ok("No errors in the sandboxed frame", not errs, str(errs[:3])); sb.close()

        print("Saved links")
        for code, expect in (("s323", "s323"), ("s32-T-24", "s323-T-24"), ("s323-dbl-1", "s323"), ("s323-vis-30", "s323-vis-30"), ("s323-xW-m4-xH-3", "s323-xW-m4-xH-3"), ("s323-hold-60", "s323-hold-60"),
                             ("s323-holdMode-fixed-holdFix-12", "s323-holdFix-12-holdMode-fixed"), ("s323-actW-7", "s323-actW-7"), ("s323-T-24-riv-HX-brk-fast", "s323-T-24")):
            f = page(code=code); ok(f"{code} opens with its settings and five rows", pack(f) == expect and matches(f) and f.evaluate(READ)["slow"]["n"] == 5, pack(f)); f.context.close()
        f = page(code="s31-T-24"); ok("A link from an unsupported version says so", "another version" in text(f, "x-toast")); f.context.close()
        f = page(code="s323-xW-m4-xH-3"); ok("Custom wallet delays are shown in full and locked until asked", f.is_disabled("#s-r-wallet") and "Custom delays" in text(f, "s-s-wallet") and (f.click("[data-xhelp=wallet]") or "Waystone 4 months earlier, Hashstone 3 months later" in text(f, "s-poptext")) and f.is_visible("#s-simple"))
        f.click("#s-simple"); settle(f); ok("Simple timing restores on request", S(f)["xW"] == 0 and S(f)["xH"] == 0 and f.is_enabled("#s-r-wallet")); f.context.close()

        print("Downloads")
        g.context.close(); g = page()
        for change in ({}, {"xW": 7, "fee": 11}):
            load(g, change); g.evaluate("document.querySelectorAll('#home details.s-detail').forEach(d=>d.open=true)")
            o = P.open(BASE + "#" + pack(g))
            with g.expect_download() as dl: g.click("[data-x-run=csv]")
            csv = open(dl.value.path(), encoding="utf-8").read()
            with g.expect_download() as dl: g.click("[data-x-run=json]")
            js = open(dl.value.path(), encoding="utf-8").read()
            g.evaluate("window.copied=''"); g.click("[data-x-run=copy]"); g.wait_for_function("window.copied!==''")
            ok(f"CSV and JSON from Simple equal the untouched v3.2.5 output, and the summary adds only the five-option block {change}", csv == download(o, "csv") and js == download(o, "json") and g.evaluate("window.copied").split("\n\nAll five options")[0] == copied(o) and "DoubleStone / flag + strict defaults: " in g.evaluate("window.copied")); o.context.close()
        load(g, {"vis": 20}); j = json.loads(download(g, "json"))
        ok("The five-option warning goes into new JSON fields and the copied summary", j["five_option_time_step"][0]["break"] == "fast" and j["warnings"] == [] and "Warning: Treat the fast-break" in copied(g))

        print("Keyboard and accessibility")
        g.context.close(); g = page(); seen = []
        for _ in range(45):
            g.keyboard.press("Tab")
            seen.append(g.evaluate("(()=>{const e=document.activeElement,s=getComputedStyle(e);if(e===document.body)return['(outside)',true];return[e.id||e.textContent.trim().slice(0,30),s.outlineStyle!=='none'&&parseFloat(s.outlineWidth)>0]})()"))
        names = [x[0] for x in seen]
        need = ["x-share", "s-scenario", "s-r-bar", "s-r-T", "s-n-T", "s-r-wallet", "s-r-refuse", "s-n-refuse", "s-r-bar", "s-r-accept", "s-r-backup", "s-more", "What would change the result?", "Downloads", "Methodology", "Sources and assumptions", "Licence and attribution"]
        ok("Tab reaches every control, starting with the skip link", all(n in names for n in need) and names[0].startswith("Skip to"), str([n for n in need if n not in names]))
        ok("Focus is always visible", all(v for _, v in seen), str([n for n, v in seen if not v]))
        for k, key, field in (("wallet", "ArrowRight", "xW"), ("bar", "ArrowRight", "bM"), ("accept", "ArrowLeft", "accept"), ("backup", "ArrowLeft", "backup"), ("T", "ArrowRight", "T")):
            v = S(g)[field]; g.focus("#s-r-" + k); g.keyboard.press(key); settle(g)
            ok(f"Arrow keys move the {k} slider one step", abs(S(g)[field] - v) == 1 and g.evaluate("document.activeElement.id") == "s-r-" + k)
        g.fill("#s-n-accept", "75"); g.press("#s-n-accept", "Enter"); settle(g); ok("Typed values apply", S(g)["accept"] == 75 and g.input_value("#s-r-accept") == "75")
        g.focus("[data-xhelp=refuse]"); g.keyboard.press("Enter"); ok("Help opens from the keyboard and is announced", g.is_visible("#s-pop") and g.get_attribute("[data-xhelp=refuse]", "aria-expanded") == "true" and "reconsider" in text(g, "s-poptext")); g.keyboard.press("Escape")
        nameless = g.evaluate(NAMES); g.click(".x-modes [data-x-view=analysis]"); settle(g); nameless += g.evaluate(NAMES)
        ok("Every control has a name", not nameless, str(nameless[:3]))
        ok("One top heading in Simple; results are announced", g.locator("#home h1").count() == 1 and g.get_attribute("#s-live", "role") == "status" and "Slow break" in g.locator("#s-live").text_content())
        g.click(".x-modes [data-x-view=home]"); settle(g); g.evaluate("document.querySelectorAll('#home details.s-detail').forEach(d=>d.open=true)"); g.click("#home .s-below [data-x-target=x-licences]"); g.wait_for_timeout(300)
        t = g.inner_text("[data-view=method]")
        ok("Method, limitations, sources, acknowledgements and licences are there", all(w in t for w in ("What's built in, and what isn't", "What's measured, derived and assumed", "Related tools and sources", "Nic Carter", "MIT licence", "CC BY 4.0", "SIL Open Font License")))
        ok("No claim of review or audit by an AI model on the page", "audited with" not in t and "ChatGPT" not in t)
        g.context.close()
    if PART != "behaviour":
        print("Layouts, light and dark")
        for scheme in SCHEMES:
            for w, h in [(375, 667), (390, 660), (390, 844), (430, 740), (320, 640), (430, 932), (768, 1024), (1024, 768), (1366, 768), (1440, 900)]:
                phone = w <= 860; g = page(w, h, has_touch=phone, color_scheme=scheme); tag = f"{w}x{h} {scheme}"
                wide = g.evaluate("document.documentElement.scrollWidth-innerWidth")
                low = g.evaluate(CONTRAST, "#home *, .x-top *")
                g.screenshot(path=str(shots / f"simple-{w}x{h}-{scheme}.png"))
                if not phone:
                    edge = g.evaluate("Math.max(...['#s-r-wallet','#s-cards','#s-explain'].map(s=>document.querySelector(s).getBoundingClientRect().bottom))")
                    ok(f"{tag}: comparison and first controls on screen; contrast; no sideways scroll", (edge <= h or h < 768) and not low and wide <= 0, f"{edge:.0f} of {h}; {low[:3]} {wide}")
                    over = g.evaluate("""[...document.querySelectorAll('.x-top button')].filter(e=>e.checkVisibility()).flatMap(e=>{const a=e.getBoundingClientRect();return[...document.querySelectorAll('.s-intro h1,.s-intro p')].filter(t=>{const r=document.createRange();r.selectNodeContents(t);return[...r.getClientRects()].some(b=>a.left<b.right&&b.left<a.right&&a.top<b.bottom&&b.top<a.bottom)}).map(t=>e.textContent+' over '+t.textContent.slice(0,20))})""")
                    ok(f"{tag}: the mode buttons and Share cover no text", not over, str(over))
                    cut = g.evaluate(CLIPPED); choose(g, "waylate"); cut += g.evaluate(CLIPPED); ok(f"{tag}: selected values aren't cut off", not cut, str(cut))
                    g.context.close(); continue
                edge = g.evaluate("[document.getElementById('s-sums').getBoundingClientRect().bottom,document.getElementById('s-adjust').getBoundingClientRect().bottom,document.getElementById('s-adjust').getBoundingClientRect().top]")
                ok(f"{tag}: both conclusions and Adjust assumptions on the opening screen", edge[1] <= h, f"conclusions end {edge[0]:.0f}, button {edge[2]:.0f}-{edge[1]:.0f} of {h}")
                rows = g.evaluate("[...document.querySelectorAll('.s-card .s-row')].filter(e=>e.checkVisibility()&&e.getBoundingClientRect().right<=innerWidth).length")
                small = lambda: g.evaluate("""[...document.querySelectorAll('button,select,input,summary')].filter(e=>e.checkVisibility()&&!e.closest('[data-view=analysis],[data-view=method]')).map(e=>{const r=e.getBoundingClientRect(),a=getComputedStyle(e,'::after'),grow=a.content!=='none'&&a.position==='absolute'?-parseFloat(a.top)*2:0;return[e.id||e.textContent.slice(0,20),Math.round(r.height+grow)]}).filter(x=>x[1]<44)""")
                s0 = small(); g.click("#s-adjust"); g.wait_for_timeout(300)
                if w in (375, 390): g.screenshot(path=str(shots / f"sheet-{w}x{h}-{scheme}.png"))
                issues = []; pin = 0
                for k in ["scenario", "T", "wallet", "bar", "refuse", "accept", "backup", "more", "vis", "actD", "covO"]:
                    if k == "vis": g.click("#s-more")
                    ident = "s-scenario" if k == "scenario" else "s-more" if k == "more" else "s-r-" + k
                    g.evaluate("i=>document.getElementById(i).scrollIntoView({block:'center'})", ident); g.wait_for_timeout(60)
                    r = g.evaluate("i=>{const p=document.getElementById('s-pin').getBoundingClientRect(),c=document.getElementById(i).getBoundingClientRect();return{top:p.top,bottom:p.bottom,c:[c.top,c.bottom],n:[...document.querySelectorAll('#s-pin td')].filter(e=>e.checkVisibility()).length,h:p.height,x:document.getElementById('s-sheetbody').scrollWidth-document.getElementById('s-sheetbody').clientWidth}}", ident)
                    pin = r["h"]
                    if not (r["top"] >= 0 and r["n"] == 10 and r["c"][0] >= r["bottom"] - 1 and r["c"][1] <= h and r["x"] <= 0): issues.append((k, r))
                before = g.evaluate("document.querySelector('#s-pin tbody tr td').textContent"); slide(g, "wallet", 9); after = g.evaluate("document.querySelector('#s-pin tbody tr td').textContent")
                ok(f"{tag}: bottom panel keeps all ten figures in view with every control, and they update", not issues and before != after, f"table {pin:.0f}px; {issues[:2]}")
                cut = g.evaluate(CLIPPED); slide(g, "wallet", -12); cut += g.evaluate(CLIPPED)
                if scheme == "light": slide(g, "wallet", 7); g.evaluate("document.getElementById('s-r-wallet').scrollIntoView({block:'center'})"); w in (375, 390) and g.screenshot(path=str(shots / f"sheet-adjusting-{w}x{h}.png"))
                s1 = small(); low += g.evaluate(CONTRAST, "#s-sheet *")
                ok(f"{tag}: selected values aren't cut off", not cut, str(cut))
                g.keyboard.press("Escape"); g.wait_for_timeout(200)
                ok(f"{tag}: Escape closes the panel and returns focus to the button", not g.is_visible("#s-sheet") and g.evaluate("document.activeElement.id") == "s-adjust")
                ok(f"{tag}: ten rows on the page, 44px targets, contrast, no sideways scroll", rows == 10 and not s0 and not s1 and not low and wide <= 0, f"{rows} {s0[:3]} {s1[:3]} {low[:3]} {wide}")
                g.context.close()
            for w, h in [(390, 844), (1366, 768)]:
                g = page(w, h, color_scheme=scheme); g.click(".x-modes [data-x-view=analysis]"); settle(g); g.wait_for_timeout(300)
                wide = g.evaluate("document.documentElement.scrollWidth-innerWidth"); low = g.evaluate(CONTRAST, "[data-view=analysis] *, .x-top *")
                g.screenshot(path=str(shots / f"advanced-{w}x{h}-{scheme}.png"))
                ok(f"Advanced {w}x{h} {scheme}: contrast, no sideways scroll", not low and wide <= 0, f"{low[:4]} {wide}"); g.context.close()
        g = page(); g.emulate_media(reduced_motion="reduce"); ok("Reduced motion turns transitions off", g.evaluate("getComputedStyle(document.querySelector('.s-fill')).transitionDuration") == "0s"); g.context.close()
        print("Examples")
        for name, change in (("waystone-lowest-in-both", {"xH": 3}), ("strict-lowest-in-both", {"xW": 9}), ("practical-tie", {"backup": 80, "backupPerm": 80}), ("all-five-equal", {"bL": 0, "bM": 0, "bS": 0}),
                             ("doublestone-30", {"vis": 30}), ("doublestone-30-one-month", {"vis": 30, "actD": 1})):
            g = page(); load(g, change); g.screenshot(path=str(shots / f"example-{name}.png")); ok(f"Example {name}", matches(g)); g.context.close()
    ok("No script errors and no network requests", not P.errors and not P.network, str((P.errors + P.network)[:3]))
    b.close()
finish()
