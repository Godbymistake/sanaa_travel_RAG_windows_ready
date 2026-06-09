import json
import urllib.request
import urllib.error

BASE_URL = 'http://127.0.0.1:7860'
SESSION_ID = 'test-session'

messages = [
    'مرحبا، هل أنت متاح للمساعدة؟',
    'أريد خطة رحلة ليومين في صنعاء',
    'ما أفضل الأماكن للزيارة في اليوم الأول؟',
]

for idx, message in enumerate(messages, start=1):
    print(f"\n=== Turn {idx} ===")
    url = f'{BASE_URL}/api/chat'
    payload = json.dumps({'message': message, 'session_id': SESSION_ID}).encode('utf-8')
    req = urllib.request.Request(url, data=payload, headers={'Content-Type': 'application/json'})
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            body = resp.read().decode('utf-8')
            print('response:', body)
    except urllib.error.HTTPError as e:
        print('HTTPError:', e.code, e.read().decode('utf-8'))
    except Exception as e:
        print('Error:', str(e))

print('\n=== Fetch session history ===')
try:
    history_url = f'{BASE_URL}/api/history'
    history_payload = json.dumps({'session_id': SESSION_ID}).encode('utf-8')
    history_req = urllib.request.Request(history_url, data=history_payload, headers={'Content-Type': 'application/json'})
    with urllib.request.urlopen(history_req, timeout=10) as resp:
        print('history:', resp.read().decode('utf-8'))
except Exception as e:
    print('Error fetching history:', e)
