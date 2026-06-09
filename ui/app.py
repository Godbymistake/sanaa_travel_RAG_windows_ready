from flask import Flask, render_template, request, jsonify, Response, stream_with_context
import os
import sys
import numpy as np

try:
    from dotenv import load_dotenv
except ImportError:
    load_dotenv = None

PLACEHOLDER_API_KEYS = {
    'your_openai_api_key_here',
    'your_gemini_api_key_here',
    'changeme',
    'replace_with_your_api_key',
    'none',
    'null',
    '***',
}


def _sanitize_api_key(value):
    if not value:
        return None
    value = str(value).strip()
    if not value:
        return None
    normalized = value.lower()
    if any(placeholder in normalized for placeholder in PLACEHOLDER_API_KEYS):
        return None
    return value

if load_dotenv:
    load_dotenv(override=True)

sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from processing.data_loader import load_data
from embedding.embedder import create_embeddings
from retrieval.search_engine import (
    create_faiss_index,
    load_index,
    save_index,
    search
)

from agents.agent_router import detect_task, TASK_CATEGORIES

from generation.generator import (
    generate_answer,
    compare_items,
    build_itinerary,
    build_answer_prompt,
    build_comparison_prompt,
    build_itinerary_prompt,
)

from llm_client import Client
import urllib.request
import urllib.error
from storage import init_db, save_message, clear_history, get_messages

app = Flask(__name__, template_folder="templates", static_folder="static")


# ====== Initialize Gemini Client (reuse same key as main.py) ======
# Prefer direct provider keys if available, otherwise use local FreeLLMAPI.
openai_api_key = _sanitize_api_key(os.getenv('OPENAI_API_KEY'))
if openai_api_key and not os.getenv('LLM_API_KEY'):
    os.environ['LLM_API_KEY'] = openai_api_key
    # Preserve an explicit OPENAI_API_BASE if the key is intended for a proxy.
    if os.getenv('OPENAI_API_BASE') in (None, ''):
        os.environ.pop('OPENAI_API_BASE', None)
elif os.getenv('OPENAI_API_KEY') and not openai_api_key:
    os.environ.pop('OPENAI_API_KEY', None)

gemini_api_key = _sanitize_api_key(os.getenv('GEMINI_API_KEY'))
if gemini_api_key and not os.getenv('LLM_API_KEY'):
    os.environ['LLM_API_KEY'] = gemini_api_key
elif os.getenv('GEMINI_API_KEY') and not gemini_api_key:
    os.environ.pop('GEMINI_API_KEY', None)

if not os.getenv('LLM_API_KEY'):
    if not os.getenv('OPENAI_API_BASE'):
        os.environ['OPENAI_API_BASE'] = 'http://127.0.0.1:3001'

# create client after ensuring env vars so `Client` picks the right provider
client = Client()


# ====== LLM API health check ======
def check_llm_api():
    # only applicable when using openai-compatible backend
    base = os.getenv('OPENAI_API_BASE')
    if client.provider != 'openai' or not base:
        return {'ok': True, 'msg': 'not using openai provider or OPENAI_API_BASE not set'}

    url = base.rstrip('/') + '/v1/models'
    try:
        req = urllib.request.Request(url, method='GET')
        api_key = _sanitize_api_key(os.getenv('LLM_API_KEY')) or _sanitize_api_key(os.getenv('OPENAI_API_KEY'))
        if api_key:
            req.add_header('Authorization', f'Bearer {api_key}')
        with urllib.request.urlopen(req, timeout=5) as resp:
            return {'ok': True, 'status': resp.status, 'url': url}
    except Exception as e:
        return {'ok': False, 'error': str(e), 'url': url}


# check at startup and warn
_llm_status = check_llm_api()
if not _llm_status.get('ok'):
    print('تحذير: فحص LLM API فشل:', _llm_status)


# ====== Load data and embeddings / index (one-time at startup) ======
all_texts = load_data()

if os.path.exists("vectors.npy") and os.path.exists("faiss.index"):
    all_embeddings = np.load("vectors.npy")
    main_index = load_index("faiss.index")
else:
    try:
        all_embeddings = create_embeddings(
            all_texts,
            task_type="RETRIEVAL_DOCUMENT"
        )
        np.save("vectors.npy", all_embeddings)
        main_index = create_faiss_index(all_embeddings)
        save_index(main_index)
    except Exception as e:
        print('Warning: failed to build embeddings at startup:', e, flush=True)
        all_embeddings = None
        main_index = None
init_db()


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/api/chat', methods=['POST'])
def chat():
    """معالج الرسائل الرئيسي"""
    data = request.get_json() or {}
    message = data.get('message', '').strip()
    session_id = data.get('session_id') or 'default'
    stream = bool(data.get('stream', False))
    print('api/chat called', {'message': message, 'session_id': session_id, 'stream': stream}, flush=True)
    if not message:
        return jsonify({"reply": "اكتب رسالة لتلقي رد."})

    try:
        # تحديد المهمة
        task = detect_task(client, message)

        # تحميل سجل المحادثة السابق لتحسين السياق
        history_messages = get_messages(session_id, limit=20)
        history_text = "\n".join(
            f"{'المستخدم' if msg['role'] == 'user' else 'المساعد'}: {msg['content']}"
            for msg in history_messages
        )

        # البحث في قاعدة المعرفة
        context = ""
        try:
            query_embedding = create_embeddings([message], task_type="RETRIEVAL_QUERY")
            if main_index is not None and query_embedding is not None:
                distances, indices = search(main_index, query_embedding)
                for i in indices[0]:
                    context += all_texts[i] + "\n\n"
        except Exception as e:
            print('Warning: retrieval embedding failed:', e, flush=True)

        if history_text:
            context = f"سجل المحادثة السابقة:\n{history_text}\n\nالمعلومات المسترجعة:\n{context}"
        else:
            context = f"المعلومات المسترجعة:\n{context}"

        # حفظ رسالة المستخدم قبل المعالجة
        try:
            save_message(session_id, 'user', message)
        except Exception:
            pass

        # إنشاء السلسلة المطلوبة للرد
        if task == "comparison":
            prompt = build_comparison_prompt(message, context)
        elif task == "itinerary":
            prompt = build_itinerary_prompt(message, context)
        else:
            prompt = build_answer_prompt(message, context, task)

        if stream:
            def generate():
                assistant_chunks = []
                try:
                    model_name = os.getenv('OPENAI_MODEL') or ("auto" if os.getenv('OPENAI_API_BASE') else "gemini-2.0-flash")
                    for chunk in client.models.stream_content(model=model_name, contents=prompt):
                        assistant_chunks.append(chunk)
                        yield chunk
                except Exception as e:
                    yield str(e)
                finally:
                    full_reply = ''.join(assistant_chunks)
                    if full_reply:
                        try:
                            save_message(session_id, 'assistant', full_reply)
                        except Exception:
                            pass

            return Response(stream_with_context(generate()), mimetype='text/plain')

        # توليد الإجابة حسب المهمة
        if task == "comparison":
            answer = compare_items(client, message, context)
        elif task == "itinerary":
            answer = build_itinerary(client, message, context)
        else:
            answer = generate_answer(client, message, context, task)

        # save history
        try:
            save_message(session_id, 'assistant', str(answer))
        except Exception:
            pass

        return jsonify({"reply": str(answer), "task": task})

    except Exception as e:
        error_str = str(e)
        if 'FreeLLMAPI Server Connection Error' in error_str:
            return jsonify({"reply": error_str})
        return jsonify({"reply": "عذراً، حدث خطأ في الاتصال. تأكد من إعدادات OpenAI أو FreeLLMAPI وتحقق من تشغيل الخادم المحلي إذا كنت تستخدمه.\n\nالخطأ: " + error_str})

@app.route('/api/clear_history', methods=['POST'])
def api_clear_history():
    data = request.get_json() or {}
    session_id = data.get('session_id') or 'default'
    try:
        clear_history(session_id)
        return jsonify({'ok': True})
    except Exception as e:
        return jsonify({'ok': False, 'error': str(e)})


@app.route('/api/llm_status', methods=['GET'])
def api_llm_status():
    return jsonify(check_llm_api())


@app.route('/api/debug_provider', methods=['GET'])
def api_debug_provider():
    try:
        return jsonify({'provider': client.provider, 'api_key_set': bool(os.getenv('LLM_API_KEY'))})
    except Exception as e:
        return jsonify({'error': str(e)})


@app.route('/api/history', methods=['POST'])
def api_history():
    data = request.get_json() or {}
    session_id = data.get('session_id') or 'default'
    try:
        msgs = get_messages(session_id)
        return jsonify({'ok': True, 'messages': msgs})
    except Exception as e:
        return jsonify({'ok': False, 'error': str(e), 'messages': []})


@app.route('/api/tasks', methods=['GET'])
def api_tasks():
    """إرجاع قائمة المهام والتصنيفات المتاحة"""
    return jsonify({
        'tasks': TASK_CATEGORIES,
        'description': 'فئات المهام المتاحة للمساعد السياحي'
    })


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=7860, debug=True)
