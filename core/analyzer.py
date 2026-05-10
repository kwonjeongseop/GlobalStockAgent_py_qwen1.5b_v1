# core/analyzer.py
# Ollama 기반의 전문 투자 전략가 페르소나를 정교화하여 일관성 있는 금융 분석 리포트를 생성합니다.
import requests
import logging
import json
from config.settings import OLLAMA_URL, OLLAMA_MODEL

class StockAnalyzer:
    def __init__(self):
        self.logger = logging.getLogger(__name__)

    def analyze(self, data):
        """
        [핵심 수정] test_agent.py 및 기타 모듈에서 호출하는 통합 분석 메서드입니다.
        입력된 데이터(dict 또는 json string)를 처리하여 리포트를 생성합니다.
        """
        if isinstance(data, dict):
            data_json = json.dumps(data, ensure_ascii=False, indent=2)
        else:
            data_json = data
            
        self.logger.info(f"Ollama 분석 시작. 모델: {OLLAMA_MODEL}")
        return self.generate_report(data_json)

    def _build_prompt(self, data_json):
        """1.5b 모델의 특성을 고려하여 논리적 일관성과 데이터 준수력을 극대화한 프롬프트를 생성합니다."""
        return f"""
        당신은 글로벌 투자은행(IB)의 수석 마켓 애널리스트입니다. 
        제공된 주가 및 시장 데이터를 바탕으로 전문적이고 객관적인 데일리 브리핑을 작성하세요.

        [엄격 준수 분석 지침]
        1. 데이터 기반: 반드시 입력 데이터에 존재하는 종목만 분석하십시오. 존재하지 않는 종목을 절대 지어내지 마십시오.
        2. 전문 용어 사용: '상승' 대신 '강세 모멘텀', '하락' 대신 '조정 국면' 등 금융 전문 용어를 적재적소에 사용하십시오.
        3. 문장 반복 금지: 동일한 표현을 기계적으로 반복하지 말고, 데이터의 수치와 의견(Opinion)을 유기적으로 연결하십시오.
        4. 가독성: 마크다운 표(Table)와 불렛포인트를 활용하여 시각적으로 명확하게 작성하십시오.

        [입력 데이터]
        {data_json}

        [보고서 마크다운 필수 구조]
        # 🌐 글로벌 증시 전략 데일리 리포트

        ## 1. 시장 요약 (Market Snapshot)
        - 금일 시장의 주요 흐름을 한 문장으로 요약하십시오.

        ## 2. 주요 종목 심층 분석 (Top Picks Analysis)
        | 종목명 | 현재가 | 등락률 | 분석 및 투자 의견 |
        | :--- | :--- | :--- | :--- |
        | [종목명] | [가격] | [변동%] | [데이터 기반의 짧고 날카로운 평] |

        ## 3. 전략적 시사점 (Strategic Outlook)
        - **현 시점 관전 포인트**: 수집된 데이터에서 발견된 가장 유의미한 변화 1가지.
        - **투자자 대응 전략**: 전문가적 관점에서 제안하는 단기 포지션 전략.

        [제약사항]
        - 반드시 한국어로 작성하십시오.
        - 인사말이나 부연 설명 없이 즉시 # 제목으로 시작하십시오.
        """

    def generate_report(self, data_json):
        """Ollama API를 통해 최종 리포트를 생성하고 예외 처리를 수행합니다."""
        prompt = self._build_prompt(data_json)
        
        payload = {
            "model": OLLAMA_MODEL,
            "prompt": prompt,
            "stream": False,
            "options": {
                "temperature": 0.2,  # 결과의 일관성을 위해 낮게 설정
                "num_predict": 1500, # 리포트가 잘리지 않도록 충분히 확보
                "num_thread": 4,     # 8스레드 CPU 환경 최적화
                "top_p": 0.9,
                "repeat_penalty": 1.1
            }
        }
        
        try:
            # 권계장님 PC 사양 및 모델 로딩 시간을 고려하여 타임아웃을 300초로 설정
            self.logger.info(f"Ollama API 요청 송신 중 (타임아웃 300초, 모델: {OLLAMA_MODEL})...")
            response = requests.post(OLLAMA_URL, json=payload, timeout=300)
            
            self.logger.info(f"Ollama 응답 수신. 상태 코드: {response.status_code}")
            
            if response.status_code != 200:
                error_detail = response.text
                self.logger.error(f"Ollama 서버 에러 발생. 상세: {error_detail}")
                return f"❌ 분석 실패. 서버 에러 코드 {response.status_code}."
                
            result = response.json().get("response", "")
            if not result:
                self.logger.warning("Ollama 응답 본문이 비어 있습니다.")
                return "⚠️ 분석 결과 본문이 비어 있습니다."
                
            self.logger.info("리포트 생성 성공.")
            return result

        except requests.exceptions.Timeout:
            self.logger.error("Ollama 응답 타임아웃 발생 (메모리 부족 또는 모델 로딩 지연).")
            return "❌ 오류. 서버 응답 시간을 초과했습니다 (300초)."
        except requests.exceptions.ConnectionError:
            self.logger.error("Ollama 서버 연결 실패. 서비스(Ollama) 실행 여부를 확인하십시오.")
            return "❌ 오류. Ollama 서버에 연결할 수 없습니다."
        except Exception as e:
            self.logger.error(f"분석 중 예외 발생: {str(e)}", exc_info=True)
            return f"❌ 시스템 오류 발생. 로그를 확인하십시오."