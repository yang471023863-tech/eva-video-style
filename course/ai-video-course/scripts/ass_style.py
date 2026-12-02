#!/usr/bin/env python3
"""把引擎 captions.py 生成的 .ass 字幕换成本技能的打包字体，并适配横 / 竖屏。

用法：python3 ass_style.py 字幕.ass [--vertical] [--y 字幕底边离画面顶的像素]
  - 字体：中文仓耳雅月体（fonts/ 里没有就退回 Noto Sans SC Black），英文 Montserrat Bold（合成时 fontsdir 指向 engine/fonts）
  - 不加描边（描边显土）：改成 50% 透明黑色投影，略微偏移
  - 横屏：1920×1080，字幕在底部
  - 竖屏：1080×1920，左右各留 60 像素；--y 按版式给（个人事业口播四种形式见 vertical/ip.js 里的 capY）
"""
import argparse, os, re

ap = argparse.ArgumentParser(); ap.add_argument("ass"); ap.add_argument("--vertical", action="store_true"); ap.add_argument("--y", type=int)
a = ap.parse_args()
s = open(a.ass, encoding="utf-8").read()
W, H = (1080, 1920) if a.vertical else (1920, 1080)
margin_lr = 60 if a.vertical else 380
margin_v = (H - a.y) if a.y else (120 if a.vertical else 34)
s = re.sub(r"PlayResX: \d+", f"PlayResX: {W}", s); s = re.sub(r"PlayResY: \d+", f"PlayResY: {H}", s)
FONTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "fonts")
CN_FONT = "TsangerYayueTi" if os.path.exists(os.path.join(FONTS, "仓耳雅月体.ttf")) else "Noto Sans SC Black"
def style(line, font, size, shadow):
    f = line.split(",")
    f[1], f[2] = font, str(size)
    f[6] = "&H80000000"            # 投影：黑色，50% 透明
    f[15], f[16], f[17] = "1", "0", str(shadow)  # 无描边，只留投影
    f[19], f[20], f[21] = str(margin_lr), str(margin_lr), str(margin_v)
    return ",".join(f)
out = []
for line in s.splitlines():
    if line.startswith("Style: CN,"): line = style(line, CN_FONT, 62 if a.vertical else 56, 3)
    elif line.startswith("Style: EN,"): line = style(line, "Montserrat", 36 if a.vertical else 34, 2)
    elif line.startswith("Style: ENB,"): line = style(line, "Montserrat", 52 if a.vertical else 50, 3)
    out.append(line)
open(a.ass, "w", encoding="utf-8").write("\n".join(out) + "\n")
print(f"字幕已换成 {CN_FONT}，无描边 + 50% 黑投影：{W}×{H}，字幕底边在 y={H - margin_v}")
