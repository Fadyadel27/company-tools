#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""كاتب السكربت: هيكل فيديو قصير بتوقيتات ثانية بثانية + عدد كلمات مستهدف لكل جزء.
الاستخدام: python3 script_writer.py "الموضوع" [--duration 30] [--style كوميدي|تعليمي|درامي]"""
import argparse, sys

STYLES = {
 "كوميدي": ["هوك: موقف مضحك/صادم", "تصعيد الموقف بمثال يومي", "المفاجأة أو الانقلاب",
            "سؤال للجمهور + CTA"],
 "تعليمي": ["هوك: سؤال أو رقم صادم", "شرح المشكلة ببساطة", "الحل خطوة بخطوة",
            "ملخص في جملة + CTA"],
 "درامي": ["هوك: لحظة توتر", "بناء الخلفية والمشاعر", "نقطة التحول", "رسالة ختامية + CTA"],
}
WPS = 2.2  # كلمات منطوقة في الثانية تقريباً بالعامية

def main():
    p = argparse.ArgumentParser(description="هيكل سكربت بتوقيتات")
    p.add_argument("topic")
    p.add_argument("--duration", type=int, default=30, help="المدة بالثواني (10-180)")
    p.add_argument("--style", choices=list(STYLES), default="تعليمي")
    a = p.parse_args()
    if not 10 <= a.duration <= 180:
        print("خطأ: المدة لازم بين 10 و180 ثانية", file=sys.stderr); return 1
    d = a.duration
    cuts = [(0, 3), (3, d // 2), (d // 2, d - 5), (d - 5, d)]
    print(f"سكربت «{a.topic}» — {d} ثانية — أسلوب {a.style}")
    print(f"إجمالي كلمات مستهدف: ~{int(d * WPS)} كلمة\n")
    for (s, e), part in zip(cuts, STYLES[a.style]):
        print(f"[{s:>3}-{e:>3}ث] {part} عن «{a.topic}» (~{int((e-s)*WPS)} كلمة)")
    print("\nقواعد: جمل قصيرة، كلمة مفتاحية في أول 3 ثواني، سؤال مفتوح في الآخر.")
    return 0

if __name__ == "__main__":
    sys.exit(main())
