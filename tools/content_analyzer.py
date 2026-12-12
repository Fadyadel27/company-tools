#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""محلّل محتوى: مدة/أبعاد/صوت + كشف فترات سكوت + مستوى صوت + تحذيرات عملية.
الاستخدام: python3 content_analyzer.py video.mp4 [--json] [--prepublish] [--strict]"""
import argparse, json, os, re, shutil, subprocess, sys

def probe(path):
    out = subprocess.check_output(["ffprobe", "-v", "quiet", "-print_format", "json",
                                   "-show_format", "-show_streams", path], text=True)
    return json.loads(out)

def silences(path, threshold=-45, min_dur=0.7):
    r = subprocess.run(["ffmpeg", "-i", path, "-af",
                        f"silencedetect=noise={threshold}dB:d={min_dur}", "-f", "null", "-"],
                       capture_output=True, text=True)
    starts = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", r.stderr)]
    ends = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", r.stderr)]
    return list(zip(starts, ends))

def volume(path):
    r = subprocess.run(["ffmpeg", "-i", path, "-af", "volumedetect", "-f", "null", "-"],
                       capture_output=True, text=True)
    m = re.search(r"mean_volume: ([\-\d.]+) dB", r.stderr)
    x = re.search(r"max_volume: ([\-\d.]+) dB", r.stderr)
    return (float(m.group(1)) if m else None, float(x.group(1)) if x else None)

def black_segments(path):
    r = subprocess.run(["ffmpeg","-i",path,"-vf","blackdetect=d=0.3:pix_th=0.10",
                        "-an","-f","null","-"], capture_output=True, text=True)
    return [(float(s),float(e)) for s,e in
            re.findall(r"black_start:([\d.]+) black_end:([\d.]+)", r.stderr)]

def white_frames(path, sample_fps=2):
    """عينات فريمات شبه بيضاء بالكامل (YAVG>=234) — علامة خلفية بيضاء/فلاش."""
    r = subprocess.run(["ffmpeg","-i",path,"-vf",
        f"fps={sample_fps},signalstats,metadata=print:key=lavfi.signalstats.YAVG",
        "-an","-f","null","-"], capture_output=True, text=True)
    vals = [float(v) for v in re.findall(r"YAVG=([\d.]+)", r.stderr)]
    return sum(1 for v in vals if v >= 234), len(vals)

def prepublish(path, info, dur, v, has_audio, sil, mean_v, max_v):
    """قائمة فحص نشر: (حالة, بند) — حالة: ok/warn/fail."""
    checks = []
    def add(state, msg): checks.append({"state":state,"check":msg})
    w,h = v.get("width",0), v.get("height",0)
    add("ok" if min(w,h)>=720 else "warn", f"الدقة {w}x{h}" + ("" if min(w,h)>=720 else " — أقل من 720p"))
    vertical = h > w
    if dur <= 180:
        add("ok" if vertical else "warn",
            "عمودي 9:16 مناسب للشورتس" if vertical else "أفقي ومدته قصيرة — الشورتس محتاج عمودي")
    add("ok" if dur<=180 else "warn", f"المدة {dur:.0f}ث" + (" داخل حد الشورتس (3د)" if dur<=180 else " — فيديو طويل، مش شورتس"))
    fps_raw = v.get("avg_frame_rate","0/1")
    try:
        num,den = fps_raw.split("/"); fps = float(num)/float(den or 1)
    except Exception: fps = 0
    add("ok" if fps>=24 else "warn", f"معدل الفريمات {fps:.0f}fps")
    add("ok" if v.get("codec_name") in ("h264","hevc","vp9","av1") else "warn",
        f"كودك الفيديو {v.get('codec_name')}")
    if not has_audio:
        add("fail","مفيش صوت خالص")
    else:
        add("ok" if mean_v is not None and -28<=mean_v<=-12 else "warn",
            f"متوسط الصوت {mean_v} dB" + ("" if mean_v is not None and -28<=mean_v<=-12 else " — بره النطاق المريح (-28..-12)"))
        add("fail" if max_v is not None and max_v>-0.5 else "ok",
            f"أعلى صوت {max_v} dB" + (" — clipping!" if max_v is not None and max_v>-0.5 else ""))
    long_sil = [(s,e) for s,e in sil if e-s>=2]
    add("warn" if long_sil else "ok",
        f"سكوت طويل (>2ث): {len(long_sil)} مرة" if long_sil else "مفيش سكوت طويل")
    if sil and sil[0][0]<0.5 and sil[0][1]>1:
        add("warn","سكوت في أول الفيديو — الهوك هيضيع")
    blacks = black_segments(path)
    add("warn" if blacks else "ok",
        f"مقاطع سوداء: {[(round(s,1),round(e,1)) for s,e in blacks]}" if blacks else "مفيش مقاطع سوداء")
    whites,total = white_frames(path)
    add("warn" if whites else "ok",
        f"فريمات بيضاء شبه كاملة: {whites}/{total} عينة — راجع بدايات المشاهد" if whites
        else f"مفيش فريمات بيضاء ({total} عينة)")
    add("warn","حقوق النشر: الأداة متقدرش تكشفها — تأكد يدوياً إن الصوت/الموسيقى "
               "مسموح بيها (تلاوة الشيخ المتفق عليه، بدون موسيقى محمية) قبل الرفع")
    return checks

def main():
    p = argparse.ArgumentParser(description="تحليل محتوى فيديو")
    p.add_argument("video"); p.add_argument("--json", action="store_true")
    p.add_argument("--prepublish", action="store_true", help="قائمة فحص قبل الرفع")
    p.add_argument("--strict", action="store_true", help="خروج بكود 1 لو فيه fail")
    a = p.parse_args()
    if not shutil.which("ffprobe") or not shutil.which("ffmpeg"):
        print("خطأ: ffmpeg/ffprobe مش مثبتين", file=sys.stderr); return 2
    if not os.path.isfile(a.video):
        print(f"خطأ: الملف مش موجود: {a.video}", file=sys.stderr); return 1
    info = probe(a.video)
    dur = float(info["format"].get("duration", 0))
    v = next((s for s in info["streams"] if s["codec_type"] == "video"), {})
    has_audio = any(s["codec_type"] == "audio" for s in info["streams"])
    sil = silences(a.video) if has_audio else []
    sil_total = sum(e - s for s, e in sil)
    mean_v, max_v = volume(a.video) if has_audio else (None, None)
    warns = []
    if dur > 60: warns.append("المدة فوق 60 ثانية — صعب كشورتس/ريلز")
    if dur and sil_total / dur > 0.15: warns.append("سكوت كتير (>15% من المدة) — قصّه بأداة silence_cutter")
    if sil and sil[0][0] < 0.5 and sil[0][1] > 1: warns.append("سكوت في أول الفيديو — الهوك هيضيع")
    if mean_v is not None and mean_v < -28: warns.append("الصوت واطي — فعّل التطبيع loudnorm")
    if max_v is not None and max_v > -0.5: warns.append("الصوت قريب من التشويش (clipping)")
    if v and v.get("height", 0) < 720: warns.append("الجودة أقل من 720p")
    if v and v.get("width", 0) > v.get("height", 0): warns.append("أفقي — لو للشورتس/الريلز اعمله عمودي 9:16")
    if not has_audio: warns.append("مفيش صوت خالص")
    checks = prepublish(a.video, info, dur, v, has_audio, sil, mean_v, max_v) if a.prepublish else None
    report = {"duration_sec": round(dur, 2), "width": v.get("width"), "height": v.get("height"),
              "has_audio": has_audio, "silence_periods": [[round(s,2), round(e,2)] for s, e in sil],
              "silence_total_sec": round(sil_total, 2), "mean_volume_db": mean_v,
              "max_volume_db": max_v, "warnings": warns, "prepublish": checks}
    if a.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print(f"المدة: {dur:.1f} ثانية | الأبعاد: {v.get('width')}x{v.get('height')} | صوت: {'أيوه' if has_audio else 'لأ'}")
        print(f"فترات سكوت: {len(sil)} (مجموع {sil_total:.1f} ثانية) {report['silence_periods']}")
        print(f"متوسط الصوت: {mean_v} dB | أعلى صوت: {max_v} dB")
        print("تحذيرات:" if warns else "مفيش تحذيرات ✅")
        for w in warns: print(" ⚠️", w)
        if checks:
            icon = {"ok":"✅","warn":"⚠️","fail":"❌"}
            print("\nقائمة فحص قبل الرفع:")
            for c in checks: print(f" {icon[c['state']]} {c['check']}")
            fails = sum(1 for c in checks if c["state"]=="fail")
            warns_n = sum(1 for c in checks if c["state"]=="warn")
            print(f"النتيجة: {fails} فشل، {warns_n} تحذير — "
                  + ("متترفعش قبل إصلاح الفشل" if fails else "جاهز للرفع بعد مراجعة التحذيرات"))
    if a.strict and checks and any(c["state"]=="fail" for c in checks):
        return 1
    return 0

if __name__ == "__main__":
    sys.exit(main())
