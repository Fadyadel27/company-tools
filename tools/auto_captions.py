#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""كابشن متزامن تلقائياً: STT (faster-whisper) → SRT → فيديو بكابشن محروق.

بيفرّغ الصوت بتوقيتات كلمات، ويقسّم الكلام لجمل كابشن قصيرة
(حد أقصى كلمات/أحرف لكل سطر عشان تتقري بسرعة)، ويكتب SRT،
واختيارياً يحرق الكابشن على الفيديو بخط Noto Naskh Arabic
(الخط اللي اتحقق إنه سليم مع الهمزات والحروف العربية).

الاستخدام:
  python3 auto_captions.py video.mp4                  # SRT + فيديو محروق
  python3 auto_captions.py audio.mp3 --srt-only
  python3 auto_captions.py video.mp4 --model small --size 24 --style أصفر
  python3 auto_captions.py video.mp4 -o out.mp4 --srt out.srt

يحتاج: pip install faster-whisper + ffmpeg للحرق.
حد صريح: دقة التفريغ على قد الموديل؛ راجع الـSRT قبل النشر
خصوصاً في الآيات والأسماء — الكابشن الغلط في آية أسوأ من مفيش كابشن.
"""
import argparse, os, shutil, subprocess, sys

STYLES = {"أبيض": "&H00FFFFFF", "أصفر": "&H0000EBFF", "أخضر": "&H0000E676"}
MAX_WORDS = 7       # كلمات لكل سطر كابشن
MAX_CHARS = 42      # أحرف لكل سطر
MAX_DUR = 4.0       # أقصى مدة عرض للسطر بالثواني


def srt_time(sec):
    ms = int(round(sec * 1000))
    h, ms = divmod(ms, 3600000); m, ms = divmod(ms, 60000); s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def transcribe(path, model_name, lang):
    try:
        from faster_whisper import WhisperModel
    except ImportError:
        print("خطأ: faster-whisper مش مثبتة: pip install faster-whisper",
              file=sys.stderr)
        return None
    model = WhisperModel(model_name, device="cpu", compute_type="int8")
    # فك الصوت بـffmpeg لمصفوفة 16kHz — أثبت من فك faster-whisper الداخلي
    # (بيتكسر مع اختلاف إصدارات مكتبة av)
    if shutil.which("ffmpeg"):
        import numpy as np
        r = subprocess.run(["ffmpeg", "-v", "error", "-i", path,
                            "-vn", "-ac", "1", "-ar", "16000",
                            "-f", "f32le", "-"], capture_output=True)
        if r.returncode != 0 or not r.stdout:
            print("خطأ: ffmpeg ما عرفش يفك صوت الملف", file=sys.stderr)
            return None
        audio = np.frombuffer(r.stdout, dtype=np.float32)
        segments, _info = model.transcribe(audio, language=lang,
                                           word_timestamps=True)
    else:
        segments, _info = model.transcribe(path, language=lang,
                                           word_timestamps=True)
    words = []
    for seg in segments:
        if seg.words:
            for w in seg.words:
                t = w.word.strip()
                if t:
                    words.append({"w": t, "start": w.start, "end": w.end})
        elif seg.text.strip():
            words.append({"w": seg.text.strip(),
                          "start": seg.start, "end": seg.end})
    return words


def chunk(words):
    """تقسيم الكلمات لأسطر كابشن قصيرة متزامنة."""
    lines, cur = [], []
    for w in words:
        cand = cur + [w]
        text = " ".join(x["w"] for x in cand)
        dur = cand[-1]["end"] - cand[0]["start"]
        gap = (w["start"] - cur[-1]["end"]) if cur else 0
        if cur and (len(cand) > MAX_WORDS or len(text) > MAX_CHARS
                    or dur > MAX_DUR or gap > 0.8):
            lines.append(cur); cur = [w]
        else:
            cur = cand
        if w["w"].endswith((".", "؟", "!", "،")) and len(cur) >= 3:
            lines.append(cur); cur = []
    if cur:
        lines.append(cur)
    return [{"start": c[0]["start"], "end": max(c[-1]["end"], c[0]["start"] + 0.6),
             "text": " ".join(x["w"] for x in c)} for c in lines]


def write_srt(lines, path):
    out = "\n\n".join(
        f"{i}\n{srt_time(l['start'])} --> {srt_time(l['end'])}\n{l['text']}"
        for i, l in enumerate(lines, 1))
    with open(path, "w", encoding="utf-8") as f:
        f.write(out + "\n")


def burn(video, srt, output, style_name, size, margin):
    if not shutil.which("ffmpeg"):
        print("خطأ: ffmpeg مش مثبت", file=sys.stderr); return False
    style = (f"FontName=Noto Naskh Arabic,FontSize={size},Bold=1,"
             f"PrimaryColour={STYLES[style_name]},OutlineColour=&H00000000,"
             f"BorderStyle=1,Outline=2,Shadow=1,Alignment=2,MarginV={margin}")
    esc = os.path.abspath(srt).replace("'", "\\'").replace(":", "\\:")
    r = subprocess.run(["ffmpeg", "-y", "-i", video, "-vf",
                        f"subtitles='{esc}':force_style='{style}'",
                        "-c:a", "copy", output],
                       capture_output=True, text=True)
    if r.returncode != 0:
        print("خطأ ffmpeg:\n" + r.stderr[-800:], file=sys.stderr)
        return False
    return True


def main():
    p = argparse.ArgumentParser(description="كابشن متزامن تلقائياً (STT + حرق)")
    p.add_argument("input", help="فيديو أو صوت")
    p.add_argument("--model", default="small",
                   help="tiny/base/small/medium/large-v3 (افتراضي small)")
    p.add_argument("--lang", default="ar")
    p.add_argument("--srt", help="مسار SRT (افتراضي: جنب الإدخال)")
    p.add_argument("-o", "--output", help="فيديو الإخراج المحروق")
    p.add_argument("--srt-only", action="store_true", help="SRT بس من غير حرق")
    p.add_argument("--style", choices=list(STYLES), default="أبيض")
    p.add_argument("--size", type=int, default=22)
    p.add_argument("--margin", type=int, default=60)
    a = p.parse_args()
    if not os.path.isfile(a.input):
        print(f"خطأ: الملف مش موجود: {a.input}", file=sys.stderr); return 1
    words = transcribe(a.input, a.model, a.lang)
    if words is None:
        return 2
    if not words:
        print("مفيش كلام اتفرّغ — اتأكد إن الملف فيه صوت كلام واضح",
              file=sys.stderr); return 1
    lines = chunk(words)
    base = os.path.splitext(a.input)[0]
    srt = a.srt or base + ".srt"
    write_srt(lines, srt)
    print(f"اتكتب {len(lines)} سطر كابشن متزامن في {srt}")
    if a.srt_only:
        return 0
    output = a.output or base + "_captioned.mp4"
    if not burn(a.input, srt, output, a.style, a.size, a.margin):
        return 1
    print(f"تمام: {output} ({os.path.getsize(output)//1024} KB) — "
          "راجع فريم من الكابشن قبل النشر")
    return 0


if __name__ == "__main__":
    sys.exit(main())
