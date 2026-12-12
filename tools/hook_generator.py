#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""مولّد الهوك: هوكس قوية لأول 3 ثواني بأنماط متعددة ودرجة قوة لكل هوك.
الاستخدام: python3 hook_generator.py "أسعار البنزين" [--count 10] [--pattern صدمة] [--json]"""
import argparse, json, sys

PATTERNS = {
 "صدمة": ["استنى! {t} هيصدمك في 3 ثواني", "اللي هتشوفه عن {t} مش هتصدقه",
          "محدش قالك الحقيقة عن {t}.. لحد دلوقتي"],
 "سؤال": ["عارف ليه {t} بيحصل كده؟", "سألت نفسك قبل كده عن {t}؟",
          "إيه أخطر حاجة في {t}؟ الإجابة هتفاجئك"],
 "غلطة": ["غلطة الكل بيعملها في {t} وانت منهم", "اوعى تعمل كده في {t}",
          "3 غلطات في {t} بيضيعوا فلوسك"],
 "رقم": ["3 ثواني بس وهتعرف سر {t}", "في 30 ثانية هتفهم {t} كله",
         "رقم واحد بس يلخص {t} كله"],
 "تحدي": ["لو فاكر إنك فاهم {t}، كمّل الفيديو", "جرب تعمل كده في {t} وقولي النتيجة",
          "أراهنك إنك ما تعرفش ده عن {t}"],
 "قصة": ["امبارح حصل معايا موقف في {t} غيّر رأيي", "كنت فاكر {t} سهل.. لحد ما جربت"],
}

def score(hook):
    """درجة قوة تقريبية 0-100: قصر + رقم/سؤال/كلمة مشحونة."""
    s = 50
    words = len(hook.split())
    if words <= 7: s += 20
    elif words <= 10: s += 10
    if any(c.isdigit() for c in hook): s += 10
    if "؟" in hook or "?" in hook: s += 8
    if "!" in hook: s += 5
    charged = ["سر","حقيقة","غلطة","اوعى","صدمة","محدش","أخطر","أراهنك","استنى"]
    s += min(15, 5 * sum(1 for w in charged if w in hook))
    return min(100, s)

def main():
    p = argparse.ArgumentParser(description="مولّد هوكس لأول 3 ثواني")
    p.add_argument("topic", help="موضوع الفيديو")
    p.add_argument("--count", type=int, default=10, help="عدد الهوكس (افتراضي 10)")
    p.add_argument("--pattern", choices=list(PATTERNS), help="نمط واحد فقط")
    p.add_argument("--json", action="store_true", help="إخراج JSON")
    a = p.parse_args()
    if not a.topic.strip():
        print("خطأ: الموضوع فاضي", file=sys.stderr); return 1
    pats = {a.pattern: PATTERNS[a.pattern]} if a.pattern else PATTERNS
    hooks = [{"pattern": k, "hook": t.format(t=a.topic), "score": score(t.format(t=a.topic))}
             for k, ts in pats.items() for t in ts]
    hooks.sort(key=lambda h: -h["score"])
    hooks = hooks[:max(1, a.count)]
    if a.json:
        print(json.dumps(hooks, ensure_ascii=False, indent=2))
    else:
        for h in hooks:
            print(f"[{h['score']}/100] ({h['pattern']}) {h['hook']}")
    return 0

if __name__ == "__main__":
    sys.exit(main())
