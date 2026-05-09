@echo off
title GlobalStockAgent 자동 검증 훅
setlocal enabledelayedexpansion

echo [🛠️ 자동 감지 시작] %date% %time%
echo --------------------------------------------------

:: 1. 의존성 파일 변경 감지
if exist requirements.txt (
    echo [1/4] 라이브러리 의존성 체크 중...
    :: 실제 환경과 requirements.txt 비교 (단순 체크)
    python -c "import pkg_resources; pkg_resources.require(open('requirements.txt', 'r'))" >nul 2>&1
    if %errorlevel% neq 0 (
        echo [! ] 새로운 라이브러리가 감지되었습니다. 설치를 진행합니다.
        pip install -r requirements.txt
    ) else (
        echo [ OK ] 라이브러리 상태가 최신입니다.
    )
)

:: 2. 필수 폴더 및 설정 파일 존재 확인
echo [2/4] 프로젝트 구조 무결성 검사 중...
set MISSING=0
for %%f in (config\settings.py core\collector.py core\analyzer.py core\notifier.py) do (
    if not exist %%f (
        echo [ERR] 필수 파일 누락: %%f
        set MISSING=1
    )
)
if !MISSING! equ 1 (
    echo [!!!] 프로젝트 구조에 문제가 있습니다. 파일을 확인해 주세요.
    pause
    exit /b
)
echo [ OK ] 프로젝트 구조가 정상입니다.

:: 3. Ollama 모델 로드 확인
echo [3/4] Ollama 모델 상태 확인 중...
curl -s http://localhost:11434/api/tags | findstr "qwen2.5-coder:7b" > nul
if %errorlevel% neq 0 (
    echo [WRN] qwen2.5-coder:7b 모델을 찾을 수 없습니다. (Ollama 구동 확인 필요)
) else (
    echo [ OK ] Ollama 모델 준비 완료.
)

:: 4. 단위 테스트 자동 실행
echo [4/4] 로직 단위 테스트 실행 중...
python test_agent.py
if %errorlevel% neq 0 (
    echo [FAIL] 로직 테스트에 실패했습니다. logs/agent.log를 확인하세요.
) else (
    echo [PASS] 모든 로직이 정상 작동합니다.
)

echo --------------------------------------------------
echo [✅ 검증 완료] 에이전트를 시작할 준비가 되었습니다.
pause