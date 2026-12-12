#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""تنبيه ترند يومي: مواضيع دينية/قصصية طالعة في بحث يوتيوب النهاردة.

بيسأل اقتراحات بحث يوتيوب (autocomplete، مصر/عربي) عن بذور دينية
بتوسيعات زمنية (اليوم/الليلة/الجمعة/قبل النوم) ويرتّب العبارات
حسب تكرار ظهورها وقربها من أول الاقتراحات، ويقترح مواضيع لليوم.
لو الشبكة فشلت أو --offline بيرجع لقائمة مواضيع ثابتة وبيعلن ده.

الاستخدام:
  python3 trend_alert.py
  python3 trend_alert.py --seeds "سورة الكهف,أذكار" --json
"""
import argparse, json, sys, urllib.parse, urllib.request
from collections import Counter
from datetime import date

ENDPOINT = "https://suggestqueries.google.com/complete/search"
DEFAULT_SEEDS = ["آية الكرسي","سورة الكهف","أذكار الصباح","أذكار المساء",
                 "قصة سيدنا يوسف","خواتيم البقرة","سورة الملك","دعاء"]
TIME_EXPANSIONS = ["اليوم","الليلة","يوم الجمعة","قبل النوم","مكررة"]

def fetch(query, timeout=8):
    url = f"{ENDPOINT}?client=youtube&ds=yt&hl=ar&gl=EG&q={urllib.parse.quote(query)}"
    req = urllib.request.Request(url, headers={"User-Agent":"Mozilla/5.0"})
    raw = urllib.request.urlopen(req, timeout=timeout).read().decode("utf-8","replace")
    data = json.loads(raw[raw.find("(")+1:raw.rfind(")")])
    return [item[0].strip() for item in data[1] if item and item[0]]

def main():
    p = argparse.ArgumentParser(description="تنبيه ترند ديني يومي من بحث يوتيوب")
    p.add_argument("--seeds", help="بذور مفصولة بفاصلة (افتراضي قائمة دينية)")
    p.add_argument("--top", type=int, default=15)
    p.add_argument("--offline", action="store_true")
    p.add_argument("--json", action="store_true")
    a = p.parse_args()
    seeds = [s.strip() for s in a.seeds.split(",")] if a.seeds else DEFAULT_SEEDS
    today = date.today()
    is_friday = today.weekday() == 4
    scores, source = Counter(), "حي — اقتراحات بحث يوتيوب (مصر/عربي)"
    if not a.offline:
        try:
            for seed in seeds:
                queries = [seed] + [f"{seed} {t}" for t in TIME_EXPANSIONS]
                for q in queries:
                    for rank, sug in enumerate(fetch(q)):
                        words = sug.split()
                        if len(words) >= 2 and words[:len(words)//2] == words[len(words)//2:]:
                            continue  # عبارة مكررة زي «آية الكرسي آية الكرسي»
                        scores[sug] += max(1, 10-rank)
        except Exception as e:
            print(f"تنبيه: البحث الحي فشل ({e}) — قائمة ثابتة", file=sys.stderr)
            scores = Counter()
    if not scores:
        source = "قائمة ثابتة (fallback — مش بيانات حية)"
        fallback = ["سورة الكهف يوم الجمعة","أذكار الصباح","آية الكرسي قبل النوم",
                    "خواتيم البقرة الليلة","سورة الملك قبل النوم","دعاء اليوم"]
        scores = Counter({s: len(fallback)-i for i,s in enumerate(fallback)})
    ranked = scores.most_common(a.top)
    suggestions = []
    if is_friday:
        suggestions.append("النهاردة الجمعة: سورة الكهف الصبح + قصة قرآنية بالليل")
    suggestions += [f"موضوع اليوم المقترح: «{ranked[0][0]}»",
                    "شورت أذكار صباح 7ص + شورت قبل النوم 10م"]
    if a.json:
        print(json.dumps({"date":str(today),"friday":is_friday,"source":source,
            "trending":[{"phrase":s,"score":n} for s,n in ranked],
            "suggestions":suggestions}, ensure_ascii=False, indent=2))
        return 0
    print(f"ترند {today} ({'جمعة' if is_friday else 'يوم عادي'}) — المصدر: {source}")
    for i,(s,n) in enumerate(ranked,1):
        print(f" {i}. {s}  (قوة {n})")
    print("\nاقتراحات اليوم:")
    for s in suggestions: print(" -", s)
    return 0

if __name__ == "__main__":
    sys.exit(main())
