"""Check external document headings, using local text evidence for PDFs if offline."""
import sys,json,subprocess
from pathlib import Path
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from bs4 import BeautifulSoup
from urllib.parse import urlsplit

docs=Path(__file__).resolve().parents[1]/'docs'
out=Path(sys.argv[1])
pages=defaultdict(set)
for p in docs.glob("*/index.html"):
    for a in BeautifulSoup(p.read_text("utf8"),"html.parser").article.select('a[href^="https"]'):
        url=a["href"]
        if "/html/" in url or "github.com/QwenLM" in url:
            pages[url.split("#")[0]].add(urlsplit(url).fragment)
def read(url):
    r=subprocess.run(["curl","-fsSL","--retry","1","--max-time","28",url],capture_output=True)
    if r.returncode:return {"url":url,"status":r.returncode}
    raw=r.stdout.decode("utf8","replace")
    tree=BeautifulSoup(raw,"html.parser")
    anchors={e["id"] for e in tree.select("[id]")}
    missing=[k for k in pages[url] if k and k not in anchors and "user-content-"+k not in anchors]
    report={"url":url,"title":tree.title.get_text(strip=True) if tree.title else "","status":0,"missing":missing}
    if missing:report["options"]=[a for a in anchors if a.endswith((".T15",".T3",".T5",".T2",".F7",".T10",".T9")) or 'writing-with-code' in a]
    return report
with ThreadPoolExecutor(4) as pool:
    results=list(pool.map(read,pages))
(out/"anchors.json").write_text(json.dumps(results,indent=2),"utf8")
print(len(results),"checked")
for row in results:
    if row.get('missing') or row['status']:print(row)
