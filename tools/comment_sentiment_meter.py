#!/usr/bin/env python3
"""قياس مشاعر كومنتات عربية بقاموس كلمات (إيجابي/سلبي/سؤال) من ملف نصي.
الاستخدام: python3 comment_sentiment_meter.py comments.txt"""
import sys,re
pos=["جميل","رائع","ممتاز","حلو","عجبني","شكرا","بارك","مفيد","قوي","استمر","وحوش","🔥","❤️","😂"]
neg=["وحش","سيء","ممل","غلط","كذب","مش حلو","ضعيف","كرينج","زهقت"]
lines=[l.strip() for l in open(sys.argv[1],encoding="utf-8") if l.strip()]
c={"إيجابي":0,"سلبي":0,"سؤال":0,"محايد":0}
for l in lines:
 if "؟" in l or "?" in l: c["سؤال"]+=1
 elif any(w in l for w in pos): c["إيجابي"]+=1
 elif any(w in l for w in neg): c["سلبي"]+=1
 else: c["محايد"]+=1
for k,v in c.items(): print(f"{k}: {v} ({v/max(len(lines),1)*100:.0f}%)")
print(f"إجمالي {len(lines)} كومنت — قاموس كلمات بسيط، السخرية واللهجة ممكن يغلطوه.")
