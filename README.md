# html-article-generator

WorkBuddy 技能：把医学文献（中/英文 PDF 为主）一键转化为微信公众号风格的文章。

## 工作流

接收文献 → 提取文本/图片 → 结构化中文总结（保留图表、麻醉视角 Take-Home、参考文献）→ 隐私脱敏 → 墨绿/黑/金主题单页 HTML → 高清单张 JPEG 长图 → <120 字摘要 → 公众号封面图。

## 目录结构

```
SKILL.md           技能说明与全流程
template.html      正文模板（墨绿/黑/金，680px 移动端）
cover_template.html 封面模板（16:9）
scripts/render_image.py  HTML → 高清 JPEG（长图 full_page / 封面 viewport）
```

## 使用

在 WorkBuddy 中调用本技能，传入文献（PDF 路径或文本），按提示产出四个文件：

- `article.html` 网页版 / 存档
- `article_long.jpg` 正文长图（1800px 宽，2× DPI，粘贴公众号编辑器）
- `cover.jpg` 公众号首图（2560×1440）
- `summary.txt` 摘要（<120 字，填公众号摘要栏）

## 渲染依赖

- Python 3 + [Playwright](https://playwright.dev/)（需 `playwright install chromium`）
- [Pillow](https://python-pillow.org/)（长图 JPEG 编码，`subsampling=0` 保清晰）

```bash
python3 scripts/render_image.py article.html article_long.jpg --width 900 --dsf 2 --mode full
python3 scripts/render_image.py cover.html cover.jpg --width 1280 --dsf 2 --mode viewport --height 720
```

## 主题

深墨绿 `#1F6B43` / 墨绿深 `#11382A` + 黑 `#1a1a1a` + 金 `#C9A227`，白底，外灰底。

## License

MIT
