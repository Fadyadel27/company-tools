#!/usr/bin/env python3
"""حرق ترجمة SRT على فيديو. الاستخدام: python3 subtitle_burner.py in.mp4 subs.srt out.mp4"""
import subprocess, sys
style = "FontName=Noto Sans Arabic,FontSize=22,PrimaryColour=&HFFFFFF,OutlineColour=&H000000,BorderStyle=1,Outline=2,Alignment=2"
subprocess.run(["ffmpeg","-y","-i",sys.argv[1],"-vf",
 f"subtitles={sys.argv[2]}:force_style='{style}'","-c:a","copy",sys.argv[3]],check=True)
print("done:",sys.argv[3])
