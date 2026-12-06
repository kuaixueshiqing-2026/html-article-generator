#!/usr/bin/env python3
"""微信粘贴修补：inline_css.py 产物 -> 可直接粘进公众号编辑器的正文片段。

固化故障（2026-11-28 实测）：
- 微信吞 background-image（渐变），页眉/深色卡变白底，白字隐形 -> 改纯色 background。
- 微信把 flex 子项 block 化（日期、标签撑满整行） -> 父级 display:block，子级 inline-block + 固定宽。
- inline_css.py 的 SKIP 跳过 width/height，编号圆 display:flex 无尺寸 -> 绿色椭圆 -> 显式 26px 圆。
- 微信把 <b>/<i> 当块级，参考文献作者独占一行 -> 去标签改纯文本。
- 覆盖属性必须追加在 style 末尾；前插会被 inline_css 后写的 transparent/flex 覆盖。

用法：python3 fix_wechat.py wechat_body.html [output.html]
不给 output 则原地写回。
"""
import re
import sys
from pathlib import Path

SRC = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path("wechat_body.html").resolve()
DST = Path(sys.argv[2]).resolve() if len(sys.argv) > 2 else SRC
h = SRC.read_text(encoding="utf-8")

# 1) masthead：去掉渐变，改纯色底；brand/date 显式 inline-block + 固定宽度
h = re.sub(
    r'(<div class="masthead" style="[^"]*?)background-image:linear-gradient\([^;]*\);',
    r'\1background-color:#11382A;background:#11382A;', h)
h = re.sub(
    r'(<span class="brand" style="[^"]*?)color:rgb\(232, 239, 233\);',
    r'\1color:#ffffff;background-color:#11382A;display:inline-block;width:auto;margin-right:12px;', h)
h = re.sub(
    r'(<span class="bar" style="[^"]*?)background-color:rgba\(0, 0, 0, 0\);',
    r'\1background-color:#C9A227;display:inline-block;width:5px;height:18px;vertical-align:middle;margin-right:8px;', h)
h = re.sub(
    r'(<span class="date" style="[^"]*?)background-color:rgba\(0, 0, 0, 0\);',
    r'\1background-color:#11382A;display:inline-block;width:140px;text-align:center;', h)

# 2) 步骤编号圆：SKIP 掉 width/height 后 display:flex 无尺寸会被撑成椭圆
h = re.sub(
    r'(<span class="num" style="[^"]*?)display:flex;',
    r'\1display:inline-block;width:26px;height:26px;line-height:26px;text-align:center;vertical-align:middle;margin-right:8px;', h)

# 3) Take-home 深色卡：div -> section，纯色底；微信对 section 的 background 更稳
a = h.find('<div class="takehome"')
b = h.find('<div class="references"', a)
if a >= 0 and b > a:
    block = h[a:b].replace('<div class="takehome"', '<section class="takehome"', 1)
    m = re.match(r'(<section class="takehome" style=")[^"]*(")', block)
    if m:
        block = m.group(1) + ('background-color:#11382A;background:#11382A;color:#ffffff;'
                              'padding:18px 20px;border-radius:12px;margin:26px 0;'
                              'border-left:4px solid #C9A227;') + m.group(2) + block[m.end():]
    block = block.replace('color:rgb(232, 239, 233);', 'color:#ffffff;')
    block = re.sub(r'(<span class="label" style="[^"]*?)color:rgb\(201, 162, 39\);',
                   r'\1color:#C9A227;background-color:#11382A;display:block;width:100%;text-align:center;', block)
    block = re.sub(r'</p>\s*</div>\s*$', '</p></section>\n', block)
    h = h[:a] + block + h[b:]

# 4) 参考文献：<b>/<i> 在微信里被断行
a = h.find('<div class="references"')
b = h.find('<div class="tags"', a)
if a >= 0 and b > a:
    ref = h[a:b]
    ref = re.sub(r'<b style="[^"]*">(.*?)</b>', r'\1', ref, flags=re.S)
    ref = re.sub(r'<i style="[^"]*">(.*?)</i>', r'\1', ref, flags=re.S)
    h = h[:a] + ref + h[b:]

# 5) 标签云：flex 父级导致子项 computed display:block -> 每个胶囊撑满整行
h = re.sub(r'(<div class="tags" style="[^"]*?)display:flex;', r'\1display:block;', h)
h = re.sub(r'(<span class="tag" style="[^"]*?)display:block;',
           r'\1display:inline-block;width:auto;margin-right:8px;margin-bottom:8px;', h)

# 6) 兜底：关键覆盖追加到 style 末尾。后写属性覆盖前写属性；
#    brand 的 color/background/display 曾被 inline_css 后写的 transparent/flex 吃掉。
def append_style(cls: str, extra: str):
    global h
    pat = re.compile(r'(class="' + re.escape(cls) + r'" style=")([^"]*)(")')
    def f(m):
        return m.group(1) + m.group(2).rstrip(';') + ';' + extra + m.group(3)
    h, n = pat.subn(f, h)
    print('append', cls, n)

append_style('masthead', 'display:block;background-color:#11382A;background:#11382A;')
append_style('brand', 'color:#ffffff;background-color:#11382A;display:inline-block;width:auto;margin-right:12px;')
append_style('bar', 'background-color:#C9A227;display:inline-block;width:5px;height:18px;vertical-align:middle;margin-right:8px;')
append_style('date', 'background-color:#11382A;display:inline-block;width:140px;text-align:center;')
append_style('label', 'color:#C9A227;background-color:#11382A;display:block;width:100%;text-align:center;')
append_style('tag', 'display:inline-block;width:auto;margin-right:8px;margin-bottom:8px;')

# 7) 2026-11-29 实测：微信连 div 的纯色 background 也会吞，只剩 brand/date 两个色块浮在白底上。
#    section 的深色底更稳（与 takehome 同理）；brand 自带深绿底会变成方块，应透明化靠 section 承底。
if '<div class="masthead"' in h:
    h = h.replace('<div class="masthead"', '<section class="masthead"', 1)
    _i = h.find('<section class="masthead"')
    _j = h.find('</div>', _i)   # 仅当开标签原为 div 时，其闭合才是紧跟的第一个 </div>
    if _j >= 0:
        h = h[:_j] + '</section>' + h[_j + 6:]
# 若源模板已是 <section class="masthead">（2026-11-29 起），不要动闭合标签，
# 否则会错吞后面 meta 的 </div>，把整篇文章包进 meta 里。

def override(cls: str, extra: str):
    global h
    pat = re.compile(r'(class="' + re.escape(cls) + r'" style=")([^"]*)(")')
    h, n = pat.subn(lambda m: m.group(1) + m.group(2).rstrip(';') + ';' + extra + m.group(3), h)
    return n

override('brand', 'color:#ffffff;background-color:transparent;background:transparent;display:inline-block;')
override('masthead', 'display:block;background-color:#11382A;background:#11382A;')

# 8) meta 的 flex 被微信 block 化导致四项各占一行；父级 block + 子项 inline-block 才会横排。
#    2026-11-30 实测：微信把 inline_css 写入的 text-align:start 按两端对齐处理，
#    两个 span 被拉到行首/行尾（截图：期刊名与年份分列两端）。显式 text-align:left +
#    span white-space:nowrap 才能保持左对齐横排。
override('meta', 'display:block;text-align:left;text-align:-webkit-left;')
_a = h.find('<div class="meta"')
_b = h.find('</div>', _a)
if _a >= 0 and _b > _a:
    _block = h[_a:_b]
    _block = re.sub(r'(<span style="[^"]*?)display:block;', r'\1display:inline-block;', _block)
    _block = re.sub(r'(<section class="meta-item" style="[^"]*?)display:block;', r'\1display:inline-block;', _block)
    _block = _block.replace('text-align:start;', 'text-align:left;')
    _block = re.sub(r'(<span style="[^"]*?)(">)',
                    r'\1white-space:nowrap;\2', _block)
    _block = re.sub(r'(<section class="meta-item" style="[^"]*?)(">)',
                    r'\1white-space:nowrap;\2', _block)
    h = h[:_a] + _block + h[_b:]

# 9) abstract 的渐变背景会被微信吞掉 -> 纯色底；避免变成白底只剩左边框。
h = re.sub(r'(<(?:div|section) class="abstract" style="[^"]*?)background-image:linear-gradient\([^;]*\);',
           r'\1background-color:#F4FAF7;background:#F4FAF7;', h)
append_style('abstract', 'background-color:#F4FAF7;background:#F4FAF7;')

# 10) 微信会把 text-align:start 当两端对齐，统一改成 left。
h = h.replace('text-align:start;', 'text-align:left;')
print('masthead section + brand transparent + meta inline left-aligned + abstract solid: done')

DST.write_text(h, encoding="utf-8")
print("fixed", DST, len(h))
