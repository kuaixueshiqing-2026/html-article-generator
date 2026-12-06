# html-article-generator

WorkBuddy 技能：把医学文献（中/英文 PDF 为主）转化为微信公众号风格的文章与可一键复制排版页。

## 工作流

接收文献 → 提取文本/图片 → 结构化中文总结（保留图表、麻醉视角 Take-Home、参考文献）→ 隐私脱敏 → 墨绿/黑/金主题单页 HTML → 高清单张 JPEG 长图 → <120 字摘要 → 公众号封面图 → section 硬化版一键复制页。

## 目录结构

```
SKILL.md                 技能说明与全流程
template.html            正文模板（section 硬化，墨绿/黑/金）
cover_template.html      封面模板（2.35:1）
assets/intro_v3_640.gif  品牌片头动图（每篇必插）
scripts/render_image.py  HTML → 高清 JPEG（长图 full_page / 封面 viewport）
scripts/inline_css.py    CSS 内联 + 图片 base64
scripts/fix_wechat.py    微信粘贴修补（section/meta/summary/takehome）
```

## 使用

在 WorkBuddy 中调用本技能，传入文献（PDF 路径或文本），按提示产出：

- `article.html` 网页版 / 存档
- `wechat_body.html` 微信正文片段（行内样式 + base64 图片）
- `公众号预览_一键复制.html` 一键复制页（由 gzh-section-copy 生成）
- `article_long.jpg` 正文长图（1800px 宽，2× DPI）
- `cover.jpg` 公众号首图（2560×1090，2.35:1）
- `summary.txt` 摘要（<120 字，填公众号摘要栏）

## 关键约束（2026-12-06）

1. 关键块级元素一律用 `<section>` + 行内样式，避免 `<div>` / `<h1>` / `<h2>` 在微信里被降级或产生左缩进。
2. meta 三项（期刊、年份、DOI）同一行；摘要框纯色 `#F4FAF7`，禁止渐变。
3. 一键复制页必须用 `gzh-section-copy`（`navigator.clipboard.write` 写原始 HTML），禁止用 `gzh-design/wrap_preview.py`（`execCommand` 会复制渲染结果并产生空白段落）。
4. 生成后必跑 `verify_paste.py`，并做 677px 剪贴板模拟自检。

## 渲染依赖

- Python 3 + [Playwright](https://playwright.dev/)（需 `playwright install chromium`）
- [Pillow](https://python-pillow.org/)（长图 JPEG 编码，`subsampling=0` 保清晰）

```bash
python3 scripts/render_image.py article.html article_long.jpg --width 900 --dsf 2 --mode full
python3 scripts/render_image.py cover.html cover.jpg --width 1280 --dsf 2 --mode viewport --height 545
```

## 主题

深墨绿 `#1F6B43` / 墨绿深 `#11382A` + 黑 `#1a1a1a` + 金 `#C9A227`，白底。

## License

MIT
