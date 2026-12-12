#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""كلمات مفتاحية حية من اقتراحات بحث يوتيوب الفعلية (autocomplete).

بيسأل endpoint الاقتراحات العام بتاع يوتيوب (suggestqueries) عن الكلمة
وتوسيعاتها، فالنتيجة عبارات الناس بتبحث عنها فعلاً دلوقتي — مش قوالب.
لو الشبكة فشلت أو استخدمت --offline بيرجع لأنماط صياغة مجربة (fallback)
وبيقولك صراحة إنها قوالب مش بيانات حية.

الاستخدام:
  python3 trend_keywords.py "آية الكرسي"
  python3 trend_keywords.py "بنزين" --city القاهرة
  python3 trend_keywords.py "قصة أصحاب الكهف" --json
  python3 trend_keywords.py "آية الكرسي" --offline   # قوالب بس
"""
import argparse, json, sys, urllib.parse, urllib.request

ENDPOINT = "https://suggestqueries.google.com/complete/search"


def fetch_suggestions(query, timeout=8):
    """اقتراحات بحث يوتيوب الحية لعبارة واحدة. بيرجع [] لو فشل."""
    url = (f"{ENDPOINT}?client=youtube&ds=yt&hl=ar&gl=EG"
           f"&q={urllib.parse.quote(query)}")
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    raw = urllib.request.urlopen(req, timeout=timeout).read().decode("utf-8", "replace")
    # الرد شكله: window.google.ac.h(["q",[["sug",0,[...]],...],{...}])
    start, end = raw.find("("), raw.rfind(")")
    data = json.loads(raw[start + 1:end])
    return [item[0] for item in data[1] if item and item[0]]


def live_keywords(topic):
    """الكلمة + توسيعات بحثية شائعة، تجميع بدون تكرار وبنفس الترتيب."""
    seeds = [topic, f"{topic} بصوت", f"{topic} مكررة",
             f"فضل {topic}", f"{topic} كاملة"]
    seen, out = set(), []
    for seed in seeds:
        for sug in fetch_suggestions(seed):
            key = sug.strip().lower()
            if key not in seen:
                seen.add(key)
                out.append(sug.strip())
    return out


def template_keywords(t, city=None):
    """Fallback: أنماط صياغة مصرية مجربة (مش بيانات حية)."""
    base = [f"{t} اليوم", f"سعر {t} في مصر اليوم", f"زيادة أسعار {t}",
            f"أخبار {t} النهاردة", f"{t} تريند", f"حقيقة {t}", f"ليه {t} غلي",
            f"{t} بكام دلوقتي", f"آخر أخبار {t}", f"{t} 2026",
            f"{t} بصوت", f"فضل {t}", f"{t} كاملة"]
    if city:
        base += [f"{t} في {city}", f"سعر {t} {city} اليوم"]
    return base


def main():
    p = argparse.ArgumentParser(description="كلمات مفتاحية حية من بحث يوتيوب")
    p.add_argument("topic")
    p.add_argument("--city")
    p.add_argument("--offline", action="store_true",
                   help="قوالب صياغة بس، من غير شبكة")
    p.add_argument("--json", action="store_true")
    a = p.parse_args()
    topic = a.topic.strip()
    if not topic:
        print("خطأ: الموضوع فاضي", file=sys.stderr)
        return 1

    source, ks = "قوالب (fallback)", []
    if not a.offline:
        try:
            ks = live_keywords(topic)
            if ks:
                source = "حي — اقتراحات بحث يوتيوب (مصر/عربي)"
        except Exception as e:  # شبكة/تحليل — نكمل بالقوالب ونقول
            print(f"تنبيه: البحث الحي فشل ({e}) — راجع للقوالب", file=sys.stderr)
    if not ks:
        ks = template_keywords(topic, a.city)
    elif a.city:
        ks += [f"{topic} في {a.city}"]

    hashtags = ["#" + k.replace(" ", "_") for k in ks[:6]]
    if a.json:
        print(json.dumps({"source": source, "keywords": ks,
                          "hashtags": hashtags},
                         ensure_ascii=False, indent=2))
    else:
        print(f"المصدر: {source}")
        print("كلمات بحث:")
        for k in ks:
            print(" -", k)
        print("\nتاجز:", " ".join(hashtags))
    return 0


if __name__ == "__main__":
    sys.exit(main())
