"""Runs the reviewed browser suite, simulator/tests/browser.py, against the redesigned page. That file is not edited.
    python3 app/tests/legacy_browser.py [path to browser]
Three adaptations, applied in memory. No selector, expectation or check is changed:
  1. PAGE is app/index.html.
  2. The older releases it compares with are still read from simulator/previous-versions.
  3. All three views are shown at once, because the suite expects every section to be on screen as on the reviewed page,
     and the analysis, which Simple mode leaves undrawn, is rebuilt."""
import pathlib
root = pathlib.Path(__file__).resolve().parents[2]; suite = root / "simulator" / "tests" / "browser.py"; src = suite.read_text()

def swap(old, new):
    global src
    assert old in src, old
    src = src.replace(old, new)

swap("PAGE='file://'+os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'index.html')", f"PAGE={(root / 'app' / 'index.html').as_uri()!r}")
swap("os.path.dirname(PAGE[7:])", repr(str(root / "simulator")))
swap("g.set_default_timeout(120000); g.goto(url)", "g.set_default_timeout(120000); g.add_init_script(SHOWALL); g.goto(url)")
SHOWALL = """addEventListener('DOMContentLoaded',()=>{if(!document.querySelector('[data-view]'))return;const s=document.createElement('style');s.textContent='html [data-view]{display:block!important}';document.head.append(s);window.SIMUI.rebuild()})"""
exec(compile(src, str(suite), "exec"), {"__file__": str(suite), "__name__": "__main__", "SHOWALL": SHOWALL})
