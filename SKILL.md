---
name: html-article-generator
description: |
  医学文献（中/英文 PDF 或文本）→ 微信公众号文章 全流程 skill。
  覆盖：文献精读总结、保留关键图片与表格、麻醉医生视角 Take-Home Message、
  参考文献、隐私脱敏、墨绿/黑/金主题单页 HTML、高清单张 JPEG 长图、
  <120 字摘要、封面图。
  当用户发来医学文献并要求"总结 / 精读 / 做公众号推文 / 出长图 / 保留图片表格 / 配封面"时调用。
---

# 医学文献 → 公众号文章（墨绿 / 黑 / 金）

## 触发场景

- 用户发来医学文献 PDF（英文居多）或中文文献 / 文字，要求"总结""精读""整理"。
- 要求"做成公众号推文""发文章""出长图""生成 HTML"。
- 要求"麻醉视角 take-home""保留图片表格""脱敏""配封面"。

## 固定视觉规范（徐医生习惯，勿擅自改色）

- 主题：深墨绿 `#1F6B43` / 墨绿深 `#11382A` + 黑 `#1a1a1a` + 金 `#C9A227`，白底 `#ffffff`，分隔线 `#e5e7eb`。
- 字体：`"PingFang SC","Hiragino Sans GB","Microsoft YaHei",-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif`；行高 1.75；正文 15.5px、h1 26px、h2 19px。
- 容器（微信优化版）：`.page{max-width:100%;margin:0 auto;background:#fff;padding:0 0 48px}`。各内容块（meta / h1 / subtitle / abstract / h2 / p / figure / ol.steps / table / takehome / references / tags）自带左右 20px 内边距；body 白底 `#ffffff`。渲染长图时内容占满图片宽度、边缘与微信公众号文章背景同色，**默认即无两侧灰边 / 余白**。如需本地预览区分灰底，可临时给 body 加 `background:#f4f5f7` 覆盖（发布前改回白底）。
- 结构顺序固定：masthead（品牌名左侧金→绿竖条 + 日期右侧绿底胶囊，2px 深绿分隔线）→ meta（期刊·年份·DOI）→ h1 标题 + subtitle → 摘要框 → h2 小节（含 figure 图片块、table、ol.steps）→ Take-Home Message 深色卡（金标签**居中**、要点**左对齐**）→ 参考文献 → 标签云（**整体居中、分散排开**的胶囊标签）。无页脚。
- 单文件、内联 `<style>`、无外链 / 无 JS 依赖，可直接发微信 / 存本地预览。

## 完整工作流（6 步）

### 第 0 步：接收与提取

- PDF（英文居多）：用 PyMuPDF 提取全文与图片。
  ```python
  import fitz
  doc = fitz.open(path)
  text = "\n".join(p.get_text() for p in doc)
  for i, page in enumerate(doc):
      for j, img in enumerate(page.get_images(full=True)):
          x = doc.extract_image(img[0])
          open(f"fig_{i}_{j}.{x['ext']}", "wb").write(x["image"])
  ```
  更深入的图片 / 表格提取可参考 `medical-literature-pdf-summary/scripts/extract_pdf.py`。
- 中文文献 / 纯文本：直接读取。

### 第 1 步：结构化总结（中文，保留关键英文术语）

模块（按需取舍，顺序即章节顺序）：

1. 文章概览：背景、目的、核心结论
2. 研究设计 / 方法要点
3. 核心发现（数据、图表结论）
4. 机制 / 病理生理（配示意图说明）
5. 风险分层 / 评估工具
6. 诊断 / 筛查手段
7. 治疗 / 管理策略
8. 临床路径 / 流程图
9. 麻醉医生 Take-Home Message（实操要点）
10. 局限与证据等级
11. 参考文献（精选 5–8 篇）

### 第 2 步：隐私脱敏（强制，先于一切输出）

- 删除患者姓名、住院号、身份证号、手机号、机构可识别信息。
- 病例 / 个体数据用"文献报道""本研究纳入"概括，不暴露真实身份或可回溯信息。
- 引用用文献编号，不贴原始患者数据。
- 自检清单（逐条打勾后再产出）：
  - [ ] 无个人姓名 / 证件号 / 联系方式
  - [ ] 无单一机构可定位信息
  - [ ] 病例已 anonymize
  - [ ] 引用规范、无未授权数据

### 第 3 步：生成 HTML（复制 template.html 填充）

- 图片：放同目录，HTML 用 `<img src="fig_x.png">`；若需独立分享 HTML，用 base64 内联（见文末参考片段）。
- 表格：转 `<table>`，绿头白字、偶数行浅绿。
- 要点步骤：转 `ol.steps` 编号圆点卡。
- 每段结论提炼进 Take-Home Message 卡（深色墨绿底 + 金标签）。
- 参考文献：`.references` 编号列表。
- 强约束：扫描成品，**字面 `**` 星号数 = 0**（加粗用 `<b>` / CSS，绝不输出 `**`）。否则打回重做。
- 摘要框（abstract）：1–3 句点出背景与价值，供后续凝练 <120 字摘要。

### 第 4 步：渲染高清单张 JPEG 长图

```bash
python3 scripts/render_image.py <article.html> <article_long.jpg> --width 900 --dsf 2 --mode full
```

- 铁律见下"渲染铁律"。
- 自检：`sips -g pixelWidth -g pixelHeight <jpg>`，像素宽应 = `width × dsf`（900×2=1800）；若等于 900 说明 2× 没生效，重来。

### 第 5 步：生成 <120 字摘要 与 封面图

- 摘要：从 abstract 凝练，<120 字，含核心结论 + 临床意义，存 `summary.txt`，填公众号摘要栏。
  - **格式铁律：`标题：摘要`**。文件首行必须是文章 h1 标题，紧跟中文冒号，再接 ≤120 字摘要正文。例：`妊娠合并肺动脉高压围术期多学科管理专家共识：中国心胸血管麻醉学会等4学会联合发布……为极高危孕产妇围术期提供可落地路径。`
- 封面：**微信公众号首图标准比例 2.35:1**（如 1280×545 / 900×383）。必须用此比例，否则首图会被裁切。
  - **派生铁律：封面 HTML 必须复制 `cover_template.html` 后仅替换文字，禁止另写 `.card` / `.poster` 等自定义类名与配色。** 模板已固化深底 `#11382A→#0c2a1f` + 54px 白标题样式；脱离模板会致各篇封面深浅、字号不一致（已发生过 ROTEM 篇自创 `.card` 浅底 38px 致"开头变淡"的漂移）。
  ```bash
  python3 scripts/render_image.py cover_template.html cover.jpg --width 1280 --dsf 2 --mode viewport --height 545
  ```
  墨绿深底、金边、标题 + 期刊 / 日期。改尺寸务必保持 **2.35:1**（宽度 ÷ 高度 = 2.35），例如 900×383。

### 第 6 步：交付

- `present_files` 预览：article.html、article_long.jpg、cover.jpg、summary.txt。

## 产物清单

| 文件 | 用途 |
|------|------|
| article.html | 单文件网页版，可本地预览 / 存档 |
| article_long.jpg | 高清单张长图，正文粘贴公众号 |
| cover.jpg | 封面图，公众号首图 |
| summary.txt | <120 字摘要，公众号摘要栏 |

## 渲染铁律（踩坑沉淀，必读）

1. `--force-device-scale-factor=2` 放 `launch(args=[...])` 无效，Playwright 用 context 默认 1 覆盖。必须 `new_page(device_scale_factor=2)`。否则中文小字每笔画不足 1px，明显糊。
2. 不要 `screenshot(type="jpeg")`：Playwright 无法控色度采样，默认 4:2:0 糊掉笔画与细线。先 PNG，再 Pillow 转 JPEG 且 `subsampling=0`（4:4:4）、`quality=94`。
3. 超长图分段：常规文章（CSS 高度 ≤ 8000 @2×）优先用 Playwright `full_page=True` 一次截全页，最简单可靠。仅当位图高度超过 Chrome 单帧上限 ~16000px 时才 fallback 为按 `clip` 分段拼接；此时必须确保 viewport height ≥ chunk 高度，否则 clip 会被截断到视口大小。
4. 含 `@media print` 时先 `re.sub(r"@media print\s*\{.*?\n\}","",html,flags=re.S)` 中和到临时文件，否则打印样式覆盖屏幕主题。
5. 交付前自检：像素宽应 = `width × dsf`。
6. 依赖：系统 `python3` 需 `playwright` + `Pillow`；缺则 `python3 -m pip install playwright Pillow` 并 `playwright install chromium`。
7. **微信去边铁律（2026-08-16 固化）：** `template.html` 默认 `body` 白底 + `.page` 占满宽度 + 各内容块自带左右 20px 内边距，长图渲染后无两侧余白。禁止把 `.page` 改回 `max-width:680px` 居中或给 `body` 加灰底，否则公众号长图会重现灰边；如确需本地预览灰底，发布前务必改回 `background:#ffffff`。

## 参考

- `template.html`（文章模板，含 figure / table / references 区块）
- `cover_template.html`（封面模板）
- `scripts/render_image.py`（HTML → 高清 JPEG，长图 / 封面通用）
- `medical-literature-pdf-summary/scripts/extract_pdf.py`（PDF 图片 / 表格提取）
- base64 内联片段（独立分享 HTML 时用）：
  ```python
  import base64
  def inline(src):
      b = open(src, "rb").read(); ext = src.split(".")[-1]
      return f'data:image/{ext};base64,' + base64.b64encode(b).decode()
  ```
