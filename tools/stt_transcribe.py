#!/usr/bin/env python3
"""STT: تحويل صوت لنص بfaster-whisper. الاستخدام: python3 stt_transcribe.py audio.mp3"""
import sys
from faster_whisper import WhisperModel
model = WhisperModel("small", device="cpu", compute_type="int8")
segments, info = model.transcribe(sys.argv[1], language="ar")
for s in segments:
    print(f"[{s.start:06.2f} --> {s.end:06.2f}] {s.text.strip()}")
