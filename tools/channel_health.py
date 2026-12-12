#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""تقرير صحة قناة يوتيوب من CSV ستوديو أو إدخال يدوي.

من تصدير تحليلات ستوديو (Table data.csv) أو JSON يدوي: إجمالي
مشاهدات، مشتركين جدد، أفضل/أضعف فيديو، نسبة شورتس/طويل
(من المدة أو #Shorts في العنوان)، متوسط تفاعل، وتوصيات أسبوع
مبنية على الأرقام — مع تنبيه لو البيانات قليلة.

الاستخدام:
  python3 channel_health.py studio_export.csv
  python3 channel_health.py --manual videos.json   # [{title,views,subs,duration_sec}]
  python3 channel_health.py studio_export.csv --json
"""
import argparse, csv, json, re, statistics, sys

COLS = {"title": ("video title", "title", "عنوان الفيديو", "العنوان"),
        "views": ("views", "المشاهدات"), "likes": ("likes", "الإعجاب"),
        "comments": ("comments", "التعليقات"),
        "subs": ("subscribers", "المشتركون", "المشتركين"),
        "duration": ("duration", "average view duration", "المدة")}


def _num(v):
    try:
        return int(float(re.sub(r"[,%\s]", "", str(v or 0))))
    except ValueError:
        return 0


def _dur(v):
    s = str(v or "").strip()
    if re.fullmatch(r"\d+:\d{2}(:\d{2})?", s):
        parts = [int(x) for x in s.split(":")]
        return parts[0] * 60 + parts[1] if len(parts) == 2 else \
            parts[0] * 3600 + parts[1] * 60 + parts[2]
    return _num(s)


def from_csv(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    if not rows:
        return []
    headers = {h.strip().lower(): h for h in rows[0] if h}
    col = {k: next((headers[n] for n in names if n in headers), None)
           for k, names in COLS.items()}
    if not col["title"] or not col["views"]:
        raise ValueError("الملف مش تصدير ستوديو معروف — لازم عنوان ومشاهدات")
    out = []
    for r in rows:
        title = str(r.get(col["title"], "")).strip()
        if not title or title.lower() in ("total", "الإجمالي"):
            continue
        out.append({"title": title, "views": _num(r.get(col["views"])),
                    "likes": _num(r.get(col["likes"])) if col["likes"] else 0,
                    "comments": _num(r.get(col["comments"])) if col["comments"] else 0,
                    "subs": _num(r.get(col["subs"])) if col["subs"] else 0,
                    "duration_sec": _dur(r.get(col["duration"])) if col["duration"] else 0})
    return out


def is_short(v):
    return (0 < v["duration_sec"] <= 180
            or "#shorts" in v["title"].lower() or "#شورتس" in v["title"])


def health(videos):
    if not videos:
        return {"error": "مفيش فيديوهات في البيانات"}
    shorts = [v for v in videos if is_short(v)]
    longs = [v for v in videos if not is_short(v)]
    total_views = sum(v["views"] for v in videos)
    total_subs = sum(v["subs"] for v in videos)
    best = max(videos, key=lambda v: v["views"])
    worst = min(videos, key=lambda v: v["views"])
    eng = [((v["likes"] + v["comments"]) / v["views"] * 100)
           for v in videos if v["views"] > 0]
    avg = lambda xs: round(statistics.mean([v["views"] for v in xs])) if xs else 0
    recs = []
    if len(videos) < 5:
        recs.append("بيانات قليلة (<5 فيديو) — التوصيات إرشادية لحد ما النشر ينتظم")
    if shorts and longs:
        recs.append(f"الشورتس متوسطها {avg(shorts)} مشاهدة مقابل الطويل "
                    f"{avg(longs)} — " + ("زوّد شورتس تجيب مشاهدات وحوّلها "
                    "لمشتركين بCTA" if avg(shorts) > avg(longs) else
                    "الطويل بيشد أكتر، خلي الشورتس بوابة ليه"))
    if total_views and total_subs / max(total_views, 1) < 0.002:
        recs.append("تحويل المشاهدات لمشتركين ضعيف — CTA اشتراك واضح في "
                    "أول الفيديو وآخره + تثبيت كومنت")
    recs.append(f"كرر زاوية الأفضل «{best['title']}» بسلسلة/جزء تاني "
                "بنفس الهوك قبل ما تغيّر النيش")
    if worst["views"] < 0.2 * (statistics.median([v['views'] for v in videos]) or 1):
        recs.append(f"راجع عنوان/صورة الأضعف «{worst['title']}» — ممكن "
                    "يتعاد تغليفه بدل ما يتدفن")
    return {"videos": len(videos), "shorts": len(shorts), "long": len(longs),
            "total_views": total_views, "new_subscribers": total_subs,
            "median_views": round(statistics.median([v['views'] for v in videos])),
            "avg_views_shorts": avg(shorts), "avg_views_long": avg(longs),
            "avg_engagement_pct": round(statistics.mean(eng), 2) if eng else 0,
            "best": best, "worst": worst, "recommendations": recs}


def main():
    p = argparse.ArgumentParser(description="تقرير صحة قناة يوتيوب")
    p.add_argument("file", nargs="?", help="CSV تصدير ستوديو")
    p.add_argument("--manual", help="JSON يدوي: قائمة فيديوهات")
    p.add_argument("--json", action="store_true")
    a = p.parse_args()
    try:
        if a.manual:
            with open(a.manual, encoding="utf-8") as f:
                videos = json.load(f)
        elif a.file:
            videos = from_csv(a.file)
        else:
            p.error("اديني CSV ستوديو أو --manual videos.json")
    except (OSError, ValueError, json.JSONDecodeError) as e:
        print("خطأ:", e, file=sys.stderr); return 1
    r = health(videos)
    if a.json or "error" in r:
        print(json.dumps(r, ensure_ascii=False, indent=2))
        return 0 if "error" not in r else 1
    print(f"صحة القناة: {r['videos']} فيديو ({r['shorts']} شورتس / "
          f"{r['long']} طويل) | مشاهدات {r['total_views']:,} | "
          f"مشتركين جدد {r['new_subscribers']:,}")
    print(f"وسيط المشاهدات {r['median_views']:,} | متوسط شورتس "
          f"{r['avg_views_shorts']:,} | متوسط طويل {r['avg_views_long']:,} | "
          f"تفاعل {r['avg_engagement_pct']}%")
    print(f"🏆 الأفضل: {r['best']['title']} ({r['best']['views']:,} مشاهدة)")
    print(f"📉 الأضعف: {r['worst']['title']} ({r['worst']['views']:,} مشاهدة)")
    print("\nتوصيات الأسبوع:")
    for rec in r["recommendations"]:
        print(" -", rec)
    return 0


if __name__ == "__main__":
    sys.exit(main())
