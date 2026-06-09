#!/usr/bin/env python3
"""Check FreeLLMAPI status and test connection"""
import socket
import sys
import os

def check_port(host='127.0.0.1', port=3001):
    """Check if a port is open"""
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.settimeout(2)
    result = sock.connect_ex((host, port))
    sock.close()
    return result == 0

def test_llm_endpoint():
    """Test the FreeLLMAPI endpoint"""
    import requests
    import json
    
    api_key = os.getenv('LLM_API_KEY') or os.getenv('OPENAI_API_KEY') or os.getenv('GEMINI_API_KEY')
    if not api_key:
        print('ERROR: Please set LLM_API_KEY or OPENAI_API_KEY or GEMINI_API_KEY in your environment.')
        return False

    url = os.getenv('OPENAI_API_BASE', 'http://127.0.0.1:3001').rstrip('/') + '/v1/chat/completions'
    headers = {
        'Authorization': f'Bearer {api_key}',
        'Content-Type': 'application/json'
    }
    payload = {
        'model': 'auto',
        'messages': [{'role': 'user', 'content': 'Hello, test'}],
        'max_tokens': 50
    }
    
    try:
        print("Testing FreeLLMAPI endpoint...")
        response = requests.post(url, json=payload, headers=headers, timeout=10)
        print(f"Status: {response.status_code}")
        print(f"Response: {response.text[:200]}")
        return response.status_code < 500
    except requests.exceptions.Timeout:
        print("❌ Timeout: FreeLLMAPI is too slow or not responding")
        return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

if __name__ == '__main__':
    print("=" * 60)
    print("FreeLLMAPI Connection Check")
    print("=" * 60)
    
    port_open = check_port()
    print(f"\n1. Port 3001 Open: {'✓ YES' if port_open else '❌ NO'}")
    
    if port_open:
        endpoint_ok = test_llm_endpoint()
        print(f"\n2. Endpoint Response: {'✓ YES' if endpoint_ok else '❌ NO'}")
    else:
        print("\n⚠️  Port 3001 is closed. FreeLLMAPI is not running.")
        print("   Please start FreeLLMAPI first:")
        print("   cd freellmapi && npm run dev")
        sys.exit(1)
    
    print("\n" + "=" * 60)
    if port_open and endpoint_ok:
        print("✓ FreeLLMAPI is running and responding!")
    else:
        print("❌ FreeLLMAPI has issues. Check status and restart.")
    print("=" * 60)
