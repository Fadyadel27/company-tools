#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""محلّل محتوى: مدة/أبعاد/صوت + كشف فترات سكوت + مستوى صوت + تحذيرات عملية.
الاستخدام: python3 content_analyzer.py video.mp4 [--json]"""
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

def main():
    p = argparse.ArgumentParser(description="تحليل محتوى فيديو")
    p.add_argument("video"); p.add_argument("--json", action="store_true")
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
    report = {"duration_sec": round(dur, 2), "width": v.get("width"), "height": v.get("height"),
              "has_audio": has_audio, "silence_periods": [[round(s,2), round(e,2)] for s, e in sil],
              "silence_total_sec": round(sil_total, 2), "mean_volume_db": mean_v,
              "max_volume_db": max_v, "warnings": warns}
    if a.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print(f"المدة: {dur:.1f} ثانية | الأبعاد: {v.get('width')}x{v.get('height')} | صوت: {'أيوه' if has_audio else 'لأ'}")
        print(f"فترات سكوت: {len(sil)} (مجموع {sil_total:.1f} ثانية) {report['silence_periods']}")
        print(f"متوسط الصوت: {mean_v} dB | أعلى صوت: {max_v} dB")
        print("تحذيرات:" if warns else "مفيش تحذيرات ✅")
        for w in warns: print(" ⚠️", w)
    return 0

if __name__ == "__main__":
    sys.exit(main())
