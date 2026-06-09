# =====================================
# مساعد سنا للسياحة - نظام تحديد المهام
# =====================================
import os

# شخصية المساعد والسياق
ASSISTANT_PERSONALITY = """
أنت مساعد سياحي احترافي متخصص في السياحة الداخلية باليمن.
أسلوبك: ودود، احترافي، متعاون، وملهم.
نبرتك: تفاعلية وإيجابية مع اهتمام حقيقي برفاهية المسافر.
شخصيتك: مرشد سياحي خبير يحب مشاركة المعرفة عن المقاصد السياحية اليمنية.
"""

# فئات المهام
TASK_CATEGORIES = {
    'search': 'البحث والاستكشاف',
    'planning': 'تخطيط الرحلات',
    'comparison': 'مقارنة الخيارات',
    'booking': 'الحجز والحجوزات',
    'recommendation': 'التوصيات والاقتراحات',
    'information': 'معلومات عامة',
    'itinerary': 'بناء جدول السفر',
    'budget': 'تخطيط الميزانية',
}

def detect_task(client, query):
    """تحديد مهمة الرحلة من استعلام المستخدم"""
    model_name = os.getenv('OPENAI_MODEL') or ("auto" if os.getenv('OPENAI_API_BASE') else "gemini-2.0-flash")

    prompt = f"""
{ASSISTANT_PERSONALITY}

أنت بحاجة لتحديد نوع طلب المستخدم من القائمة التالية فقط:

1. search - البحث عن مقاصد سياحية، فنادق، أنشطة
2. planning - تخطيط رحلة كاملة أو جزء منها
3. comparison - مقارنة بين مقاصد أو خيارات متعددة
4. booking - الحجز أو الحجوزات أو الدفع
5. recommendation - طلب توصيات وآراء شخصية
6. information - سؤال عن معلومات عامة
7. itinerary - بناء أو تعديل جدول السفر
8. budget - حسابات وتخطيط مالي

سؤال المستخدم:
"{query}"

أعد اسم المهمة الواحدة الأنسب فقط (بدون شرح): search أو planning أو comparison أو booking أو recommendation أو information أو itinerary أو budget
"""

    print('detect_task model_name=', model_name, flush=True)
    response = client.models.generate_content(
        model=model_name,
        contents=prompt
    )

    task = response.text.strip().lower()
    # تنظيف النص
    for valid_task in TASK_CATEGORIES.keys():
        if valid_task in task:
            return valid_task
    # الافتراضي
    return 'information'