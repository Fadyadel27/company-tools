#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""حرق ترجمة SRT على فيديو بأنماط جاهزة (كبير/أصفر/أبيض) وموضع قابل للضبط.
الاستخدام: python3 subtitle_burner.py in.mp4 subs.srt out.mp4 [--style أصفر] [--size 22]"""
import argparse, os, shutil, subprocess, sys

STYLES = {  # PrimaryColour بصيغة ASS: &HAABBGGRR
 "أبيض": "&H00FFFFFF", "أصفر": "&H0000EBFF", "أخضر": "&H0000E676",
}

def main():
    p = argparse.ArgumentParser(description="حرق ترجمة عربية على فيديو")
    p.add_argument("input"); p.add_argument("srt"); p.add_argument("output")
    p.add_argument("--style", choices=list(STYLES), default="أبيض")
    p.add_argument("--size", type=int, default=22)
    p.add_argument("--margin", type=int, default=60, help="البعد عن أسفل الشاشة")
    a = p.parse_args()
    if not shutil.which("ffmpeg"):
        print("خطأ: ffmpeg مش مثبت", file=sys.stderr); return 2
    for f in (a.input, a.srt):
        if not os.path.isfile(f):
            print(f"خطأ: الملف مش موجود: {f}", file=sys.stderr); return 1
    style = (f"FontName=Noto Naskh Arabic,FontSize={a.size},Bold=1,"
             f"PrimaryColour={STYLES[a.style]},OutlineColour=&H00000000,"
             f"BorderStyle=1,Outline=2,Shadow=1,Alignment=2,MarginV={a.margin}")
    srt = a.srt.replace("'", "\\'").replace(":", "\\:")
    r = subprocess.run(["ffmpeg", "-y", "-i", a.input, "-vf",
                        f"subtitles='{srt}':force_style='{style}'",
                        "-c:a", "copy", a.output], capture_output=True, text=True)
    if r.returncode != 0:
        print("خطأ ffmpeg:\n" + r.stderr[-800:], file=sys.stderr); return 1
    print(f"تمام: {a.output} ({os.path.getsize(a.output)//1024} KB)")
    return 0

if __name__ == "__main__":
    sys.exit(main())
