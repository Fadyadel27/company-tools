#!/usr/bin/env python3
"""مخطط حلقات سلسلة: حلقات + لقطات + دفعات توليد (حد 6/تشغيل) + شورتات + مواعيد.
الاستخدام: python3 episode_planner.py "المغامرات" --episodes "المغارة اللي بتنده,القصر المهجور,الهرم,المدينة تحت الأرض" --shots 18 --start 2026-12-13
"""
import argparse
from datetime import date, timedelta

def main():
    p = argparse.ArgumentParser(); p.add_argument("series")
    p.add_argument("--episodes", required=True, help="أسماء الحلقات مفصولة بفواصل")
    p.add_argument("--shots", type=int, default=18, help="لقطات كل حلقة (10ث/لقطة)")
    p.add_argument("--shorts", type=int, default=5, help="شورتات من كل حلقة")
    p.add_argument("--start", default=str(date.today()), help="تاريخ أول عرض YYYY-MM-DD")
    p.add_argument("--gap-days", type=int, default=7, help="أيام بين كل حلقة والتانية")
    p.add_argument("--batch", type=int, default=6, help="حد توليد الفيديو في التشغيل الواحد")
    a = p.parse_args()
    eps = [e.strip() for e in a.episodes.split(",") if e.strip()]
    start = date.fromisoformat(a.start)
    batches = -(-a.shots // a.batch)
    print(f"سلسلة «{a.series}» — {len(eps)} حلقات، كل حلقة {a.shots} لقطة "
          f"(~{a.shots*10}ث)، {batches} دفعات توليد/حلقة، {a.shorts} شورتات/حلقة\n")
    for i, ep in enumerate(eps):
        show = start + timedelta(days=a.gap_days * i)
        print(f"الحلقة {i+1}: «{ep}» — عرض {show} 20:00 القاهرة")
        for b in range(batches):
            lo, hi = b * a.batch + 1, min((b + 1) * a.batch, a.shots)
            print(f"  دفعة {b+1}: لقطات {lo}-{hi} (فحص فريمات 3 مرات + إصلاح دون سؤال)")
        print(f"  صوت الحوار من Instinct قبل التجميع، ثم {a.shorts} شورتات بعد العرض بيومين متباعدين")
    print(f"\nإجمالي: {len(eps)*a.shots} لقطة، {len(eps)*batches} دفعة توليد، "
          f"{len(eps)*a.shorts} شورت. آخر عرض: {start + timedelta(days=a.gap_days*(len(eps)-1))}")
    print("ملحوظة: المواعيد خطة إنتاج، وميزانية التوليد اليومية ممكن تزحلقها — راجع قبل الوعد بمعاد.")

if __name__ == "__main__":
    main()
