"""Generate paths.png and velocity.png. Run python figures.py OUTPUT_DIR.

The two Gaussian examples have closed-form solutions. Paths are sampled
with an exact OU transition. The curves in the lower panel are analytic,
not correlations estimated from the small number of paths on display.
"""
from pathlib import Path
import json
import math
import os
import sys
import matplotlib as mpl
mpl.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
import numpy as np
from PIL import Image


BG, TEAL, RED = "#faf9f6", "#14525d", "#b14431"
INK, FAINT, GUIDE = "#1d3035", "#455d61", "#d7dcd7"
SEED, DURATION, N = 77, 3.0, 240
DPI = 200


def cjk(bold=False):
    fonts = Path(os.environ.get("WINDIR", "C:/Windows")) / "Fonts"
    path = fonts / ("msyhbd.ttc" if bold else "msyh.ttc")
    if path.is_file():
        return font_manager.FontProperties(fname=path)
    return font_manager.FontProperties(
        family=["Noto Sans CJK SC", "PingFang SC", "Source Han Sans SC"],
        weight="bold" if bold else "regular")


NORMAL, BOLD = cjk(), cjk(True)
mpl.rcParams.update({
    "axes.facecolor": BG, "figure.facecolor": BG, "savefig.facecolor": BG,
    "mathtext.fontset": "stix", "axes.spines.top": False,
    "axes.spines.right": False, "axes.edgecolor": "#a5b0ac",
    "axes.linewidth": .8, "axes.axisbelow": True, "font.size": 13.5,
    "xtick.color": FAINT, "ytick.color": FAINT,
    "xtick.major.size": 0, "ytick.major.size": 0,
    "xtick.major.pad": 7, "ytick.major.pad": 7,
    "lines.solid_capstyle": "round", "path.simplify": False,
})


def label(canvas, x, y, text, size=15, color=INK, bold=False, anchor="left"):
    return canvas.text(x, y, text, fontproperties=BOLD if bold else NORMAL,
                       fontsize=size, color=color, ha=anchor, va="center")


def exact_ou(rng, count, steps=N):
    # dX = -X dt + sqrt(2) dW. Independent innovations have variance 1-a².
    dt = DURATION / steps
    a, b = math.exp(-dt), math.sqrt(-math.expm1(-2*dt))
    x = rng.standard_normal(count)
    yield x
    for _ in range(steps):
        x = a*x + b*rng.standard_normal(count)
        yield x


def sigma(t, rho):
    # X_t = (1-t)Z + tY, std(Z)=1, std(Y)=2, corr(Z,Y)=rho.
    return np.sqrt((1-t)**2 + 4*t**2 + 4*rho*t*(1-t))


def velocity_factor(t, rho):
    # Gaussian regression v(x,t) = Cov(Y-Z, X_t) / Var(X_t) * x.
    return (5*t-1 + 2*rho*(1-2*t)) / sigma(t, rho)**2


def check():
    rng = np.random.default_rng(20261222)
    paths = exact_ou(rng, 65536)
    first = next(paths)
    stats = {}
    for i, current in enumerate(paths, 1):
        if i in [N//3, 2*N//3, N]:
            dt = DURATION*i/N
            corr = float(np.corrcoef(first, current)[0, 1])
            stats[dt] = dict(mean=current.mean(), sd=current.std(), corr=corr,
                             theory=math.exp(-dt))
            assert abs(current.mean()) < .02 and abs(current.std()-1) < .02
            assert abs(corr-math.exp(-dt)) < .02
    grid = np.linspace(0., 1., 501)
    h = 1.e-5
    for rho in (0, 1):
        s = sigma(grid,rho)
        assert s[0] == 1 and s[-1] == 2
        ds = (sigma(grid+h, rho)-sigma(grid-h, rho))/(2*h)
        np.testing.assert_allclose(ds, s * velocity_factor(grid,rho), atol=2.e-9)
        assert 1 + velocity_factor(0,rho) == 2*rho
    np.testing.assert_allclose(sigma(grid,1), 1+grid)
    assert abs(velocity_factor(.2,0)) < 1.e-12
    return stats


def finish(fig, target):
    fig.savefig(target, dpi=DPI, metadata={"Software": "Matplotlib"})
    plt.close(fig)
    with Image.open(target) as pic:
        pic.verify()
    with Image.open(target) as pic:
        assert pic.getpixel((0,0))[:3] == (250,249,246)
        print(target.name, pic.size)


def paths_plot(folder):
    fig = plt.figure(figsize=(8.6, 7.35))
    label(fig, .055, .939, "任意时刻，位置都服从标准正态分布", 21, bold=True)
    ts = np.linspace(0., DURATION, N+1)
    xs = np.array(list(exact_ou(np.random.default_rng(SEED), 8)))
    assert np.max(np.abs(xs)) < 3
    frozen = np.broadcast_to(xs[0], xs.shape)
    for left, color, name, ys in [(.103, TEAL, "静止过程", frozen),
                                  (.577, RED, "平稳 OU 过程", xs)]:
        label(fig, left+.181, .828, name, 17, color, True, "center")
        a = fig.add_axes([left,.505,.362,.27])
        a.set(xlim=(0,DURATION), ylim=(-3,3), xticks=[0,1,2,3], yticks=[-2,0,2])
        label(a,-.16,3.,r"$X_t$",16,FAINT,anchor="right")
        label(a,3.14,-3.,r"$t$",16,FAINT,anchor="center")
        a.grid(axis="y",color=GUIDE,linewidth=.8)
        for j in range(ys.shape[1]):
            y = ys[:,j]
            main = j == 5
            a.plot(ts, y, color=color, linewidth=2.1 if main else 1.15,
                   alpha=1.0 if main else .37, zorder=3 if main else 2)
            a.plot(0,y[0],"o",ms=5.3 if main else 3.5,color=color,clip_on=False,zorder=5)
    label(fig, .055, .359, "与初值的相关系数", 17, bold=True)
    a = fig.add_axes([.103,.104,.836,.182])
    a.set(xlim=(0,DURATION),ylim=(0,1.09),xticks=[0,1,2,3],
          yticks=[0,.5,1],yticklabels=["0","0.5","1"])
    a.grid(axis="y",color=GUIDE,linewidth=.8)
    a.plot(ts,np.ones_like(ts),color=TEAL,lw=2.5)
    a.plot(ts,np.exp(-ts),color=RED,lw=2.5)
    label(a,2.91,.764,"静止过程    1",15,TEAL,anchor="right")
    label(a,2.91,.315,"平稳 OU    $e^{-t}$",15,RED,anchor="right")
    label(fig,.529,.031,"时间  $t$",14,FAINT,anchor="center")
    finish(fig,folder/"paths.png")


def velocity_plot(folder):
    fig = plt.figure(figsize=(8.6, 5.95))
    label(fig,.055,.922,r"从  $\mathcal{N}(0,1)$  到  $\mathcal{N}(0,4)$  的标准差变化",21,bold=True)
    for left, name, style in [(.088,"ODE 精确解","-"),(.565,"一步欧拉",(0,(5,4)))]:
        fig.add_artist(plt.Line2D((left,left+.067),(.815,.815),
                       color=INK,lw=2.1,ls=style,transform=fig.transFigure))
        label(fig,left+.087,.815,name,15,FAINT)
    ts = np.linspace(0.,1.,501)
    for left,rho,color,title,formula in [
        (.103,0,RED,"独立配对",r"$\sqrt{(1-t)^2+4t^2}$"),
        (.577,1,TEAL,"同向配对",r"$1+t$")]:
        center=left+.181
        label(fig,center,.698,title,17,color,True,"center")
        label(fig,center,.603,"$\\sigma(t)=$ " + formula,17,color,anchor="center")
        a = fig.add_axes([left,.192,.362,.343])
        a.set(xlim=(0,1),ylim=(0,2.13),xticks=[0,.5,1],
              xticklabels=["0","0.5","1"],yticks=[0,1,2])
        label(a,1.06,0.,r"$t$",16,FAINT,anchor="center")
        a.grid(axis="y",color=GUIDE,lw=.8)
        a.plot(ts,sigma(ts,rho),lw=3.8,color=color)
        # A single Euler update follows the tangent at t=0 across the entire interval.
        a.plot(ts,1+velocity_factor(0,rho)*ts,lw=1.6,color=BG if rho else INK,ls=(0,(5,4)),
               dash_capstyle="round")
        a.plot([0,1],[1,2],"o",ms=7,clip_on=False,color=color,zorder=4)
        a.plot(1,2*rho,"o",ms=6.7,clip_on=False,color=INK,zorder=5)
        label(fig,center,.052,f"一步欧拉    1 → {2*rho}",16,color,True,"center")
    finish(fig,folder/"velocity.png")


if __name__=="__main__":
    folder=Path(sys.argv[1])
    folder.mkdir(parents=True,exist_ok=True)
    evidence=check()
    paths_plot(folder)
    velocity_plot(folder)
    record={"python":sys.version.split()[0],"matplotlib":mpl.__version__,
            "numpy":np.__version__,"display_seed":SEED,"steps":N,
            "OU_check_n":65536,"OU_check":evidence,
            "sigma_at_one":[float(sigma(1,j)) for j in (0,1)],
            "Euler_sigma":[float(1+velocity_factor(0,j)) for j in (0,1)]}
    (folder/"checks.json").write_text(json.dumps(record,indent=2),encoding="utf-8")
    print(record)
