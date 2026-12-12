#!/usr/bin/env python3
"""قص السكوت من فيديو/صوت بffmpeg. الاستخدام: python3 silence_cutter.py in.mp4 out.mp4"""
import subprocess, sys
subprocess.run(["ffmpeg","-y","-i",sys.argv[1],"-af",
 "silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.3:"
 "stop_periods=-1:stop_threshold=-45dB:stop_silence=0.3",sys.argv[2]],check=True)
print("done:",sys.argv[2])
