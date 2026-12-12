#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""مولّد سلسلة: من موضوع/فيديو ناجح يبني أجزاء بعناوين وهوك وزاوية.

الاستخدام:
  python3 series_generator.py "أصحاب الكهف" --niche قصص --parts 5
  python3 series_generator.py "آية الكرسي" --niche ديني --json
"""
import argparse, json, sys

ANGLES = {
 "قصص": [
  ("البداية الصادمة","{t} | الجزء 1: اللي حصل قبل ما كل حاجة تتغير","تخيل تبقى مكانهم في أول لحظة..."),
  ("الاختبار","{t} | الجزء 2: أصعب اختبار عدّى عليهم","هنا كان ممكن كل حاجة تنتهي!"),
  ("التحول","{t} | الجزء 3: اللحظة اللي قلبت القصة","محدش كان متوقع اللي حصل بعد كده"),
  ("المعجزة","{t} | الجزء 4: آية من ربنا شافوها بعينيهم","دي اللحظة اللي تثبت إن وعد ربنا حق"),
  ("العبرة","{t} | الجزء الأخير: الدرس اللي يغيّر حياتك","القصة خلصت، بس العبرة لسه عايشة"),
  ("أسرار","أسرار {t} اللي ناس كتير متعرفهاش","تفاصيل صغيرة بس معناها كبير"),
  ("أسئلة","أسئلة عن {t} وإجاباتها من القرآن","أكتر سؤال اتسأل عن القصة دي"),
 ],
 "ديني": [
  ("الفضل","فضل {t} | ليه النبي وصّى بيها؟","لو عرفت فضلها مش هتسيبها يوم"),
  ("الوقت الصح","{t} في الوقت الصح | امتى تقولها؟","التوقيت بيفرق في الأجر والحفظ"),
  ("التدبر","تدبر {t} كلمة كلمة","كل كلمة فيها رسالة ليك انت"),
  ("العادة اليومية","خلي {t} عادة يومية في دقيقة","دقيقة واحدة تغيّر يومك كله"),
  ("قصص الأثر","ناس داومت على {t} وحصل معاهم كده","شهادات حقيقية عن أثرها"),
  ("أخطاء شائعة","أخطاء بنعملها مع {t} من غير ما نحس","غلطة صغيرة ممكن تضيّع الأجر"),
  ("تحدي","تحدي 7 أيام مع {t}","جرّب أسبوع وشوف الفرق بنفسك"),
 ],
}
CTA = "اشترك وفعّل الجرس عشان يوصلك الجزء الجاي، واكتب في الكومنتات أكتر لحظة لمستك."

def main():
    p = argparse.ArgumentParser(description="توليد سلسلة أجزاء من موضوع ناجح")
    p.add_argument("topic"); p.add_argument("--niche",choices=["قصص","ديني"],default="قصص")
    p.add_argument("--parts",type=int,default=5); p.add_argument("--json",action="store_true")
    a = p.parse_args()
    topic = a.topic.strip()
    if not topic: print("خطأ: الموضوع فاضي",file=sys.stderr); return 1
    angles = ANGLES[a.niche]
    parts = []
    for i in range(max(1,min(a.parts,len(angles)))):
        name,title,hook = angles[i]
        parts.append({"part":i+1,"angle":name,"title":title.format(t=topic),
                      "hook":hook,"cta":CTA,
                      "publish_hint":"قصص 8م" if a.niche=="قصص" else "صباحي 7ص/ليلي 10م"})
    if a.json:
        print(json.dumps({"topic":topic,"niche":a.niche,"parts":parts},
                         ensure_ascii=False,indent=2)); return 0
    print(f"سلسلة «{topic}» ({a.niche}) — {len(parts)} أجزاء:")
    for x in parts:
        print(f"\nالجزء {x['part']} [{x['angle']}] — نشر: {x['publish_hint']}")
        print(" العنوان:",x["title"],f"({len(x['title'])} حرف)")
        print(" الهوك:",x["hook"]); print(" CTA:",x["cta"])
    return 0

if __name__ == "__main__":
    sys.exit(main())
