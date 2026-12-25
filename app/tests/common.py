import json, os, pathlib, subprocess, sys
from playwright.sync_api import sync_playwright
ROOT = pathlib.Path(__file__).resolve().parents[2]
APP = (ROOT / "app" / "index.html").as_uri()
BASE = (ROOT / "baseline" / "v3.2.5" / "index.html").as_uri()
BROWSER = sys.argv[1] if len(sys.argv) > 1 else None
# data-state: the reviewed analysis is up to date. data-x: the comparison page's text and reversals are too.
# data-advanced: the hidden analysis is left stale until opened, so a view that is on screen must also be current.
CURRENT = "(document.documentElement.dataset.advanced!=='stale'||![...document.querySelectorAll('[data-view=analysis],[data-view=method]')].some(e=>e.getClientRects().length))"
READY = "document.documentElement.dataset.state==='done' && document.documentElement.dataset.x==='done' && " + CURRENT
bad, count = [], 0

def ok(name, good, note=""):
    global count; count += 1
    if not good: bad.append(name)
    print(("  pass  " if good else "  FAIL  ") + name + (f"  [{note}]" if note else ""), flush=True)

def launch(p):
    return p.chromium.launch(**({"executable_path": BROWSER} if BROWSER else {}), args=["--no-sandbox"])

class Pages:
    def __init__(self, browser): self.b, self.errors, self.network = browser, [], []
    def open(self, url=APP, w=1440, h=900, **kw):
        c = self.b.new_context(viewport={"width": w, "height": h}, accept_downloads=True, **kw); g = c.new_page()
        g.add_init_script("Object.defineProperty(navigator,'clipboard',{value:{writeText:async t=>{window.copied=t}}})")
        g.on("pageerror", lambda e: self.errors.append(str(e)))
        g.on("console", lambda m: m.type == "error" and self.errors.append(m.text))
        g.on("request", lambda r: r.url.startswith("http") and self.network.append(r.url))
        g.set_default_timeout(120000); g.goto(url); self.wait(g); return g
    def wait(self, g):
        g.wait_for_timeout(30)     # let the redraw the action asked for begin
        app = g.evaluate("!!document.getElementById('home')")
        g.wait_for_function(READY if app else "document.documentElement.dataset.state==='done'", timeout=120000)

def download(g, ident):
    with g.expect_download() as d: g.evaluate("i=>document.getElementById(i).click()", ident)
    return open(d.value.path(), encoding="utf-8").read()

def copied(g):
    g.evaluate("window.copied='';document.getElementById('copy').click()"); g.wait_for_function("window.copied!==''"); return g.evaluate("window.copied")

def finish():
    print(f"\n{count - len(bad)} of {count} passed")
    for b in bad: print("  failed:", b)
    sys.exit(1 if bad else 0)
