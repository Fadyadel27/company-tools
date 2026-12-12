#!/usr/bin/env python3
"""تحليل مخاطر احتفاظ من سكريبت: هوك أول سطر، إيقاع كلمات/10ث، جمل طويلة، CTA.
الاستخدام: python3 retention_risk_analyzer.py script.md [--seconds 180]"""
import argparse,re
p=argparse.ArgumentParser();p.add_argument("script");p.add_argument("--seconds",type=float,default=180)
a=p.parse_args(); text=open(a.script,encoding="utf-8").read()
lines=[l.strip() for l in text.splitlines() if l.strip() and not l.startswith("#")]
words=len(text.split()); wps=words/a.seconds
print(f"كلمات: {words} على {a.seconds:.0f}ث = {wps:.1f} كلمة/ث (المريح 2-2.8)")
if wps>3: print("⚠️ كلام مزدحم: قص أو زوّد المدة")
if wps<1.4: print("⚠️ إيقاع بطيء/فراغات: خطر ملل في النص")
first=lines[0] if lines else ""
hook_words=["سر","محدش","ليه","إزاي","خطر","همس","نادى","؟","!","قبل ما","الحق"]
print("أول سطر:",first[:90])
print("هوك:", "قوي ✅" if any(w in first for w in hook_words) else "ضعيف ⚠️ ابدأ بسؤال/سر/خطر")
long=[l for l in lines if len(l.split())>35]
print(f"سطور طويلة (>35 كلمة): {len(long)}")
print("CTA:", "موجود ✅" if re.search(r"فولو|اشتراك|شارك|لايك|تابع",text) else "مفيش ⚠️")
print("تقدير قواعد نصية، مش بيانات احتفاظ حقيقية.")
