#!/usr/bin/env python3
"""كلمات مفتاحية مقترحة من موضوع. الاستخدام: python3 trend_keywords.py "بنزين" """
import sys
t = sys.argv[1] if len(sys.argv) > 1 else "الموضوع"
for k in [f"{t} اليوم", f"سعر {t} في مصر", f"زيادة {t}", f"أخبار {t}", f"{t} تريند"]:
    print(k)
