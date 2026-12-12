#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""مولّد الهوك: هوكس لأول 3 ثواني بأنماط مجربة ودرجة قوة لكل هوك.

الأنماط العامة + أنماط مخصوصة لليوتيوب الديني والقصص القرآنية
(رقم صادم، وعد نبوي، سؤال إيماني، قصة) — لأن هوك «309 سنة»
غير هوك الأسعار. اختار --niche ديني أو قصص عشان تركز.

الاستخدام:
  python3 hook_generator.py "أصحاب الكهف" --niche قصص
  python3 hook_generator.py "آية الكرسي" --niche ديني
  python3 hook_generator.py "أسعار البنزين" [--count 10] [--json]
"""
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

RELIGIOUS_PATTERNS = {
 "رقم صادم": ["ناموا 309 سنة وصحيوا في زمن تاني!",
              "يوم واحد طوله 50 ألف سنة.. {t}",
              "آية واحدة بس.. و{t} يغير حياتك"],
 "وعد": ["من قرأها في ليلة كفتاه.. {t}",
         "النبي ﷺ وعدك بالحفظ لو قلت {t}",
         "لو قلتها الصبح، ربنا يحفظك لحد الليل"],
 "سؤال إيماني": ["تعرف ليه {t} أعظم ما في القرآن؟",
                 "إيه اللي هيحصل لو سمعت {t} كل يوم؟",
                 "سألت نفسك: ليه ربنا ذكر {t} بالذات؟"],
 "قصة قرآنية": ["شباب هربوا بدينهم.. فربنا حفظهم 309 سنة",
                "قصة {t} اللي ربنا خلّدها في القرآن",
                "تخيل تصحى بعد 309 سنة! دي قصة {t}"],
 "ثواب": ["اسمع {t} واكسب أجر كل اللي يسمعها منك",
          "دقيقة واحدة من {t} تساوي كنز حسنات",
          "شارك {t}.. فالدال على الخير كفاعله"],
}

NICHES = {"عام": PATTERNS,
          # ديني = تلاوة/أذكار: من غير هوكس قصص مخصوصة (309 سنة إلخ)
          "ديني": {k: RELIGIOUS_PATTERNS[k]
                   for k in ("وعد", "سؤال إيماني", "ثواب")},
          "قصص": {k: RELIGIOUS_PATTERNS[k]
                  for k in ("رقم صادم", "قصة قرآنية", "سؤال إيماني")}}


def score(hook):
    """درجة قوة تقريبية 0-100: قصر + رقم/سؤال/كلمة مشحونة."""
    s = 50
    words = len(hook.split())
    if words <= 7:
        s += 20
    elif words <= 10:
        s += 10
    if any(c.isdigit() for c in hook):
        s += 10
    if "؟" in hook or "?" in hook:
        s += 8
    if "!" in hook:
        s += 5
    charged = ["سر", "حقيقة", "غلطة", "اوعى", "صدمة", "محدش", "أخطر",
               "أراهنك", "استنى", "أعظم", "يحفظك", "309", "كنز", "وعد"]
    s += min(15, 5 * sum(1 for w in charged if w in hook))
    return min(100, s)


def main():
    p = argparse.ArgumentParser(description="مولّد هوكس لأول 3 ثواني")
    p.add_argument("topic", help="موضوع الفيديو")
    p.add_argument("--count", type=int, default=10, help="عدد الهوكس (افتراضي 10)")
    p.add_argument("--niche", choices=list(NICHES), default="عام",
                   help="عام/ديني/قصص (افتراضي عام)")
    p.add_argument("--pattern", help="نمط واحد فقط من أنماط النيش المختار")
    p.add_argument("--json", action="store_true", help="إخراج JSON")
    a = p.parse_args()
    if not a.topic.strip():
        print("خطأ: الموضوع فاضي", file=sys.stderr)
        return 1
    pats = NICHES[a.niche]
    if a.pattern:
        if a.pattern not in pats:
            print(f"خطأ: النمط «{a.pattern}» مش في نيش {a.niche} — "
                  f"المتاح: {'، '.join(pats)}", file=sys.stderr)
            return 1
        pats = {a.pattern: pats[a.pattern]}
    hooks = [{"pattern": k, "hook": t.format(t=a.topic),
              "score": score(t.format(t=a.topic))}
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
