#!/usr/bin/env python3
"""إزاحة توقيتات SRT بثواني (موجب تأخير/سالب تقديم) + فحص تداخل.
الاستخدام: python3 subtitle_timing_shifter.py in.srt +1.5 out.srt"""
import sys,re
def parse(t):
 h,m,s,ms=map(int,re.split("[:,]",t)); return h*3600+m*60+s+ms/1000
def fmt(x):
 x=max(0,x); h=int(x//3600); m=int(x%3600//60); s=int(x%60); ms=int(round((x-int(x))*1000))
 return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"
src,shift,out=sys.argv[1],float(sys.argv[2]),sys.argv[3]
txt=open(src,encoding="utf-8").read(); prev_end=-1; warn=0
def rep(m):
 global prev_end,warn
 s,e=parse(m.group(1))+shift,parse(m.group(2))+shift
 if s<prev_end: warn+=1
 prev_end=e
 return f"{fmt(s)} --> {fmt(e)}"
txt=re.sub(r"(\d{2}:\d{2}:\d{2},\d{3}) --> (\d{2}:\d{2}:\d{2},\d{3})",rep,txt)
open(out,"w",encoding="utf-8").write(txt)
print(f"اتزاح {shift:+}ث واتكتب {out}؛ تحذيرات تداخل: {warn}")
