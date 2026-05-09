# Ollama 기반의 전문 투자 전략가 페르소나를 통해 심층 금융 분석 리포트를 생성하며 실행 로그를 기록합니다.
import requests
import logging
import json
from config.settings import OLLAMA_URL, OLLAMA_MODEL

class StockAnalyzer:
    def __init__(self):
        self.logger = logging.getLogger(__name__)

    def _build_prompt(self, data_json):
        """전문 투자 전략가 페르소나를 적용한 프롬프트를 생성합니다."""
        return f"""
        당신은 20년 경력의 글로벌 헤지펀드 수석 전략가입니다. 
        제공된 주가 및 시장 데이터를 바탕으로 전문적이고 객관적인 일일 브리핑을 작성하세요.

        [분석 지침]
        1. 전문 용어 사용. 단순히 '올랐다' 대신 '강세 모멘텀', '기술적 반등', '저점 매수세 유입' 등의 용어를 사용하십시오.
        2. 다각도 분석. 가격 변화율(Change %), 시장 의견(Opinion)을 종합하여 판단하십시오.
        3. 가독성. 마크다운 형식을 사용하여 중요한 지표는 굵게 처리하십시오.

        [입력 데이터]
        {data_json}

        [보고서 필수 구조]
        # 🌐 글로벌 증시 전략 데일리 리포트
        
        ## 1. 시장 요약 (Market Snapshot)
        - 국가별 주요 지표 동향 요약.

        ## 2. 국가별 심층 분석 (Deep Dive)
        ### [국가명]
        - **주요 종목 동향**. 개별 기업의 퍼포먼스 해석.
        - **투자 등급**. 수집된 의견을 바탕으로 한 종합 의견 (Strong Buy/Hold 등).

        ## 3. 전략적 시사점 (Strategic Outlook)
        - 오늘 데이터를 통해 본 단기 향후 전망 및 투자자가 주목해야 할 포인트 3가지.

        [제약사항]
        - 반드시 한국어로 작성하십시오.
        - 불필요한 인사말은 생략하고 즉시 본론으로 들어가십시오.
        """

    def analyze(self, data_json):
        """데이터를 분석하여 리포트를 생성하고 과정을 로그로 남깁니다."""
        self.logger.info(f"Ollama 분석 시작. 모델: {OLLAMA_MODEL}")
        
        prompt = self._build_prompt(data_json)
        payload = {
            "model": OLLAMA_MODEL,
            "prompt": prompt,
            "stream": False,
            "options": {
                "temperature": 0.3,
                "num_predict": 1000,
                "num_thread": 4  # CPU 점유율 최적화
            }
        }
        
        try:
            # 원칙 8 적용. 단계별 상태 로그 기록 및 넉넉한 타임아웃(3분) 설정
            self.logger.info("Ollama API 요청 송신 중...")
            response = requests.post(OLLAMA_URL, json=payload, timeout=180)
            
            self.logger.info(f"Ollama 응답 수신. 상태 코드: {response.status_code}")
            
            if response.status_code != 200:
                error_detail = response.text
                self.logger.error(f"Ollama 서버 에러 발생. 상세: {error_detail}")
                return f"❌ 분석 실패. 서버 에러 코드 {response.status_code}."
                
            result = response.json().get("response", "")
            if not result:
                self.logger.warning("Ollama 응답은 성공했으나 결과 본문이 비어 있습니다.")
                return "⚠️ 분석 결과 본문이 없습니다."
                
            self.logger.info("리포트 생성 성공.")
            return result

        except requests.exceptions.Timeout:
            self.logger.error("Ollama 응답 타임아웃 발생. 메모리 부족 또는 모델 로드 지연 가능성.")
            return "❌ 오류. 서버 응답 시간을 초과했습니다 (타임아웃)."
        except requests.exceptions.ConnectionError:
            self.logger.error("Ollama 서버 연결 실패. Ollama가 실행 중인지 확인하십시오.")
            return "❌ 오류. Ollama 서버에 연결할 수 없습니다."
        except Exception as e:
            self.logger.error(f"분석 중 예기치 못한 예외 발생. 내용: {str(e)}", exc_info=True)
            return f"❌ 분석 중 시스템 오류가 발생했습니다. 로그를 확인하십시오."