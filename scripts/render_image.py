#!/usr/bin/env python3
"""HTML -> 高清 JPEG（长图分段拼接 / 封面 viewport 模式）。

固化铁律：
- device_scale_factor 必须写在 new_page 上（写 launch args 无效）。
- 先 PNG 截图，再 Pillow 转 JPEG，subsampling=0（4:4:4）、quality=94。
- 长图超过渲染位图上限时按 clip 分段拼接。
"""
import sys, re, argparse, tempfile, os
from pathlib import Path
from urllib.parse import quote
from PIL import Image
from playwright.sync_api import sync_playwright

CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"


def neutralize_print(html: str) -> str:
    return re.sub(r"@media print\s*\{.*?\n\}", "", html, flags=re.S)


def inject_base(html: str, base_dir: Path) -> str:
    """铁律：脚本把 HTML 复制到 /tmp 临时文件后渲染，相对路径的 <img src>
    会相对 /tmp 解析 → 图片 404。必须在 <head> 注入 <base href> 指回原目录。"""
    if re.search(r"<base\s", html, flags=re.I):
        return html
    href = "file://" + quote(str(base_dir)) + "/"
    tag = f'<base href="{href}">'
    m = re.search(r"<head[^>]*>", html, flags=re.I)
    if m:
        return html[:m.end()] + "\n" + tag + html[m.end():]
    return tag + html


def wait_images(page, timeout_ms=60000):
    """等待所有图片解码完成（必须 naturalWidth>0），并报告加载失败的图片。

    2026-09-11 修正：原实现只判 i.complete，且异常被吞掉。若测高时图片尚未布局完成，
    document.body.scrollHeight 会偏小，后续 clip 分段就会丢内容（实测 9821px 的文章被
    测成 7200px，正文后半段整体丢失）。
    """
    try:
        page.wait_for_function(
            "() => Array.from(document.images).every(i => i.complete && i.naturalWidth > 0)",
            timeout=timeout_ms,
        )
    except Exception:
        pass
    bad = page.evaluate(
        "() => Array.from(document.images)"
        ".filter(i => !i.complete || i.naturalWidth === 0)"
        ".map(i => i.getAttribute('src'))"
    )
    if bad:
        print(f"[WARN] 图片未加载（fallback 占位）: {bad}", file=sys.stderr)
    return bad


def render(html_path, out_path, width, dsf, mode, height=None):
    html = open(html_path, encoding="utf-8").read()
    html = neutralize_print(html)
    html = inject_base(html, Path(html_path).resolve().parent)
    tmp = tempfile.NamedTemporaryFile("w", suffix=".html", delete=False, encoding="utf-8")
    tmp.write(html)
    tmp.close()

    chunks = []
    with sync_playwright() as p:
        # 2026-09-15：本机系统 Chrome 的 headless 启动即崩（crashpad value out of range → SIGTERM），
        # 任何 --no-sandbox/--disable-crashpad 组合都无效。故先试系统 Chrome，失败即回落到
        # playwright 自带 chromium（~/Library/Caches/ms-playwright/chromium-1234，已装）。
        try:
            b = p.chromium.launch(executable_path=CHROME, args=["--no-sandbox", "--disable-gpu"])
        except Exception as e:
            print(f"[WARN] 系统 Chrome 启动失败（{e.__class__.__name__}），回落到 playwright 自带 chromium",
                  file=sys.stderr)
            b = p.chromium.launch()
        if mode == "viewport":
            h = height or 720
            page = b.new_page(viewport={"width": width, "height": h}, device_scale_factor=dsf)
            page.goto("file://" + tmp.name, wait_until="load")
            wait_images(page)
            page.wait_for_timeout(1500)
            page.screenshot(path=f"/tmp/shot_{len(chunks)}.png", type="png")
            chunks.append(f"/tmp/shot_{len(chunks)}.png")
        else:
            page = b.new_page(viewport={"width": width, "height": 800}, device_scale_factor=dsf)
            page.goto("file://" + tmp.name, wait_until="load")
            wait_images(page)
            page.evaluate("window.scrollTo(0,document.body.scrollHeight)")
            page.wait_for_timeout(800)
            page.evaluate("window.scrollTo(0,0)")
            page.wait_for_timeout(1500)
            total = page.evaluate("document.documentElement.scrollHeight")
            MAX_BITMAP = 32000  # Chrome captureBeyondViewport 实测可稳定输出 ~20000px
            max_css = MAX_BITMAP // dsf
            if total <= max_css:
                # 常规文章：一次 full_page 截全页（Playwright 自动处理滚动）
                page.screenshot(path="/tmp/shot_0.png", type="png", full_page=True)
                chunks.append("/tmp/shot_0.png")
            else:
                # 超长文章：full_page=True + clip 分段。
                # 2026-09-11 修正：clip 必须与 full_page=True 同用，Playwright 才会向视口外
                # 捕获；只 scrollTo + clip 会被视口高度截断（实测第二段只剩 200px）。
                chunk = min(7000, max_css)
                y = 0
                while y < total:
                    h = min(chunk, total - y)
                    page.screenshot(
                        path=f"/tmp/shot_{len(chunks)}.png", type="png",
                        full_page=True,
                        clip={"x": 0, "y": y, "width": width, "height": h},
                    )
                    chunks.append(f"/tmp/shot_{len(chunks)}.png")
                    y += h
                print(f"[info] chunks={len(chunks)}")
        b.close()

    imgs = [Image.open(c).convert("RGB") for c in chunks]
    if len(imgs) == 1:
        canvas = imgs[0]
    else:
        W = max(im.width for im in imgs)
        H = sum(im.height for im in imgs)
        canvas = Image.new("RGB", (W, H))
        yy = 0
        for im in imgs:
            canvas.paste(im, (0, yy))
            yy += im.height
    if mode == "full":
        expect_h = total * dsf
        if abs(canvas.height - expect_h) > 4:
            print(
                f"[ERROR] 长图高度不符：got {canvas.height}, expect {expect_h}"
                f"（CSS 高 {total} × dsf {dsf}）——很可能发生分段丢内容，请检查 clip/full_page 组合",
                file=sys.stderr,
            )
            sys.exit(2)
    canvas.save(out_path, "JPEG", quality=94, subsampling=0, optimize=True, progressive=True, dpi=(144, 144))
    print(f"saved {out_path} size={canvas.size}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("html")
    ap.add_argument("out")
    ap.add_argument("--width", type=int, default=900)
    ap.add_argument("--dsf", type=int, default=2)
    ap.add_argument("--mode", choices=["full", "viewport"], default="full")
    ap.add_argument("--height", type=int, default=720)
    a = ap.parse_args()
    render(a.html, a.out, a.width, a.dsf, a.mode, a.height)
