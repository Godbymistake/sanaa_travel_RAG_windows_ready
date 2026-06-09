#!/usr/bin/env python3
"""
مساعد سنا - اختبار الاتصال والإعدادات
Sanaa Assistant - Connection & Configuration Test
"""
import os
import sys

print("=" * 70)
print("مساعد سنا السياحي - اختبار الإعدادات")
print("Sanaa Travel Assistant - Configuration Test")
print("=" * 70)

# Load environment
from dotenv import load_dotenv
load_dotenv()

print("\n📋 التكوينات المكتشفة (Configuration Detected):\n")

config_items = {
    'OPENAI_API_BASE': 'LLM Server Base URL',
    'OPENAI_MODEL': 'Model Name',
    'LLM_API_KEY': 'LLM API Key (masked)',
    'LLM_PROVIDER': 'LLM Provider',
    'FLASK_PORT': 'Flask Port',
}

for key, label in config_items.items():
    value = os.getenv(key)
    if key == 'LLM_API_KEY' and value:
        display = value[:10] + '...' + value[-10:] if len(value) > 20 else '***'
    else:
        display = value or '❌ NOT SET'
    print(f"  {label:.<40} {display}")

# Test port connectivity
print("\n🔌 اختبار الاتصال (Connection Tests):\n")

import socket

def test_port(host, port, name):
    """Test if a port is open"""
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.settimeout(2)
    result = sock.connect_ex((host, port))
    sock.close()
    
    if result == 0:
        print(f"  ✓ {name:.<40} OPEN")
        return True
    else:
        print(f"  ❌ {name:.<40} CLOSED")
        return False

llm_ok = test_port('127.0.0.1', 3001, 'FreeLLMAPI (Port 3001)')
flask_ok = test_port('0.0.0.0', 7860, 'Flask Server (Port 7860)')

# Test LLM connectivity
print("\n🧪 اختبار استدعاء LLM (LLM Call Test):\n")

if llm_ok:
    try:
        import requests
        url = os.getenv('OPENAI_API_BASE', '').rstrip('/') + '/v1/chat/completions'
        headers = {
            'Authorization': f"Bearer {os.getenv('LLM_API_KEY')}",
            'Content-Type': 'application/json'
        }
        payload = {
            'model': 'auto',
            'messages': [{'role': 'user', 'content': 'test'}],
            'max_tokens': 10
        }
        
        resp = requests.post(url, json=payload, headers=headers, timeout=5)
        if resp.status_code == 200:
            print(f"  ✓ LLM Endpoint Response:............ SUCCESS (200)")
        else:
            print(f"  ⚠️  LLM Endpoint Response:........... HTTP {resp.status_code}")
            print(f"     Response: {resp.text[:100]}")
    except requests.exceptions.Timeout:
        print(f"  ❌ LLM Endpoint Response:........... TIMEOUT")
    except Exception as e:
        print(f"  ❌ LLM Endpoint Response:........... ERROR")
        print(f"     {type(e).__name__}: {e}")
else:
    print(f"  ⏭️  Skipping (FreeLLMAPI not running)")

# Provide recommendations
print("\n" + "=" * 70)
print("📝 التوصيات (Recommendations):\n")

if not llm_ok:
    print("  1. START FreeLLMAPI:")
    print("     cd freellmapi")
    print("     npm run dev")
    print()

if not llm_ok or not flask_ok:
    print("  2. Run Flask Backend (new terminal):")
    print("     python ui/app.py")
    print()

if os.getenv('OPENAI_MODEL') != 'auto':
    print(f"  3. Current OPENAI_MODEL: {os.getenv('OPENAI_MODEL')}")
    print("     Tip: Set to 'auto' for FreeLLMAPI auto-routing:")
    print("     set OPENAI_MODEL=auto")
    print()

print("\n  4. Test Chat Interface:")
print(f"     http://127.0.0.1:7860/")
print()

print("=" * 70)
print("✅ Setup Check Complete!" if (llm_ok and flask_ok) else "⚠️  Some issues detected - see above")
print("=" * 70)
