#!/usr/bin/env python3
"""تحليل فيديو: مدة وأبعاد وصوت. الاستخدام: python3 content_analyzer.py video.mp4"""
import json, subprocess, sys
out = subprocess.check_output(["ffprobe","-v","quiet","-print_format","json",
 "-show_format","-show_streams",sys.argv[1]])
info = json.loads(out)
print("المدة:", info["format"].get("duration"), "ثانية")
for s in info["streams"]:
    print(s["codec_type"], s.get("width",""), s.get("height",""), s.get("codec_name"))
