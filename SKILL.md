---
name: html-article-generator
description: |
  医学文献（中/英文 PDF 或文本）→ 微信公众号文章 全流程 skill。
  覆盖：文献精读总结、保留关键图片与表格、麻醉医生视角 Take-Home Message、
  参考文献、隐私脱敏、墨绿/黑/金主题单页 HTML、高清单张 JPEG 长图、
  <120 字摘要、封面图，以及标题下方固定插入品牌片头 GIF。
  当用户发来医学文献并要求"总结 / 精读 / 做公众号推文 / 出长图 / 保留图片表格 / 配封面"时调用。
---

# 医学文献 → 公众号文章（墨绿 / 黑 / 金）

## 触发场景

- 用户发来医学文献 PDF（英文居多）或中文文献 / 文字，要求"总结""精读""整理"。
- 要求"做成公众号推文""发文章""出长图""生成 HTML"。
- 要求"麻醉视角 take-home""保留图片表格""脱敏""配封面"。

## 固定视觉规范（徐医生习惯，勿擅自改色）

- 主题：深墨绿 `#1F6B43` / 墨绿深 `#11382A` + 黑 `#1a1a1a` + 金 `#C9A227`，白底 `#ffffff`，分隔线 `#e5e7eb`。
- 字体：`"PingFang SC","Hiragino Sans GB","Microsoft YaHei",-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif`；行高 1.75；正文 15.5px、标题 26px、小节标题 19px。
- 容器（微信优化版）：`.page{max-width:100%;margin:0 auto;background:#fff;padding:0 0 48px}`。各内容块（meta / title / subtitle / abstract / section-title / p / figure / ol.steps / table / takehome / references / tags）自带左右 20px 内边距；body 白底 `#ffffff`。渲染长图时内容占满图片宽度、边缘与微信公众号文章背景同色，**默认即无两侧灰边 / 余白**。如需本地预览区分灰底，可临时给 body 加 `background:#f4f5f7` 覆盖（发布前改回白底）。
- 结构顺序固定：masthead（`<section>` 整条深绿横幅；品牌名左侧金竖条用 `border-left`、透明底 + 白字；日期胶囊 inline-block，3px 金色分隔线）→ meta（期刊·年份·DOI，`display:block` + `span inline-block` 横排）→ section.title 标题 + subtitle → 摘要框 → section.section-title 小节（含 figure 图片块、table、ol.steps 真实 `.num` 圆点）→ Take-Home Message 深色卡（金标签**居中**、要点**左对齐**）→ 参考文献 → 标签云（**整体居中、分散排开**的胶囊标签）。无页脚。HTML 结构细节见下方「微信粘贴铁律」第 6/7 条。
- 单文件、内联 `<style>`、无外链 / 无 JS 依赖，可直接发微信 / 存本地预览。
- **片头 GIF（强制，2026-12-05 起）**：每篇文章的 title + subtitle 正下方、正文（abstract / h2 / p）之前，必须插入 `intro_v3_640.gif`。`template.html` 已内置该 `<figure class="intro">`，**不要删除、不要换位置**。详见下方「片头 GIF（强制）」。

### 备选配色：浅绿主题（2026-09-15 新增，徐医生指定）

当用户要求"主题色由深绿改为浅绿"时，整套替换为以下变量，**其余版式规则不变**：

```css
--paper:#FCFCFA;  --ink:#2A2A28;  --ink-2:#4A4A46;  --ink-3:#7A7A74;
--green:#8ACFAD;      /* 主色：浅绿 */
--green-mid:#63B492;  /* 描边 / 次级强调 */
--green-deep:#39805F; /* 文字用绿（保证对比度） */
--sage:#BFE3D2;       /* 鼠尾草绿：编号圆底 / 标签底 / 徽章底 */
--green-pale:#E7F4EE; --green-wash:#F4FAF7; --line:#D8EBE2;
--card:#FFFFFF;
```

**关键可读性规则（务必遵守）**：浅绿 `#8ACFAD` 上放白字对比度仅约 2.1:1，不可用。凡是"圆底 + 数字/文字"的元素（编号圆、Take-home 序号、日期徽章），一律改为**浅绿底 `--sage` + 深绿字 `--green-deep` + `--green-mid` 描边**，既保住浅绿的观感，又拿到足够对比度。同理，正文引用色块改用 `--green-wash` 底 + `--green-deep` 字。

配色分内容层级时：重点条目（如当期最高价值政策）编号圆可用 `--green` 底 + `#1F5C43` 字与普通条目区分。

### 长图 / 封面的截图要点（2026-09-15 实测，避免两侧灰边）

用 Playwright 驱动本机 Chrome 截图（无需下载 chromium：`chromium.launch(channel="chrome")`）：

1. **长图必须先注入覆盖样式再截元素**。模板的 `.sheet{max-width:820px}` 在大 viewport 下居中，直接整页截图会得到两侧大片灰底 —— 用户的雷区。做法：
   ```python
   pg.add_style_tag(content="body{background:#FCFCFA!important;padding:0!important;}"
                            ".sheet{max-width:1800px!important;box-shadow:none!important;"
                            "border-radius:0!important;}")
   pg.wait_for_timeout(900)                       # 等重排完成
   pg.query_selector(".sheet").screenshot(path=...)  # 截元素，不截整页
   ```
   同时在覆盖样式里把正文字号整体放大（正文 15.5→25px、h1 26→60px 等），长图在小屏上才清晰。
2. **scale 自适应，避开 Chrome 截图上限（约 16384px）**：先以 `device_scale_factor=1` 量 `.sheet` 高度，再 `scale = 2 if h*2<=16000 else (1.5 if h*1.5<=16000 else 1)`，然后以该 scale 重开页面截图。
3. **输出统一过 PIL**（`quality=92, dpi=(300,300), subsampling=0, progressive=True`）。浏览器直接写 `.jpg` 不会带 dpi 标记，且 quality 不可控。先 2x 渲染再 LANCZOS 缩回目标宽度，等效超采样，比 1x 直出锐利得多。
4. **封面用独立 `cover.html`**：`html,body{width:1280px;height:545px;overflow:hidden}` + `device_scale_factor=2` → 2560×1090（2.35:1）。不要设更大的 viewport 高度再裁切，否则会把超出部分一起截进去。封面右下角放一句"一句话结论"，与波形/装饰元素错开（装饰层 `bottom:-16px; opacity:.72` 即可避免打架）。

可直接复用的脚本：本工作流产出的 `2026-09-15-麻醉线-公众号套件/shoot.py`（浅绿主题，含封面 + 长图两段）。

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

**矢量图表页（研报 / 年鉴 / 白皮书）的高保真取图（2026-09-12 实测，UBS Yearbook 2026）：**
PDF 里的图常是矢量绘制，`page.get_images()` 只返回 3 张装饰位图，真正的 10 张图表一张都抽不到。此时不要抽图，改为**按页裁剪渲染**：
```python
# 1) 定位该页独立成行的 "Figure N" 标签行，作为裁剪上边界
for b in pg.get_text("dict")["blocks"]:
    if b["type"]: continue
    for l in b["lines"]:
        t = "".join(s["text"] for s in l["spans"]).strip()
        if t == "Figure 12": top = l["bbox"][1] - 8
# 2) 定位以 "Source" / "Note: Source" 开头的块，取其 y1 作为下边界
# 3) clip 后 3 倍渲染（3x 足够，页面宽度 595pt → 1572px）
pix = pg.get_pixmap(matrix=fitz.Matrix(3, 3), clip=fitz.Rect(38, top, 562, bot), alpha=False)
```
要点：`top` 必须锚定**独立成行**的标签（正文里出现 "Figure 62 shows that…" 是段落文本，用 `== ` 全等匹配排除）；不要用 drawings bbox 顶边当上边界，否则会切进上一段正文，留下半行字的残影。整页含正文的截图会重复翻译内容，只在图完全无法定位时兜底。

**本流水线自制 PDF（含示意图 + 真实影像）的取图规律（2026-09-15 实测，21 页 IPF 肺移植综述）：**
- `page.get_images()` 会**在每一页都返回同一组 xref**（模板把全部图片挂在每页资源里）。先按 xref 去重，再用 `page.get_image_rects(xref)` 找出它**真正出现在哪一页、什么位置**——返回空 list 的页面就是没用到。
- 双图并列的图（如 HRCT 两个层面、冠脉 CTA 容积重建+钙化评分）在正文里是左右两张独立位图 → 用 PIL 按**等高**横向拼接（白底 + 26px 间隙）再做一次 LANCZOS 上采样。
- 自己画的示意图（ECMO 插管、右心恶性循环）是**矢量绘制**，抽图抽不到 → 按页裁剪渲染：`get_drawings()` 里找那个覆盖整幅图的**浅底大 rect**（宽 >200、高 >80），取其 bbox 直接 `clip` + `Matrix(4,4)` 渲染，比按 "Figure N / 图 N" 文字锚定更稳，且不会切进正文。
- 全文移植模式（用户要求"保留原来的所有内容"）不做压缩改写，逐节搬全文；此时**校验覆盖度**用 15 字滑窗比对（剔除 HTML 标签后），逐行检查命中率，剩余"未命中行"应全部落在示意图内部的文字上。

**非医学题材的迁移（研报 / 年鉴 / 上市公司年报）：** 版式与配色全部沿用，只改三处映射——`meta` 放发布机构·版本·数据区间·ISBN；`Take-Home Message` 换成读者视角（投资者 / 研究者 / 执业者）；正文每条结论后加一个 `.critique` 批判性审视块（浅金底 `#fdfaf0` + 4px 金左边框），把原文未言明的前提、偏差与反例写出来。这条对财经题材尤其必要，因为研报的结论普遍带幸存者偏差与起点选择。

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

- **先放片头 GIF（第一步就做，别漏）**：把 `assets/intro_v3_640.gif` 复制到 article.html 同目录，保持文件名不变；`template.html` 里已内置 `<figure class="intro"><img src="intro_v3_640.gif" ...></figure>`，位于 title + subtitle 之后、abstract 之前，**保持原样**。
- **块级标签铁律（2026-12-06 固化）**：微信对 `<div>`、`<h1>/<h2>` 的行内样式保留不稳定（div 被 block 化、标题被映射成编辑器样式并产生左缩进）。模板已全部改为 `<section>` 承载：标题 `.title`、副标题 `.subtitle`、小节标题 `.section-title`、meta 项 `.meta-item`、摘要 `.abstract`、批判块 `.critique`、Take-home 卡。**禁止把关键样式挂在 div/h1/h2 上。**
- **meta 单行铁律**：期刊、年份、DOI 三项必须放在同一个 `.meta-row` 中，字号 12px、右间距 8px；在 677px 正文宽度下三项横排。不得拆成两行。
- **摘要纯色铁律**：`.abstract` 必须是 `background:#F4FAF7;background-image:none`，禁止渐变。微信吞 `background-image` 后渐变框会变透明。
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
  - **格式铁律：`标题：摘要`**。文件首行必须是文章标题，紧跟中文冒号，再接 ≤120 字摘要正文。例：`妊娠合并肺动脉高压围术期多学科管理专家共识：中国心胸血管麻醉学会等4学会联合发布……为极高危孕产妇围术期提供可落地路径。`
- 封面：**微信公众号首图标准比例 2.35:1**（如 1280×545 / 900×383）。必须用此比例，否则首图会被裁切。
  - **派生铁律：封面 HTML 必须复制 `cover_template.html` 后仅替换文字，禁止另写 `.card` / `.poster` 等自定义类名与配色。** 模板已固化深底 `#11382A→#0c2a1f` + 54px 白标题样式；脱离模板会致各篇封面深浅、字号不一致（已发生过 ROTEM 篇自创 `.card` 浅底 38px 致"开头变淡"的漂移）。
  ```bash
  python3 scripts/render_image.py cover_template.html cover.jpg --width 1280 --dsf 2 --mode viewport --height 545
  ```
  墨绿深底、金边、标题 + 期刊 / 日期。改尺寸务必保持 **2.35:1**（宽度 ÷ 高度 = 2.35），例如 900×383。

### 第 5.5 步（强制）：生成微信「一键复制」版

**2026-12-06 血泪修正：唯一正确路线是 gzh-section-copy，禁止用 gzh-design 的 `wrap_preview.py`。**

原因：`wrap_preview.py` 的复制按钮走 `execCommand('copy')`，复制的是浏览器**渲染结果**，会把空白段落、baked 计算样式一起写入剪贴板；实测表现为 meta 与标题之间出现巨大空白。正确做法是用 `navigator.clipboard.write()` 直接写**原始 HTML**。

```bash
# 1) 计算样式内联 + 图片转 base64（无头 Chrome 逐个元素读 getComputedStyle）
python3 scripts/inline_css.py article.html wechat_body.html
#    产出：纯片段（无 <style>/<script>），配图已内嵌 data URI

# 2) 必跑：微信粘贴修补（见下方「微信粘贴铁律」）
python3 scripts/fix_wechat.py wechat_body.html

# 3) 生成复制页：用 gzh-section-copy，--no-stage1 保留已内联的 base64 图片
python3 ~/.workbuddy/skills/gzh-section-copy/scripts/gzh_section_copy.py \
        wechat_body.html -o 公众号预览_一键复制.html \
        --title "文章标题" --width 677 --no-stage1

# 4) 必跑：剪贴板校验
NODE_PATH=~/.workbuddy/binaries/node/workspace/node_modules \
  python3 ~/.workbuddy/skills/gzh-section-copy/scripts/verify_paste.py 公众号预览_一键复制.html
```

**四命令缺一不可**。`verify_paste.py` 必须通过：无 `div/h1-h6/figure/ul/ol/li`、剪贴板含 `text/html`。

交付话术：**先清空公众号编辑器旧内容 → 打开 `公众号预览_一键复制.html` → 点「复制到公众号」→ 微信编辑器 ⌘/Ctrl+V 粘贴**。

**发布前 677px 剪贴板模拟自检（2026-12-06 固化）**：点击复制按钮后用 `navigator.clipboard.read()` 取 `text/html`，塞进一个只有 `body{margin:0;background:#fff}` 的最小 HTML，在 677×420 视口截图；确认 meta 三项同一行、标题紧贴 meta、摘要为纯色底。此步能提前捕获「渲染结果被复制」类问题。

## 片头 GIF（强制，2026-12-05 徐医生指定）

每篇文章标题正下方固定插入品牌片头动图。**这是默认行为，用户没特别说明时不需要询问。**

### 规格

| 项 | 值 |
|---|---|
| 文件 | `assets/intro_v3_640.gif`（skill 自带，勿重命名） |
| 尺寸 | 640×360，15 fps，48 帧，3.2 s 无限循环 |
| 体积 | 2.0 MB（base64 内联后约 2.7 MB） |
| 内容 | 黑底监护仪风格，「麻练为裳」标题随 ECG 的 R 波峰搏动 |
| 备用 | 弱网 / 被平台压成静态时改用 `intro_v3_480.gif`（480×270，1.1 MB） |

生成源与参数说明见 `/Users/xuguang/WorkBuddy/2026-12-05-15-20-18/gzh-intro/make_intro_v3.py`。

### 位置（唯一，不可改）

```
masthead → meta → section.title → subtitle → 【片头 GIF】 → abstract → section.section-title 正文 …
```

`template.html` 已内置，样式为 `.intro{margin:6px 20px 22px}` + `img{width:100%;border-radius:8px}`——满宽、无边框、无 figcaption（片头不是插图，不加图注）。

### 落地步骤

```bash
SKILL=~/.workbuddy/skills/html-article-generator
cp "$SKILL/assets/intro_v3_640.gif" ./            # 1) 复制到 article.html 同目录
# 2) 按 template.html 生成 article.html，片头 <figure class="intro"> 原样保留
python3 "$SKILL/scripts/inline_css.py" article.html wechat_body.html
python3 "$SKILL/scripts/fix_wechat.py" wechat_body.html
```

`inline_css.py` 会把 GIF 一并转成 data URI（打印 `images inlined: N`），无需额外处理。

### 三条注意事项

1. **长图里 GIF 只显示首帧**。v3 无入场动画，首帧即完整标题，静态长图观感正常，无需特殊处理。
2. **微信粘贴后必须确认仍是动图**。若被平台压成静态图：删掉正文里的 base64 图，改用素材库上传 `intro_v3_640.gif` 后在编辑器里手动插入到同一位置。
3. **不要给片头加 `class="figure"`**——那会带上浅绿底 + 边框 + 圆角容器，破坏满宽黑底的观感。

### 模板里的行内样式不能删（2026-12-05 实测踩坑）

`template.html` 中片头写的是**行内** `style="margin:6px 20px 22px"` 与 `style="width:100%;height:auto;display:block;border-radius:8px"`，不是只靠 `<style>` 里的 `.intro`。原因：

- `inline_css.py` 的 `SKIP` 集合含 `width` / `height`，计算样式里的 `width:100%` **不会**被内联 → 微信里 GIF 按原图 640px 宽显示，375px 手机上横向溢出。
- 脚本的 auto 居中判据「左右 margin 相等且 `父宽 − 2×margin ≈ 自身宽`」会把 `margin:6px 20px 22px` 的满宽元素**误判成 auto 居中**而丢掉 `margin-left/right` → GIF 贴到正文边缘，比正文文字宽 40px。
- 脚本对**元素上已有的行内属性一律不覆盖**，且把原行内 style 追加在计算样式之后（后者优先），所以预写行内简写 `margin` 即可两头兼顾。

**同一坑对 `.figure`（`margin:18px 20px`）同样成立**——插图块若在微信里贴边，就是这个原因；修法相同（给 `<figure>` 补行内 margin）。

实测（375px 视口）：`figure.left=28 / width=319 / img.width=319`，与正文段落文字左边缘（28px）对齐，右边距同为 28px。

### 自检

- [ ] `article.html` 同目录存在 `intro_v3_640.gif`
- [ ] 片头 `<figure class="intro">` 在 `</section>`（subtitle）之后、`<section class="abstract">` 之前
- [ ] `inline_css.py` 输出里能搜到 `data:image/gif;base64,`
- [ ] 一键复制页粘贴到微信后，片头是**会动的**

## 产物清单

| 文件 | 用途 |
|------|------|
| article.html | 单文件网页版，可本地预览 / 存档 / 渲染长图 |
| wechat_body.html | **微信一键复制正文**（行内样式 + base64 图片，纯片段） |
| 公众号预览_一键复制.html | 带「复制到公众号」按钮的预览页（用户实际使用的入口） |
| article_long.jpg | 高清单张长图（存档 / 兜底；超长文需压到 <10 MB） |
| cover.jpg | 封面图，公众号首图 |
| summary.txt | <120 字摘要，公众号摘要栏 |

## 渲染铁律（踩坑沉淀，必读）

1. `--force-device-scale-factor=2` 放 `launch(args=[...])` 无效，Playwright 用 context 默认 1 覆盖。必须 `new_page(device_scale_factor=2)`。否则中文小字每笔画不足 1px，明显糊。
2. 不要 `screenshot(type="jpeg")`：Playwright 无法控色度采样，默认 4:2:0 糊掉笔画与细线。先 PNG，再 Pillow 转 JPEG 且 `subsampling=0`（4:4:4）、`quality=94`。
3. 超长图分段：CSS 高度 × dsf ≤ 32000 时优先 `full_page=True` 一次截全（最简单可靠）。超过时才分段，且**必须 `full_page=True` 与 `clip` 同用**——Playwright 只在 full_page 模式下向视口外捕获；只 `scrollTo` + `clip` 会被视口高度截断（2026-09-11 实测：9821px 文章第二段只剩 200px，正文后半整体丢失）。脚本已内置「最终高度 = CSS 高 × dsf」断言，不符即 exit 2。
4. 含 `@media print` 时先 `re.sub(r"@media print\s*\{.*?\n\}","",html,flags=re.S)` 中和到临时文件，否则打印样式覆盖屏幕主题。
5. 交付前自检：像素宽应 = `width × dsf`。
6. 依赖：系统 `python3` 需 `playwright` + `Pillow`；缺则 `python3 -m pip install playwright Pillow` 并 `playwright install chromium`。
7. **微信去边铁律（2026-08-16 固化）：** `template.html` 默认 `body` 白底 + `.page` 占满宽度 + 各内容块自带左右 20px 内边距，长图渲染后无两侧余白。禁止把 `.page` 改回 `max-width:680px` 居中或给 `body` 加灰底，否则公众号长图会重现灰边；如确需本地预览灰底，发布前务必改回 `background:#ffffff`。
8. **深色卡内加粗隐形陷阱（2026-09-09 修复）：** 全局 `p b{color:var(--green-dark)}` 会穿透 `.takehome`（元素选择器优先级高于父级 color 继承），使深墨绿卡内加粗文字与背景同色而"隐形"。template.html 已内置 `.takehome p b{color:var(--gold);}`，自写样式时凡深色底容器内的 `<b>` 必须显式改色（金/浅绿）。

9. **深色卡标签竖排成窄柱（2026-11-12 实测，EJA 老年围术期篇）：** `.takehome .label` 若写成 `margin:0 auto;width:max-content`，`inline_css.py` 的 `SKIP` 跳过 `width`，但 `margin-left/right` 的 **auto 计算值**会被内联成 900px 视口下的 `278.094px`；粘到 375px 微信正文后元素被压成约 40px 宽，"TAKE-HOME MESSAGE · 麻醉科视角"逐字竖排。
   - **修法（双保险，已固化到 `template.html` 与 `scripts/inline_css.py`）**：① 标签改 `width:100%;margin:0 0 14px;text-align:center`（整行金框 + 文字居中），禁止用 `max-content` / auto 居中；② `inline_css.py` 自动识别 auto 居中（左右 margin 相等且 `父宽 − 2×margin ≈ 自身宽`），跳过 `margin-left/right` 不内联。
   - 自检：一键复制页用 `getBoundingClientRect()` 量标签宽度，应 ≈ 容器宽度；<100px 即竖排前兆。
10. **参考文献在 section 硬化后只剩编号（2026-11-12 实测）：** 走 `gzh-section-copy` 时 `<ol><li>纯文本</li></ol>` 会变成 `<section>1. </section>` —— 硬化脚本只 `append(li 的子元素)`，而纯文本存在 `li.text`，不会随子元素带过来，107 条参考文献全部丢失。
   - **修法**：`~/.workbuddy/skills/gzh-section-copy/scripts/gzh_section_copy.py` 的 `harden()` 中 ul/ol 两处改为 `sec.text = prefix + (li.text or "")`；`child.tail` 由 lxml 自动保留。已修复。
   - 自检：交付前在一键复制页搜索首条参考文献作者串（如 `Yang M`），搜不到即为此 bug。

## 微信粘贴铁律（2026-11-28 实测，2026-11-29 增补，必读）

`inline_css.py` 的产物在本地浏览器里完美，**直接粘进微信公众号编辑器会坏**。原因与固化对策（全部已写入 `scripts/fix_wechat.py`，必须执行）：

1. **渐变背景被吞**：微信保留 `background-color` 但丢弃 `background-image:linear-gradient(...)`。页眉 `.masthead`、Take-home `.takehome` 因此变白底，白字/浅字隐形。对策：改纯色 `background:#11382A`；Take-home 用 `<section>` 而非 `<div>`（微信对 section 的深色底更稳），文字显式 `color:#ffffff`。
2. **flex 子项被 block 化**：`.masthead`、`.tags`、`.meta` 的 `display:flex` 在微信里失效，子元素 computed `display:block`，日期胶囊与标签撑满整行、meta 三项竖排。对策：父级 `display:block`；子级显式 `display:inline-block`，日期给固定 `width:140px`，标签给 `width:auto` + `margin-right/bottom:8px`。
3. **编号圆变椭圆**：`inline_css.py` 的 `SKIP` 跳过 `width/height`，`.num` 的 `display:flex` 无尺寸被拉成横条。对策：显式 `display:inline-block;width:26px;height:26px;line-height:26px;text-align:center`。
4. **`<b>` / `<i>` 被当块级**：参考文献 `<li><b>Author</b>, et al...` 在微信里断成两行。对策：references 区块内去掉 `<b>/<i>` 标签，保留纯文本。
5. **覆盖必须写在 style 末尾**：前插的修复值会被 `inline_css.py` 后写的 `background-color:rgba(0,0,0,0)` / `display:flex` 覆盖（曾导致品牌文字再次消失）。`fix_wechat.py` 末尾统一 `append_style()` 追加到 style 尾部，不可改成前插。
6. **2026-11-29 实测：连 `div` 的纯色背景也会被吞**——页眉塌成白底，只剩 `.brand` / `.date` 两个深绿色块浮在白纸上（用户粘贴截图已确认）。对策（已固化进 `template.html` 与 `fix_wechat.py` 第 7 步）：页眉一律 `<section class="masthead">` + 纯色 `#11382A`；**`.brand` 必须 `background:transparent`**，仅用 `border-left:5px solid var(--gold)` 画金竖条——若 brand 自带深绿底，会变成横幅上的孤立方块。
   - **防呆**：`fix_wechat.py` 仅在开标签**原为 `<div class="masthead">`** 时才去做 div→section 的开闭标签替换；若源模板已是 `<section>`，跳过。否则会拿 meta 的 `</div>` 当页眉闭合，把整篇文章包进 meta（已踩过，DOM 全乱）。
7. **meta 竖排 / 两端拉开**（2026-11-30 二次实测）：`fix_wechat.py` 第 8 步把 `.meta` 强制 `display:block` 并把其下所有 `span` 从 block 改 `inline-block`，四项才会横排。若微信把 `inline_css.py` 写入的 `text-align:start` 当作两端对齐，同行两个 span 会被拉到行首/行尾（粘贴截图中期刊名与年份分列两端）；必须显式写 `text-align:left` 并给 span 加 `white-space:nowrap`。

**交付前自检**（在 677px 视口打开一键复制页，并在浏览器控制台模拟 `m.style.background='transparent'` 后再看）：
- [ ] 页眉是**整条深绿横幅**（不是白底上两个孤立的深绿色块）
- [ ] 品牌文字白字 + 左侧金竖条，无自带深绿方块；日期胶囊约 140px
- [ ] meta 三项同一行 `inline-block` 横排，期刊/年份/DOI 均可见，不折行
- [ ] 步骤编号为 26px 圆形，数字居中
- [ ] Take-home 深色底 + 白字，金色标签横排居中
- [ ] 参考文献作者与后文逗号同行，无单独断行
- [ ] 标签胶囊横向排列，非每个独占一行
- [ ] 标题正下方有片头 GIF（`<figure class="intro">`），且**粘贴后仍在动**
- [ ] 字面 `**` 数 = 0；首条参考文献作者串可搜到
- [ ] 复制页由 `gzh-section-copy` 生成，`verify_paste.py` 全通过；未使用 `wrap_preview.py`
- [ ] 677px 剪贴板模拟：meta 三项同一行，标题无额外左缩进，摘要为浅绿纯色底

## 参考

- `template.html`（文章模板，含 figure / table / references 区块，**已内置片头 GIF 占位**）
- `assets/intro_v3_640.gif`（品牌片头动图，每篇必插，见「片头 GIF（强制）」）
- `cover_template.html`（封面模板）
- `scripts/render_image.py`（HTML → 高清 JPEG，长图 / 封面通用）
- `scripts/fix_wechat.py`（微信粘贴修补，必跑；规则见「微信粘贴铁律」）
- `~/.workbuddy/skills/gzh-section-copy/scripts/gzh_section_copy.py`（生成一键复制页，唯一正确路线）
- `~/.workbuddy/skills/gzh-section-copy/scripts/verify_paste.py`（剪贴板校验，必跑）
- `medical-literature-pdf-summary/scripts/extract_pdf.py`（PDF 图片 / 表格提取）
- base64 内联片段（独立分享 HTML 时用）：
  ```python
  import base64
  def inline(src):
      b = open(src, "rb").read(); ext = src.split(".")[-1]
      return f'data:image/{ext};base64,' + base64.b64encode(b).decode()
  ```
- **内联后重渲染的坑（2026-09-13 实测）**：一旦把 `<img src="fig1.png">` 换成 data URI，后续再改图并想重新内联时，按 `src="fig(\d+)\.png"` 匹配会一条都匹配不到（图默默保持旧版）。必须**按 `alt` 属性定位**重映射：
  ```python
  import re, base64, pathlib
  MAP = {"图的alt文字A": "fig1.png", "图的alt文字B": "fig2.png"}
  def repl(m):
      pre, alt, post = m.group("pre"), m.group("alt"), m.group("post")
      f = pathlib.Path(MAP.get(alt, ""))
      if not f.exists(): print("MISS", alt); return m.group(0)
      b64 = base64.b64encode(f.read_bytes()).decode()
      return f'{pre}data:image/png;base64,{b64}{post}'
  html = pathlib.Path("article.html").read_text(encoding="utf-8")
  html, n = re.subn(r'(?P<pre><img src=")[^"]*(?P<post>" alt="(?P<alt>[^"]*)"[^>]*>)', repl, html)
  print("replaced:", n)   # 必须等于图片张数，否则有图没更新
  ```
  另一条更省事的做法：**每张图的文件名与它在正文中的出现顺序保持一致**（先出现的叫 fig1），就可以始终用同一个 MAP，不必两处对调。
