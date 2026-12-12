#!/usr/bin/env python3
"""فحص أول 3 ثواني: حركة/سطوع/تغير مشهد (هوك بصري) من فريمات متتالية.
الاستخدام: python3 hook_first3s_checker.py video.mp4"""
import subprocess,sys,os
from PIL import Image
os.makedirs("/tmp/hook_frames",exist_ok=True)
subprocess.run(["ffmpeg","-y","-v","error","-t","3","-i",sys.argv[1],"-vf","fps=4","/tmp/hook_frames/f%02d.jpg"],check=True)
files=sorted(os.listdir("/tmp/hook_frames")); prev=None; motion=[]; bright=[]
for f in files:
 im=Image.open(f"/tmp/hook_frames/{f}").convert("L").resize((64,64))
 px=list(im.getdata()); bright.append(sum(px)/len(px))
 if prev: motion.append(sum(abs(x-y) for x,y in zip(px,prev))/len(px))
 prev=px
print(f"فريمات: {len(files)} | سطوع أول فريم: {bright[0]:.0f}/255 | متوسط حركة: {sum(motion)/max(len(motion),1):.1f}")
if bright[0]<25: print("⚠️ بداية مظلمة جداً (مقصودة للهمس؟ غير كده خطر تخطي)")
if motion and sum(motion)/len(motion)<2: print("⚠️ حركة شبه معدومة في أول 3ث — هوك ضعيف")
else: print("حركة موجودة في الهوك ✅")
print("قياس بكسلات فقط؛ قوة الهوك الحقيقية في الفكرة والصوت.")
