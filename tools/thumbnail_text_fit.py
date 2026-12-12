#!/usr/bin/env python3
"""فحص نص صورة مصغرة: عدد كلمات/أحرف وقراءة على موبايل + اقتراح تقصير.
الاستخدام: python3 thumbnail_text_fit.py "الكود التاني PMGC بونص باس مجاني" """
import sys
text=" ".join(sys.argv[1:]); words=text.split()
print(f"النص: {text}\nكلمات: {len(words)} | أحرف: {len(text)}")
score=100
if len(words)>4: score-=15*(len(words)-4); print("⚠️ أكتر من 4 كلمات بيصغر الخط على الموبايل")
if len(text)>28: score-=20; print("⚠️ أطول من 28 حرف")
if not any(c.isdigit() for c in text): score-=5; print("ملحوظة: رقم/كود في النص بيزود النقر غالباً")
print(f"درجة قراءة تقديرية: {max(score,10)}/100")
if len(words)>3: print("اقتراح أقصر:", " ".join(words[:3]))
