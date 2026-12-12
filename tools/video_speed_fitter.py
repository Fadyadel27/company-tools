#!/usr/bin/env python3
"""ضبط مدة فيديو لهدف بالثانية بتسريع/إبطاء الصورة والصوت معاً (atempo متسلسل).
الاستخدام: python3 video_speed_fitter.py in.mp4 22 out.mp4"""
import subprocess,sys
src,target,out=sys.argv[1],float(sys.argv[2]),sys.argv[3]
dur=float(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",src],capture_output=True,text=True).stdout)
factor=dur/target  # >1 تسريع
atempo=[]
f=factor
while f>2.0: atempo.append("atempo=2.0"); f/=2.0
while f<0.5: atempo.append("atempo=0.5"); f/=0.5
atempo.append(f"atempo={f:.4f}")
subprocess.run(["ffmpeg","-y","-v","error","-i",src,"-filter_complex",
 f"[0:v]setpts={1/factor:.4f}*PTS[v];[0:a]{','.join(atempo)}[a]",
 "-map","[v]","-map","[a]","-c:v","libx264","-pix_fmt","yuv420p","-c:a","aac",out],check=True)
nd=float(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",out],capture_output=True,text=True).stdout)
print(f"{dur:.1f}ث -> {nd:.1f}ث (هدف {target}ث، عامل {factor:.2f}x) في {out}")
print("تحذير: عامل فوق 1.5x أو تحت 0.7x بيبان على الصوت والحركة.")
