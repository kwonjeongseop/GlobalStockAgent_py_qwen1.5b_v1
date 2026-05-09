# 글로벌 증시 수집 대상 기업 및 시스템 기본 설정을 관리합니다.
import os
from dotenv import load_dotenv

# .env 로드 (텔레그램 토큰 등을 위해 유지)
load_dotenv(os.path.join(os.path.dirname(__file__), '.env'))

TICKERS = {
    "KOREA": ["005930.KS", "000660.KS", "005380.KS", "035420.KS", "005490.KS"],
    "USA": ["AAPL", "MSFT", "NVDA", "GOOGL", "AMZN"],
    "JAPAN": ["7203.T", "6758.T", "9984.T", "6861.T", "8306.T"],
    "CHINA": ["0700.HK", "9988.HK", "3690.HK", "1810.HK", "1211.HK"]
}

FETCH_TIME = "00:00"
OLLAMA_URL = "http://localhost:11434/api/generate"

# [핵심 수정] 환경 변수를 무시하고 1.5b 모델로 직접 고정합니다.
OLLAMA_MODEL = "qwen2.5-coder:1.5b"

# 텔레그램 정보는 .env에서 가져옵니다.
TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")