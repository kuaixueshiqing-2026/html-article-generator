#!/usr/bin/env python3
"""HTML -> 高清 JPEG（长图分段拼接 / 封面 viewport 模式）。

固化铁律：
- device_scale_factor 必须写在 new_page 上（写 launch args 无效）。
- 先 PNG 截图，再 Pillow 转 JPEG，subsampling=0（4:4:4）、quality=94。
- 长图超过渲染位图上限时按 clip 分段拼接。
"""
import sys, re, argparse, tempfile, os
from PIL import Image
from playwright.sync_api import sync_playwright

CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"


def neutralize_print(html: str) -> str:
    return re.sub(r"@media print\s*\{.*?\n\}", "", html, flags=re.S)


def render(html_path, out_path, width, dsf, mode, height=None):
    html = open(html_path, encoding="utf-8").read()
    html = neutralize_print(html)
    tmp = tempfile.NamedTemporaryFile("w", suffix=".html", delete=False, encoding="utf-8")
    tmp.write(html)
    tmp.close()

    chunks = []
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=CHROME, args=["--no-sandbox", "--disable-gpu"])
        if mode == "viewport":
            h = height or 720
            page = b.new_page(viewport={"width": width, "height": h}, device_scale_factor=dsf)
            page.goto("file://" + tmp.name)
            page.wait_for_timeout(1500)
            page.screenshot(path=f"/tmp/shot_{len(chunks)}.png", type="png")
            chunks.append(f"/tmp/shot_{len(chunks)}.png")
        else:
            page = b.new_page(viewport={"width": width, "height": 800}, device_scale_factor=dsf)
            page.goto("file://" + tmp.name)
            page.evaluate("window.scrollTo(0,document.body.scrollHeight)")
            page.wait_for_timeout(800)
            page.evaluate("window.scrollTo(0,0)")
            page.wait_for_timeout(1500)
            total = page.evaluate("document.body.scrollHeight")
            MAX_BITMAP = 16000  # Chrome 单帧位图上限 (px)
            max_css = MAX_BITMAP // dsf
            if total <= max_css:
                # 常规文章：一次 full_page 截全页（Playwright 自动处理滚动）
                page.screenshot(path="/tmp/shot_0.png", type="png", full_page=True)
                chunks.append("/tmp/shot_0.png")
            else:
                # 超长文章：分段拼接；viewport 高度 ≥ chunk 确保 clip 不被截断
                chunk = min(7000, max_css)
                page.set_viewport_size({"width": width, "height": chunk + 200})
                y = 0
                while y < total:
                    h = min(chunk, total - y)
                    page.evaluate(f"window.scrollTo(0,{y})")
                    page.wait_for_timeout(300)
                    page.screenshot(
                        path=f"/tmp/shot_{len(chunks)}.png", type="png",
                        clip={"x": 0, "y": y, "width": width, "height": h},
                    )
                    chunks.append(f"/tmp/shot_{len(chunks)}.png")
                    y += h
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
