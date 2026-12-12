#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""تتبع أداء الفيديوهات بلقطات زمنية (24/48 ساعة...) وحساب النمو.

كل فيديو له لقطات: سجّل أرقامه بعد 24 ساعة وبعد 48 ساعة وهكذا،
والتقرير يحسب معدل النمو بين اللقطات وينبّهك لأفضل فيديو نمواً
عشان تزود من نوعه. التخزين JSON جنب الأداة (performance.json).

الاستخدام:
  python3 performance_tracker.py add "آية الكرسي" --views 1200 --likes 90 --at 24
  python3 performance_tracker.py add "آية الكرسي" --views 3100 --likes 210 --at 48
  python3 performance_tracker.py report
  python3 performance_tracker.py report --json
"""
import argparse, csv, json, os, re, sys
from datetime import datetime

PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "performance.json")


def load():
    if not os.path.exists(PATH):
        return {"videos": {}}
    try:
        with open(PATH, encoding="utf-8") as f:
            return json.load(f)
    except (json.JSONDecodeError, OSError):
        print(f"تحذير: {PATH} تالف — بدأنا من الصفر", file=sys.stderr)
        return {"videos": {}}


def save(data):
    with open(PATH, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def growth(video):
    """(نمو المشاهدات %، مشاهدات/ساعة) بين أول وآخر لقطة، أو None."""
    snaps = sorted(video["snapshots"], key=lambda s: s["at_hours"])
    if len(snaps) < 2:
        return None
    first, last = snaps[0], snaps[-1]
    hours = last["at_hours"] - first["at_hours"]
    if hours <= 0 or first["views"] <= 0:
        return None
    pct = (last["views"] - first["views"]) / first["views"] * 100
    per_hour = (last["views"] - first["views"]) / hours
    return pct, per_hour


# أعمدة تصدير تحليلات يوتيوب ستوديو (Table data.csv) بالإنجليزي والعربي
CSV_COLS = {
    "title": ("video title", "title", "عنوان الفيديو", "العنوان"),
    "views": ("views", "المشاهدات"),
    "likes": ("likes", "الإعجاب", "تسجيلات الإعجاب"),
    "comments": ("comments", "التعليقات"),
    "shares": ("shares", "المشاركات"),
    "subs": ("subscribers", "المشتركون", "المشتركين"),
    "published": ("video publish time", "publish time", "وقت نشر الفيديو",
                  "تاريخ النشر"),
    "id": ("content", "video id", "معرّف الفيديو"),
}


def _num(v):
    if v is None:
        return 0
    s = re.sub(r"[,%\s]", "", str(v))
    try:
        return int(float(s))
    except ValueError:
        return 0


def import_csv(path, at_hours=None):
    """استيراد CSV ستوديو → لقطات. يرجع (عدد الفيديوهات، قائمة عناوين)."""
    with open(path, encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    if not rows:
        return 0, []
    headers = {h.strip().lower(): h for h in rows[0] if h}
    col = {}
    for field, names in CSV_COLS.items():
        for n in names:
            if n in headers:
                col[field] = headers[n]; break
    if "title" not in col or "views" not in col:
        raise ValueError("الملف مش تصدير ستوديو معروف — لازم عمود عنوان "
                         "وعمود مشاهدات (Views). الأعمدة الموجودة: "
                         + "، ".join(headers))
    data = load()
    done = []
    for row in rows:
        title = str(row.get(col["title"], "")).strip()
        if not title or title.lower() in ("total", "الإجمالي"):
            continue
        at = at_hours
        if at is None and "published" in col:
            raw = str(row.get(col["published"], "")).strip()
            for fmt in ("%b %d, %Y", "%Y-%m-%d", "%d/%m/%Y", "%m/%d/%Y",
                        "%Y-%m-%d %H:%M:%S"):
                try:
                    pub = datetime.strptime(raw, fmt)
                    at = max(1.0, round(
                        (datetime.now() - pub).total_seconds() / 3600, 1))
                    break
                except ValueError:
                    continue
        if at is None:
            at = 24
        vid = str(row.get(col["id"], "")).strip() if "id" in col else ""
        url = f"https://youtu.be/{vid}" if re.fullmatch(r"[\w-]{11}", vid) else ""
        video = data["videos"].setdefault(title, {"url": url, "snapshots": []})
        if url:
            video["url"] = url
        video["snapshots"] = [s for s in video["snapshots"]
                              if s["at_hours"] != at]
        video["snapshots"].append({
            "at_hours": at, "views": _num(row.get(col["views"])),
            "likes": _num(row.get(col["likes"])) if "likes" in col else 0,
            "comments": _num(row.get(col["comments"])) if "comments" in col else 0,
            "shares": _num(row.get(col["shares"])) if "shares" in col else 0,
            "subs": _num(row.get(col["subs"])) if "subs" in col else 0,
            "recorded_at": datetime.now().isoformat(timespec="seconds"),
            "source": "youtube_studio_csv",
        })
        video["snapshots"].sort(key=lambda s: s["at_hours"])
        done.append(title)
    save(data)
    return len(done), done


def main():
    p = argparse.ArgumentParser(description="تتبع أداء الفيديوهات ونموها")
    sub = p.add_subparsers(dest="cmd", required=True)
    pa = sub.add_parser("add", help="تسجيل لقطة أرقام لفيديو")
    pa.add_argument("title")
    pa.add_argument("--views", type=int, required=True)
    pa.add_argument("--likes", type=int, default=0)
    pa.add_argument("--comments", type=int, default=0)
    pa.add_argument("--shares", type=int, default=0)
    pa.add_argument("--subs", type=int, default=0, help="مشتركين جدد من الفيديو")
    pa.add_argument("--at", type=float, default=24,
                    help="ساعات بعد النشر (24/48/72...) افتراضي 24")
    pa.add_argument("--url", default="")
    pr = sub.add_parser("report", help="تقرير النمو وأفضل فيديو")
    pr.add_argument("--json", action="store_true")
    pab = sub.add_parser("ab-add", help="تسجيل نسخة A/B (عنوان/صورة) لفيديو")
    pab.add_argument("video"); pab.add_argument("variant", choices=["A","B"])
    pab.add_argument("--label", default="", help="وصف النسخة: العنوان أو الصورة")
    pab.add_argument("--views", type=int, required=True)
    pab.add_argument("--likes", type=int, default=0)
    pab.add_argument("--at", type=float, default=24, help="ساعات بعد النشر")
    par = sub.add_parser("ab-report", help="مقارنة A/B وتحديد الفائز")
    par.add_argument("video", nargs="?", help="اسم الفيديو (اختياري: كل الاختبارات)")
    par.add_argument("--json", action="store_true")
    pi = sub.add_parser("import-csv",
                        help="استيراد تصدير تحليلات يوتيوب ستوديو (CSV)")
    pi.add_argument("file")
    pi.add_argument("--at", type=float, default=None,
                    help="ساعات بعد النشر لكل اللقطات (افتراضي: من تاريخ "
                         "النشر في الملف، أو 24)")
    a = p.parse_args()

    data = load()
    if a.cmd == "import-csv":
        if not os.path.isfile(a.file):
            print(f"خطأ: الملف مش موجود: {a.file}", file=sys.stderr)
            return 1
        try:
            n, titles = import_csv(a.file, a.at)
        except ValueError as e:
            print(f"خطأ: {e}", file=sys.stderr)
            return 1
        print(f"اتستوردت لقطات {n} فيديو من {a.file}:")
        for t in titles:
            print(f"  • {t}")
        print("شغّل report عشان تشوف النمو والأفضل")
        return 0
    if a.cmd == "add":
        if min(a.views, a.likes, a.comments, a.shares, a.subs) < 0 or a.at <= 0:
            print("خطأ: الأرقام والساعات لازم تكون موجبة", file=sys.stderr)
            return 1
        video = data["videos"].setdefault(
            a.title, {"url": a.url, "snapshots": []})
        if a.url:
            video["url"] = a.url
        video["snapshots"] = [s for s in video["snapshots"]
                              if s["at_hours"] != a.at]
        video["snapshots"].append({
            "at_hours": a.at, "views": a.views, "likes": a.likes,
            "comments": a.comments, "shares": a.shares, "subs": a.subs,
            "recorded_at": datetime.now().isoformat(timespec="seconds"),
        })
        video["snapshots"].sort(key=lambda s: s["at_hours"])
        save(data)
        print(f"اتسجلت لقطة «{a.title}» بعد {a.at:g} ساعة: "
              f"{a.views:,} مشاهدة (إجمالي لقطات الفيديو: "
              f"{len(video['snapshots'])})")
        return 0

    if a.cmd == "ab-add":
        if a.views < 0 or a.at <= 0:
            print("خطأ: الأرقام والساعات لازم تكون موجبة", file=sys.stderr)
            return 1
        test = data.setdefault("ab_tests", {}).setdefault(a.video, {})
        test[a.variant] = {"label": a.label, "views": a.views,
                           "likes": a.likes, "at_hours": a.at,
                           "recorded_at": datetime.now().isoformat(timespec="seconds")}
        save(data)
        print(f"اتسجلت نسخة {a.variant} لفيديو «{a.video}»: {a.views:,} مشاهدة "
              f"بعد {a.at:g} ساعة ({a.views/a.at:.1f}/ساعة)")
        return 0
    if a.cmd == "ab-report":
        tests = data.get("ab_tests", {})
        if a.video:
            tests = {a.video: tests[a.video]} if a.video in tests else {}
        if not tests:
            print("لسه مفيش اختبارات A/B — سجّل نسختين بأمر ab-add")
            return 0
        out = []
        for name, test in tests.items():
            if not all(v in test for v in ("A", "B")):
                out.append({"video": name, "status": "ناقص نسخة",
                            "have": sorted(test)})
                continue
            rates = {v: test[v]["views"] / test[v]["at_hours"] for v in "AB"}
            winner = max(rates, key=rates.get)
            loser = "B" if winner == "A" else "A"
            margin = ((rates[winner] - rates[loser]) / rates[loser] * 100
                      if rates[loser] else float("inf"))
            out.append({"video": name, "winner": winner,
                        "winner_label": test[winner]["label"],
                        "views_per_hour": {v: round(rates[v], 1) for v in "AB"},
                        "margin_pct": round(margin, 1) if margin != float("inf") else None,
                        "verdict": "فرق حاسم" if margin >= 20 else
                                   "فرق بسيط — استنى لقطة تانية" if margin >= 5 else
                                   "تعادل عملياً"})
        if a.json:
            print(json.dumps(out, ensure_ascii=False, indent=2))
            return 0
        for o in out:
            if o.get("status"):
                print(f"«{o['video']}»: {o['status']} (الموجود: {o['have']})")
            else:
                print(f"«{o['video']}»: الفائز {o['winner']} "
                      f"({o['winner_label'] or 'بدون وصف'}) — "
                      f"A={o['views_per_hour']['A']}/ساعة، B={o['views_per_hour']['B']}/ساعة"
                      + (f"، فرق {o['margin_pct']:+.1f}%" if o["margin_pct"] is not None else "")
                      + f" | {o['verdict']}")
        return 0
    videos = data["videos"]
    if not videos:
        print("لسه مفيش بيانات — ضيف أول لقطة بأمر add")
        return 0
    rows = []
    for title, video in videos.items():
        snaps = sorted(video["snapshots"], key=lambda s: s["at_hours"])
        last = snaps[-1]
        g = growth(video)
        eng = last["likes"] + last["comments"] + last["shares"]
        rows.append({
            "title": title, "url": video.get("url", ""),
            "snapshots": len(snaps), "last_at_hours": last["at_hours"],
            "views": last["views"], "subs": last["subs"],
            "engagement_pct": round(eng / last["views"] * 100, 2)
            if last["views"] else 0,
            "growth_pct": round(g[0], 1) if g else None,
            "views_per_hour": round(g[1], 1) if g else None,
        })
    rows.sort(key=lambda r: -r["views"])
    best_views = rows[0]
    grown = [r for r in rows if r["growth_pct"] is not None]
    best_growth = max(grown, key=lambda r: r["growth_pct"]) if grown else None
    if a.json:
        print(json.dumps({"videos": rows, "best_views": best_views["title"],
                          "best_growth": best_growth["title"]
                          if best_growth else None},
                         ensure_ascii=False, indent=2))
        return 0
    total = sum(r["views"] for r in rows)
    print(f"فيديوهات متتبعة: {len(rows)} | إجمالي آخر مشاهدات: {total:,}")
    for r in rows:
        line = (f" «{r['title']}» — {r['views']:,} مشاهدة "
                f"(بعد {r['last_at_hours']:g}س، {r['snapshots']} لقطة) "
                f"تفاعل {r['engagement_pct']}%")
        if r["growth_pct"] is not None:
            line += (f" | نمو {r['growth_pct']:+.1f}% "
                     f"({r['views_per_hour']:g} مشاهدة/ساعة)")
        if r["subs"]:
            line += f" | +{r['subs']} مشترك"
        print(line)
    print(f"\n🏆 الأعلى مشاهدات: «{best_views['title']}» "
          f"({best_views['views']:,})")
    if best_growth:
        print(f"📈 الأسرع نمواً: «{best_growth['title']}» "
              f"({best_growth['growth_pct']:+.1f}%) — زوّد من نوعه")
    else:
        print("📈 النمو: سجّل لقطة تانية (48 ساعة) لأي فيديو عشان يتحسب")
    return 0


if __name__ == "__main__":
    sys.exit(main())
