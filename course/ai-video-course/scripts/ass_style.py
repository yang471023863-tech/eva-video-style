#!/usr/bin/env python3
"""把引擎 captions.py 生成的 .ass 字幕换成本技能的打包字体，并适配横 / 竖屏。

用法：python3 ass_style.py 字幕.ass [--vertical] [--y 字幕底边离画面顶的像素]
  - 字体：中文仓耳雅月体（fonts/ 里没有就退回 Noto Sans SC Black），英文 Montserrat Bold（合成时 fontsdir 指向 engine/fonts）
  - 不加描边（描边显土）：改成柔和投影——每句下面垫一层 50% 透明的黑字，往右下偏 1–3 像素再模糊，隐约托住就好
  - 关键词高亮色换成金黄 #FFD23C（引擎默认是青柠）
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
def style(line, font, size):
    f = line.split(",")
    f[1], f[2] = font, str(size)
    f[6] = "&H80000000"            # 投影：黑色，50% 透明
    f[15], f[16], f[17] = "1", "0", "0"  # 无描边；投影由下面的模糊垫层做（libass 自带投影是实的）
    f[19], f[20], f[21] = str(margin_lr), str(margin_lr), str(margin_v)
    return ",".join(f)
SH = r"\1c&H000000&\1a&H80&\blur5"
out = []
for line in s.splitlines():
    if line.startswith("Style: CN,"): line = style(line, CN_FONT, 62 if a.vertical else 56)
    elif line.startswith("Style: EN,"): line = style(line, "Montserrat", 36 if a.vertical else 34)
    elif line.startswith("Style: ENB,"): line = style(line, "Montserrat", 52 if a.vertical else 50)
    if line.startswith("Dialogue:") and SH in line: continue  # 重复运行：丢掉旧垫层，下面重新生成
    if line.startswith("Dialogue:"):
        f = line.split(",", 9)
        body = f[9].replace("&H2EFFD4&", "&H3CD2FF&")  # 高亮：青柠 → 金黄
        # 垫层：同一句黑字、50% 透明、偏右下、模糊；去掉颜色标签，\r 换样式后重新套上
        sh = re.sub(r"\\c&H[0-9A-Fa-f]+&", "", body)
        sh = re.sub(r"\\r(\w*)", lambda m: m.group(0) + SH, sh)
        sh = "{" + SH + "}" + sh
        shadow = f[:9]; shadow[0] = "Dialogue: 0"; shadow[5], shadow[6], shadow[7] = str(margin_lr + 2), str(margin_lr - 2), str(margin_v - 3)
        main = f[:9]; main[0] = "Dialogue: 1"
        out.append(",".join(shadow + [sh])); line = ",".join(main + [body])
    out.append(line)
open(a.ass, "w", encoding="utf-8").write("\n".join(out) + "\n")
print(f"字幕已换成 {CN_FONT}，无描边 + 柔和投影：{W}×{H}，字幕底边在 y={H - margin_v}")
