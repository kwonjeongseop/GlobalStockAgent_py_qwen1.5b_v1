import logging
import sys
import os
import json
from datetime import datetime
from config.settings import TICKERS
from core.collector import StockCollector
from core.analyzer import StockAnalyzer
from core.notifier import MultiNotifier

# 로깅 설정 (UTF-8 인코딩 보장)
if not os.path.exists('logs'): os.makedirs('logs')
logging.basicConfig(
    filename='logs/agent.log', 
    level=logging.INFO, 
    format='%(asctime)s - %(levelname)s - %(message)s', 
    encoding='utf-8'
)

def run_once():
    print(f"[🔔 {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] 작업 시작")
    logging.info("스케줄러에 의한 단회 실행 시작")
    
    try:
        # 1. 데이터 수집
        collector = StockCollector()
        raw_data = collector.collect_all(TICKERS)
        # JSON 문자열로 변환 (Ollama 전달용)
        data_json = json.dumps(raw_data, ensure_ascii=False, indent=2)
        
        # 2. AI 분석
        analyzer = StockAnalyzer()
        # 함수명이 analyze일 수도 있고 generate_report일 수도 있으므로 안전하게 호출
        if hasattr(analyzer, 'generate_report'):
            report = analyzer.generate_report(data_json)
        else:
            report = analyzer.analyze(data_json)
        
        # 3. 알림 전송
        notifier = MultiNotifier()
        notifier.send_all(report)
        
        print("✅ 리포트 전송 성공")
        logging.info("정기 보고서 생성 및 전송 완료")
        
    except Exception as e:
        error_msg = f"실행 중 치명적 오류 발생: {str(e)}"
        print(f"❌ {error_msg}")
        logging.error(error_msg, exc_info=True)

if __name__ == "__main__":
    run_once()
    sys.exit(0)