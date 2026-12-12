#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""يتعلم أفضل أوقات النشر من بياناتنا الفعلية (performance.json).

بيقرأ لقطات performance_tracker: لكل فيديو بيحسب مشاهدات/ساعة
(بين أول وآخر لقطة، أو آخر لقطة ÷ ساعاتها)، ويربطها بساعة النشر
لو متوفرة (published_at / publish_hour / type في بيانات الفيديو)،
ويجمع الأداء حسب فترة اليوم وحسب نوع المحتوى، ويقارن بالجدول
الافتراضي في posting_scheduler. عينة صغيرة = تحذير صريح وعدم
اعتماد النتيجة.

الاستخدام:
  python3 best_time_learner.py
  python3 best_time_learner.py --data /tmp/performance.json --json
"""
import argparse, json, os, statistics, sys
from collections import defaultdict

DEFAULTS = {"أذكار صباح": "07:00", "قصص": "20:00", "تلاوة": "21:00",
            "أذكار مساء": "22:00", "شورت عام": "13:00", "كوميديا": "21:30"}
BUCKETS = [(5, 9, "صباح بدري 05-09"), (9, 12, "صباح 09-12"),
           (12, 16, "ضهر 12-16"), (16, 19, "عصر 16-19"),
           (19, 22, "مساء ذروة 19-22"), (22, 24, "ليل 22-24"),
           (0, 5, "فجر 00-05")]


def bucket(hour):
    for lo, hi, name in BUCKETS:
        if lo <= hour < hi:
            return name
    return "غير معروف"


def views_per_hour(video):
    snaps = sorted(video.get("snapshots", []), key=lambda s: s["at_hours"])
    if not snaps:
        return None
    if len(snaps) >= 2:
        f, l = snaps[0], snaps[-1]
        h = l["at_hours"] - f["at_hours"]
        if h > 0:
            return (l["views"] - f["views"]) / h
    last = snaps[-1]
    return last["views"] / last["at_hours"] if last["at_hours"] > 0 else None


def publish_hour(video):
    if video.get("publish_hour") is not None:
        return int(video["publish_hour"]) % 24
    raw = video.get("published_at") or video.get("publish_time") or ""
    for sep in ("T", " "):
        if sep in str(raw):
            try:
                return int(str(raw).split(sep)[1][:2])
            except ValueError:
                pass
    return None


def learn(data):
    rows = []
    for title, v in data.get("videos", {}).items():
        vph = views_per_hour(v)
        if vph is None:
            continue
        rows.append({"title": title, "vph": round(vph, 1),
                     "hour": publish_hour(v), "type": v.get("type", "غير مصنف")})
    by_bucket, by_type = defaultdict(list), defaultdict(list)
    for r in rows:
        if r["hour"] is not None:
            by_bucket[bucket(r["hour"])].append(r["vph"])
        by_type[r["type"]].append(r["vph"])
    agg = lambda d: sorted(
        ({"key": k, "videos": len(v), "median_vph": round(statistics.median(v), 1),
          "avg_vph": round(statistics.mean(v), 1)} for k, v in d.items()),
        key=lambda x: -x["median_vph"])
    timed = sum(1 for r in rows if r["hour"] is not None)
    warnings = []
    if timed < 10:
        warnings.append(f"عينة صغيرة: {timed} فيديو بس بساعة نشر معروفة "
                        "(الاعتماد محتاج 10+ على الأقل، ويفضل أسبوعين نشر) — "
                        "النتيجة إرشادية ومتغيرش الجدول الافتراضي بناءً عليها لوحدها")
    if timed == 0:
        warnings.append("مفيش ساعة نشر في البيانات — سجّل published_at أو "
                        "publish_hour مع كل فيديو في performance.json، أو استورد "
                        "CSV ستوديو فيه وقت النشر")
    return {"videos_analyzed": len(rows), "with_publish_hour": timed,
            "by_time_bucket": agg(by_bucket), "by_type": agg(by_type),
            "default_schedule": DEFAULTS, "warnings": warnings, "rows": rows}


def main():
    p = argparse.ArgumentParser(description="تعلم أفضل أوقات النشر من بياناتنا")
    p.add_argument("--data", default=os.path.join(
        os.path.dirname(os.path.abspath(__file__)), "performance.json"))
    p.add_argument("--json", action="store_true")
    a = p.parse_args()
    if not os.path.exists(a.data):
        print(f"مفيش بيانات: {a.data} — سجّل لقطات الأول بـ performance_tracker",
              file=sys.stderr)
        return 1
    with open(a.data, encoding="utf-8") as f:
        result = learn(json.load(f))
    if a.json:
        print(json.dumps(result, ensure_ascii=False, indent=2)); return 0
    print(f"فيديوهات اتحللت: {result['videos_analyzed']} "
          f"(بساعة نشر معروفة: {result['with_publish_hour']})")
    for w in result["warnings"]:
        print("⚠️", w)
    print("\nالأداء حسب فترة النشر (مشاهدات/ساعة، وسيط):")
    for b in result["by_time_bucket"] or []:
        print(f" - {b['key']}: وسيط {b['median_vph']} من {b['videos']} فيديو")
    if not result["by_time_bucket"]:
        print(" - لا بيانات توقيت بعد")
    print("\nالأداء حسب النوع:")
    for t in result["by_type"]:
        d = DEFAULTS.get(t["key"], "—")
        print(f" - {t['key']}: وسيط {t['median_vph']} مشاهدة/ساعة "
              f"({t['videos']} فيديو) | الوقت الافتراضي الحالي {d}")
    print("\nالجدول الافتراضي يفضل زي ما هو لحد ما العينة تكبر وتثبت عكسه.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
