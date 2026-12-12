#!/usr/bin/env python3
"""هيكل سكربت بتوقيتات لفيديو قصير. الاستخدام: python3 script_writer.py "الموضوع" 30"""
import sys
topic = sys.argv[1] if len(sys.argv) > 1 else "الموضوع"
dur = int(sys.argv[2]) if len(sys.argv) > 2 else 30
print(f"[0-3s] هوك: سؤال صادم عن {topic}")
print(f"[3-{dur//2}s] المشكلة + مثال من الحياة اليومية")
print(f"[{dur//2}-{dur-5}s] الحل خطوة بخطوة")
print(f"[{dur-5}-{dur}s] سؤال للجمهور + CTA للكومنتات")
