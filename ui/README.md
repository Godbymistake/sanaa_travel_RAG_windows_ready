واجهة المحادثة الحديثة

تشغيل محلي سريع:

1. ثبت المتطلبات:

```bash
python -m pip install -r requirements.txt
```

2. شغل السيرفر:

```bash
python ui/app.py
```

ثم افتح المتصفح على `http://localhost:7860`.

دمج مع خط المعالجة الخلفي:
- حاليا نقطة النهاية `/api/chat` ترجع ردًا تجريبيًا. لاستدعاء نموذج الذكاء الاصطناعي أو وظائف البحث، قم باستيراد الدوال المناسبة من المشروع (`generation.generator`, `retrieval.search_engine`، إلخ) داخل `ui/app.py` واطلبها.
