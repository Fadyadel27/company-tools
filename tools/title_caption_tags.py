#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""عنوان + كابشن + تاجز جاهزة للنسخ مباشرة، بعدة بدائل عنوان.
الاستخدام: python3 title_caption_tags.py "أسعار البنزين" [--platform فيسبوك|يوتيوب]"""
import argparse, sys

def main():
    p = argparse.ArgumentParser(description="عنوان وكابشن وتاجز")
    p.add_argument("topic")
    p.add_argument("--platform", choices=["فيسبوك", "يوتيوب"], default="فيسبوك")
    a = p.parse_args()
    t = a.topic.strip()
    if not t:
        print("خطأ: الموضوع فاضي", file=sys.stderr); return 1
    titles = [f"{t}.. اللي محدش قالك عليه!",
              f"حقيقة {t} في أقل من دقيقة",
              f"ليه {t} بقى كده؟ الإجابة هتصدمك"]
    print("عناوين بديلة:")
    for i, x in enumerate(titles, 1): print(f"{i}. {x}")
    print("\nالكابشن (انسخ على طول):")
    print(f"كل اللي محتاج تعرفه عن {t} في أقل من دقيقة 👀")
    print("قولنا في الكومنتات: إنت شايف الحل إيه؟ 👇")
    tags = [t.replace(" ", "_"), "مصر", "تريند", "اكسبلور",
            "فيديو_قصير" if a.platform == "فيسبوك" else "shorts", "القاهرة"]
    print("\nالتاجز:")
    print(" ".join("#" + x for x in tags))
    if a.platform == "يوتيوب":
        print("\nوصف يوتيوب: اشترك وفعل الجرس عشان يوصلك كل جديد 🔔")
    return 0

if __name__ == "__main__":
    sys.exit(main())
