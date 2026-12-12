#!/usr/bin/env python3
"""فحص تعارض مواعيد نشر بين القنوات من ملف CSV (channel,title,datetime).
الاستخدام: python3 posting_conflict_checker.py schedule.csv [--gap-min 60]"""
import argparse,csv
from datetime import datetime
p=argparse.ArgumentParser();p.add_argument("csv");p.add_argument("--gap-min",type=int,default=60)
a=p.parse_args()
rows=[]
for r in csv.DictReader(open(a.csv,encoding="utf-8")):
 rows.append((datetime.fromisoformat(r["datetime"]),r["channel"],r["title"]))
rows.sort(); conflicts=0
for (t1,c1,n1),(t2,c2,n2) in zip(rows,rows[1:]):
 gap=(t2-t1).total_seconds()/60
 mark=""
 if gap<a.gap_min: mark=" ⚠️ قريبين/متعارضين"; conflicts+=1
 print(f"{t1} [{c1}] {n1} -> بعدها {gap:.0f}د{mark}")
print(f"آخر: {rows[-1][0]} [{rows[-1][1]}] {rows[-1][2]}")
print(f"تعارضات تحت {a.gap_min}د: {conflicts}")
