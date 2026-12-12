#!/usr/bin/env python3
"""توليد هوكس لأول 3 ثواني. الاستخدام: python3 hook_generator.py "موضوع الفيديو" """
import sys
topic = sys.argv[1] if len(sys.argv) > 1 else "الموضوع"
templates = [
 f"استنى! {topic} هيغير رأيك في 3 ثواني",
 f"محدش قالك الحقيقة عن {topic}.. لحد دلوقتي",
 f"لو فاكر إنك فاهم {topic}، الفيديو ده هيصدمك",
 f"3 ثواني بس وهتعرف سر {topic}",
 f"غلطة الكل بيعملها في {topic} وانت منهم",
]
print("\n".join(templates))
