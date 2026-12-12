#!/usr/bin/env python3
"""صورة مصغرة 1080x1920 بنص عربي كبير. الاستخدام: python3 thumbnail_maker.py "النص" out.jpg"""
import sys
from PIL import Image, ImageDraw, ImageFont
img = Image.new("RGB",(1080,1920),(18,18,18))
d = ImageDraw.Draw(img)
font = ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoSansArabic-CondensedBlack.ttf",140)
d.multiline_text((540,900),sys.argv[1],font=font,fill=(255,235,59),
 stroke_width=8,stroke_fill=(0,0,0),anchor="mm",align="center")
img.save(sys.argv[2] if len(sys.argv)>2 else "thumbnail.jpg")
print("saved")
