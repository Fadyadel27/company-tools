# أدوات الشركة الـ23 — لصناعة فيديو يطلع تريند

كل أداة ملف بايثون مستقل، واجهة سطر أوامر واضحة (`--help` لأي أداة)،
تعليقات ورسائل بالعربي، ومعالجة أخطاء برسائل مفهومة. مفيش مفاتيح API
ولا خدمات مدفوعة — بس ffmpeg وPillow وfaster-whisper (اختيارية للـSTT).

| # | الأداة | بتعمل إيه | مثال |
|---|--------|-----------|------|
| 1 | `hook_generator.py` | هوكس لأول 3 ثواني: أنماط عامة + ديني/قصص قرآنية (`--niche`) ودرجة قوة 0-100 | `python3 hook_generator.py "أصحاب الكهف" --niche قصص` |
| 2 | `script_writer.py` | هيكل سكربت بتوقيتات وعدد كلمات مستهدف، 3 أساليب | `python3 script_writer.py "الموضوع" --duration 45 --style كوميدي` |
| 3 | `stt_transcribe.py` | صوت→نص عربي، توقيتات كلمات، إخراج نص/SRT/JSON | `python3 stt_transcribe.py a.mp3 --format srt -o a.srt` |
| 4 | `silence_cutter.py` | قصّ السكوت + تطبيع صوت loudnorm | `python3 silence_cutter.py in.mp4 out.mp4 --normalize` |
| 5 | `subtitle_burner.py` | حرق ترجمة SRT بأنماط لون وحجم وموضع | `python3 subtitle_burner.py in.mp4 s.srt out.mp4 --style أصفر` |
| 6 | `thumbnail_maker.py` | صورة مصغرة: خلفية صورة أو تدرّج، التفاف نص تلقائي | `python3 thumbnail_maker.py "النص" out.jpg --bg photo.jpg` |
| 7 | `trend_keywords.py` | **كلمات بحث حية** من اقتراحات يوتيوب الفعلية (autocomplete، مصر/عربي) + قوالب fallback | `python3 trend_keywords.py "آية الكرسي"` |
| 8 | `title_caption_tags.py` | عناوين بحثية بعدّ أحرف وحدود يوتيوب + وصف + تاجز حية من autocomplete | `python3 title_caption_tags.py "آية الكرسي" --sheikh "سعود الجمعة"` |
| 9 | `content_analyzer.py` | مدة/أبعاد/سكوت/مستوى صوت + تحذيرات عملية | `python3 content_analyzer.py video.mp4` |
| 10 | `posting_scheduler.py` | جدولة حسب نوع المحتوى بتوقيت القاهرة (أذكار صباح 7ص، مساء 10م، قصص 8م، كهف الجمعة 8ص) + خطة أسبوع | `python3 posting_scheduler.py` |
| 11 | `performance_tracker.py` | لقطات أداء 24/48 ساعة (JSON) + معدل نمو ومشاهدات/ساعة وتنبيه أسرع فيديو نمواً | `python3 performance_tracker.py report` |

| 12 | `shorts_cutter.py` | تقطيع فيديو طويل لشورتات عمودية 1080x1920 بأقوى لحظات طاقة الصوت (+SRT اختياري) | `python3 shorts_cutter.py long.mp4 --clips 3 --length 30` |
| 13 | `trend_alert.py` | تنبيه ترند يومي ديني/قصصي من بحث يوتيوب الحي بتوسيعات زمنية | `python3 trend_alert.py` |
| 14 | `series_generator.py` | سلسلة أجزاء من موضوع ناجح: عنوان+هوك+زاوية+CTA لكل جزء | `python3 series_generator.py "أصحاب الكهف" --niche قصص` |
| 15 | `comment_replies.py` | ردود كومنتات مقترحة مصنفة (دعاء/سؤال/طلب/نقد...) | `python3 comment_replies.py "جزاكم الله خيرا"` |
| 16 | `auto_captions.py` | كابشن متزامن تلقائياً: STT بتوقيتات كلمات → SRT أسطر قصيرة + حرق بخط Noto Naskh | `python3 auto_captions.py video.mp4` |
| 17 | `thumbnail_analyzer.py` | تحليل صورة مصغرة: سطوع/تباين/تشبع/ألوان سائدة/مساحة نص تقريبية/وضوح موبايل + درجة وتوصيات (صورة أو مجلد منافسين) | `python3 thumbnail_analyzer.py thumb.jpg` |
| 18 | `performance_forecast.py` | توقع جاهزية قبل النشر من الهوك+العنوان+الصورة+وقت النشر مع تفسير كل عامل (تقديري) | `python3 performance_forecast.py --title "..." --thumb thumb.jpg --type قصص --time 20:00` |
| 19 | `weekly_report.py` | تقرير أسبوعي عربي ماركداون من بيانات المتتبع + خطة نشر الأسبوع الجاي + توصيات | `python3 weekly_report.py` |

| 20 | `best_time_learner.py` | يتعلم أفضل أوقات النشر من لقطاتنا (مشاهدات/ساعة حسب الفترة والنوع) + تحذير عينة صغيرة | `python3 best_time_learner.py` |
| 21 | `keyword_competition.py` | منافسة كلمة تقديرية من عمق autocomplete + عبارات long-tail أسهل (مش حجم بحث) | `python3 keyword_competition.py "آية الكرسي"` |
| 22 | `multiplatform_planner.py` | خطة نشر يوتيوب/تيك توك/فيسبوك: مقاسات وحدود أحرف وهاشتاجات وأوقات وفحص | `python3 multiplatform_planner.py "قصة أصحاب الكهف" --type قصص` |
| 23 | `channel_health.py` | صحة قناة من CSV ستوديو/يدوي: أفضل/أضعف، شورتس/طويل، توصيات أسبوع | `python3 channel_health.py studio.csv` |

## تطوير 2026-12-12 (اتختبر فعلياً)
- `trend_keywords "آية الكرسي"`: رجّع ~57 عبارة بحث حقيقية من يوتيوب
  (مكررة 7 مرات، بصوت عبد الباسط/المعيقلي، فضل آية الكرسي قبل النوم...)
  والمصدر مكتوب صراحة «حي». `--offline` بيرجع للقوالب وبيقول كده.
- `performance_tracker`: لقطتين تجريبيتين (24/48س) لفيديوهين —
  التقرير حسب النمو (+158.3%، 79.2 مشاهدة/ساعة) وعلّم الأسرع نمواً.
- `posting_scheduler --start 2026-12-14`: خطة أسبوع كاملة، الجمعة
  08:00 سورة الكهف + 20:00 قصص، وباقي الأيام 07:00 صباحي + ليلي.
- `hook_generator --niche قصص/ديني`: هوكس «ناموا 309 سنة» للقصص،
  و«لو قلتها الصبح ربنا يحفظك» للتلاوة — من غير خلط بين النيشين.
- `title_caption_tags "آية الكرسي" --sheikh "سعود الجمعة"`: 5 عناوين
  بحثية بعدّ أحرف (35–63، كلها ✅ تحت 70) وتاجز حية من بحث يوتيوب.

## تطوير ثانٍ 2026-12-12 (اتختبر فعلياً)
- `shorts_cutter` على فيديو أصحاب الكهف المتحرك (79ث): اختار أقوى
  لحظتين (0–20ث و58–78ث) وقصّ شورتين 1080x1920 + `moments.json`.
  الاختيار بطاقة الصوت بس؛ `--srt` بيقرّب البداية لبداية جملة.
- `trend_alert`: بحث حي فعلي — أعلى عبارات اليوم: «خواتيم البقرة»،
  «آية الكرسي»، «قصة سيدنا يوسف»، «أذكار المساء مكررة» + اقتراح
  موضوع اليوم. عبارات مكررة من الاقتراحات بتتفلتر.
- `series_generator "أصحاب الكهف" --niche قصص`: أجزاء بزوايا
  (بداية صادمة/اختبار/تحول/معجزة/عبرة) عناوينها 45–52 حرف.
- `comment_replies`: تصنيف صح لطلب دعاء/طلب محتوى/آمين/نقد
  (أولوية الطلب قبل السؤال العام) وردين مقترحين لكل كومنت.
- `performance_tracker ab-add/ab-report`: نسختا عنوان تجريبيتين
  (50 مقابل 87.5 مشاهدة/ساعة) — الفائز B بفرق +75% «فرق حاسم».
- `content_analyzer --prepublish` على شورت آية الكرسي: 10 بنود ✅
  وتحذير حقوق نشر يدوي واحد. كشف الفريمات البيضاء اتختبر بفيديو
  أبيض صناعي (6/6 عينة) بعد ضبط العتبة YAVG>=234.

## المتطلبات
- Python 3.10+
- ffmpeg + ffprobe (لأدوات الصوت/الفيديو)
- Pillow + numpy: `pip install pillow numpy` (للصورة المصغرة وتحليلها)
- faster-whisper: `pip install faster-whisper` (للـSTT بس)
- شبكة (اختيارية): للكلمات/التاجز الحية بس؛ من غيرها الأدوات
  بتشتغل بالقوالب وبتعلن المصدر.

## حدود صادقة
- الكلمات الحية اقتراحات بحث يوتيوب الحقيقية، لكنها **مش حجم بحث**
  ولا ترتيب منافسة — دي محتاجة أدوات مدفوعة (vidIQ/TubeBuddy).
- درجة قوة الهوك تقديرية بقواعد بسيطة، مش نموذج تعلم آلي.
- أوقات النشر مبنية على عادات جمهور المحتوى الديني؛ عدّلها على
  «وقت نشاط الجمهور» في يوتيوب ستوديو بعد أسبوعين من البيانات.
- متتبع الأداء: لقطات يدوية أو استيراد CSV من تصدير تحليلات
  ستوديو (`import-csv`)؛ الشد المباشر من الحساب لسه مش موجود.
- `auto_captions` دقة تفريغه على قد موديل STT — أخطاء إملائية
  في العامية القاهرية واردة (اتشافت في الاختبار)؛ راجع الـSRT
  قبل الحرق/النشر خصوصاً في الآيات.
- `thumbnail_analyzer` مساحة النص تقدير من الحواف مش OCR،
  ودرجته ودرجة `performance_forecast` إرشادية بقواعد عامة —
  مش تنبؤ بمشاهدات؛ تتعاير بعد بيانات حقيقية.
- `shorts_cutter` بيختار بطاقة الصوت مش بفهم المحتوى — راجع
  اللحظات قبل النشر؛ القصّ الوسطي ممكن يقطع عناصر على الأطراف
  (استخدم `--blur-bg` للأفقي).
- `trend_alert` قوة العبارة = تكرار/ترتيب الاقتراحات، مش حجم بحث.
- فحص ما قبل الرفع ميقدرش يكشف حقوق النشر فعلياً — تنبيه يدوي بس.
  وفحصه بياخد وقت على الفيديوهات الطويلة (فك ترميز كامل كذا مرة).

## تطوير ثالث 2026-12-12 — المرحلة 3 (اتختبر فعلياً)
- `auto_captions` على مقطع 25ث من فيديو أصحاب الكهف النهائي
  (موديل small): 9 أسطر كابشن متزامنة بتوقيتات كلمات + نسخة محروقة
  اتفحص فريم منها بصرياً — النص العربي سليم ومقروء RTL بخط
  Noto Naskh. أخطاء تفريغ عامية ظهرت (تصحب/تلت مية) فالمراجعة
  قبل النشر لازمة. فك الصوت بـffmpeg لمصفوفة 16kHz عشان كسر
  توافق إصدارات مكتبة av مع faster-whisper.
- `thumbnail_analyzer` على صورة الكهف المصغرة: درجة 79/100
  (سطوع 18.2% — تنبيه إنها غامقة، تباين 22.7%، تشبع 60.4%،
  مساحة نص تقريبية 2.6% بعد معايرة عتبة الحواف على الصورة
  الفعلية، وضوح موبايل تباين 23.3%).
- `performance_forecast` على فيديو الكهف نفسه (عنوانه وهوكه
  وصورته ونشر 20:00 قصص): 88/100 — هوك 90، عنوان 86، صورة 79،
  وقت 100، وأضعف عامل الصورة. تقديري صراحة.
- `performance_tracker import-csv` بملف تصدير ستوديو تجريبي
  في /tmp: استورد فيديوهين (تخطى صف Total، قرأ فواصل الألوف،
  بنى روابط من معرّف الفيديو) + لقطة 48س يدوية → نمو +150%.
- `weekly_report` على نفس البيانات التجريبية: تقرير عربي كامل
  بالأرقام والأعلى والأسرع وخطة نشر الأسبوع الجاي وتوصيات.
  مفيش بيانات تجريبية اتسابت في مجلد الأدوات.

## تطوير رابع 2026-12-12 — بقية الخطة (اتختبر فعلياً)
- `best_time_learner` ببيانات تجريبية /tmp (4 فيديوهات بساعات نشر):
  مساء الذروة وسيط 133.3 مشاهدة/ساعة، صباح بدري 75، ضهر 8.3 —
  مع تحذير عينة صغيرة صريح وعدم تغيير الجدول الافتراضي.
- `keyword_competition` حياً: «آية الكرسي» منافسة تقديرية 82/100
  (96 اقتراح فريد، 8/8 توسيعات)، «أصحاب الكهف» 77/100 (47 اقتراح)
  + عبارات long-tail أسهل لكل كلمة. تقديري معلن، مش حجم بحث.
- `multiplatform_planner` على قصة أصحاب الكهف: خطة 3 منصات
  بمقاسات وحدود أحرف (عنوان يوتيوب 51/100 ✅) وهاشتاجات وفحص.
- `channel_health` بCSV ستوديو تجريبي /tmp (5 فيديوهات): 10,830
  مشاهدة، 79 مشترك جديد، الأفضل سورة الكهف، توصيات أسبوع.
  فيديو 1:19 اتحسب شورتس بمعيار المدة (≤180ث) — راجع التصنيف
  لو الفيديو القصير مقصود طويل.

## مرحلة 5 — 21 أداة جديدة (2026-12-12) — الإجمالي 44 أداة
gaming_trend_titles (عناوين أكواد ألعاب حية)، dialogue_splitter (حوار→طلب Instinct)،
sync_checker (مدة/صوت ساكت/صمت/فريمات سوداء قبل التسليم)، episode_planner (حلقات/دفعات/شورتات)،
audio_loudness_normalizer، voice_segmenter، subtitle_timing_shifter، video_speed_fitter،
arrow_overlay_maker، frame_drift_checker، posting_conflict_checker، redeem_code_tracker،
retention_risk_analyzer، thumbnail_text_fit، thumbnail_variant_maker، publish_pack_builder،
backup_manifest، channel_lineup_calendar، trend_keyword_differ، comment_sentiment_meter،
hook_first3s_checker. كلها اتختبرت على بيانات حقيقية (PMGC/المغارة/سكينه) — الحدود في تقرير المرحلة.

## مرحلة 6 — مؤثرات صوتية للمشاهد (2026-12-12، بطلب الريس)
- `sfx_library.py`: مكتبة 20 مؤثر مولّدة برمجياً بـffmpeg بدون ملفات
  خارجية — حماس (riser/whoosh/boom/drum_hit/crowd_cheer/sword_clash)،
  رعب (drone/heartbeat/whisper_noise/sting/creak/wind)، كوميدي
  (boing/pop/slide_whistle/record_scratch)، انتقالات
  (swoosh/ding/notification/cash_register). `--list/--category/--only/
  --out-dir/--format wav|mp3`. الافتراضي: `~/workspace/company/sfx_library/`.
- `sfx_mixer.py`: تركيب مؤثرات عند ثوانٍ محددة `--at "3.5:boom,7:whoosh@0.6"`
  أو `--json cues.json`، مستوى لكل مؤثر، إخراج ملف جديد والأصل ما يتمسّش.
  المؤثر الناقص بيتولّد تلقائياً؛ ولو الفيديو بلا صوت أصلاً بيتبني مسار صامت.
- اتختبر فعلياً: توليد الـ20 كلهم + volumedetect لكل ملف (مفيش صمت؛
  max بين ‎-12.8 و‎-3.0 dB، مستوى آمن)، وميكسر على أول 12ث من
  cave_sample (sting/boom/whoosh/heartbeat) + اختبار JSON (ding/riser).
- حدود صادقة: المؤثرات مولّدة رياضياً (تقريبية) مش تسجيلات حقيقية.
  الأقوى: boom/riser/heartbeat/ding/sting. الأضعف تقريباً: crowd_cheer
  وrecord_scratch وcash_register وwhisper_noise — طبقة دعم تحت المشهد،
  مش بديل عن تسجيل حقيقي لو المشهد معتمد عليها.

- `voice_studio.py`: أصوات عربية (قاهري ar-EG + فصحى ar-SA عبر edge-tts، بديل gTTS عند حجب الشبكة) + backends اختيارية بمفاتيح بيئة: --backend hamsa (HAMSA_API_KEY) / sawtak (SAWTAK_API_KEY+SAWTAK_VOICE_ID) / speechgen (SPEECHGEN_TOKEN+SPEECHGEN_EMAIL) — جملة أو حوار بشخصيات جاهزة + timings.json لمزامنة الشفايف
- `lip_sync_2d.py`: مزامنة شفايف كارتون 2D عبر Rhubarb Lip Sync 1.14 (مثبت في `bin/rhubarb-1.14.0/`) — صورة شخصية + صوت + إحداثيات البق `--mouth x,y,w` (كسور 0-1) ← فيديو عمودي بأشكال بق A-H/X مرسومة وحركة تنفس خفيفة + ملف cues.json. المحلل الافتراضي phonetic (ينفع عربي)، وpocketSphinx إنجليزي. مثال: `python3 lip_sync_2d.py --image scene.webp --audio voice.mp3 --mouth 0.25,0.445,0.11 --out talking.mp4`
- `character_animator.py`: تحريك شخصية 2D محدود (Talking Head) بدون ميزانية فيديو — Rhubarb للشفايف + تمايل راس + رمش + كاميرا push/left/right. مثال رفاعي: `--mouth 0.58,0.435,0.14 --eyes 0.52,0.315,0.75,0.315 --skin 235,165,110 --camera push`. حدود: أشكال بق مرسومة بسيطة ورقعة جلد باينة سنة على الوش نصف الواقعي؛ ما بيحرّكش إيدين/جسم (ده يحتاج Rig في Tahoma2D/OpenToonz/Synfig).
- Tahoma2D/OpenToonz/Synfig: برامج GUI للـRig والعظام؛ Tahoma2D لينكس ~498MB وتنزيله فشل/وقف عند 270MB والبيئة headless، فما اتثبتش. البديل الجاهز: Rhubarb بيطلع `.dat` (Moho/OpenToonz/Tahoma) — اتولد `refai/output/rafaai_11_mouth.dat` فعلياً. `openfacefx` اتثبت pip كبديل منحنيات Viseme.

## قواعد برمجة جاهزة
- `ponytail_rules/` — قواعد Ponytail والمهارة الكاملة (`AGENTS.md` + `SKILL.md` + ترخيص MIT):
  أقل كود جديد ممكن، إعادة استخدام الموجود والمكتبة القياسية أولاً،
  من غير بلجن ولا هوكس. انسخ `AGENTS.md` لجذر المشروع لتفعيلها.

## مهارات فريق الوكيل (2026-12-15)
- `agent_team_skills/` — مهارات مختارة من دليل 7lol بموافقة فادي (Markdown فقط):
  مونتير ffmpeg، باحث last30days، منهجية superpowers (15)، CLI-Anything (2)،
  والباقي روابط موثقة بس. التفاصيل والتراخيص في `agent_team_skills/README.md`.
- `design_md/` — 134 ملف DESIGN.md جاهز (ألوان/خطوط مواقع مشهورة، MIT).

## قواعد مراجعة وفحص صارم (2026-12-15)
- `agent_operations_kit/` — من Chisiki1/muse-agent-operations-kit (MIT، Markdown فقط بموافقة فادي):
  مهارتا اكتشاف/إصلاح الأخطاء + فحص صارم قبل التسليم + قواعد مراجعة تلقائية في AGENTS.md.
  الكيت الكامل والسجلات والتدقيقات المجدولة ما اتثبتوش عمداً. التفاصيل في `agent_operations_kit/README.md`.
