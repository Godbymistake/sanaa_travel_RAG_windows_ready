import requests

BASE = 'http://127.0.0.1:7860'

print('LLM status ->', end=' ')
try:
    r = requests.get(f'{BASE}/api/llm_status', timeout=5)
    print(r.status_code, r.json())
except Exception as e:
    print('ERROR', e)

print('\nChat ->', end=' ')
try:
    payload = {'message': 'اختبار التشغيل', 'session_id': 'test_local'}
    r = requests.post(f'{BASE}/api/chat', json=payload, timeout=15)
    print(r.status_code, r.json())
except Exception as e:
    print('ERROR', e)
