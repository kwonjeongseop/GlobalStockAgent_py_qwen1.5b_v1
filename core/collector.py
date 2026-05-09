# yfinance를 이용한 주가 데이터 수집 및 Selenium 기반 스크린샷 기능을 제공합니다.
import yfinance as yf
import os
from datetime import datetime
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager

class StockCollector:
    def __init__(self):
        self.output_dir = "screenshots"
        os.makedirs(self.output_dir, exist_ok=True)

    def collect_all(self, ticker_dict):
        data_log = {}
        for country, tickers in ticker_dict.items():
            country_results = []
            for code in tickers:
                t = yf.Ticker(code)
                info = t.info
                country_results.append({
                    "name": info.get("shortName", code),
                    "price": info.get("currentPrice"),
                    "change": info.get("regularMarketChangePercent"),
                    "opinion": info.get("recommendationKey", "N/A")
                })
            data_log[country] = country_results
        return data_log

    def take_screenshot(self, ticker_code):
        options = Options()
        options.add_argument("--headless") # 창 없이 실행
        options.add_argument("--window-size=1280,800")
        
        driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)
        try:
            url = f"https://finance.yahoo.com/quote/{ticker_code}"
            driver.get(url)
            path = os.path.join(self.output_dir, f"{ticker_code}_{datetime.now().strftime('%Y%m%d')}.png")
            driver.save_screenshot(path)
            return path
        finally:
            driver.quit()