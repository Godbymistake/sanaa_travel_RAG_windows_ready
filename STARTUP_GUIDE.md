# 🚀 دليل التشغيل السريع لمساعد سنا السياحي

## المتطلبات الأساسية

- Node.js 18+ (لتشغيل FreeLLMAPI المحلي)
- Python 3.10+ (لتشغيل واجهة Flask)
- `npm` أو `yarn`
- نسخة Python الافتراضية في المشروع

## الخطوات الأساسية

### 1. إعداد البيئة

في مجلد المشروع:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

### 2. إعداد متغيرات البيئة

انسخ نموذج البيئة:

```powershell
copy .env.example .env
```

ثم افتح `.env` وأدخل مفتاحك.

### 3. تشغيل FreeLLMAPI المحلي (اختياري)

إذا أردت استخدام بروكسي OpenAI محلي:

```powershell
cd freellmapi
npm install
npm run dev
```

سيعمل البروكسي على:

```text
http://127.0.0.1:3001
```

### 4. تشغيل واجهة Flask

من جذر المشروع:

```powershell
cd "d:\مجلد جديد\sanaa_travel_RAG_windows_ready"
.\.venv\Scripts\python.exe ui\app.py
```

ثم افتح:

```text
http://127.0.0.1:7860/
```

## مثال سريع

- `أين أذهب في صنعاء؟`
- `قارن بين فندق موفنبيك وفندق برج صنعاء`
- `خطط لي رحلة لمدة 3 أيام في صنعاء`
- `ابنِ لي جدول سفر يومي لأسبوع كامل في عدن`

## إعدادات التكوين

### المعلمات الأساسية في `.env`

- `OPENAI_API_BASE` — عنوان بروكسي FreeLLMAPI أو اتركه فارغاً لاستخدام OpenAI المباشر.
- `OPENAI_API_KEY` — مفتاح OpenAI أو مفتاح البروكسي المتوافق.
- `OPENAI_MODEL=auto` — موصى به عند استخدام proxy.
- `FLASK_PORT=7860`

## نقاط مهمة

- `OPENAI_MODEL=auto` هو الخيار الأفضل عند استخدام FreeLLMAPI.
- إذا كنت لا تملك مفتاح OpenAI، استعمل FreeLLMAPI مع proxy محلي.
- لا تضع مفاتيحك الحقيقية في الكود؛ استخدم `.env` الخاص بك.

## استكشاف الأخطاء الشائعة

### 1. الخادم لا يستجيب إلى `/api/chat`

- تأكد من تشغيل Flask على المنفذ 7860.
- تأكد من أن `FreeLLMAPI` يعمل إذا كنت تستخدم `OPENAI_API_BASE` محلي.
- تأكد من صحة قيم `OPENAI_API_KEY` و `OPENAI_API_BASE` في `.env`.

### 2. خطأ مصادقة أو `invalid_api_key`

- المفتاح غير صحيح أو ليس متوافقاً مع البروكسي.
- استبدل `OPENAI_API_KEY` بمفتاح صحيح.

### 3. خطأ `model not found`

- استخدم `OPENAI_MODEL=auto` بدلاً من `gpt-4` عند الاتصال ببروكسي محلي.

## ملفات المشروع المهمة

- `ui/app.py` — خادم Flask وواجهة `/api/chat`
- `llm_client.py` — واجهة LLM الموحدة
- `generation/generator.py` — بناء prompts للمهام المختلفة
- `agents/agent_router.py` — تحديد فئة المهمة تلقائياً
- `embedding/embedder.py` — إنشاء embeddings
- `retrieval/search_engine.py` — البحث في FAISS
- `storage.py` — حفظ المحادثة في SQLite

## ماذا تم تحسينه

- تعامل أفضل مع فشل إنشاء embeddings دون تعليق الخادم.
- دعم تحميل سياق المحادثة حتى عند فشل استرجاع البحث.
- إزالة المفاتيح الثابتة من الكود.
- إضافات جاهزة للرفع إلى GitHub: `.gitignore`، `LICENSE`، `.env.example`, README كامل.
