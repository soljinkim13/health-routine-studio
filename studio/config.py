import os
from pathlib import Path
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]
load_dotenv(ROOT / '.env')
DATA = ROOT / 'data'
# 크기와 중복의 단위는 임베딩 모델 토큰이다.
SIZE = int(os.getenv('CHUNK_TOKENS', '110'))
OVERLAP = int(os.getenv('CHUNK_TOKEN_OVERLAP', '20'))
TOP_K = int(os.getenv('TOP_K', '5'))
if not 0 <= OVERLAP < SIZE or TOP_K < 1:
    raise ValueError('토큰 청크 크기·중복 또는 TOP_K 설정을 확인하세요.')

def model(purpose='answer'):
    load_dotenv(ROOT / '.env', override=True)
    from langchain_openai import ChatOpenAI
    key = os.getenv('GMS_KEY')
    if not key:
        raise ValueError('GMS_KEY missing')
    name=os.getenv('RETRIEVAL_MODEL','gpt-5.4-nano') if purpose=='retrieval' else os.getenv('LLM_MODEL','gpt-6.1-sol')
    options={'reasoning_effort':os.getenv('LLM_REASONING_EFFORT','low')} if name=='gpt-6.1-sol' else {}
    return ChatOpenAI(model=name, api_key=key,
        base_url=os.getenv('GMS_BASE_URL', 'https://gms.ssafy.io/gmsapi/api.openai.com/v1/'),
        timeout=90, max_retries=2, **options)
