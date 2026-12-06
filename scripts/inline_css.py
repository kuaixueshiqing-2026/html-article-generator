#!/usr/bin/env python3
"""article.html -> 微信「一键复制」版：计算样式内联 + 图片 base64 内嵌。

用途：微信公众号编辑器会丢弃 <style> 与 class，只保留元素上的行内样式。
本脚本用无头 Chrome 逐个元素读取 getComputedStyle，转成行内 style 属性，
再把 5 张配图换成 data URI，产出可直接 Ctrl+A/Ctrl+C 粘贴的正文片段。
"""
import base64
import json
import re
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

SRC = Path(sys.argv[1] if len(sys.argv) > 1 else "article.html").resolve()
OUT = Path(sys.argv[2] if len(sys.argv) > 2 else "wechat_body.html").resolve()

JS = r"""
() => {
  const SKIP = new Set(['width','height','max-width','min-width','max-height','min-height',
    'position','top','left','right','bottom','inset','transform','transition','opacity',
    'z-index','cursor','content','box-shadow','overflow-x','overflow-y','flex','flex-grow',
    'flex-shrink','flex-basis','order','align-self','justify-self','grid-template-columns',
    'grid-template-rows','animation','filter','object-fit','aspect-ratio']);
  const PROPS = ['color','background-color','background-image','font-family','font-size',
    'font-weight','font-style','line-height','letter-spacing','text-align','text-indent',
    'text-decoration-line','vertical-align','display','float','clear','box-sizing',
    'border-radius','border-collapse','list-style-type','white-space','word-break',
    'margin-top','margin-right','margin-bottom','margin-left',
    'padding-top','padding-right','padding-bottom','padding-left'];

  const root = document.querySelector('.page');
  const nodes = [root, ...root.querySelectorAll('*')];

  for (const el of nodes) {
    const inline = new Set();
    (el.getAttribute('style') || '').split(';').forEach(d => {
      const p = d.split(':')[0].trim().toLowerCase();
      if (p) inline.add(p);
    });
    const cs = getComputedStyle(el);
    // auto 居中（margin:0 auto）在 getComputedStyle 里会返回固定 px（900px 视口下常为 278px）。
    // 这个 px 一旦内联，粘到 375px 的微信正文会把元素挤成 40px 竖条、文字逐字换行。
    // 判据：左右 margin 相等且「父宽 - 2*margin ≈ 自身宽」＝典型 auto 居中，跳过不内联。
    const pw = el.parentElement ? el.parentElement.getBoundingClientRect().width : 0;
    const ew = el.getBoundingClientRect().width;
    const ml = parseFloat(cs.marginLeft);
    const mr = parseFloat(cs.marginRight);
    const autoCentered = ml > 0 && ml === mr && Math.abs(pw - 2 * ml - ew) < 3;
    const out = [];
    for (const p of PROPS) {
      if (SKIP.has(p) || inline.has(p)) continue;
      if (autoCentered && (p === 'margin-left' || p === 'margin-right')) continue;
      let v = cs.getPropertyValue(p);
      if (!v) continue;
      v = v.trim();
      if (!v || v === 'normal' || v === 'auto' || v === 'none' || v === 'baseline') continue;
      if (p === 'display' && v === 'inline') continue;
      out.push(p + ':' + v);
    }
    // 边框四边（计算值展开为 w/s/c）
    for (const side of ['top', 'right', 'bottom', 'left']) {
      const key = 'border-' + side;
      if (inline.has(key) || inline.has('border')) continue;
      const w = cs.getPropertyValue(key + '-width').trim();
      const s = cs.getPropertyValue(key + '-style').trim();
      const c = cs.getPropertyValue(key + '-color').trim();
      if (!w || !s || s === 'none' || w === '0px') continue;
      out.push(key + ':' + w + ' ' + s + ' ' + c);
    }
    const prev = el.getAttribute('style') || '';
    el.setAttribute('style', (out.join(';') + ';' + prev).replace(/^;/, ''));
  }
  return root.outerHTML;
}
"""


def main():
    html = SRC.read_text(encoding="utf-8")
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=CHROME, args=["--no-sandbox", "--disable-gpu"])
        page = b.new_page(viewport={"width": 900, "height": 1000})
        page.goto("file://" + str(SRC), wait_until="load")
        page.wait_for_timeout(1200)
        outer = page.evaluate(JS)
        b.close()

    # 图片 -> base64
    base = SRC.parent

    def to_data(m):
        src = m.group(1)
        if src.startswith('data:'):
            return m.group(0)
        f = base / src
        if not f.exists():
            print("MISS", src)
            return m.group(0)
        ext = f.suffix.lstrip(".").lower().replace("jpg", "jpeg")
        b64 = base64.b64encode(f.read_bytes()).decode()
        return f'src="data:image/{ext};base64,{b64}"'

    outer, n = re.subn(r'src="([^"]+)"', to_data, outer)
    print("images inlined:", n)

    outer = outer.replace(' class="page"', '')
    OUT.write_text(outer, encoding="utf-8")
    print("wrote", OUT, len(outer), "chars")


if __name__ == "__main__":
    main()
