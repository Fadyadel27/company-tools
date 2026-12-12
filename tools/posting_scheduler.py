#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""جدولة نشر ذكية حسب نوع المحتوى — توقيت القاهرة.

كل نوع محتوى له وقته الطبيعي اللي الجمهور بيطلبه فيه:
أذكار الصباح 7ص، أذكار المساء/النوم 10م، قصص 8م، تلاوة 9م،
ويوم الجمعة سورة الكهف الصبح. الخطة الأسبوعية بتوزع الأنواع
على الأيام وتطلع جدول جاهز للجدولة في يوتيوب ستوديو.

الاستخدام:
  python3 posting_scheduler.py                 # خطة أسبوع من النهاردة
  python3 posting_scheduler.py --start 2026-12-13
  python3 posting_scheduler.py --type قصص      # أفضل وقت لنوع واحد
  python3 posting_scheduler.py --json
"""
import argparse, json, sys
from datetime import date, timedelta

DAYS = ["الاثنين", "الثلاثاء", "الأربعاء", "الخميس",
        "الجمعة", "السبت", "الأحد"]

# نوع المحتوى: (الوقت بتوقيت القاهرة، ليه الوقت ده)
SLOTS = {
    "أذكار صباح": ("07:00", "الناس بتفتح أذكار الصباح أول ما تصحى"),
    "تلاوة": ("21:00", "ذروة مشاهدة المساء"),
    "أذكار مساء": ("22:00", "أذكار المساء وقبل النوم"),
    "قصص": ("20:00", "وقت العيلة والتصفح الطويل"),
    "شورت عام": ("13:00", "ذروة ضهرية للشورتس"),
    "كوميديا": ("21:30", "ذروة سهرة"),
}

# توزيع أسبوعي ثابت لقناة دينية: شورت صباحي + شورت ليلي يومياً
# + قصة أسبوعية، والجمعة كهف بدل أذكار الصباح.
WEEK_PLAN = [
    ("أذكار صباح", "أذكار مساء"),   # الاثنين
    ("أذكار صباح", "تلاوة"),        # الثلاثاء
    ("أذكار صباح", "أذكار مساء"),   # الأربعاء
    ("أذكار صباح", "تلاوة"),        # الخميس
    ("سورة الكهف (جمعة)", "قصص"),   # الجمعة
    ("أذكار صباح", "قصص"),          # السبت
    ("أذكار صباح", "أذكار مساء"),   # الأحد
]
FRIDAY_SLOT = ("08:00", "سورة الكهف صباح الجمعة — بحث أسبوعي ثابت")


def slot_for(kind):
    if kind.startswith("سورة الكهف"):
        return FRIDAY_SLOT
    return SLOTS[kind]


def week_plan(start):
    plan = []
    for i in range(7):
        d = start + timedelta(days=i)
        items = []
        for kind in WEEK_PLAN[d.weekday()]:
            time, why = slot_for(kind)
            items.append({"time_cairo": time, "type": kind, "why": why})
        plan.append({"date": d.isoformat(), "day": DAYS[d.weekday()],
                     "posts": items})
    return plan


def main():
    p = argparse.ArgumentParser(description="جدولة نشر حسب نوع المحتوى")
    p.add_argument("--start", help="تاريخ البداية YYYY-MM-DD (افتراضي: النهاردة)")
    p.add_argument("--type", choices=list(SLOTS),
                   help="أفضل وقت لنوع محتوى واحد بس")
    p.add_argument("--json", action="store_true")
    a = p.parse_args()

    if a.type:
        time, why = SLOTS[a.type]
        if a.json:
            print(json.dumps({"type": a.type, "time_cairo": time, "why": why},
                             ensure_ascii=False, indent=2))
        else:
            print(f"{a.type}: انشر {time} بتوقيت القاهرة — {why}")
        return 0

    try:
        start = date.fromisoformat(a.start) if a.start else date.today()
    except ValueError:
        print("خطأ: صيغة التاريخ لازم YYYY-MM-DD", file=sys.stderr)
        return 1
    plan = week_plan(start)
    if a.json:
        print(json.dumps(plan, ensure_ascii=False, indent=2))
        return 0
    print("خطة نشر أسبوع — كل الأوقات بتوقيت القاهرة (Africa/Cairo)")
    for day in plan:
        line = " | ".join(f"{x['time_cairo']} {x['type']}"
                           for x in day["posts"])
        print(f"{day['day']} {day['date']}: {line}")
    print("\nملحوظة: الأوقات مبنية على عادات جمهور المحتوى الديني؛ "
          "راجع «وقت نشاط الجمهور» في يوتيوب ستوديو بعد أسبوعين وعدّل.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
