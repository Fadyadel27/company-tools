#!/usr/bin/env python3
"""مقسّم حوار لأصوات Instinct: يقرأ سكريبت ماركداون فيه حوار «الشخصية: «النص»»
ويطلع: نص طلب جاهز للإرسال للبوت (أصوات مختلفة + وقفات) + تقدير مدة كل جملة.
الاستخدام: python3 dialogue_splitter.py script.md [--voices voices.json] [--out request.txt]
voices.json اختياري: {"سامي": "طفل مصري متحمس", ...}
"""
import argparse, json, re, sys

DEFAULT_VOICES = {"سامي": "طفل مصري فضولي متحمس", "كريم": "شاب مصري ساخر",
    "منى": "بنت مصرية ذكية واثقة", "عم رجب": "عجوز مصري حكيم هادي",
    "تيتو": "مراهق مصري جبّان ظريف", "الهمس": "همس غامض هادي مش مرعب",
    "الظل": "صوت غامض هادي"}

NAMES = ["عم رجب", "سامي", "كريم", "منى", "تيتو", "الهمس", "الظل"]
def parse(text):
    lines = []
    for raw in text.splitlines():
        if raw.startswith("#") or "نصوص الصوت" in raw:
            continue
        for m in re.finditer(r"«([^»]+)»", raw):
            before = raw[:m.start()]
            who = None
            for n in NAMES:
                if n in before:
                    who = n  # آخر اسم قبل الاقتباس يفوز عملياً بترتيب القائمة
            if "همس" in before:
                who = "الهمس"
            if who:
                lines.append((who, m.group(1).strip()))
    return lines

def main():
    p = argparse.ArgumentParser(); p.add_argument("script")
    p.add_argument("--voices"); p.add_argument("--out")
    a = p.parse_args()
    text = open(a.script, encoding="utf-8").read()
    voices = dict(DEFAULT_VOICES)
    if a.voices: voices.update(json.load(open(a.voices, encoding="utf-8")))
    lines = parse(text)
    if not lines:
        print("مفيش حوار بصيغة «الشخصية: «النص»» في الملف."); sys.exit(1)
    out = ["محتاج فويس أوفر حوار كارتون مصري، ملف صوت واحد، أصوات مختلفة لكل شخصية، "
           "وكل جملة بعدها وقفة قصيرة، بالترتيب ده بالحرف:"]
    total = 0.0
    for who, line in lines:
        v = voices.get(who, "صوت مصري طبيعي")
        out.append(f"[{who}، {v}] {line}")
        total += max(1.2, len(line.split()) / 2.4) + 0.5  # ~2.4 كلمة/ث + وقفة
    out.append("ابعت الملف الصوتي نفسه هنا في الشات، ومتعملش نشر على أي قناة.")
    req = "\n".join(out)
    print(req)
    print(f"\n— {len(lines)} جملة، مدة تقديرية ~{total:.0f} ثانية (تقدير إيقاع كلام، مش قياس فعلي)")
    chars = {}
    for who, _ in lines: chars[who] = chars.get(who, 0) + 1
    print("توزيع الجمل:", "، ".join(f"{k}: {v}" for k, v in chars.items()))
    if a.out:
        open(a.out, "w", encoding="utf-8").write(req); print("اتكتب في", a.out)

if __name__ == "__main__":
    main()
