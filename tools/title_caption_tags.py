#!/usr/bin/env python3
"""عنوان + كابشن + تاجز جاهزة للنسخ. الاستخدام: python3 title_caption_tags.py "الموضوع" """
import sys
t = sys.argv[1] if len(sys.argv) > 1 else "الموضوع"
print(f"{t}.. اللي محدش قالك عليه!\n")
print(f"كل اللي محتاج تعرفه عن {t} في أقل من دقيقة. قولنا رأيك في الكومنتات 👇\n")
print(" ".join("#"+w for w in [t.replace(" ","_"),"مصر","تريند","اكسبلور","فيديو_قصير"]))
