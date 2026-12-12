#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""قصّ السكوت من فيديو/صوت مع تطبيع مستوى الصوت (loudnorm) اختيارياً.
الاستخدام: python3 silence_cutter.py in.mp4 out.mp4 [--threshold -45] [--silence 0.3] [--normalize] [--shortest]
ملحوظة: القص على الصوت؛ للفيديو استخدم --shortest عشان الصورة تتقص مع الصوت، وإلا هيحصل عدم تزامن."""
import argparse, os, shutil, subprocess, sys

def main():
    p = argparse.ArgumentParser(description="قص السكوت + تطبيع صوت")
    p.add_argument("input"); p.add_argument("output")
    p.add_argument("--threshold", type=float, default=-45, help="حد السكوت بالديسيبل")
    p.add_argument("--silence", type=float, default=0.3, help="أقل مدة سكوت تُقص بالثواني")
    p.add_argument("--normalize", action="store_true", help="تطبيع الصوت لمستوى موحد")
    p.add_argument("--shortest", action="store_true", help="قصّ الفيديو على طول الصوت بعد القص")
    a = p.parse_args()
    if not shutil.which("ffmpeg"):
        print("خطأ: ffmpeg مش مثبت", file=sys.stderr); return 2
    if not os.path.isfile(a.input):
        print(f"خطأ: الملف مش موجود: {a.input}", file=sys.stderr); return 1
    af = (f"silenceremove=start_periods=1:start_threshold={a.threshold}dB:"
          f"start_silence={a.silence}:stop_periods=-1:stop_threshold={a.threshold}dB:"
          f"stop_silence={a.silence}")
    if a.normalize:
        af += ",loudnorm=I=-16:TP=-1.5:LRA=11"
    cmd = ["ffmpeg", "-y", "-i", a.input, "-af", af] + (["-shortest"] if a.shortest else []) + [a.output]
    r = subprocess.run(cmd,
                       capture_output=True, text=True)
    if r.returncode != 0:
        print("خطأ ffmpeg:\n" + r.stderr[-800:], file=sys.stderr); return 1
    print(f"تمام: {a.output} ({os.path.getsize(a.output)//1024} KB)")
    return 0

if __name__ == "__main__":
    sys.exit(main())
