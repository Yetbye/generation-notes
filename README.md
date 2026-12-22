# 生成手记

[图像生成这一年](https://yetbye.github.io/generation-notes/) 收录八篇中文短文，从 DINO 的消融实验谈到图像编辑。每篇的引用直接指向论文或作者的项目页。

| 篇目 | 文稿 |
| --- | --- |
| 一 | [我把 DINO 的功劳记错了](docs/01/article.md) |
| 二 | [重建变差了，我反而会选这个解码器](docs/02/article.md) |
| 三 | [我同意先画结构，直到要我说清什么叫结构](docs/03/article.md) |
| 四 | [噪声添回去，怎么也能生成](docs/04/article.md) |
| 五 | [每一步都算对了，为什么一步走不到](docs/05/article.md) |
| 六 | [一步生成，我最想要的是换损失以前的那个模型](docs/06/article.md) |
| 七 | [一步模型把时间藏进了深度里吗](docs/07/article.md) |
| 八 | [画完一张图，我只想改一个字](docs/08/article.md) |

第一、三篇使用 AI 插画。第四、五篇用 [figures.py](scripts/figures.py) 生成解析曲线和高斯过程示例。其余研究结果来自文中标明的原论文，文中拟议的训练实验尚未实施。

## 阅读与维护

每篇以 `docs/编号/article.md` 为底稿。`index.html` 含导航，`plain.html` 仅保留图文和出处，`article.txt` 供复制。GitHub Pages 从本仓库 main 分支的 docs 目录发布。

在 Python 3.12 下，构建依赖 Markdown、Beautiful Soup 和 Pillow，绘图另需 NumPy、Matplotlib 与中文字体。浏览器检查使用 Playwright 和 Edge。脚本接收单独的输出目录。

```sh
python scripts/figures.py "$OUTPUT_DIR"
python scripts/build.py "$OUTPUT_DIR"
python scripts/check.py "$OUTPUT_DIR"
python scripts/online.py "$OUTPUT_DIR"
```

运行前将 OUTPUT_DIR 指向已创建的结果目录。只改文章无需重绘。重绘后将 paths.png 和 velocity.png 分别复制到 docs/04 和 docs/05，再构建网页。构建脚本同时校对同文版本并打包 generation-notes.zip。
