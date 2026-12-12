#!/usr/bin/env python3
"""سهم أحمر نابض شفاف (PNG) للمونتاج: اتجاه وحجم، جاهز للتركيب بـffmpeg overlay.
الاستخدام: python3 arrow_overlay_maker.py out.png [--dir down|right|left|up] [--size 300]"""
import argparse
from PIL import Image,ImageDraw
p=argparse.ArgumentParser();p.add_argument("out");p.add_argument("--dir",default="down");p.add_argument("--size",type=int,default=300)
a=p.parse_args(); s=a.size
im=Image.new("RGBA",(s,s),(0,0,0,0)); d=ImageDraw.Draw(im)
pts=[(0.42,0.05),(0.58,0.05),(0.58,0.55),(0.85,0.55),(0.5,0.97),(0.15,0.55),(0.42,0.55)]
poly=[(x*s,y*s) for x,y in pts]
rot={"down":0,"up":180,"right":90,"left":270}[a.dir]
d.polygon(poly,fill=(230,0,0,255),outline=(255,255,255,255),width=max(4,s//40))
if rot: im=im.rotate(rot,expand=False)
im.save(a.out); print(f"سهم {a.dir} {s}x{s} شفاف في {a.out} — ركّبه overlay مع enable بين ثواني الجملة.")
