#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""عنوان بحثي + وصف + تاجز جاهزة للنسخ، بحدود أحرف يوتيوب.

العناوين بصيغ بحثية (الكلمة المفتاحية الأول + فائدة/رقم/سؤال)
مع عدّ أحرف: حد يوتيوب 100 حرف، واللي بيبان في البحث ~70.
التاجز من اقتراحات بحث يوتيوب الحية (autocomplete) لو الشبكة
متاحة، وإلا قوالب — وبيقولك المصدر صراحة.

الاستخدام:
  python3 title_caption_tags.py "آية الكرسي" --platform يوتيوب
  python3 title_caption_tags.py "قصة أصحاب الكهف" --platform يوتيوب --sheikh "سعود الجمعة"
  python3 title_caption_tags.py "أسعار البنزين" --offline
"""
import argparse, json, sys, urllib.parse, urllib.request

TITLE_LIMIT = 100      # حد يوتيوب الصارم
TITLE_VISIBLE = 70     # اللي بيبان تقريباً في نتائج البحث


def live_tags(topic, timeout=8):
    """تاجز من اقتراحات بحث يوتيوب الحية، أو [] لو الشبكة فشلت."""
    url = ("https://suggestqueries.google.com/complete/search"
           "?client=youtube&ds=yt&hl=ar&gl=EG"
           f"&q={urllib.parse.quote(topic)}")
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    raw = urllib.request.urlopen(req, timeout=timeout).read().decode("utf-8", "replace")
    data = json.loads(raw[raw.find("(") + 1:raw.rfind(")")])
    return [item[0].strip() for item in data[1] if item and item[0]][:12]


def titles_for(t, sheikh=None):
    voice = f" بصوت الشيخ {sheikh}" if sheikh else ""
    return [
        f"{t} | أعظم ما تسمعه اليوم{voice} #Shorts",
        f"{t} كاملة{voice} — اسمعها كل يوم",
        f"فضل {t}.. ليه لازم تسمعها كل صباح ومساء؟",
        f"{t} مكررة{voice} للسكينة والحفظ",
        f"قصة {t} كاملة في دقيقة واحدة",
    ]


def main():
    p = argparse.ArgumentParser(description="عنوان بحثي وكابشن وتاجز")
    p.add_argument("topic")
    p.add_argument("--platform", choices=["فيسبوك", "يوتيوب"], default="يوتيوب")
    p.add_argument("--sheikh", help="اسم القارئ لصيغة «بصوت الشيخ ...»")
    p.add_argument("--offline", action="store_true",
                   help="تاجز قوالب بس، من غير شبكة")
    a = p.parse_args()
    t = a.topic.strip()
    if not t:
        print("خطأ: الموضوع فاضي", file=sys.stderr)
        return 1

    print("عناوين بحثية (الكلمة المفتاحية الأول):")
    for i, x in enumerate(titles_for(t, a.sheikh), 1):
        n = len(x)
        flag = " ✅" if n <= TITLE_VISIBLE else (
            " ⚠️ هيتقطع في البحث" if n <= TITLE_LIMIT
            else " ❌ أطول من حد يوتيوب 100")
        print(f"{i}. [{n} حرف]{flag} {x}")

    print("\nالوصف/الكابشن (انسخ على طول):")
    print(f"{t} — اسمعها وشاركها مع من تحب، فالدال على الخير كفاعله.")
    print("اشترك في القناة وفعل الجرس عشان توصلك التلاوات والقصص كل يوم 🔔")
    print("قولنا في الكومنتات: إيه أكتر آية لمست قلبك؟ 👇")

    tags, source = [], "قوالب (fallback)"
    if not a.offline:
        try:
            tags = live_tags(t)
            if tags:
                source = "حي — اقتراحات بحث يوتيوب"
        except Exception as e:
            print(f"\nتنبيه: التاجز الحية فشلت ({e}) — راجع للقوالب",
                  file=sys.stderr)
    if not tags:
        tags = [t, f"{t} كاملة", f"فضل {t}", "تلاوة خاشعة", "قرآن كريم",
                "أذكار", "قصص القرآن", "shorts"]
    print(f"\nالتاجز ({source}) — انسخ على طول:")
    print(", ".join(tags))
    print("\nهاشتاجز للوصف:")
    print(" ".join("#" + x.replace(" ", "_") for x in tags[:5]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
