# 生成手记

[图像生成这一年](https://yetbye.github.io/generation-notes/) 收录八篇中文短文。全书是这一年图像生成领域的发展总结，每篇占一个维度，开头点明主题，正文把这一年冒出来的论文串在一起讲。每篇的引用直接指向论文或作者的项目页。

| 篇目 | 维度 | 文稿 |
| --- | --- | --- |
| 一 | 表征的作用 | [我把 DINO 的功劳记错了](docs/01/article.md) |
| 二 | 生成与重建 | [重建变差了，我反而会选这个解码器](docs/02/article.md) |
| 三 | 表征结构分析 | [我同意先画结构，直到要我说清什么叫结构](docs/03/article.md) |
| 四 | 一步生成 | [一次前向画一张图](docs/04/article.md) |
| 五 | 什么是轨迹 | [轨迹这一年，从副产品变成了设计对象](docs/05/article.md) |
| 六 | 如何理解生成任务 | [为什么能生成，先得能测](docs/06/article.md) |
| 七 | code to image / video | [画完一张图，我只想改一个字](docs/07/article.md) |
| 八 | 大模型的 pixel 生成能力 | [它不吐像素，它一格一格画](docs/08/article.md) |

第一、三篇使用 AI 插画。第四、五篇用 [figures.py](scripts/figures.py) 生成配对曲线与相关系数两张解析图。其余研究结果来自文中标明的原论文，文中拟议的训练实验尚未实施。

## 阅读与维护

每篇以 `docs/编号/article.md` 为底稿。`index.html` 含导航，`plain.html` 仅保留图文和出处，`article.txt` 供复制。GitHub Pages 从本仓库 main 分支的 docs 目录发布。

在 Python 3.12 下，构建依赖 Markdown、Beautiful Soup 和 Pillow，绘图另需 NumPy、Matplotlib 与中文字体。浏览器检查使用 Playwright 和 Edge。脚本接收单独的输出目录。

```sh
python scripts/figures.py "$OUTPUT_DIR"
python scripts/build.py "$OUTPUT_DIR"
python scripts/check.py "$OUTPUT_DIR"
python scripts/online.py "$OUTPUT_DIR"
```

运行前将 OUTPUT_DIR 指向已创建的结果目录。只改文章无需重绘。重绘后将 velocity.png 复制到 docs/04、paths.png 复制到 docs/05，再构建网页。构建脚本同时校对同文版本并打包 generation-notes.zip。
