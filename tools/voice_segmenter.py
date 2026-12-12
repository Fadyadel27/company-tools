#!/usr/bin/env python3
"""تقطيع ملف صوت لجمل عند الصمت + خريطة توقيتات (لتركيب الحوار على المشاهد).
الاستخدام: python3 voice_segmenter.py voice.mp3 [outdir]"""
import subprocess,sys,re,os,json
src=sys.argv[1]; outdir=sys.argv[2] if len(sys.argv)>2 else "/tmp/voice_segments"
os.makedirs(outdir,exist_ok=True)
e=subprocess.run(["ffmpeg","-i",src,"-af","silencedetect=noise=-40dB:d=0.35","-f","null","-"],capture_output=True,text=True).stderr
dur=float(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",src],capture_output=True,text=True).stdout)
cuts=[0.0]+[float(x) for x in re.findall(r"silence_end: ([\d.]+)",e)]+[dur]
segs=[]
for i in range(len(cuts)-1):
 s,en=cuts[i],cuts[i+1]
 if en-s<0.4: continue
 f=f"{outdir}/seg{len(segs)+1:02d}.mp3"
 subprocess.run(["ffmpeg","-y","-v","error","-ss",str(s),"-to",str(en),"-i",src,"-c:a","libmp3lame",f],check=True)
 segs.append({"file":f,"start":round(s,2),"end":round(en,2),"dur":round(en-s,2)})
print(json.dumps(segs,ensure_ascii=False,indent=1))
print(f"{len(segs)} مقطع في {outdir} — الحدود من الصمت، راجع أول/آخر كل مقطع قبل التركيب.")
