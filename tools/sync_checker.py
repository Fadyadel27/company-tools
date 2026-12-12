#!/usr/bin/env python3
"""مدقق تزامن/سلامة قبل التسليم: مدة مقابل هدف، صوت ساكت أو واطي،
فترات صمت طويلة، أبعاد، فريمات سوداء. (اتولد من غلطة صوت PMGC الساكت.)
الاستخدام: python3 sync_checker.py video.mp4 [--min-duration 20] [--max-silence 2.5]
الخروج: 0 نضيف، 1 فيه مشكلة لازم تتصلح قبل العرض/النشر.
"""
import argparse, json, re, subprocess, sys

def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True).stderr

def probe(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries",
        "format=duration:stream=codec_type,width,height", "-of", "json", path],
        capture_output=True, text=True).stdout
    return json.loads(out)

def main():
    p = argparse.ArgumentParser(); p.add_argument("video")
    p.add_argument("--min-duration", type=float, default=0)
    p.add_argument("--max-silence", type=float, default=2.5)
    a = p.parse_args()
    info = probe(a.video)
    dur = float(info["format"]["duration"])
    streams = info.get("streams", [])
    has_audio = any(s["codec_type"] == "audio" for s in streams)
    vid = next((s for s in streams if s["codec_type"] == "video"), {})
    problems, notes = [], []
    print(f"المدة: {dur:.1f}ث | الأبعاد: {vid.get('width')}x{vid.get('height')} | صوت: {'موجود' if has_audio else 'مفيش'}")
    if a.min_duration and dur < a.min_duration:
        problems.append(f"المدة {dur:.1f}ث أقل من المطلوب {a.min_duration}ث")
    if not has_audio:
        problems.append("مفيش تراك صوت أصلاً")
    else:
        err = run(["ffmpeg", "-i", a.video, "-af", "volumedetect", "-f", "null", "-"])
        mean = re.search(r"mean_volume: (-?[\d.]+) dB", err)
        mx = re.search(r"max_volume: (-?[\d.]+) dB", err)
        if mean and mx:
            mean, mx = float(mean.group(1)), float(mx.group(1))
            print(f"مستوى الصوت: متوسط {mean} dB، أعلى {mx} dB")
            if mx < -40: problems.append("الصوت ساكت فعلياً (أعلى مستوى أقل من -40dB)")
            elif mean < -35: problems.append("الصوت واطي جداً (متوسط أقل من -35dB)")
        err = run(["ffmpeg", "-i", a.video, "-af",
                   f"silencedetect=noise=-45dB:d={a.max_silence}", "-f", "null", "-"])
        sils = re.findall(r"silence_start: ([\d.]+).*?silence_duration: ([\d.]+)", err, re.S)
        for start, length in sils:
            if float(start) > 0.5 and float(start) + float(length) < dur - 0.5:
                problems.append(f"صمت {float(length):.1f}ث في النص عند {float(start):.1f}ث")
            else:
                notes.append(f"صمت طرفي {float(length):.1f}ث عند {float(start):.1f}ث (مقبول غالباً)")
    err = run(["ffmpeg", "-i", a.video, "-vf", "blackdetect=d=0.5:pix_th=0.05", "-f", "null", "-"])
    blacks = re.findall(r"black_start:([\d.]+) black_end:([\d.]+)", err)
    for s, e in blacks:
        if float(e) - float(s) > 0.6:
            problems.append(f"فريمات سوداء {float(s):.1f}-{float(e):.1f}ث")
    for n in notes: print("ملحوظة:", n)
    if problems:
        print("\n❌ مشاكل لازم تتصلح قبل العرض:")
        for pr in problems: print(" -", pr)
        sys.exit(1)
    print("\n✅ نضيف: مدة وصوت وصمت وفريمات تمام.")

if __name__ == "__main__":
    main()
