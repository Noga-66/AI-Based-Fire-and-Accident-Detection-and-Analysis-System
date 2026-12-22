# AIN — Eye of the City | Streamlit Dashboard

واجهة تفاعلية للمودل الأصلي المدرب من مشروع عين المدينة.

## التشغيل على Windows
1. فك ضغط الملف بالكامل.
2. ثبّت Python 3.12 (64-bit) وفعل Python Launcher عند التثبيت إن لم يكن موجوداً.
3. افتح `Run_AIN.bat` بضغطتين. في أول مرة يحمّل المكتبات من الإنترنت، وقد يستغرق عدة دقائق ويحتاج مساحة تخزين.
4. ستفتح الواجهة في المتصفح تلقائياً، أو افتح http://localhost:8501.

## التشغيل يدوياً
افتح Terminal في مجلد المشروع:

```powershell
py -3.12 -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe -m streamlit run app.py
```

على macOS/Linux (Python 3.12):
```bash
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m streamlit run app.py
```

## استخدام الواجهة
- ارفع صورة أو فيديو قصير، ثم اضغط Analyze scene.
- الصورة: تظهر أعلى فئة وتوزيع احتمالات Softmax للفئات الأربع.
- الفيديو: يظهر التصنيف بالأغلبية، والنسبة من الأصوات، وتفاصيل الفريمات، مع إمكانية تنزيل CSV.
- من الـ Sidebar يمكن تعديل الفاصل الزمني لأخذ الفريمات (الافتراضي نصف ثانية). حد أقصى 240 فريم تم أخذ عينات منها و100 MB للملف.
- الرادار المتحرك وسطر المسح أثناء التحليل مؤثرات بصرية توضيحية، وليست بيانات مباشرة من كاميرا أو حساسات.

## ملفات المشروع
- app.py: واجهة Streamlit.
- style.css: التصميم والتأثيرات المتحركة.
- engine.py: قراءة الصور والفيديو وتشغيل المودل.
- ain_cnn_simple.keras: المودل الأصلي كما تم رفعه، بدون إعادة تدريب أو تعديل.
- requirements.txt: المكتبات.


live demo [https://ain-eye-of-the-city.streamlit.app/]
- Run_AIN.bat: تشغيل تلقائي على Windows.
- .streamlit/config.toml: إعدادات واجهة Streamlit.

ترتيب الفئات: Fire, Smoke, Accident, Normal. مدخل المودل 128×128 RGB. المودل يحتوي على Rescaling داخلي، لذلك لا يتم القسمة على 255 مرة أخرى. دقة 91.31% المعروضة مأخوذة من Notebook على test set (11,142 صورة)، وليست ضماناً لدقة كل توقع. النظام تجريبي وليس خدمة طوارئ.
