#!/usr/bin/env python3
"""عناوين تريند للألعاب/الأكواد: كلمات بحث حية + عنوان/وصف/تاجز/تعليق مثبت.
الاستخدام: python3 gaming_trend_titles.py "كود PMGC" --game "ببجي موبايل" --reward "بونص باس مجاني" [--code BETHE1]
"""
import argparse, json, sys, urllib.parse, urllib.request

def autocomplete(q):
    url = "https://suggestqueries.google.com/complete/search?client=firefox&ds=yt&hl=ar&gl=eg&q=" + urllib.parse.quote(q)
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=8) as r:
            return json.loads(r.read().decode("utf-8", "ignore"))[1]
    except Exception:
        return []

def main():
    p = argparse.ArgumentParser(); p.add_argument("topic")
    p.add_argument("--game", default="ببجي موبايل"); p.add_argument("--reward", default="")
    p.add_argument("--code", default=""); p.add_argument("--offline", action="store_true")
    a = p.parse_args()
    kws, source = [], "قوالب (أوفلاين)"
    if not a.offline:
        for q in [a.topic, f"{a.reward} {a.game}".strip(), f"كود {a.game}"]:
            for s in autocomplete(q):
                if s not in kws: kws.append(s)
        if kws: source = "حي — اقتراحات بحث يوتيوب (مصر/عربي)"
    if not kws:
        kws = [a.topic, f"كود {a.game}", f"{a.reward} {a.game}".strip(), f"{a.game} جديد"]
    reward = a.reward or "جوايز مجانية"
    titles = [
        f"{a.topic} وصل 🔥 {reward} في {a.game} | الحق قبل ما يخلص!",
        f"كود {a.game} الجديد 😱 {reward} | الطريقة كاملة في ثواني",
        f"متفوتش ده! {a.topic} + {reward} قبل الانتهاء ⏰",
    ]
    print(f"المصدر: {source}\nكلمات بحث حية/مقترحة:")
    for k in kws[:12]: print(" -", k)
    print("\nعناوين (مع عدد الأحرف):")
    for t in titles: print(f" [{len(t)}] {t}")
    code_line = f"الكود: {a.code}\n" if a.code else ""
    desc = (f"{a.topic} وصل يا وحوش 🔥 {code_line}خد {reward} في {a.game} بالطريقة اللي في الفيديو، "
            f"والحق قبل ما يخلص. اعمل فولو عشان الكود الجاي يوصلك أول واحد.\n"
            f"#{a.game.replace(' ','_')} #كود_جديد #Shorts")
    print("\nالوصف:\n" + desc)
    print("\nتاجز:\n" + ", ".join(kws[:12]))
    print("\nتعليق مثبت:\n" + (f"الكود هو {a.code} 👇 جربته واشتغل معاك؟" if a.code else "جربت الكود؟ قولي اشتغل معاك ولا لأ 👇"))

if __name__ == "__main__":
    main()
