#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""تقطيع فيديو طويل لشورتات عمودية 1080x1920 من أقوى لحظات الصوت.

بيحسب طاقة الصوت كل نص ثانية (RMS) وبيختار نوافذ عالية الطاقة
قليلة السكوت وغير متداخلة، وبعدين يقصّها عمودي (قصّ وسطي أو
خلفية مموّهة). لو اديته ملف SRT بيقرّب بداية المقطع لبداية جملة
وبيكتب نص اللحظة في التقرير.

الاستخدام:
  python3 shorts_cutter.py long.mp4 --clips 3 --length 30 --out shorts/
  python3 shorts_cutter.py long.mp4 --srt long.srt --blur-bg --dry-run
"""
import argparse, array, json, math, os, re, shutil, subprocess, sys

def probe_dur(path):
    out = subprocess.check_output(["ffprobe","-v","quiet","-print_format","json",
        "-show_format",path], text=True)
    return float(json.loads(out)["format"]["duration"])

def energy_profile(path, step=0.5):
    """RMS لكل step ثانية من صوت أحادي 16kHz عبر ffmpeg."""
    cmd = ["ffmpeg","-v","quiet","-i",path,"-vn","-ac","1","-ar","16000",
           "-f","s16le","-"]
    raw = subprocess.check_output(cmd)
    samples = array.array("h"); samples.frombytes(raw[:len(raw)//2*2])
    per = int(16000*step); prof = []
    for i in range(0, len(samples), per):
        chunk = samples[i:i+per]
        if not chunk: break
        rms = math.sqrt(sum(s*s for s in chunk)/len(chunk)) if chunk else 0
        prof.append(rms/32768.0)
    return prof

def parse_srt(path):
    cues = []
    txt = open(path, encoding="utf-8", errors="replace").read()
    for m in re.finditer(r"(\d+):(\d+):([\d,]+)\s*-->\s*(\d+):(\d+):([\d,]+)\s*\n([^\n]+)", txt):
        s = int(m.group(1))*3600+int(m.group(2))*60+float(m.group(3).replace(",","."))
        e = int(m.group(4))*3600+int(m.group(5))*60+float(m.group(6).replace(",","."))
        cues.append((s,e,m.group(7).strip()))
    return cues

def pick_windows(prof, dur, length, n, step=0.5):
    win = max(1,int(length/step)); scored = []
    for i in range(0, max(1,len(prof)-win+1)):
        seg = prof[i:i+win]
        mean = sum(seg)/len(seg)
        silence = sum(1 for v in seg if v < 0.01)/len(seg)
        scored.append((mean*(1-silence), i*step))
    scored.sort(reverse=True); picked = []
    for score,start in scored:
        if all(abs(start-p[1]) >= length for p in picked):
            picked.append((score, round(start,1)))
        if len(picked) >= n: break
    return sorted(picked, key=lambda x: x[1])

def cut(src, start, length, out, blur):
    if blur:
        vf = ("split[a][b];[a]scale=1080:1920:force_original_aspect_ratio=increase,"
              "crop=1080:1920,gblur=sigma=40[bg];"
              "[b]scale=1080:-2[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2")
    else:
        vf = "crop=ih*9/16:ih,scale=1080:1920"
    subprocess.run(["ffmpeg","-y","-v","error","-ss",str(start),"-i",src,
        "-t",str(length),"-vf",vf,"-c:v","libx264","-preset","veryfast",
        "-c:a","aac","-b:a","160k",out], check=True)

def main():
    p = argparse.ArgumentParser(description="تقطيع فيديو طويل لشورتات عمودية")
    p.add_argument("video"); p.add_argument("--clips",type=int,default=3)
    p.add_argument("--length",type=float,default=30,help="طول الشورت بالثواني (أقصى 58)")
    p.add_argument("--out",default="shorts_out"); p.add_argument("--srt")
    p.add_argument("--blur-bg",action="store_true",help="خلفية مموّهة بدل قصّ الوسط")
    p.add_argument("--dry-run",action="store_true",help="تقرير اللحظات بس من غير قصّ")
    a = p.parse_args()
    if not shutil.which("ffmpeg"): print("خطأ: ffmpeg مش مثبت",file=sys.stderr); return 2
    if not os.path.isfile(a.video): print(f"خطأ: الملف مش موجود: {a.video}",file=sys.stderr); return 1
    length = min(max(a.length,5),58)
    dur = probe_dur(a.video)
    if dur <= length:
        print(f"تنبيه: الفيديو {dur:.0f}ث أقصر من طول الشورت — مقطع واحد من البداية")
        windows = [(0.0,0.0)]; length = dur
    else:
        prof = energy_profile(a.video)
        windows = pick_windows(prof, dur, length, a.clips)
    cues = parse_srt(a.srt) if a.srt and os.path.isfile(a.srt) else []
    rows = []
    for idx,(score,start) in enumerate(windows,1):
        text = ""
        if cues:
            near = [c for c in cues if abs(c[0]-start) <= 3]
            if near:
                start = round(near[0][0],1)
            text = " ".join(c[2] for c in cues if start <= c[0] < start+length)[:160]
        rows.append({"clip":idx,"start_sec":start,"end_sec":round(start+length,1),
                     "score":round(score,4),"text":text})
    print(f"أقوى {len(rows)} لحظة من {dur:.0f}ث (شورت {length:g}ث):")
    for r in rows:
        print(f" {r['clip']}. {r['start_sec']:.0f}–{r['end_sec']:.0f}ث | طاقة {r['score']}"
              + (f" | {r['text']}" if r["text"] else ""))
    if a.dry_run:
        print("(dry-run: مفيش ملفات اتقصّت)"); return 0
    os.makedirs(a.out, exist_ok=True)
    base = os.path.splitext(os.path.basename(a.video))[0]
    for r in rows:
        out = os.path.join(a.out, f"{base}_short{r['clip']}.mp4")
        cut(a.video, r["start_sec"], length, out, a.blur_bg)
        r["file"] = out; print("اتقصّ:", out)
    with open(os.path.join(a.out,"moments.json"),"w",encoding="utf-8") as f:
        json.dump(rows,f,ensure_ascii=False,indent=2)
    print("تقرير اللحظات:", os.path.join(a.out,"moments.json"))
    return 0

if __name__ == "__main__":
    sys.exit(main())
