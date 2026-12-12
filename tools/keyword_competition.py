#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""تقدير منافسة كلمة مفتاحية من عمق اقتراحات بحث يوتيوب.

بيسأل autocomplete عن الكلمة وتوسيعاتها وبيقيس: عدد الاقتراحات
الفريدة، عمق التوسيعات اللي رجعت نتائج، متوسط طول العبارات،
ونسبة العبارات الطويلة (long-tail). كلما زاد العمق والتنوع زادت
المنافسة المتوقعة — وكلما طالت العبارة قلّت منافستها المباشرة.

⚠️ ده بديل تقريبي معلن: مش حجم بحث حقيقي ولا عدد فيديوهات منافسة
(ده محتاج vidIQ/TubeBuddy). ينفع للمقارنة النسبية بين كلمات.

الاستخدام:
  python3 keyword_competition.py "آية الكرسي" "أصحاب الكهف"
  python3 keyword_competition.py "آية الكرسي" --json
"""
import argparse, json, statistics, sys, urllib.parse, urllib.request

ENDPOINT = "https://suggestqueries.google.com/complete/search"
EXPANSIONS = ["", " بصوت", " مكررة", " كاملة", " قبل النوم", " للاطفال",
              " شرح", " فضل"]


def fetch(query, timeout=8):
    url = (f"{ENDPOINT}?client=youtube&ds=yt&hl=ar&gl=EG"
           f"&q={urllib.parse.quote(query)}")
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    raw = urllib.request.urlopen(req, timeout=timeout).read().decode("utf-8", "replace")
    data = json.loads(raw[raw.find("(") + 1:raw.rfind(")")])
    return [i[0].strip() for i in data[1] if i and i[0]]


def analyze(keyword):
    seen, per_expansion = set(), {}
    for exp in EXPANSIONS:
        try:
            sugs = fetch(keyword + exp)
        except Exception:
            sugs = []
        per_expansion[exp.strip() or "(الأصل)"] = len(sugs)
        seen.update(s.lower() for s in sugs)
    phrases = sorted(seen)
    if not phrases:
        return {"keyword": keyword, "error": "لا اقتراحات — شبكة أو كلمة نادرة جداً"}
    lengths = [len(p.split()) for p in phrases]
    depth = sum(1 for n in per_expansion.values() if n > 0)
    long_tail = sum(1 for n in lengths if n >= 4) / len(lengths)
    # درجة منافسة 0-100: عمق وعدد اقتراحات يزودوها، long-tail يقللها
    score = min(100, round(
        min(len(phrases), 60) / 60 * 45 + depth / len(EXPANSIONS) * 35
        + (1 - long_tail) * 20))
    level = ("عالية" if score >= 70 else "متوسطة" if score >= 45 else "منخفضة")
    easiest = sorted(phrases, key=lambda p: -len(p.split()))[:5]
    return {"keyword": keyword, "competition_score": score, "level": level,
            "unique_suggestions": len(phrases), "expansions_with_results":
            f"{depth}/{len(EXPANSIONS)}", "avg_phrase_words":
            round(statistics.mean(lengths), 1),
            "long_tail_ratio": round(long_tail, 2),
            "easiest_long_tail_phrases": easiest,
            "per_expansion": per_expansion,
            "note": "تقدير من عمق autocomplete — مش حجم بحث حقيقي"}


def main():
    p = argparse.ArgumentParser(description="تقدير منافسة كلمة مفتاحية (تقريبي)")
    p.add_argument("keywords", nargs="+")
    p.add_argument("--json", action="store_true")
    a = p.parse_args()
    results = [analyze(k.strip()) for k in a.keywords if k.strip()]
    if a.json:
        print(json.dumps(results, ensure_ascii=False, indent=2)); return 0
    for r in results:
        if "error" in r:
            print(f"«{r['keyword']}»: {r['error']}"); continue
        print(f"«{r['keyword']}» — منافسة تقديرية {r['competition_score']}/100 "
              f"({r['level']})")
        print(f"  اقتراحات فريدة: {r['unique_suggestions']} | توسيعات ناجحة: "
              f"{r['expansions_with_results']} | متوسط طول العبارة: "
              f"{r['avg_phrase_words']} كلمة | long-tail: {r['long_tail_ratio']}")
        print("  عبارات أطول = منافسة مباشرة أقل غالباً:")
        for e in r["easiest_long_tail_phrases"]:
            print("   -", e)
    print("\n⚠️ درجة تقديرية من عمق الاقتراحات للمقارنة النسبية — "
          "مش حجم بحث ولا عدد منافسين حقيقي.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
