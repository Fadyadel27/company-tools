# أدوات الشركة الـ11 — لصناعة فيديو يطلع تريند

كل أداة ملف بايثون مستقل، واجهة سطر أوامر واضحة (`--help` لأي أداة)،
تعليقات ورسائل بالعربي، ومعالجة أخطاء برسائل مفهومة. مفيش مفاتيح API
ولا خدمات مدفوعة — بس ffmpeg وPillow وfaster-whisper (اختيارية للـSTT).

| # | الأداة | بتعمل إيه | مثال |
|---|--------|-----------|------|
| 1 | `hook_generator.py` | هوكس لأول 3 ثواني بـ6 أنماط ودرجة قوة 0-100 | `python3 hook_generator.py "أسعار البنزين"` |
| 2 | `script_writer.py` | هيكل سكربت بتوقيتات وعدد كلمات مستهدف، 3 أساليب | `python3 script_writer.py "الموضوع" --duration 45 --style كوميدي` |
| 3 | `stt_transcribe.py` | صوت→نص عربي، توقيتات كلمات، إخراج نص/SRT/JSON | `python3 stt_transcribe.py a.mp3 --format srt -o a.srt` |
| 4 | `silence_cutter.py` | قصّ السكوت + تطبيع صوت loudnorm | `python3 silence_cutter.py in.mp4 out.mp4 --normalize` |
| 5 | `subtitle_burner.py` | حرق ترجمة SRT بأنماط لون وحجم وموضع | `python3 subtitle_burner.py in.mp4 s.srt out.mp4 --style أصفر` |
| 6 | `thumbnail_maker.py` | صورة مصغرة: خلفية صورة أو تدرّج، التفاف نص تلقائي | `python3 thumbnail_maker.py "النص" out.jpg --bg photo.jpg` |
| 7 | `trend_keywords.py` | أنماط كلمات بحث مصرية + تاجز (مش بيانات حية) | `python3 trend_keywords.py "بنزين" --city القاهرة` |
| 8 | `title_caption_tags.py` | 3 عناوين بديلة + كابشن + تاجز جاهزة للنسخ | `python3 title_caption_tags.py "الموضوع" --platform يوتيوب` |
| 9 | `content_analyzer.py` | مدة/أبعاد/سكوت/مستوى صوت + تحذيرات عملية | `python3 content_analyzer.py video.mp4` |
| 10 | `posting_scheduler.py` | خطة نشر أسبوعية بأوقات ذروة مصر | `python3 posting_scheduler.py --posts-per-day 2` |
| 11 | `performance_tracker.py` | تسجيل أداء + تقرير متوسطات وأفضل فيديو | `python3 performance_tracker.py report` |

## المتطلبات
- Python 3.10+
- ffmpeg + ffprobe (لأدوات الصوت/الفيديو)
- Pillow: `pip install pillow` (للصورة المصغرة)
- faster-whisper: `pip install faster-whisper` (للـSTT بس)

## حدود صادقة
- كلمات التريند أنماط صياغة مجربة، مش بيانات بحث حية.
- درجة قوة الهوك تقديرية بقواعد بسيطة، مش نموذج تعلم آلي.
- أوقات النشر تقريبية؛ عدّلها على إحصائيات صفحتك.
