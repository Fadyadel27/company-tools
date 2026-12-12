#!/usr/bin/env python3
"""تسجيل ومقارنة أداء الفيديوهات في CSV. الاستخدام: python3 performance_tracker.py "العنوان" 10000 500"""
import csv, os, sys
path = os.path.join(os.path.dirname(__file__),"performance.csv")
new = not os.path.exists(path)
with open(path,"a",newline="",encoding="utf-8") as f:
    w = csv.writer(f)
    if new: w.writerow(["title","views","likes"])
    w.writerow(sys.argv[1:4])
print("اتسجل في", path)
