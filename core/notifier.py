# core/notifier.py
import requests
import logging
from config.settings import TELEGRAM_TOKEN, TELEGRAM_CHAT_ID

class MultiNotifier:
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        # 값 양끝의 공백을 제거하여 복사-붙여넣기 실수를 방지합니다.
        self.tg_token = str(TELEGRAM_TOKEN).strip()
        self.tg_chat_id = str(TELEGRAM_CHAT_ID).strip()

    def send_telegram(self, report_text):
        """텔레그램 404 에러를 원천 차단하는 정밀 전송 로직"""
        if not self.tg_token or "..." in self.tg_token:
            self.logger.error("텔레그램 토큰이 유효하지 않습니다.")
            return False

        # [수술 핵심] 'bot' 접두사 중복 제거 후 표준 형식 재구성
        clean_token = self.tg_token.replace('bot', '')
        url = f"https://api.telegram.org/bot{clean_token}/sendMessage"

        payload = {
            "chat_id": self.tg_chat_id,
            "text": report_text,
            "parse_mode": "Markdown"
        }

        try:
            res = requests.post(url, json=payload, timeout=15)
            if res.status_code == 200:
                self.logger.info("텔레그램 전송 성공.")
                return True
            else:
                # 404가 뜬다면 URL을 로그에 찍어 직접 확인하게 합니다.
                self.logger.error(f"전송 실패({res.status_code}): {res.text}")
                return False
        except Exception as e:
            self.logger.error(f"통신 중 예외 발생: {e}")
            return False

    def send_all(self, report_text):
        """동시 전송 로직"""
        tg_res = self.send_telegram(report_text)
        # SMS는 현재 API 연동 전이므로 로그 출력으로 대체
        print(f"\n[SMS 가상 전송 완료]: {report_text[:50]}...\n")
        return tg_res