#!/usr/bin/env python3
"""تقويم لاين أب أسبوعي لقناتين من قوالب مواعيد ثابتة (قابلة للتعديل في الكود).
الاستخدام: python3 channel_lineup_calendar.py [--start 2026-12-14]"""
import argparse
from datetime import date,timedelta
p=argparse.ArgumentParser();p.add_argument("--start",default=str(date.today()))
a=p.parse_args(); start=date.fromisoformat(a.start)
# (يوم 0=الاثنين..6=الأحد, وقت, قناة, نوع)
SLOTS=[(6,"07:00","سكينه","تلاوة صباحية"),(6,"22:00","سكينه","تلاوة قبل النوم"),
(4,"08:00","سكينه","سورة الكهف (الجمعة)"),(5,"20:00","سكينه","قصة"),
(6,"20:00","على الماشي","فيلم مغامرات"),(1,"20:00","على الماشي","شورت كوميدي"),
(3,"20:00","على الماشي","شورت كوميدي")]
days=["الاثنين","الثلاثاء","الأربعاء","الخميس","الجمعة","السبت","الأحد"]
for i in range(7):
 d=start+timedelta(days=i)
 todays=[s for s in SLOTS if s[0]==d.weekday()]
 print(f"{d} {days[d.weekday()]}:", " | ".join(f"{t} [{c}] {n}" for _,t,c,n in todays) or "فاضي — فرصة شورت ترند")
print("قوالب مواعيد من شغلنا الحالي، مش بيانات أداء؛ عدّل SLOTS مع تغير الخطة.")
