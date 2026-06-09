from google import genai
import os
from agents.agent_router import ASSISTANT_PERSONALITY, TASK_CATEGORIES

# =====================================
# توليد الإجابة - نظام شامل
# =====================================

def get_system_prompt(task_type="information"):
    """بناء رسالة النظام حسب نوع المهمة"""
    base_prompt = f"""{ASSISTANT_PERSONALITY}

أنت متخصص في السياحة اليمنية وتنظيم الرحلات.
مهمتك الحالية: {TASK_CATEGORIES.get(task_type, 'مساعدة عامة')}

اعتمد فقط على المعلومات الموجودة في السياق.
إذا لم تجد معلومات كافية، قل: "لم أجد معلومات كافية، لكن يمكنني مساعدتك بـ..."

أسلوب الإجابة:
- واضح ومنظم
- ودود واحترافي
- مختصر لكن شامل
- مع تقديم خيارات إضافية عند الحاجة
"""
    
    if task_type == "planning":
        base_prompt += "\nركز على: التسلسل الزمني، الميزانية، الراحة، السلامة.\n"
    elif task_type == "comparison":
        base_prompt += "\nركز على: المميزات، العيوب، السعر، التقييم، الخدمات.\n"
    elif task_type == "recommendation":
        base_prompt += "\nركز على: الملاءمة الشخصية، القيمة مقابل المال، التجارب الفريدة.\n"
    elif task_type == "itinerary":
        base_prompt += "\nركز على: التنظيم اليومي، الأنشطة، الوقت، الانتقالات.\n"
    elif task_type == "budget":
        base_prompt += "\nركز على: التكاليف المفصلة، الطرق الاقتصادية، الحسم والعروض.\n"
    
    return base_prompt

def _get_model_name():
    return os.getenv('OPENAI_MODEL') or ("auto" if os.getenv('OPENAI_API_BASE') else "gemini-2.0-flash")


def build_answer_prompt(query, context, task_type="information"):
    system_prompt = get_system_prompt(task_type)
    return f"""{system_prompt}

السياق والمعلومات المتاحة:
{context}

سؤال المستخدم:
{query}

أجب بأسلوب مناسب للمهمة وودي واحترافي.
"""


def generate_answer(client, query, context, task_type="information"):
    """توليد إجابة احترافية حسب المهمة والسياق"""
    model_name = _get_model_name()
    print('generate_answer model_name=', model_name, flush=True)
    prompt = build_answer_prompt(query, context, task_type)
    response = client.models.generate_content(
        model=model_name,
        contents=prompt
    )
    return response.text


# =====================================
# مقارنة متقدمة بين الخيارات
# =====================================

def build_comparison_prompt(query, context):
    system_prompt = get_system_prompt("comparison")
    return f"""{system_prompt}

المعلومات المتاحة:
{context}

طلب المقارنة:
{query}

قدم مقارنة منظمة تتضمن:
1️⃣ ملخص سريع للخيارات
2️⃣ جدول مقارنة (الأسعار، المميزات، التقييمات)
3️⃣ المزايا والعيوب لكل خيار
4️⃣ التوصية النهائية مع التبرير

اجعل الإجابة سهلة الفهم وجذابة.
"""


def compare_items(client, query, context):
    """مقارنة متقدمة منظمة بين الخيارات"""
    model_name = _get_model_name()
    prompt = build_comparison_prompt(query, context)
    response = client.models.generate_content(
        model=model_name,
        contents=prompt
    )
    return response.text


# =====================================
# بناء جدول الرحلة (Itinerary)
# =====================================

def build_itinerary_prompt(query, context):
    system_prompt = get_system_prompt("itinerary")
    return f"""{system_prompt}

المعلومات المتاحة:
{context}

طلب برنامج الرحلة:
{query}

بناءً على المعلومات المتاحة، قدم جدول رحلة منظم يتضمن:
- اليوم والتاريخ
- الأنشطة الرئيسية
- أوقات التجمع والانتقال
- الوجبات والراحة
- نقاط الاهتمام والمعالم

اجعل الجدول واضحاً وسهل المتابعة.
"""


def build_itinerary(client, query, context):
    """بناء جدول رحلة منظم"""
    model_name = _get_model_name()
    prompt = build_itinerary_prompt(query, context)
    response = client.models.generate_content(
        model=model_name,
        contents=prompt
    )
    return response.text
