#!/usr/bin/env python3
"""بناء باك نشر ماركداون: عنوان/وصف/تاجز/موعد/قائمة فحص قبل الرفع.
الاستخدام: python3 publish_pack_builder.py --channel "على الماشي" --title "..." --desc "..." --tags "أ,ب" --when "2026-12-13 20:00" --out pack.md"""
import argparse
p=argparse.ArgumentParser()
for k in ["channel","title","desc","tags","when","out"]: p.add_argument("--"+k,required=True)
a=p.parse_args()
pack=f"""# باك نشر — {a.channel}
الموعد: {a.when} بتوقيت القاهرة

## العنوان
{a.title}

## الوصف
{a.desc}

## تاجز
{a.tags}

## فحص قبل الرفع
- [ ] فحص فريمات 3 مرات وإصلاح الغلطات
- [ ] sync_checker نضيف (مدة/صوت/صمت)
- [ ] فحص حقوق النشر في ستوديو نضيف
- [ ] صورة مصغرة مقروءة على موبايل
- [ ] تأكيد القناة والحساب قبل الرفع
- [ ] جدولة بالموعد الصح وتأكيد الحالة في ستوديو
"""
open(a.out,"w",encoding="utf-8").write(pack); print("اتكتب",a.out)
