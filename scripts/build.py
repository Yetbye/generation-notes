"""Build the eight essays and a portable bundle from their Markdown sources."""
from pathlib import Path
from html import escape
from bs4 import BeautifulSoup
from PIL import Image
import json, re, sys, zipfile, markdown

root = Path(__file__).resolve().parents[1]
docs = root / "docs"
out = Path(sys.argv[1])
out.mkdir(parents=True, exist_ok=True)
site = "https://yetbye.github.io/generation-notes/"
repo = "https://github.com/Yetbye/generation-notes"
series = "图像生成这一年"
teasers = [
    "我曾相信，平均完了还认得出猫，就能解释为什么 DINO 有用。附录里两次重新训练，让我把这句话收了回来。",
    "同一批特征交给两个解码器，拿原图重建和从噪声生成，名次恰好反过来。",
    "能从一张糊图里认出什么，和这时还来不来得及改它，得分开测。",
    "一条路上，所有样本都在动。另一条路上，谁也没动。它们每一刻的分布都一样。",
    "只把标准差放大一倍。模型学得分毫不差，起点的速度却指向相反的方向。",
    "Priming 连一张像样的图还画不出来的时候，已经学到了什么？",
    "从中间层读出一排由糊到清的图以后，我更想看那张又糊回去的。",
    "同一句话能画出千百张图。两句话只差一个字，能不能画出几乎相同的那一张？",
]
caps = {
    "cats.png": "同一只猫的三种姿势。AI 插画，用来说明类内差异。",
    "studies.jpg": "同一幅雪景的三种画法。AI 插画，并非模型的中间输出。",
    "paths.png": "上图共用相同初值，OU 过程按精确转移抽样。下图画的是理论相关系数，静止过程为 1，OU 过程为 exp(−t)。",
    "velocity.png": "实线按两种配对的解析解绘制。虚线从起点只走一次欧拉步，终点标准差分别为 0 和 2。",
}
chapters = sorted(docs.glob("[0-9][0-9]/article.md"))
assert len(chapters) == len(teasers) == 8
titles = [p.read_text("utf-8").splitlines()[0][2:] for p in chapters]
def meta(title, desc, where, css):
    url = site + where
    return f"""<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{escape(title)} · 生成手记</title>
<meta name="description" content="{escape(desc)}">
<meta property="og:title" content="{escape(title)}">
<meta property="og:description" content="{escape(desc)}">
<meta property="og:image" content="{site}01/cats.png">
<link rel="canonical" href="{url}">{css}
</head>"""
def text_of(tree):
    return "\n\n".join(n.get_text() for n in tree.select("h1,h2,p") if n.get_text().strip()) + "\n"
def save(path, data):
    path.write_text(data.strip()+"\n", "utf-8", newline="\n")

# Keep all versions independent of JavaScript, hosted fonts and the server root.
toc, reports = [], []
for i, file in enumerate(chapters):
    folder, title, desc = file.parent, titles[i], teasers[i]
    key = folder.name
    assert key == f"{i+1:02}"
    toc.append(f'<li><a href="{key}/index.html"><span class="n">{key}</span><b>{title}</b><small>{desc}</small></a></li>')
    raw = file.read_text("utf-8")
    tree = BeautifulSoup(markdown.markdown(raw), "html.parser")
    citations = [a["href"] for a in tree.select("a[href]")]
    assert all(u.startswith("https://") for u in citations)
    for tag in tree.select("img"):
        src = tag["src"]
        with Image.open(folder/src) as img:
            tag["width"], tag["height"] = img.size
            img.verify()
        fig = tag.parent
        fig.name = "figure"
        tag.wrap(tree.new_tag("a",href=src))
        cap=tree.new_tag("figcaption")
        cap.string=caps[src]
        fig.append(cap)
    txt = text_of(tree)
    count = len(re.findall("[一-鿿]",txt))
    assert count>=1300 and not any(s in txt for s in ("电影院","售票","母亲","七点半"))
    save(folder/"article.txt", txt)
    plain = meta(title, desc, key+"/", "<style>body{max-width:42em;margin:2em auto;padding:0 1em;font-size:17px;line-height:1.9}figure{margin:1.5em 0}img{max-width:100%;height:auto}h1{font-size:1.6em}h2{font-size:1.25em}figcaption{font-size:.85em}</style>")
    save(folder/"plain.html", plain+f"<body><main><article>{tree}</article></main></body></html>")
    tree.h1.insert_after(BeautifulSoup(f'<div class="postmeta">Yetbye　·　2026 年 12 月　·　约 {round(count/100)*100:,} 字</div>',"html.parser"))
    nav = f'<nav><a href="../index.html">生成手记</a><span>{series}　{key} / 08</span></nav>'
    prev = f'<a href="../{i:02}/index.html" rel="prev"><span>← 上一篇</span>{titles[i-1]}</a>' if i else '<a href="../index.html">← 全部八篇</a>'
    nxt = f'<a href="../{i+2:02}/index.html" rel="next"><span>下一篇 →</span>{titles[i+1]}</a>' if i+1<len(titles) else '<a href="../index.html">回到目录 ↑</a>'
    tools = '<div class="foot"><a href="plain.html">素版图文</a><a href="article.txt">纯文字</a><a href="article.md">Markdown</a>'
    if i in (3,4):
        tools += f'<a href="{repo}/blob/main/scripts/figures.py">复算这张图</a>'
    tools += "</div>"
    head = meta(title,desc,key+"/",'<link rel="stylesheet" href="../style.css">')
    save(folder/"index.html",head+f"<body>{nav}<main><article>{tree}</article></main>{tools}<footer>{prev}{nxt}</footer></body></html>")
    for html in ("index.html","plain.html"):
        check=BeautifulSoup((folder/html).read_text("utf-8"),"html.parser").article
        assert text_of(check) == txt and citations == [a["href"] for a in check.select('a[href^="https"]')]
    reports.append(dict(chapter=key, title=title, chars=count, citations=citations))

intro="有几篇论文，我读完正文很喜欢，读完附录，喜欢的地方却换了。"
top = meta(series, intro, "", '<link rel="stylesheet" href="style.css">')
save(docs/"index.html", top+f"""<body class="home">
<nav><a href="index.html">生成手记</a><a href="{repo}">Yetbye ↗</a></nav>
<main><h1>{series}</h1><p class="intro">{intro}</p>
<figure><a href="01/index.html"><img src="01/cats.png" width="1922" height="818" alt="蜷睡、回望、跃起。读第一篇"></a></figure>
<p>最初想写的是一步生成。翻来覆去，先得弄清楚两件事。给模型什么样的表征，它会学得轻松些？把扩散的几十步省掉，那些计算去了哪里？</p>
<p>从 DINO 的一组消融写起，最后又回到一首可以改字的诗。八篇各自成文，挑一篇感兴趣的读就好。</p>
<ol class="toc">{''.join(toc)}</ol></main>
<footer><span>Yetbye　·　2026 年 12 月</span><a href="{repo}">文稿与复算代码 ↗</a></footer></body></html>""")
(docs/".nojekyll").touch()
for page in docs.rglob("*.html"):
    for tag in BeautifulSoup(page.read_text("utf-8"),"html.parser").select("a[href],img[src],link[href]"):
        s = tag.get("href") or tag["src"]
        if not s.startswith("https://"):
            target = (page.parent / s).resolve()
            assert target.is_relative_to(docs) and target.is_file(),(page,s)
save(out/"verified.json", json.dumps(reports,ensure_ascii=False,indent=2))
archive=out/"generation-notes.zip"
with zipfile.ZipFile(archive,"w",compression=zipfile.ZIP_DEFLATED) as z:
    for p in sorted(docs.rglob("*")):
        if p.is_file() and not p.name.startswith("."):
            z.write(p, p.relative_to(docs).as_posix())
    z.write(root/"scripts/figures.py","scripts/figures.py")
with zipfile.ZipFile(archive) as z:
    assert z.testzip() is None
    for name in z.namelist():
        assert z.read(name)==((root if name.startswith("scripts/") else docs)/name).read_bytes()
    print(len(z.namelist()),"ZIP files checked")
print([(r['chapter'],r['chars'],len(r['citations'])) for r in reports])
