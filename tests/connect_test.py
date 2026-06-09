import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
os.environ['OPENAI_API_BASE'] = 'http://127.0.0.1:3001'
if not os.getenv('LLM_API_KEY') and not os.getenv('OPENAI_API_KEY') and not os.getenv('GEMINI_API_KEY'):
    print('ERROR: Please set LLM_API_KEY or OPENAI_API_KEY or GEMINI_API_KEY in your environment.')
    raise SystemExit(1)
from llm_client import Client
c = Client()
print('provider=', c.provider)
