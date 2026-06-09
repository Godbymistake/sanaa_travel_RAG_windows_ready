import os
import requests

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

api_key = _sanitize_api_key(os.getenv('LLM_API_KEY')) or _sanitize_api_key(os.getenv('OPENAI_API_KEY')) or _sanitize_api_key(os.getenv('GEMINI_API_KEY'))
if not api_key:
    print('WARNING: No valid LLM API key detected. Proceeding without Authorization header for local FreeLLMAPI if supported.')

# Test FreeLLMAPI or compatible LLM proxy
url = os.getenv('OPENAI_API_BASE', 'http://127.0.0.1:3001').rstrip('/') + '/v1/models'
try:
    headers = {'Content-Type': 'application/json'}
    if api_key:
        headers['Authorization'] = f'Bearer {api_key}'
    response = requests.get(
        url,
        headers=headers,
        timeout=5
    )
    print(f"Status: {response.status_code}")
    print(f"Response: {response.text[:500]}")
except Exception as e:
    print(f"Error: {type(e).__name__}: {e}")
