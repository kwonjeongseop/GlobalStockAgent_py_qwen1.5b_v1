import logging
import sys
import os
from datetime import datetime
from config.settings import TICKERS
from core.collector import StockCollector
from core.analyzer import StockAnalyzer
from core.notifier import MultiNotifier

# 로깅 설정
if not os.path.exists('logs'): os.makedirs('logs')
logging.basicConfig(filename='logs/agent.log', level=logging.INFO, 
                    format='%(asctime)s - %(levelname)s - %(message)s', encoding='utf-8')

def run_once():
    """즉시 실행 후 종료되는 단일 작업 단위"""
    print(f"[🔔 {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] 작업 시작")
    try:
        collector = StockCollector()
        raw_data = collector.collect_all(TICKERS)
        
        analyzer = StockAnalyzer()
        report = analyzer.generate_report(raw_data)
        
        notifier = MultiNotifier()
        notifier.send_all(report)
        
        print("✅ 리포트 전송 성공")
        logging.info("정기 보고서 생성 및 전송 완료")
    except Exception as e:
        print(f"❌ 오류 발생: {e}")
        logging.error(f"오류 발생: {e}")

if __name__ == "__main__":
    run_once()
    sys.exit(0) # 작업 완료 후 즉시 종료