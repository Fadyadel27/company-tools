#!/usr/bin/env python3
"""مانيفست بصمات ملفات + مقارنة مجلدين (tools مقابل repo/tools مثلاً).
الاستخدام: python3 backup_manifest.py dirA [dirB]"""
import hashlib,os,sys
def hashes(d):
 out={}
 for root,_,files in os.walk(d):
  for f in files:
   p=os.path.join(root,f); rel=os.path.relpath(p,d)
   out[rel]=hashlib.sha256(open(p,"rb").read()).hexdigest()[:12]
 return out
a=hashes(sys.argv[1]); print(f"{sys.argv[1]}: {len(a)} ملف")
if len(sys.argv)>2:
 b=hashes(sys.argv[2]); print(f"{sys.argv[2]}: {len(b)} ملف")
 only_a=sorted(set(a)-set(b)); only_b=sorted(set(b)-set(a))
 diff=sorted(k for k in set(a)&set(b) if a[k]!=b[k])
 print("ناقص في التاني:",only_a or "مفيش")
 print("زيادة في التاني:",only_b or "مفيش")
 print("مختلف المحتوى:",diff or "مفيش")
 print("متطابقين ✅" if not (only_a or only_b or diff) else "مش متطابقين ⚠️")
