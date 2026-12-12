#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""جدول نشر أسبوعي بأوقات ذروة مصر + توليد خطة بتوزيع أنواع محتوى.
الاستخدام: python3 posting_scheduler.py [--posts-per-day 2] [--start 2026-12-13]"""
import argparse, sys
from datetime import date, timedelta

DAYS = ["الاثنين", "الثلاثاء", "الأربعاء", "الخميس", "الجمعة", "السبت", "الأحد"]
SLOTS = ["13:00", "21:00", "22:30"]  # ذروات تقريبية للمشاهدة في مصر
TYPES = ["فيديو قصير (هوك قوي)", "ميمز/كوميديا", "فيديو تعليمي", "سؤال تفاعلي للجمهور"]

def main():
    p = argparse.ArgumentParser(description="خطة نشر أسبوعية")
    p.add_argument("--posts-per-day", type=int, default=2, choices=[1, 2, 3])
    p.add_argument("--start", help="تاريخ البداية YYYY-MM-DD (افتراضي: النهاردة)")
    a = p.parse_args()
    try:
        start = date.fromisoformat(a.start) if a.start else date.today()
    except ValueError:
        print("خطأ: صيغة التاريخ لازم YYYY-MM-DD", file=sys.stderr); return 1
    print("خطة نشر أسبوع — توقيت القاهرة")
    for i in range(7):
        d = start + timedelta(days=i)
        slots = SLOTS[:a.posts_per_day]
        kinds = [TYPES[(i + j) % len(TYPES)] for j in range(a.posts_per_day)]
        line = " | ".join(f"{s} {k}" for s, k in zip(slots, kinds))
        print(f"{DAYS[d.weekday()]} {d.isoformat()}: {line}")
    print("\nملحوظة: الأوقات تقريبية؛ راجع إحصائيات صفحتك وعدّل على أساسها.")
    return 0

if __name__ == "__main__":
    sys.exit(main())
