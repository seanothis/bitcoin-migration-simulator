"""Compares this build with the untouched v3.2.5 copy in baseline/: all 22 named scenarios, all five options, every month,
the CSV, JSON and copied summary, and random and boundary settings.
    python3 app/tests/equivalence.py [path to browser]"""
import hashlib, random
from common import *

SHOWN = ['bar','lead','start','hs','step','mile','twin','meas','measTxt','led','overlap','poolTxt','tor','flat','perm','permTxt','sc','cost','costH','pay','lab','reach','cap','expNote','d1','d2','d3']
TEXT = "ids=>Object.fromEntries(ids.map(i=>[i,document.getElementById(i).textContent]))"
MONTHLY = "([code,o])=>JSON.stringify(sim(unpack('#'+code).S,o,120))"
FIVE = ["W", "H", "HX", "D", "DX"]
added = []                                       # where the five-option warning added something

def stripped(app_json, app_copy):
    """Removes only the documented additions, so what is left must equal the reviewed page's output."""
    assert "\n\nAll five options" in app_copy
    app_copy = app_copy.split("\n\nAll five options")[0]
    j = json.loads(app_json); extra = j.pop("five_option_time_step", None)
    if extra is None: return app_json, app_copy
    j.pop("interface_version"); texts = [e["text"] for e in extra]
    for t in texts: app_copy = app_copy.replace("Warning: " + t + "\n", "", 1)
    return json.dumps(j, indent=1, ensure_ascii=False), app_copy

base = ROOT / "baseline/v3.2.5"
manifest = (base / "test-results/SHA256.txt").read_bytes()
ok("Original v3.2.5 release manifest and all 49 listed files match",
    hashlib.sha256(manifest).hexdigest() == "5431b800410e092a4d6b7e4d490054322affc7100d4950dc6158f03f911d1d71" and
    manifest == (ROOT / "simulator/test-results/SHA256.txt").read_bytes() and
    all(hashlib.sha256((ROOT / "simulator" / f).read_bytes()).hexdigest() == d
        for d, f in (line.split(None, 1) for line in manifest.decode().splitlines())) and
    all((base / f).read_bytes() == (ROOT / "simulator" / f).read_bytes()
        for f in ("index.html", "model.js", "state.js", "checks.js")))
page = (ROOT / "app/index.html").read_text()
ok("This build contains the engine, saved-state code and checks unchanged", all(
    (ROOT / "simulator" / f).read_text() in page for f in ("model.js", "state.js", "checks.js")))
reviewed = (ROOT / "simulator/ui.js").read_text().rstrip()[:-1]
for old, new in json.loads((ROOT / "app/src/gates.json").read_text()): reviewed = reviewed.replace(old, new)
ok("The reviewed interface code is unchanged apart from the added bridge and the listed display and redraw edits", reviewed in page)

with sync_playwright() as p:
    b = launch(p); P = Pages(b)
    a = P.open(BASE); z = P.open(APP)
    z.click(".x-modes [data-x-view=analysis]"); P.wait(z)          # the analysis text is only drawn when on screen
    codes = a.evaluate("SC.map(s=>[s[0],pack({...START,...s[2]})])")
    ok("There are 22 named scenarios", len(codes) == 22, str(len(codes)))
    months = 0; digest = hashlib.sha256()

    def load(g, code):
        g.evaluate("c=>{history.replaceState(null,'',location.pathname);location.hash=c}", code); P.wait(g); g.wait_for_timeout(250); P.wait(g)

    def compare(name, code, full):
        global months
        load(a, code); load(z, code); differ = []
        for o in FIVE:
            x, y = a.evaluate(MONTHLY, [code, o]), z.evaluate(MONTHLY, [code, o])
            if full: months += len(json.loads(x)); digest.update(x.encode())
            if x != y: differ.append("monthly " + o)
        if download(a, "csv") != download(z, "csv"): differ.append("CSV")
        zj, zc = download(z, "json"), copied(z)
        sj, sc = stripped(zj, zc)
        if sj != zj: added.append(name)
        if download(a, "json") != sj: differ.append("JSON")
        if copied(a) != sc: differ.append("copied summary")
        ta, tz = a.evaluate(TEXT, SHOWN), z.evaluate(TEXT, SHOWN)
        differ += ["text of " + k for k in SHOWN if ta[k] != tz[k] and not (k == "tor" or k == "flat")]
        for k in ("tor", "flat"):
            if full and ta[k] != tz[k]: differ.append("text of " + k)
        # what the Simple page itself shows, against the untouched copy's engine
        shown = z.evaluate("[...document.querySelectorAll('#home .s-card')].flatMap(c=>[...c.querySelectorAll('.s-row')].map(r=>[c.dataset.sk,r.dataset.so,Number(r.dataset.v)]))")
        want = a.evaluate("([code,list])=>list.map(([k,o])=>{const S=unpack('#'+code).S;return KIND[k](sim(S,o,S.T)[S.T])})", [code, [[k, o] for k, o, _ in shown]])
        if len(shown) != 10 or [v for _, _, v in shown] != want: differ.append("figures on the Simple page")
        return differ

    for name, code in codes:
        differ = compare(name, code, True); ok(name, not differ, ", ".join(differ))
    ok("Every monthly record of all five options in the 22 scenarios was compared", months == 13310, f"{months:,} records, sha256 {digest.hexdigest()[:16]}")

    random.seed(325)
    R = a.evaluate("RANGE"); modes = a.evaluate("MODES")
    def rnd():
        keys = random.sample(sorted(R), random.randint(3, 14)); parts = {}
        for k in keys:
            lo, hi, _ = R[k]
            parts[k] = random.choice([lo, hi]) if random.random() < .25 else random.randint(int(lo + .999), int(hi))
        for k, v in modes.items():
            if random.random() < .3: parts[k] = random.choice(v)
        return parts
    edges = [{"T": 1}, {"T": 120}, {"T": 18}, {"actW": 7}, {"holdMode": "fixed", "holdFix": 5}, {"holdMode": "fixed", "holdFix": 60, "bL": 2, "bM": 2, "bS": 2},
             {"vis": 20}, {"vis": 100, "actD": -24}, {"xW": -12, "xH": 24}, {"bL": 0, "bM": 0, "bS": 0}, {"bL": 100, "bM": 100, "bS": 100, "hold": 100, "temp": 0}, {"tie": 0}, {"minBand": 7}, {"block": 2, "order": "shared", "rot": 80}]
    fails = []
    for i, q in enumerate(edges + [rnd() for _ in range(40)]):
        code = a.evaluate("q=>pack({...START,...q})", q)
        d = compare(f"setting {i}", code, False)
        if d: fails.append((i, code, d))
    ok(f"{len(edges)} boundary and 40 random settings: monthly records, CSV, JSON, summary, analysis text and figures are equivalent", not fails, str(fails[:2]))
    print(f"      five-option time-step warning added in {len(added)} of these {22 + len(edges) + 40}: {added[:8]}")
    ok("No script errors and no network requests", not P.errors and not P.network, str((P.errors + P.network)[:3]))
    b.close()
finish()
