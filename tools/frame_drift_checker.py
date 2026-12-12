#!/usr/bin/env python3
"""كشف انحراف بصري: مقارنة هستوجرام فريمات فيديو بصورة مرجع (أنكور شخصية/مكان).
الاستخدام: python3 frame_drift_checker.py video.mp4 anchor.png [--threshold 0.35]"""
import argparse,subprocess,os
from PIL import Image
p=argparse.ArgumentParser();p.add_argument("video");p.add_argument("anchor");p.add_argument("--threshold",type=float,default=0.35)
a=p.parse_args()
def hist(path):
 im=Image.open(path).convert("RGB").resize((64,64)); h=im.histogram()
 return [x/sum(h) for x in h]
ref=hist(a.anchor); os.makedirs("/tmp/drift_frames",exist_ok=True)
subprocess.run(["ffmpeg","-y","-v","error","-i",a.video,"-vf","fps=1/2","/tmp/drift_frames/f%03d.jpg"],check=True)
bad=0; files=sorted(os.listdir("/tmp/drift_frames"))
for i,f in enumerate(files):
 h=hist(f"/tmp/drift_frames/{f}")
 dist=sum(abs(x-y) for x,y in zip(h,ref))/2
 flag=" ⚠️ انحراف محتمل" if dist>a.threshold else ""
 if flag: bad+=1
 print(f"ث {i*2}: مسافة {dist:.2f}{flag}")
print(f"{bad}/{len(files)} فريم فوق العتبة {a.threshold} — الهستوجرام لون فقط، مش فهم محتوى؛ الفحص البصري لسه لازم.")
