#!/usr/bin/env python3
"""تطبيع مستوى صوت فيديو/صوت لهدف -16 LUFS (loudnorm) مع تقرير قبل/بعد.
الاستخدام: python3 audio_loudness_normalizer.py in.mp4 out.mp4"""
import subprocess,sys,re
def vol(p):
 e=subprocess.run(["ffmpeg","-i",p,"-af","volumedetect","-f","null","-"],capture_output=True,text=True).stderr
 m=re.search(r"mean_volume: (-?[\d.]+)",e); x=re.search(r"max_volume: (-?[\d.]+)",e)
 return (m.group(1),x.group(1)) if m else ("?","?")
inp,out=sys.argv[1],sys.argv[2]
print("قبل: متوسط/أعلى dB =",vol(inp))
subprocess.run(["ffmpeg","-y","-v","error","-i",inp,"-c:v","copy","-af","loudnorm=I=-16:TP=-1.5","-c:a","aac",out],check=True)
print("بعد: متوسط/أعلى dB =",vol(out)); print("اتكتب",out)
