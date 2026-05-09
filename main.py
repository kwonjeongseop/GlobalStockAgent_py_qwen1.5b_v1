# main.py
import schedule
import time
import logging
import sys
import os
from datetime import datetime

# 설정 및 코어 모듈 임포트
from config.settings import TICKERS, FETCH_TIME
from core.collector import StockCollector
from core.analyzer import StockAnalyzer
from core.notifier import MultiNotifier  # 클래스 구조로 변경된 부분 반영

# 로깅 설정
if not os.path.exists('logs'):
    os.makedirs('logs')

logging.basicConfig(
    filename='logs/agent.log', 
    level=logging.INFO, 
    format='%(asctime)s - %(levelname)s - %(message)s',
    encoding='utf-8'
)

def auto_detect_environment():
    """실행 전 라이브러리 및 Ollama 상태를 자동 감지합니다."""
    print("\n[🔍 시스템 자동 감지 중...]")
    
    # 1. 의존성 체크
    try:
        import yfinance, pandas, selenium, requests
        print("✅ 필수 라이브러리 확인 완료.")
    except ImportError as e:
        print(f"❌ 라이브러리 누락 감지: {e}")
        print("TIP: pip install yfinance pandas selenium requests 를 실행하세요.")
        sys.exit(1)

    # 2. Ollama 상태 체크
    try:
        import requests
        res = requests.get("http://localhost:11434/api/tags", timeout=2)
        if res.status_code == 200:
            print("✅ Ollama 서버 연결 확인.")
    except:
        print("⚠️ Ollama 서버가 응답하지 않습니다. 로컬 AI 분석이 실패할 수 있습니다.")

def job():
    """자정에 실행될 핵심 작업입니다."""
    logging.info("정기 보고서 생성 작업 시작")
    print(f"\n[🔔 {datetime.now().strftime('%H:%M:%S')}] 정기 리포트 생성 프로세스 가동...")

    try:
        # 1. 데이터 수집
        collector = StockCollector()
        raw_data = collector.collect_all(TICKERS)
        
        # 2. 분석 및 리포트 생성
        analyzer = StockAnalyzer()
        report = analyzer.generate_report(raw_data)
        
        # 3. 멀티 채널 전송 (텔레그램 + 문자 로그)
        notifier = MultiNotifier()
        tg_res, sms_res = notifier.send_all(report)
        
        if tg_res:
            print("✅ 텔레그램 리포트 발송 완료.")
        if sms_res:
            print("✅ 문자 전송 프로세스 완료 (로그 확인).")
            
        logging.info("정기 보고서 생성 및 전송 완료")
        
    except Exception as e:
        error_msg = f"작업 중 치명적 오류 발생: {str(e)}"
        print(f"❌ {error_msg}")
        logging.error(error_msg)

if __name__ == "__main__":
    # 1. 환경 감지
    auto_detect_environment()
    
    # 2. 즉시 실행 테스트 (필요 시 주석 해제하여 지금 바로 확인 가능)
    # job() 

    # 3. 스케줄러 등록
    schedule.every().day.at(FETCH_TIME).do(job)
    
    print(f"🚀 에이전트가 가동되었습니다. 예약 시간: {FETCH_TIME}")
    print("📢 프로그램을 종료하려면 Ctrl+C를 누르세요.\n")

    # 4. 루프 가동
    try:
        while True:
            schedule.run_pending()
            time.sleep(60) # 1분마다 체크
    except KeyboardInterrupt:
        print("\n👋 시스템을 종료합니다. 안녕히 가세요!")
        sys.exit(0)