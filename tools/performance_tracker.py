#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""تتبع أداء الفيديوهات: إضافة/تقرير بمتوسطات وأفضل فيديو ونسبة تفاعل.
الاستخدام:
  python3 performance_tracker.py add "العنوان" --views 10000 --likes 500 --comments 80 --shares 40
  python3 performance_tracker.py report"""
import argparse, csv, os, sys
from datetime import date

PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "performance.csv")
FIELDS = ["date", "title", "views", "likes", "comments", "shares"]

def load():
    if not os.path.exists(PATH): return []
    with open(PATH, encoding="utf-8") as f:
        return list(csv.DictReader(f))

def main():
    p = argparse.ArgumentParser(description="تتبع أداء الفيديوهات")
    sub = p.add_subparsers(dest="cmd", required=True)
    pa = sub.add_parser("add"); pa.add_argument("title")
    for k in ("views", "likes", "comments", "shares"):
        pa.add_argument(f"--{k}", type=int, default=0)
    sub.add_parser("report")
    a = p.parse_args()
    if a.cmd == "add":
        if min(a.views, a.likes, a.comments, a.shares) < 0:
            print("خطأ: الأرقام ما تكونش سالبة", file=sys.stderr); return 1
        new = not os.path.exists(PATH)
        with open(PATH, "a", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=FIELDS)
            if new: w.writeheader()
            w.writerow({"date": date.today().isoformat(), "title": a.title,
                        "views": a.views, "likes": a.likes,
                        "comments": a.comments, "shares": a.shares})
        print(f"اتسجل «{a.title}» في {PATH}")
        return 0
    rows = load()
    if not rows:
        print("لسه مفيش بيانات — ضيف أول فيديو بأمر add"); return 0
    def num(r, k):
        try: return int(r.get(k) or 0)
        except ValueError: return 0
    n = len(rows)
    tot_v = sum(num(r, "views") for r in rows)
    eng = sum(num(r, "likes") + num(r, "comments") + num(r, "shares") for r in rows)
    best = max(rows, key=lambda r: num(r, "views"))
    print(f"فيديوهات مسجلة: {n}")
    print(f"إجمالي المشاهدات: {tot_v:,} | المتوسط: {tot_v // n:,}")
    print(f"نسبة التفاعل الكلية: {eng / tot_v * 100:.2f}%" if tot_v else "نسبة التفاعل: —")
    print(f"أفضل فيديو: «{best['title']}» ({num(best,'views'):,} مشاهدة)")
    print("\nآخر 5:")
    for r in rows[-5:]:
        v = num(r, "views")
        e = num(r, "likes") + num(r, "comments") + num(r, "shares")
        print(f" {r['date']} «{r['title']}» — {v:,} مشاهدة، تفاعل {e / v * 100:.1f}%" if v
              else f" {r['date']} «{r['title']}» — 0 مشاهدة")
    return 0

if __name__ == "__main__":
    sys.exit(main())
