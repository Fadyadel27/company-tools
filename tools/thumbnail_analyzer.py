#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""تحليل صورة مصغرة قبل النشر: هتتشاف وتتقري على الموبايل ولا لأ؟

بيقيس: السطوع، التباين، تشبع الألوان، الألوان السائدة،
نسبة مساحة النص التقريبية (بكسلات عالية التباين الموضعي/حواف)،
ووضوح الصورة بعد تصغيرها لمقاس موبايل (168x94) زي ما بتظهر
في فيد يوتيوب. ويدي درجة 0-100 وتوصيات عملية.

الاستخدام:
  python3 thumbnail_analyzer.py thumb.jpg
  python3 thumbnail_analyzer.py مجلد_صور/          # مقارنة صور منافسين
  python3 thumbnail_analyzer.py thumb.jpg --json

يحتاج: pip install pillow numpy
حد صريح: «مساحة النص» تقدير من الحواف مش قراءة نص فعلي (مش OCR)،
والدرجة إرشادية — الحكم الأخير لعينك على مقاس صغير.
"""
import argparse, json, os, sys

IMG_EXT = (".jpg", ".jpeg", ".png", ".webp", ".bmp")


def analyze(path):
    """تحليل صورة واحدة → dict بالمقاييس والدرجة والتوصيات."""
    import numpy as np
    from PIL import Image
    img = Image.open(path).convert("RGB")
    w, h = img.size
    arr = np.asarray(img, dtype=float)
    gray = arr.mean(axis=2)
    brightness = float(gray.mean()) / 255 * 100
    contrast = float(gray.std()) / 255 * 100
    mx, mn = arr.max(axis=2), arr.min(axis=2)
    saturation = float(np.where(mx > 0, (mx - mn) / np.maximum(mx, 1), 0).mean()) * 100
    # ألوان سائدة: تقليل الصورة وتكميم الألوان
    small = img.resize((64, 64)).quantize(colors=5).convert("RGB")
    counts = {}
    for px in small.getdata():
        counts[px] = counts.get(px, 0) + 1
    total = sum(counts.values())
    dominant = [{"rgb": list(c), "pct": round(n / total * 100, 1)}
                for c, n in sorted(counts.items(), key=lambda x: -x[1])[:5]]
    # مساحة نص تقريبية: نسبة بكسلات الحواف القوية (تدرج عالٍ)
    gx = np.abs(np.diff(gray, axis=1)); gy = np.abs(np.diff(gray, axis=0))
    edge_pct = float(((gx > 30).mean() + (gy > 30).mean()) / 2) * 100
    # وضوح على مقاس موبايل: تباين وحدة بعد التصغير لـ168x94
    mob = np.asarray(img.resize((168, 94)).convert("L"), dtype=float)
    mob_contrast = float(mob.std()) / 255 * 100
    mob_sharp = float(np.abs(np.diff(mob, axis=1)).mean()
                      + np.abs(np.diff(mob, axis=0)).mean())
    # درجة مركبة إرشادية
    score = 0
    score += 25 if 35 <= brightness <= 75 else 12 if 20 <= brightness <= 88 else 4
    score += 25 if contrast >= 22 else 16 if contrast >= 15 else 7
    score += 20 if saturation >= 35 else 13 if saturation >= 20 else 6
    score += 15 if mob_contrast >= 20 else 9 if mob_contrast >= 13 else 4
    score += 15 if 1.5 <= edge_pct <= 8 else 8 if edge_pct <= 14 else 3
    recs = []
    if brightness < 35:
        recs.append("الصورة غامقة — ارفع الإضاءة عشان تبرز في الفيد")
    elif brightness > 75:
        recs.append("الصورة فاتحة زيادة — النص الأبيض هيضيع عليها")
    if contrast < 15:
        recs.append("التباين ضعيف — زوّد الفرق بين الخلفية والعنصر الرئيسي")
    if saturation < 20:
        recs.append("الألوان باهتة — شبّع الألوان شوية عشان العين تلقطها")
    if edge_pct > 14:
        recs.append("تفاصيل/نص كتير — قلّل الكلمات وكبّر الخط (3-4 كلمات كفاية)")
    elif edge_pct < 1.5:
        recs.append("مفيش نص واضح تقريباً — ضيف كلمتين كبار بخط عريض")
    if mob_contrast < 13:
        recs.append("على مقاس الموبايل الصورة بتبهت — كبّر العنصر الرئيسي")
    if w < 1280 or h < 720:
        recs.append(f"المقاس {w}x{h} أقل من 1280x720 الموصى به ليوتيوب")
    if not recs:
        recs.append("الصورة متوازنة — راجعها بعينك على مقاس صغير قبل النشر")
    return {"file": os.path.basename(path), "size": [w, h],
            "brightness_pct": round(brightness, 1),
            "contrast_pct": round(contrast, 1),
            "saturation_pct": round(saturation, 1),
            "dominant_colors": dominant,
            "text_area_est_pct": round(edge_pct, 1),
            "mobile_contrast_pct": round(mob_contrast, 1),
            "mobile_sharpness": round(mob_sharp, 1),
            "score": int(score), "recommendations": recs}


def main():
    p = argparse.ArgumentParser(description="تحليل صورة مصغرة قبل النشر")
    p.add_argument("path", help="صورة أو مجلد صور")
    p.add_argument("--json", action="store_true")
    a = p.parse_args()
    try:
        import numpy, PIL  # noqa: F401
    except ImportError:
        print("خطأ: محتاج pillow وnumpy: pip install pillow numpy",
              file=sys.stderr); return 2
    if os.path.isdir(a.path):
        files = sorted(os.path.join(a.path, f) for f in os.listdir(a.path)
                       if f.lower().endswith(IMG_EXT))
    elif os.path.isfile(a.path):
        files = [a.path]
    else:
        print(f"خطأ: مش موجود: {a.path}", file=sys.stderr); return 1
    if not files:
        print("مفيش صور في المجلد", file=sys.stderr); return 1
    rows = []
    for f in files:
        try:
            rows.append(analyze(f))
        except Exception as e:
            print(f"تحذير: {f} ما اتحلّلش ({e})", file=sys.stderr)
    rows.sort(key=lambda r: -r["score"])
    if a.json:
        print(json.dumps(rows, ensure_ascii=False, indent=2)); return 0
    for r in rows:
        colors = "، ".join(f"rgb{tuple(c['rgb'])} {c['pct']}%"
                           for c in r["dominant_colors"][:3])
        print(f"\n«{r['file']}» {r['size'][0]}x{r['size'][1]} — درجة {r['score']}/100")
        print(f"  سطوع {r['brightness_pct']}% | تباين {r['contrast_pct']}% | "
              f"تشبع {r['saturation_pct']}% | مساحة نص تقريبية "
              f"{r['text_area_est_pct']}%")
        print(f"  وضوح موبايل: تباين {r['mobile_contrast_pct']}% "
              f"وحدة {r['mobile_sharpness']}")
        print(f"  ألوان سائدة: {colors}")
        for rec in r["recommendations"]:
            print(f"  • {rec}")
    if len(rows) > 1:
        print(f"\n🏆 الأقوى بصرياً: «{rows[0]['file']}» ({rows[0]['score']}/100)")
    print("\nملحوظة: مساحة النص تقدير من الحواف مش OCR، والدرجة إرشادية.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
