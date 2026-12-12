#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""كلمات مفتاحية للتريند: أنماط بحث مصرية + توليفات للعنوان والوصف والتاجز.
ملحوظة صادقة: دي أنماط صياغة مجربة، مش بيانات بحث حية (مفيش API مجاني موثوق).
الاستخدام: python3 trend_keywords.py "بنزين" [--city القاهرة] [--json]"""
import argparse, json, sys

def keywords(t, city=None):
    base = [f"{t} اليوم", f"سعر {t} في مصر اليوم", f"زيادة أسعار {t}",
            f"أخبار {t} النهاردة", f"{t} تريند", f"حقيقة {t}", f"ليه {t} غلي",
            f"{t} بكام دلوقتي", f"آخر أخبار {t}", f"{t} 2026"]
    if city:
        base += [f"{t} في {city}", f"سعر {t} {city} اليوم"]
    return base

def main():
    p = argparse.ArgumentParser(description="كلمات مفتاحية تريند")
    p.add_argument("topic"); p.add_argument("--city")
    p.add_argument("--json", action="store_true")
    a = p.parse_args()
    if not a.topic.strip():
        print("خطأ: الموضوع فاضي", file=sys.stderr); return 1
    ks = keywords(a.topic.strip(), a.city)
    if a.json:
        print(json.dumps({"keywords": ks,
                          "hashtags": ["#" + k.replace(" ", "_") for k in ks[:6]]},
                         ensure_ascii=False, indent=2))
    else:
        print("كلمات بحث:")
        for k in ks: print(" -", k)
        print("\nتاجز:", " ".join("#" + k.replace(" ", "_") for k in ks[:6]))
    return 0

if __name__ == "__main__":
    sys.exit(main())
