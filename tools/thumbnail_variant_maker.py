#!/usr/bin/env python3
"""نسخ A/B لصورة مصغرة عمودية من فريم + نصوص بديلة (خط عربي سليم، لاتيني منفصل).
الاستخدام: python3 thumbnail_variant_maker.py frame.jpg "نص أ" "نص ب" [--outdir dir]"""
import argparse,os
from PIL import Image,ImageDraw,ImageFont,ImageEnhance
p=argparse.ArgumentParser();p.add_argument("frame");p.add_argument("texts",nargs="+")
p.add_argument("--outdir",default="/tmp/thumb_variants");a=p.parse_args()
os.makedirs(a.outdir,exist_ok=True)
fb="/usr/share/fonts/truetype/noto/NotoSansArabic-CondensedBlack.ttf"
for i,text in enumerate(a.texts):
 src=Image.open(a.frame).convert("RGB"); w,h=src.size
 cw=int(h*1080/1920); x=max(0,(w-cw)//2)
 im=src.crop((x,0,x+cw,h)).resize((1080,1920))
 im=ImageEnhance.Brightness(im).enhance(0.8); d=ImageDraw.Draw(im)
 size=150 if len(text)<=14 else 115
 d.multiline_text((540,420),text,font=ImageFont.truetype(fb,size),fill="yellow",
   anchor="mm",align="center",stroke_width=9,stroke_fill="black")
 out=f"{a.outdir}/variant_{chr(97+i)}.jpg"; im.save(out,quality=92); print(out,"—",text)
print("افحص كل نسخة بصرياً قبل الرفع؛ النص اللاتيني الطويل ممكن يحتاج خط منفصل.")
