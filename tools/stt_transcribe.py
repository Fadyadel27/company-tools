#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""STT: تحويل الصوت لنص عربي بتوقيتات جمل وكلمات، وإخراج نص/SRT/JSON.
الاستخدام: python3 stt_transcribe.py audio.mp3 [--model small] [--format srt] [--words] [-o out.srt]
يحتاج مكتبة faster-whisper: pip install faster-whisper"""
import argparse, json, os, sys

def srt_time(sec):
    ms = int(round(sec * 1000))
    h, ms = divmod(ms, 3600000); m, ms = divmod(ms, 60000); s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"

def main():
    p = argparse.ArgumentParser(description="تحويل صوت لنص (STT)")
    p.add_argument("audio")
    p.add_argument("--model", default="small", help="tiny/base/small/medium/large-v3")
    p.add_argument("--lang", default="ar")
    p.add_argument("--format", choices=["text", "srt", "json"], default="text")
    p.add_argument("--words", action="store_true", help="توقيتات على مستوى الكلمة")
    p.add_argument("-o", "--output", help="ملف الإخراج (افتراضي: الشاشة)")
    a = p.parse_args()
    if not os.path.isfile(a.audio):
        print(f"خطأ: الملف مش موجود: {a.audio}", file=sys.stderr); return 1
    try:
        from faster_whisper import WhisperModel
    except ImportError:
        print("خطأ: مكتبة faster-whisper مش مثبتة. ثبّتها بـ: pip install faster-whisper",
              file=sys.stderr); return 2
    model = WhisperModel(a.model, device="cpu", compute_type="int8")
    segments, info = model.transcribe(a.audio, language=a.lang, word_timestamps=a.words)
    rows = []
    for s in segments:
        row = {"start": round(s.start, 2), "end": round(s.end, 2), "text": s.text.strip()}
        if a.words and s.words:
            row["words"] = [{"w": w.word.strip(), "start": round(w.start, 2),
                             "end": round(w.end, 2)} for w in s.words]
        rows.append(row)
    if a.format == "json":
        out = json.dumps(rows, ensure_ascii=False, indent=2)
    elif a.format == "srt":
        out = "\n\n".join(f"{i}\n{srt_time(r['start'])} --> {srt_time(r['end'])}\n{r['text']}"
                            for i, r in enumerate(rows, 1))
    else:
        out = "\n".join(f"[{r['start']:06.2f} --> {r['end']:06.2f}] {r['text']}" for r in rows)
    if a.output:
        open(a.output, "w", encoding="utf-8").write(out + "\n")
        print(f"اتكتب {len(rows)} مقطع في {a.output}")
    else:
        print(out)
    return 0

if __name__ == "__main__":
    sys.exit(main())
