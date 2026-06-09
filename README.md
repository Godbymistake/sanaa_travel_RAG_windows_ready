# Sana'a Travel RAG

مرحباً بك في المشروع التجريبي لمساعد سياحي ذكي يدعم واجهة ويب ودمج LLM محلي/سحابي.

## نظرة عامة

هذا المشروع يجمع بين:
- واجهة Flask للرد على استعلامات المستخدم
- تخزين سجل المحادثات في SQLite
- بحث سياقي قائم على FAISS عبر embeddings
- دعم مصادر LLM متعددة عبر `llm_client.py`
- بروكسي OpenAI-compatible محلي عبر `freellmapi`

## البنية العامة

- `ui/app.py` — واجهة الويب Flask وواجهات `/api/*`
- `ui/static/chat.js` — تفاعل المستخدم والـ streaming في المتصفح
- `llm_client.py` — عميل موحد لـ OpenAI/Gemini/proxy
- `embedding/embedder.py` — إنشاء embeddings باستخدام `google-genai`
- `retrieval/search_engine.py` — بناء فهرس FAISS والبحث الدلالي
- `generation/generator.py` — توليد مطالبات مخصصة حسب نوع المهمة
- `agents/agent_router.py` — تصنيف المهمة وحساب فئة الطلب
- `storage.py` — حفظ واسترجاع المحادثات عبر SQLite

## المتطلبات

- Python 3.10 أو أحدث
- Node.js 18+ (في حال استخدام FreeLLMAPI المحلي)
- `pip install -r requirements.txt`
- ملف `.env` مع مفاتيح OpenAI أو FreeLLMAPI

## الإعداد الأولي

1. انسخ ملف البيئة:

```powershell
copy .env.example .env
```

2. افتح `.env` وضع قيمتك:

```text
OPENAI_API_KEY=your_openai_api_key_here
OPENAI_API_BASE=http://127.0.0.1:3001
OPENAI_MODEL=auto
```

- إذا كنت تستخدم FreeLLMAPI محلياً، فتأكد من أن `OPENAI_API_KEY` هو مفتاح FreeLLMAPI الموحد الصحيح عندما يتطلب الخادم المصادقة.
- لا تستخدم قيمة العنصر النائب `your_openai_api_key_here` في `.env`، فهي ستؤدي إلى خطأ 401 Unauthorized.

3. ثبت تبعيات Python:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

4. إذا كنت تستخدم `FreeLLMAPI` محلياً، قم بتشغيله:

```powershell
cd freellmapi
npm install
npm run dev
```

## تشغيل التطبيق

من جذر المشروع:

```powershell
cd "d:\مجلد جديد\sanaa_travel_RAG_windows_ready"
.\.venv\Scripts\python.exe ui\app.py
```

ثم افتح المتصفح على:

```text
http://127.0.0.1:7860/
```

## اختبار المشروع

يمكنك تشغيل أدوات الفحص التالية للتحقق من الإعداد والمحادثات متعددة الأدوار:

```powershell
.\.venv\Scripts\python.exe test_setup.py
.\.venv\Scripts\python.exe tests\chat_test.py
.\.venv\Scripts\python.exe ui\test_api.py
```

## كيفية الاستخدام

- اكتب سؤالاً بالعربية أو الإنجليزية.
- الواجهة تحتوي على أزرار سريعة لبدء المحادثة.
- يتم استخدام سجل المحادثة لإنشاء سياق أعمق لكل جلسة.

## التكوين الموصى به

- `OPENAI_MODEL=auto` عند استخدام FreeLLMAPI المحلي.
- `OPENAI_API_BASE` موجود عند توجيه الطلبات إلى بنية بروكسي محلية.
- استخدم `OPENAI_API_KEY` لمفتاح OpenAI أو مفتاح بروكسي متوافق إذا كان البروكسي يدعم ذلك.

## استكشاف الأخطاء وإصلاحها

### 1. الخادم لا يبدأ

- تأكد من تنشيط البيئة الافتراضية.
- تأكد من تثبيت جميع المتطلبات.

### 2. خطأ `Read timed out` من FreeLLMAPI

- تأكد من تشغيل `freellmapi` على `http://127.0.0.1:3001`.
- تحقق من أن `OPENAI_API_BASE` و `OPENAI_API_KEY` في `.env` صحيحة.

### 3. خطأ مصادقة OpenAI

- إذا رأيت رسالة `Incorrect API key provided`، استبدل المفتاح في `.env` بمفتاح صحيح.

### 4. فشل بناء embeddings

- إذا فشل الاسترجاع، سيستمر التطبيق في العمل باستخدام السياق المتاح فقط.
- تأكد من وجود مفتاح `GEMINI_API_KEY` إذا كنت تستخدم Gemini لإنشاء embeddings.

## ملفات إضافية

- `.env.example` — نموذج إعداد متغيرات البيئة.
- `.gitignore` — تجاهل ملفات البيئة والمؤشرات الكبيرة.
- `LICENSE` — ترخيص MIT.

## رفع المشروع إلى GitHub

1. أنشئ مستودع Git محلي:

```powershell
git init
```

2. أضف الملفات المطلوبة:

```powershell
git add .
```

3. أنشئ أول `commit`:

```powershell
git commit -m "Initial commit: Sana'a Travel RAG with Flask UI and FreeLLMAPI support"
```

4. إذا كان لديك مستودع GitHub جاهز، أضف الـ remote:

```powershell
git remote add origin https://github.com/your-username/your-repo-name.git
```

5. ادفع التغييرات إلى GitHub:

```powershell
git push -u origin main
```

> إذا كان الفرع الرئيسي لديك `master` بدلاً من `main`، استخدم `git push -u origin master`.
## GitHub CI

هذا المستودع يحتوي الآن على ملف GitHub Actions في `.github/workflows/python-ci.yml` يقوم بـ:
- تثبيت تبعيات Python
- تشغيل `python -m py_compile` على الملفات الأساسية

إذا قمت بدفع المشروع إلى GitHub، سيتحقق GitHub تلقائياً من بناء Python وتهيئة المستودع.
## شرح رفع المشروع إلى GitHub

- تأكد من أن `.env` غير مضمّن في المستودع عبر `.gitignore`.
- لا ترفع مفاتيح API حقيقية إلى GitHub.
- استخدم `README.md` و`LICENSE` كمستندات أساسية للمشروع.
- يمكنك إنشاء مستودع جديد على GitHub واتباع رابط `Quick setup` للحصول على عنوان الـ remote.

## ما تم تحسينه في هذه النسخة

- معالجة فشل إنشاء embeddings بشكل أسرع بدلاً من تعليق الخادم.
- استرجاع المعلومات يعمل بشكل متدرج حتى لو فشل embedding الاستعلام.
- حذف المفاتيح الثابتة من الكود.
- إعداد توثيق وإرشادات GitHub واضحة.
