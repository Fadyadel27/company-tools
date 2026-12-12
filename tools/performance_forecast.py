#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""توقع أداء فيديو قبل النشر من الهوك والعنوان والصورة ووقت النشر.

بيجمع درجات الأدوات التانية: قوة الهوك (hook_generator)،
جودة العنوان (طول/كلمة مفتاحية بدري/رقم/سؤال)، درجة الصورة
المصغرة (thumbnail_analyzer)، وملاءمة وقت النشر لنوع المحتوى
(posting_scheduler). الناتج درجة 0-100 وتفسير كل عامل.

الاستخدام:
  python3 performance_forecast.py --title "ناموا 309 سنة وصحيوا في زمن تاني! | قصة أصحاب الكهف كاملة" \\
      --hook "ناموا 309 سنة وصحيوا في زمن تاني!" --thumb thumb.jpg \\
      --type قصص --time 20:00 --keyword "أصحاب الكهف"

حد صريح: الدرجة تقديرية مبنية على قواعد عامة، مش تنبؤ بمشاهدات —
مفيش أداة تعرف خوارزمية يوتيوب. قيمتها مقارنة نسختين قبل النشر
واكتشاف عامل ضعيف بدري، وبعد أسبوعين بيانات حقيقية نعاير الأوزان.
"""
import argparse, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def title_score(title, keyword):
    s, notes = 40, []
    n = len(title)
    if n <= 60:
        s += 20; notes.append(f"طول العنوان {n} حرف — بيظهر كامل في البحث")
    elif n <= 70:
        s += 12; notes.append(f"طول العنوان {n} حرف — على الحد، ممكن يتقص في الموبايل")
    elif n <= 100:
        s += 4; notes.append(f"طول العنوان {n} حرف — هيتقطع، اختصره")
    else:
        notes.append(f"طول العنوان {n} حرف — فوق حد يوتيوب 100")
    if keyword:
        pos = title.find(keyword)
        if pos == 0:
            s += 20; notes.append("الكلمة المفتاحية في أول العنوان — ممتاز للبحث")
        elif 0 < pos <= 30:
            s += 14; notes.append("الكلمة المفتاحية بدري في العنوان")
        elif pos > 30:
            s += 6; notes.append("الكلمة المفتاحية متأخرة — قدّمها")
        else:
            notes.append(f"الكلمة المفتاحية «{keyword}» مش في العنوان أصلاً")
    else:
        s += 10; notes.append("مفيش كلمة مفتاحية محددة — مرّر --keyword لتقييم أدق")
    if any(c.isdigit() for c in title):
        s += 10; notes.append("فيه رقم في العنوان — بيلفت العين")
    if "؟" in title or "?" in title or "!" in title:
        s += 5; notes.append("فيه علامة استفهام/تعجب — فضول أعلى")
    if "|" in title or ":" in title:
        s += 5; notes.append("فيه فاصل — العنوان متقسم ومقروء بسرعة")
    return min(100, s), notes


def time_score(kind, time_str):
    from posting_scheduler import SLOTS, slot_for
    if kind not in SLOTS and not kind.startswith("سورة الكهف"):
        return 50, [f"نوع «{kind}» مش معروف — الدرجة محايدة"]
    best, why = slot_for(kind)
    if not time_str:
        return 70, [f"من غير وقت محدد — الأفضل لـ{kind}: {best} ({why})"]
    def mins(t):
        h, m = t.split(":"); return int(h) * 60 + int(m)
    diff = abs(mins(time_str) - mins(best))
    diff = min(diff, 1440 - diff)
    if diff == 0:
        return 100, [f"وقت النشر {time_str} هو الأفضل لـ{kind} — {why}"]
    if diff <= 60:
        return 85, [f"وقت النشر {time_str} قريب من الأفضل {best} لـ{kind}"]
    if diff <= 180:
        return 60, [f"وقت النشر {time_str} بعيد عن الأفضل {best} لـ{kind} ({why})"]
    return 35, [f"وقت النشر {time_str} ضد عادة جمهور {kind} — الأفضل {best}"]


def forecast(title, hook, thumb, kind, time_str, keyword):
    from hook_generator import score as hook_score
    factors = []
    hs = hook_score(hook) if hook else 50
    factors.append(("الهوك", hs, 0.30,
                    [f"قوة الهوك {hs}/100 من hook_generator"]
                    if hook else ["مفيش هوك محدد — درجة محايدة"]))
    ts, tn = title_score(title, keyword)
    factors.append(("العنوان", ts, 0.30, tn))
    if thumb and os.path.isfile(thumb):
        from thumbnail_analyzer import analyze
        r = analyze(thumb)
        factors.append(("الصورة المصغرة", r["score"], 0.25,
                        r["recommendations"]))
    else:
        factors.append(("الصورة المصغرة", 50, 0.25,
                        ["مفيش صورة محددة — درجة محايدة، مرّر --thumb"]))
    xs, xn = time_score(kind, time_str)
    factors.append(("وقت النشر", xs, 0.15, xn))
    total = round(sum(s * w for _n, s, w, _notes in factors))
    verdict = ("جاهز للنشر — العوامل كلها قوية" if total >= 80 else
               "كويس — صلّح أضعف عامل قبل النشر" if total >= 65 else
               "متوسط — فيه عامل أو اتنين بيشدّوه لتحت" if total >= 50 else
               "ضعيف — راجع الهوك والعنوان والصورة قبل ما تنشر")
    return {"score": total, "verdict": verdict,
            "factors": [{"name": n, "score": s, "weight": w, "notes": notes}
                        for n, s, w, notes in factors],
            "disclaimer": "درجة تقديرية بقواعد عامة، مش تنبؤ بمشاهدات"}


def main():
    p = argparse.ArgumentParser(description="توقع أداء قبل النشر (تقديري)")
    p.add_argument("--title", required=True)
    p.add_argument("--hook", default="")
    p.add_argument("--thumb", default="")
    p.add_argument("--type", default="قصص", help="نوع المحتوى (قصص/تلاوة/...)")
    p.add_argument("--time", default="", help="وقت النشر HH:MM بتوقيت القاهرة")
    p.add_argument("--keyword", default="")
    p.add_argument("--json", action="store_true")
    a = p.parse_args()
    r = forecast(a.title, a.hook, a.thumb, a.type, a.time, a.keyword)
    if a.json:
        print(json.dumps(r, ensure_ascii=False, indent=2)); return 0
    print(f"درجة الجاهزية التقديرية: {r['score']}/100 — {r['verdict']}")
    for f in r["factors"]:
        print(f"\n{f['name']}: {f['score']}/100 (وزن {int(f['weight']*100)}%)")
        for note in f["notes"]:
            print(f"  • {note}")
    weak = min(r["factors"], key=lambda f: f["score"])
    print(f"\nأضعف عامل: {weak['name']} ({weak['score']}/100) — ابدأ بيه")
    print(f"ملحوظة: {r['disclaimer']}.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
