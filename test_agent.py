# 테스트 실행 과정을 상세히 기록하고 스크린샷을 통해 시각적 검증을 수행합니다.
import logging
import os
from datetime import datetime
from core.collector import StockCollector
from core.analyzer import StockAnalyzer

# 테스트 전용 로깅 설정
os.makedirs('logs', exist_ok=True)
os.makedirs('screenshots', exist_ok=True)
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(message)s',
    handlers=[logging.FileHandler('logs/test_result.log', encoding='utf-8'), logging.StreamHandler()]
)

def run_debug_test():
    logging.info("=== 디버깅 테스트 시작 ===")
    
    try:
        # 1. 수집 및 스크린샷 테스트
        collector = StockCollector()
        ticker = "005930.KS"
        logging.info(f"데이터 수집 시도: {ticker}")
        
        data = collector.collect_all({"KOREA": [ticker]})
        logging.info(f"수집 데이터: {data}")
        
        shot_path = collector.take_screenshot(ticker)
        logging.info(f"스크린샷 저장 완료: {shot_path}")
        
        # 2. 분석 테스트 (타임아웃 강화)
        analyzer = StockAnalyzer()
        logging.info("Ollama 분석 요청 송신 (대기 시작)...")
        
        report = analyzer.analyze(data)
        
        if "오류" in report or "실패" in report:
            logging.error(f"분석 단계에서 실패 감지: {report}")
        else:
            logging.info("분석 리포트 수신 성공.")
            print(f"\n--- 최종 리포트 ---\n{report}\n")
            
    except Exception as e:
        logging.error(f"테스트 중 예외 발생: {str(e)}", exc_info=True)
    
    logging.info("=== 디버깅 테스트 종료 ===")

if __name__ == "__main__":
    run_debug_test()