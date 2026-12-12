#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""تقرير أسبوعي عربي جاهز للإرسال من بيانات متتبع الأداء + خطة الأسبوع الجاي.

بيقرأ performance.json (لقطات performance_tracker)، يلخص: إجمالي
المشاهدات، أفضل فيديو، أسرع نمو، فائز اختبارات A/B، وتوصيات
عملية، وبعدين خطة نشر الأسبوع الجاي من posting_scheduler.
الإخراج ماركداون عربي يتنسخ ويتبعت على طول.

الاستخدام:
  python3 weekly_report.py                    # تقرير الأسبوع الحالي
  python3 weekly_report.py --data performance.json --start 2026-12-14
  python3 weekly_report.py -o report.md
"""
import argparse, json, os, sys
from datetime import date, timedelta
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def load(path):
    if not os.path.exists(path):
        return {"videos": {}}
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def build(data, start):
    from performance_tracker import growth
    from posting_scheduler import week_plan
    lines = [f"# تقرير الأسبوع — {start.isoformat()}",
             "", "## أرقام الفيديوهات المتتبعة"]
    videos = data.get("videos", {})
    rows = []
    for title, video in videos.items():
        snaps = sorted(video.get("snapshots", []), key=lambda s: s["at_hours"])
        if not snaps:
            continue
        last, g = snaps[-1], growth(video)
        eng = last.get("likes", 0) + last.get("comments", 0) + last.get("shares", 0)
        rows.append({"title": title, "views": last["views"],
                     "at": last["at_hours"], "subs": last.get("subs", 0),
                     "eng_pct": round(eng / last["views"] * 100, 2)
                     if last["views"] else 0,
                     "growth_pct": round(g[0], 1) if g else None,
                     "per_hour": round(g[1], 1) if g else None})
    rows.sort(key=lambda r: -r["views"])
    recs = []
    if not rows:
        lines.append("لسه مفيش لقطات مسجلة — سجّل أرقام أول فيديو "
                     "بـ performance_tracker بعد 24 ساعة من نشره.")
        recs.append("ابدأ تسجيل لقطات 24/48 ساعة لكل فيديو جديد")
    else:
        total = sum(r["views"] for r in rows)
        subs = sum(r["subs"] for r in rows)
        lines.append(f"فيديوهات متتبعة: {len(rows)} | إجمالي آخر مشاهدات: "
                     f"{total:,} | مشتركين جدد من الفيديوهات: +{subs}")
        lines.append("")
        for r in rows:
            line = (f"- «{r['title']}» — {r['views']:,} مشاهدة "
                    f"(بعد {r['at']:g}س) تفاعل {r['eng_pct']}%")
            if r["growth_pct"] is not None:
                line += f" | نمو {r['growth_pct']:+.1f}% ({r['per_hour']:g}/ساعة)"
            if r["subs"]:
                line += f" | +{r['subs']} مشترك"
            lines.append(line)
        best = rows[0]
        lines += ["", f"🏆 الأعلى مشاهدات: «{best['title']}» ({best['views']:,})"]
        grown = [r for r in rows if r["growth_pct"] is not None]
        if grown:
            fast = max(grown, key=lambda r: r["growth_pct"])
            lines.append(f"📈 الأسرع نمواً: «{fast['title']}» "
                         f"({fast['growth_pct']:+.1f}%)")
            recs.append(f"زوّد من نوع «{fast['title']}» — هو الأسرع نمواً")
        else:
            recs.append("سجّل لقطة 48 ساعة عشان النمو يتحسب الأسبوع الجاي")
        weak = rows[-1]
        if len(rows) > 1:
            recs.append(f"راجع هوك/صورة «{weak['title']}» — الأقل مشاهدات")
    tests = data.get("ab_tests", {})
    decided = []
    for name, test in tests.items():
        if all(v in test for v in ("A", "B")):
            rates = {v: test[v]["views"] / test[v]["at_hours"] for v in "AB"}
            win = max(rates, key=rates.get)
            decided.append(f"- «{name}»: الفائز {win} "
                           f"({test[win].get('label') or 'بدون وصف'}) "
                           f"{rates[win]:.1f} مشاهدة/ساعة")
    if decided:
        lines += ["", "## اختبارات A/B"] + decided
        recs.append("طبّق صيغة النسخة الفائزة في عناوين/صور الأسبوع الجاي")
    lines += ["", "## خطة نشر الأسبوع الجاي (بتوقيت القاهرة)"]
    for day in week_plan(start + timedelta(days=7)):
        posts = " | ".join(f"{x['time_cairo']} {x['type']}"
                           for x in day["posts"])
        lines.append(f"- {day['day']} {day['date']}: {posts}")
    recs.append("راجع كلمات الترند اليومية بـ trend_alert قبل كل نشر")
    lines += ["", "## توصيات الأسبوع الجاي"]
    lines += [f"- {r}" for r in recs]
    lines += ["", "ملحوظة: الأرقام من لقطات مسجلة يدوياً/مستوردة؛ "
              "شدّها من يوتيوب ستوديو وحدّث اللقطات قبل التقرير الجاي."]
    return "\n".join(lines) + "\n"


def main():
    p = argparse.ArgumentParser(description="تقرير أسبوعي عربي جاهز للإرسال")
    here = os.path.dirname(os.path.abspath(__file__))
    p.add_argument("--data", default=os.path.join(here, "performance.json"))
    p.add_argument("--start", help="بداية الأسبوع YYYY-MM-DD (افتراضي النهاردة)")
    p.add_argument("-o", "--output", help="اكتب التقرير في ملف بدل الشاشة")
    a = p.parse_args()
    try:
        start = date.fromisoformat(a.start) if a.start else date.today()
    except ValueError:
        print("خطأ: صيغة التاريخ لازم YYYY-MM-DD", file=sys.stderr); return 1
    report = build(load(a.data), start)
    if a.output:
        with open(a.output, "w", encoding="utf-8") as f:
            f.write(report)
        print(f"اتكتب التقرير في {a.output}")
    else:
        print(report)
    return 0


if __name__ == "__main__":
    sys.exit(main())
