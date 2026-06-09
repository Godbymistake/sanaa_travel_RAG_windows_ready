import json
import os
try:
    from google import genai
except Exception:
    genai = None

try:
    import openai
except Exception:
    openai = None

try:
    import requests
except Exception:
    requests = None

PLACEHOLDER_API_KEYS = {
    'your_openai_api_key_here',
    'your_gemini_api_key_here',
    'changeme',
    'replace_with_your_api_key',
    'none',
    'null',
    '***',
}


def _sanitize_api_key(key):
    if not key:
        return None
    key = str(key).strip()
    if not key:
        return None
    normalized = key.lower()
    if any(placeholder in normalized for placeholder in PLACEHOLDER_API_KEYS):
        return None
    return key


class _Response:
    def __init__(self, text):
        self.text = text


class _Models:
    def __init__(self, provider, api_key):
        self.provider = provider
        self.api_key = api_key
        self._client = None
        # prefer explicit OPENAI_API_BASE when available
        self.openai_base = os.getenv('OPENAI_API_BASE')
        if provider == 'gemini' and genai and api_key:
            self._client = genai.Client(api_key=api_key)
        if provider == 'openai' and openai:
            if hasattr(openai, 'OpenAI'):
                # Use the new OpenAI client interface when available.
                try:
                    self._client = openai.OpenAI(api_key=api_key, api_base=self.openai_base) if self.openai_base else openai.OpenAI(api_key=api_key)
                except TypeError:
                    self._client = openai.OpenAI(api_key=api_key, base_url=self.openai_base) if self.openai_base else openai.OpenAI(api_key=api_key)
            else:
                openai.api_key = api_key
                if self.openai_base:
                    openai.api_base = self.openai_base
                self._client = openai

    def generate_content(self, model, contents):
        # mock provider for local testing when no real provider/config is available
        if self.provider == 'mock':
            return _Response("هذا رد تجريبي محلي لأن لم يتم تكوين مزود LLM بعد.")

        if self.provider == 'gemini':
            if not self._client:
                raise RuntimeError('google-genai not installed or not available')
            resp = self._client.models.generate_content(model=model, contents=contents)
            return resp

        if self.provider == 'openai':
            # If an explicit OPENAI_API_BASE is configured, prefer direct HTTP requests
            if self.openai_base and requests:
                url = self.openai_base.rstrip('/') + '/v1/chat/completions'
                headers = {'Content-Type': 'application/json'}
                if self.api_key:
                    headers['Authorization'] = f'Bearer {self.api_key}'
                payload = {
                    'model': model,
                    'messages': [{'role': 'user', 'content': contents}]
                }
                try:
                    # Use reasonable timeout (10 seconds for faster feedback)
                    resp = requests.post(url, json=payload, headers=headers, timeout=10)
                    data_text = resp.text
                    try:
                        data = resp.json()
                    except Exception:
                        data = None
                    if not resp.ok:
                        raise RuntimeError(f'OpenAI-compatible backend error {resp.status_code}: {data_text}')
                    if isinstance(data, dict) and 'choices' in data and len(data['choices']) > 0:
                        choice = data['choices'][0]
                        if 'message' in choice and isinstance(choice['message'], dict) and 'content' in choice['message']:
                            text = choice['message']['content']
                        else:
                            text = choice.get('text', '')
                        return _Response(text)
                except Exception as e:
                    error_msg = str(e)
                    if 'connection' in error_msg.lower() or 'timeout' in error_msg.lower():
                        raise RuntimeError(f'⚠️  FreeLLMAPI Server Connection Error\n\nPlease ensure FreeLLMAPI is running:\n  cd freellmapi\n  npm run dev\n\nError: {error_msg}')
                    raise RuntimeError('OpenAI-compatible backend request failed: ' + error_msg)

            if openai and self._client:
                if hasattr(self._client, 'chat') and hasattr(self._client.chat, 'completions'):
                    resp = self._client.chat.completions.create(
                        model=model,
                        messages=[{"role": "user", "content": contents}]
                    )
                    return _Response(self._extract_openai_text(resp))

                if hasattr(self._client, 'ChatCompletion'):
                    resp = self._client.ChatCompletion.create(
                        model=model,
                        messages=[{"role": "user", "content": contents}]
                    )
                    return _Response(self._extract_openai_text(resp))

            raise RuntimeError('openai package not installed and OPENAI_API_BASE not reachable')

        raise RuntimeError('Unsupported LLM provider: ' + str(self.provider))

    def _extract_openai_text(self, resp):
        if hasattr(resp, 'choices') and len(resp.choices) > 0:
            choice = resp.choices[0]
            if hasattr(choice, 'message'):
                message = choice.message
                if hasattr(message, 'content'):
                    return message.content
                if isinstance(message, dict):
                    return message.get('content', '')
            if isinstance(choice, dict):
                if 'message' in choice and isinstance(choice['message'], dict):
                    return choice['message'].get('content', '')
                return choice.get('text', '')
        return str(resp)

    def stream_content(self, model, contents):
        if self.provider == 'openai':
            if self.openai_base and requests:
                url = self.openai_base.rstrip('/') + '/v1/chat/completions'
                headers = {'Content-Type': 'application/json'}
                if self.api_key:
                    headers['Authorization'] = f'Bearer {self.api_key}'
                payload = {
                    'model': model,
                    'messages': [{'role': 'user', 'content': contents}],
                    'stream': True
                }
                with requests.post(url, json=payload, headers=headers, stream=True, timeout=10) as resp:
                    if not resp.ok:
                        data_text = resp.text
                        raise RuntimeError(f'OpenAI-compatible backend error {resp.status_code}: {data_text}')
                    for line in resp.iter_lines(decode_unicode=True):
                        if not line or line.startswith(':'):
                            continue
                        if line.startswith('data:'):
                            raw = line[len('data:'):].strip()
                            if raw == '[DONE]':
                                break
                            try:
                                event = json.loads(raw)
                            except Exception:
                                continue
                            choice = event.get('choices', [{}])[0]
                            delta = choice.get('delta', {})
                            chunk = delta.get('content', '')
                            if chunk:
                                yield chunk
                return

            if self._client and hasattr(self._client, 'chat') and hasattr(self._client.chat, 'completions') and hasattr(self._client.chat.completions, 'stream'):
                for event in self._client.chat.completions.stream(
                    model=model,
                    messages=[{"role": "user", "content": contents}]
                ):
                    choice = event.choices[0] if hasattr(event, 'choices') else (event.get('choices', [None])[0] if isinstance(event, dict) else None)
                    if not choice:
                        continue
                    delta = getattr(choice, 'delta', None) or (choice.get('delta') if isinstance(choice, dict) else None)
                    if delta:
                        content = getattr(delta, 'content', None) if not isinstance(delta, dict) else delta.get('content')
                        if content:
                            yield content
                return

            # Fallback: non-streaming generation
            yield self.generate_content(model, contents).text
            return

        raise RuntimeError('Streaming is only supported for the openai provider')


class Client:
    def __init__(self, api_key=None, provider=None):
        self.api_key = _sanitize_api_key(api_key or os.getenv('LLM_API_KEY') or os.getenv('OPENAI_API_KEY') or os.getenv('GEMINI_API_KEY'))
        self.provider = provider or os.getenv('LLM_PROVIDER')

        # If the user set a direct OpenAI key, prefer OpenAI provider.
        if not self.provider and _sanitize_api_key(os.getenv('OPENAI_API_KEY')):
            self.provider = 'openai'

        # If the user set a direct Gemini key, prefer Gemini unless OpenAI is explicit.
        if not self.provider and _sanitize_api_key(os.getenv('GEMINI_API_KEY')):
            self.provider = 'gemini'

        # prefer explicit OPENAI_API_BASE mapping to openai
        if not self.provider and os.getenv('OPENAI_API_BASE'):
            self.provider = 'openai'

        # if no provider and no keys, fall back to a safe mock for local testing
        if not self.provider and not self.api_key:
            self.provider = 'mock'

        # final default
        self.provider = self.provider or 'gemini'
        self.models = _Models(self.provider, self.api_key)
