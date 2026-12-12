#!/usr/bin/env python3
"""مقارنة لقطتين كلمات ترند (ملفين نصيين، سطر لكل كلمة): جديد/اختفى/ثابت.
الاستخدام: python3 trend_keyword_differ.py old.txt new.txt"""
import sys
old=[l.strip() for l in open(sys.argv[1],encoding="utf-8") if l.strip()]
new=[l.strip() for l in open(sys.argv[2],encoding="utf-8") if l.strip()]
print("جديد صاعد:", [k for k in new if k not in old] or "مفيش")
print("اختفى:", [k for k in old if k not in new] or "مفيش")
moved=[(k,old.index(k)-new.index(k)) for k in new if k in old and old.index(k)!=new.index(k)]
print("اتحرك في الترتيب:", moved or "مفيش")
print("الترتيب من autocomplete، مش حجم بحث حقيقي.")
