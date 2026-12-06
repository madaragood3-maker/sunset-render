فيديو "سيل الوادي" - جاهز للرندر
================================
الملفات:
  projects/wadi/script.txt      النص (176 كلمة)
  projects/wadi/words.json      توقيت كل كلمة (مبني من صوتك)
  projects/wadi/make_story.py   يولّد الستوري (50 لقطة) على توقيت الكلمات
  projects/wadi/story.json      الستوري
  projects/wadi/final.json      المدخل النهائي للرندر
  public/audio/wadi.wav         صوتك + مؤثرات + موسيقى خلفية (متمكسة)

الرندر على الكمبيوتر:
  npm install
  bash render.sh          (ويندوز: render.bat)   -> out/wadi.mp4

الرندر من الموبايل (GitHub Actions):
  ارفع المشروع كله على ريبو، افتح Actions > Render > Run workflow، وحمّل wadi-video.

لو عدّلت شيء في make_story.py:
  python3 projects/wadi/make_story.py
  npx tsx scripts/build-video.ts projects/wadi
  python3 scripts/mix_audio.py projects/wadi/audio/narration.wav projects/wadi/words.json public/audio/wadi.wav --sounds projects/wadi/sounds.json --bed-db 8
  python3 projects/wadi/qa.py        (فحص الإطارات)

ملاحظات:
  - توقيت الكلمات مبني من فترات الصمت في الصوت، دقته تقريبًا ±0.3 ثانية.
    لو شغّلت align.py (Whisper) لا تنسَ تغيير language إلى "ar"، وتأكد أن عدد الكلمات 176 قبل ما تعيد توليد الستوري.
  - عدّلت المحرك: مياه ترتفع، شفافية الزجاج، حركة الأجسام، ارتفاع الشخصية (rise)، وحركات جديدة للتسلق والقفز.
