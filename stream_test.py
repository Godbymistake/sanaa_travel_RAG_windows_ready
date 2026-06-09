import urllib.request, urllib.error, json
url = 'http://127.0.0.1:7860/api/chat'
data = json.dumps({'message':'اختبار البث', 'session_id':'test-session', 'stream': True}).encode('utf-8')
req = urllib.request.Request(url, data=data, headers={'Content-Type':'application/json'})
with urllib.request.urlopen(req, timeout=20) as resp:
    print('status', resp.status)
    body = resp.read().decode('utf-8', errors='replace')
    print('body:', body[:800])
