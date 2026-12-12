#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ردود كومنتات مقترحة بأسلوب قناة دينية هادئ، مصنفة حسب النوع.

الاستخدام:
  python3 comment_replies.py "جزاكم الله خيرا"
  python3 comment_replies.py --file comments.txt   # كومنت في كل سطر
  python3 comment_replies.py "ادعولي" --json
"""
import argparse, json, os, sys

RULES = [
 ("طلب_دعاء", ["ادعولي","ادعو لي","دعواتكم","محتاج دعاء","مريض","هم"],
  ["أسأل الله العظيم رب العرش العظيم أن يفرّج همك ويشفيك ويكتب لك الخير كله 🤲",
   "ربنا ييسر أمرك ويجبر خاطرك، اكتب «آمين» وخلينا ندعيلك كلنا"]),
 ("طلب_محتوى", ["اعمل","نزل","عايزين","ممكن تعمل","سورة","قصة"],
  ["حاضر يا طيب، طلبك اتسجل وهيكون في الخطة الجاية إن شاء الله 🌿",
   "فكرة جميلة، تابع القناة وهننزله قريب بإذن الله"]),
 ("دعاء_للقناة", ["جزاك","جزاكم","بارك الله","ربنا يبارك","احسنتم","أحسنتم"],
  ["وجزاك الله خيراً أخي الكريم، بارك الله فيك وفي أهلك 🌿",
   "آمين وإياك يا طيب، نسأل الله أن ينفعنا وإياك بما نسمع"]),
 ("آمين_وتفاعل", ["آمين","امين","اللهم صل","سبحان الله","الحمد لله","ما شاء الله"],
  ["آمين يا رب العالمين 🤲 ربنا يتقبل منا ومنك",
   "بارك الله فيك، شارك الفيديو مع حد تحبه فالدال على الخير كفاعله"]),
 ("نقد", ["غلط","مش صح","ضعيف","مش عاجبني","وحش","خطأ"],
  ["جزاك الله خيراً على التنبيه، هنحقق في الملاحظة ونصلح لو في خطأ 🌿",
   "رأيك يهمنا، قولنا بالظبط إيه اللي محتاج يتحسن وهنشتغل عليه"]),
 ("سؤال", ["؟","?","ازاي","إزاي","ليه","امتى","هل","ما هو","يعني ايه"],
  ["سؤال جميل 🌿 هنعمل عنه فيديو قريب إن شاء الله، تابعنا",
   "جزاك الله خيراً على السؤال، الإجابة المختصرة في وصف الفيديو، ولو حابب تفصيل اكتبلنا"]),
 ("شكر_عام", ["شكرا","شكراً","تسلم","رائع","جميل","ممتاز","حلو"],
  ["العفو يا طيب، وجودك وتفاعلك هو اللي بيخلي القناة تكمل 🌿",
   "تسلم، ربنا ينفعك بيه ويجعله في ميزان حسناتك"]),
]
FALLBACK = ["بارك الله فيك يا طيب 🌿 نورت القناة",
            "جزاك الله خيراً على مرورك، اكتبلنا أكتر لحظة لمستك في الفيديو"]

def classify(comment):
    for name, keys, replies in RULES:
        if any(k in comment for k in keys):
            return name, replies
    return "عام", FALLBACK

def main():
    p = argparse.ArgumentParser(description="ردود كومنتات مقترحة لقناة دينية")
    p.add_argument("comment", nargs="?"); p.add_argument("--file")
    p.add_argument("--json", action="store_true")
    a = p.parse_args()
    comments = []
    if a.file:
        if not os.path.isfile(a.file):
            print(f"خطأ: الملف مش موجود: {a.file}",file=sys.stderr); return 1
        comments = [l.strip() for l in open(a.file,encoding="utf-8") if l.strip()]
    elif a.comment:
        comments = [a.comment]
    else:
        p.print_help(); return 1
    out = []
    for c in comments:
        kind, replies = classify(c)
        out.append({"comment":c,"type":kind,"replies":replies})
    if a.json:
        print(json.dumps(out,ensure_ascii=False,indent=2)); return 0
    for o in out:
        print(f"\nالكومنت: {o['comment']}  [{o['type']}]")
        for r in o["replies"]: print(" رد مقترح:", r)
    return 0

if __name__ == "__main__":
    sys.exit(main())
