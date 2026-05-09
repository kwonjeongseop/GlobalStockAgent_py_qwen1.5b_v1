# 전체 시스템 실행 및 자정 스케줄링 관리와 환경 자동 감지 훅을 담당합니다.
import schedule
import time
import logging
import subprocess
import sys
from config.settings import TICKERS, FETCH_TIME
from core.collector import StockCollector
from core.analyzer import StockAnalyzer
from core.notifier import send_telegram

# 로깅 설정
logging.basicConfig(filename='logs/agent.log', level=logging.INFO, 
                    format='%(asctime)s - %(levelname)s - %(message)s')

def auto_detect_environment():
    """실행 전 라이브러리 및 Ollama 상태를 자동 감지합니다."""
    print("[🔍 시스템 자동 감지 중...]")
    
    # 1. 의존성 체크
    try:
        import yfinance, pandas, selenium, requests
        print("✅ 필수 라이브러리 확인 완료.")
    except ImportError as e:
        print(f"❌ 라이브러리 누락 감지: {e}")
        print("TIP: pip install -r requirements.txt 를 실행하세요.")
        sys.exit(1)

    # 2. Ollama 상태 체크 (Ollama가 켜져 있어야 분석이 가능합니다)
    try:
        import requests
        res = requests.get("http://localhost:11434/api/tags", timeout=2)
        if res.status_code == 200:
            print("✅ Ollama 서버 연결 확인.")
    except:
        print("⚠️ Ollama 서버가 응답하지 않습니다. 분석 기능이 제한될 수 있습니다.")

def job():
    logging.info("정기 보고서 생성 작업 시작")
    # ... (기존 수집/분석/발송 로직)

if __name__ == "__main__":
    auto_detect_environment()  # 실행 즉시 자동 감지 훅 작동
    print(f"🚀 에이전트가 가동되었습니다. 예약 시간: {FETCH_TIME}")
    # ... (스케줄러 루프)