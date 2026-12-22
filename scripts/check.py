"""Test public pages and all document pairs with Edge using Playwright."""
import sys, json, http.server, threading, functools
from pathlib import Path
from playwright.sync_api import sync_playwright

out = Path(sys.argv[1])
docs = Path(__file__).resolve().parents[1]/"docs"
class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*args): pass
httpd = http.server.ThreadingHTTPServer(("127.0.0.1",0),functools.partial(Quiet,directory=str(docs)))
threading.Thread(target=httpd.serve_forever,daemon=True).start()
base = "http://127.0.0.1:%d/"%httpd.server_port
issues, checks = [], []
with sync_playwright() as pw:
    browser=pw.chromium.launch(channel="msedge",headless=True)
    for width in (1280,390,320):
        p=browser.new_page(viewport={"width":width,"height":900})
        p.on("pageerror",lambda exc: issues.append(str(exc)))
        p.on("response",lambda r: issues.append(r.url) if r.status>=400 else None)
        for h in sorted(docs.rglob("*.html")):
            name=h.relative_to(docs).as_posix()
            p.goto(base+name,wait_until="load")
            state=p.evaluate("""() => ({
              spill:document.documentElement.scrollWidth-innerWidth,
              missing:[...document.images].filter(i=>!i.naturalWidth).length,
              title:document.querySelectorAll('h1').length,
              height:document.documentElement.scrollHeight,
              text:[...document.querySelectorAll("article h1,article h2,article p")].map(e=>e.textContent).join("\\n\\n")
            })""")
            txt=state.pop("text")
            if state["spill"] or state["missing"] or state["title"]!=1:
                issues.append([name,width,state])
            if name!="index.html":
                if txt!=(h.parent/"article.txt").read_text("utf8").strip():issues.append([name,"body"])
            elif p.locator(".toc a").count()!=8: issues.append([name,"links"])
            if width>320 and name in ("index.html","01/index.html","04/index.html","06/plain.html","08/index.html"):
                p.screenshot(path=out/f"{width}-{name.replace('/','-')}.png")
            checks.append([name,width,state])
        p.goto(base)
        p.locator(".toc a").first.click()
        for i in range(1,9):
            assert f"/{i:02}/" in p.url
            if i<8:p.locator('[rel="next"]').click()
        p.close()
    print("Edge",browser.version)
    browser.close()
httpd.shutdown()
(out/"check.json").write_text(json.dumps({"pages":checks,"issues":issues},indent=2),"utf8")
print(len(checks),"pages",issues)
assert not issues and len(checks)==51
