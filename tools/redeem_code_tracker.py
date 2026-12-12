#!/usr/bin/env python3
"""سجل أكواد ألعاب/بطولات: إضافة/قائمة/تنبيه قرب انتهاء (JSON محلي).
الاستخدام: python3 redeem_code_tracker.py add BETHE1 --game PMGC --reward "Bonus Pass" [--expires 2026-12-20]
          python3 redeem_code_tracker.py list"""
import argparse,json,os
from datetime import date
DB=os.path.expanduser("~/workspace/company/tools/redeem_codes.json")
p=argparse.ArgumentParser();p.add_argument("cmd",choices=["add","list"]);p.add_argument("code",nargs="?")
p.add_argument("--game",default="");p.add_argument("--reward",default="");p.add_argument("--expires",default="")
a=p.parse_args()
data=json.load(open(DB)) if os.path.exists(DB) else []
if a.cmd=="add":
 data.append({"code":a.code,"game":a.game,"reward":a.reward,"expires":a.expires,"added":str(date.today())})
 json.dump(data,open(DB,"w"),ensure_ascii=False,indent=1); print("اتسجل",a.code)
else:
 for d in data:
  warn=""
  if d["expires"]:
   days=(date.fromisoformat(d["expires"])-date.today()).days
   warn=f" (ينتهي بعد {days} يوم)" if days>=0 else " (منتهي!)"
  print(f"{d['code']} | {d['game']} | {d['reward']} | اتضاف {d['added']}{warn}")
 print(f"{len(data)} كود — تاريخ الانتهاء من إدخالك، الأداة ما تعرفوش لوحدها.")
