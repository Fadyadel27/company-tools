#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""صورة مصغرة عمودية/أفقية: نص عربي كبير، خلفية صورة اختيارية أو تدرّج لوني، التفاف تلقائي.
الاستخدام: python3 thumbnail_maker.py "البنزين بـ26.5؟!" out.jpg [--bg photo.jpg] [--size 1080x1920]"""
import argparse, os, sys

FONT = "/usr/share/fonts/truetype/noto/NotoSansArabic-CondensedBlack.ttf"

def wrap(draw, text, font, max_w):
    words, lines, cur = text.split(), [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=font) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur); cur = w
    if cur: lines.append(cur)
    return lines

def main():
    p = argparse.ArgumentParser(description="صانع صور مصغرة")
    p.add_argument("text"); p.add_argument("output", nargs="?", default="thumbnail.jpg")
    p.add_argument("--bg", help="صورة خلفية اختيارية")
    p.add_argument("--size", default="1080x1920", help="العرضxالارتفاع")
    p.add_argument("--color", default="255,235,59", help="لون النص R,G,B")
    a = p.parse_args()
    try:
        from PIL import Image, ImageDraw, ImageFont, ImageFilter
    except ImportError:
        print("خطأ: مكتبة Pillow مش مثبتة: pip install pillow", file=sys.stderr); return 2
    try:
        W, H = (int(x) for x in a.size.lower().split("x"))
        color = tuple(int(x) for x in a.color.split(","))
    except ValueError:
        print("خطأ: صيغة --size أو --color غلط", file=sys.stderr); return 1
    if a.bg:
        if not os.path.isfile(a.bg):
            print(f"خطأ: صورة الخلفية مش موجودة: {a.bg}", file=sys.stderr); return 1
        img = Image.open(a.bg).convert("RGB")
        scale = max(W / img.width, H / img.height)
        img = img.resize((int(img.width * scale), int(img.height * scale)))
        x, y = (img.width - W) // 2, (img.height - H) // 2
        img = img.crop((x, y, x + W, y + H)).filter(ImageFilter.GaussianBlur(2))
        dark = Image.new("RGB", (W, H), (0, 0, 0))
        img = Image.blend(img, dark, 0.35)
    else:  # تدرّج غامق
        img = Image.new("RGB", (W, H))
        px = img.load()
        for yy in range(H):
            t = yy / H
            c = (int(18 + 40 * t), int(18 + 10 * t), int(28 + 60 * (1 - t)))
            for xx in range(0, W, 4):
                for dx in range(4):
                    if xx + dx < W: px[xx + dx, yy] = c
    d = ImageDraw.Draw(img)
    size = int(W * 0.16)
    while size > 40:
        font = ImageFont.truetype(FONT, size)
        lines = wrap(d, a.text, font, W * 0.88)
        if len(lines) <= 4 and all(d.textlength(l, font=font) <= W * 0.92 for l in lines):
            break
        size -= 10
    font = ImageFont.truetype(FONT, size)
    d.multiline_text((W // 2, H // 2), "\n".join(lines), font=font, fill=color,
                     stroke_width=max(4, size // 14), stroke_fill=(0, 0, 0),
                     anchor="mm", align="center", spacing=size // 6)
    img.save(a.output, quality=92)
    print(f"اتحفظت: {a.output} ({W}x{H})")
    return 0

if __name__ == "__main__":
    sys.exit(main())
