#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""خطة نشر فيديو واحد على يوتيوب/تيك توك/فيسبوك.

لكل منصة: المقاس المطلوب، عنوان/كابشن بحدود أحرفها، هاشتاجات،
وقت مقترح (توقيت القاهرة)، وقائمة فحص قبل النشر. الخطة بس —
النشر الفعلي عندنا يدوياً/بالمتصفح، والأداة مبتدخلش أي حساب.

الاستخدام:
  python3 multiplatform_planner.py "قصة أصحاب الكهف" --type قصص
  python3 multiplatform_planner.py "آية الكرسي" --type "أذكار صباح" --vertical
"""
import argparse, json, sys

PLATFORMS = {
    "يوتيوب": {"size": "1280x720 (طويل) أو 1080x1920 (شورتس)",
               "title_limit": 100, "title_safe": 70, "desc_limit": 5000,
               "tags": "هاشتاجات في الوصف + تاجز بحثية في الاستوديو"},
    "تيك توك": {"size": "1080x1920 عمودي 9:16",
                "title_limit": 2200, "title_safe": 150, "desc_limit": 2200,
                "tags": "3-5 هاشتاجات قوية في أول الكابشن"},
    "فيسبوك": {"size": "1080x1920 (ريلز) أو 1280x720 (فيديو)",
               "title_limit": 255, "title_safe": 90, "desc_limit": 63206,
               "tags": "2-4 هاشتاجات + سؤال تفاعلي في آخر الكابشن"},
}
TIMES = {"أذكار صباح": "07:00", "أذكار مساء": "22:00", "قصص": "20:00",
         "تلاوة": "21:00", "شورت عام": "13:00", "كوميديا": "21:30"}


def hashtags(topic, kind):
    base = ["#" + topic.replace(" ", "_")]
    extra = {"قصص": ["#قصص_القرآن", "#قصص_إسلامية"],
             "تلاوة": ["#تلاوة", "#قرآن"],
             "أذكار صباح": ["#أذكار_الصباح", "#أذكار"],
             "أذكار مساء": ["#أذكار_المساء", "#أذكار_النوم"],
             "كوميديا": ["#كوميديا", "#مصر"]}.get(kind, ["#ترند"])
    return base + extra


def plan(topic, kind, vertical, hook):
    time = TIMES.get(kind, "20:00")
    tags = hashtags(topic, kind)
    out = {}
    for name, spec in PLATFORMS.items():
        if name == "يوتيوب":
            title = f"{hook} | {topic}" if hook else topic
            caption = (f"{topic}\nلو لمس قلبك شاركه مع حد محتاج يسمعه، "
                       f"واشترك في القناة.\n" + " ".join(tags))
        elif name == "تيك توك":
            title = f"{hook or topic} {' '.join(tags[:4])}"
            caption = title
        else:
            title = hook or topic
            caption = (f"{hook or topic}\nإيه أكتر حاجة لمستك؟ اكتب في "
                       f"الكومنتات 👇\n" + " ".join(tags[:4]))
        out[name] = {
            "size": spec["size"], "suggested_time_cairo": time,
            "title": title, "title_chars": len(title),
            "title_limit": spec["title_limit"],
            "title_ok": len(title) <= spec["title_safe"],
            "caption": caption, "caption_chars": len(caption),
            "hashtags": tags, "tags_note": spec["tags"],
            "checklist": [
                "هوك واضح في أول 3 ثواني",
                "كابشن/نص على الشاشة لو المنصة بتتفرج صامت",
                "مفيش علامة مائية من منصة تانية",
                "فحص حقوق الصوت قبل الرفع",
                "عنوان تحت الحد الآمن ووصف فيه كلمة بحثية",
                f"جدولة {time} بتوقيت القاهرة" if name == "يوتيوب"
                else f"نشر حوالين {time} بتوقيت القاهرة",
            ],
        }
    if vertical:
        out["يوتيوب"]["size"] = "1080x1920 شورتس (+ #Shorts في العنوان)"
    return {"topic": topic, "type": kind, "platforms": out,
            "note": "خطة نشر بس — التنفيذ عندنا، مفيش دخول حسابات من الأداة"}


def main():
    p = argparse.ArgumentParser(description="خطة نشر متعددة المنصات")
    p.add_argument("topic")
    p.add_argument("--type", default="قصص", choices=list(TIMES))
    p.add_argument("--hook", default="", help="هوك/عنوان جاذب اختياري")
    p.add_argument("--vertical", action="store_true", help="الفيديو عمودي")
    p.add_argument("--json", action="store_true")
    a = p.parse_args()
    r = plan(a.topic.strip(), a.type, a.vertical, a.hook.strip())
    if a.json:
        print(json.dumps(r, ensure_ascii=False, indent=2)); return 0
    print(f"خطة نشر «{r['topic']}» ({r['type']}) — أوقات القاهرة")
    for name, s in r["platforms"].items():
        print(f"\n== {name} ==")
        print(f"المقاس: {s['size']} | الوقت: {s['suggested_time_cairo']}")
        print(f"العنوان ({s['title_chars']}/{s['title_limit']} حرف"
              f"{' ✅' if s['title_ok'] else ' ⚠️ طويل'}): {s['title']}")
        print(f"الكابشن:\n{s['caption']}")
        print("فحص قبل النشر:")
        for c in s["checklist"]:
            print("  ☐", c)
    print("\n" + r["note"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
