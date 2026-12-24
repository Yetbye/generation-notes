"""Check deployed GitHub Pages files against the independent checkout."""
import subprocess, json, sys, time, hashlib
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
docs=Path(__file__).resolve().parents[1]/"docs"
out=Path(sys.argv[1])
rev=subprocess.check_output(["git","-C",str(docs),"rev-parse","--short","HEAD"],text=True).strip()
base="https://yetbye.github.io/generation-notes/"
def check(f):
    key=f.relative_to(docs).as_posix()
    expected=f.read_bytes()
    def normalize(data):
        return data if f.suffix in (".jpg",".png") else data.replace(b"\r\n",b"\n")
    link=base+key.removesuffix("index.html")+"?v="+rev
    for i in range(4):
        req=subprocess.run(["curl","--max-time","120","--retry","2","-fsSL","-w","%{http_code}",link],capture_output=True)
        if req.returncode==0 and normalize(req.stdout[:-3])==normalize(expected):break
        if i<3:time.sleep(3+i)
    return {"name":key,"status":req.stdout[-3:].decode("ascii","replace"),"matches":req.returncode==0 and normalize(req.stdout[:-3])==normalize(expected),"size":len(expected),"sha256":hashlib.sha256(normalize(expected)).hexdigest()}
with ThreadPoolExecutor(5) as pool:
    rows=list(pool.map(check,sorted(f for f in docs.rglob("*") if f.is_file() and f.name!=".nojekyll")))
(out/"pages.json").write_text(json.dumps(rows,indent=2),"utf-8")
bad=[r["name"] for r in rows if not r["matches"] or r["status"]!="200"]
print(rev,len(rows),"checked",bad)
assert not bad
