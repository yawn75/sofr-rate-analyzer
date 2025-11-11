#!/bin/bash
#
# SOFR Analyzer 사용 예제 스크립트
#

# FRED API 키 설정 (여기에 본인의 API 키를 입력하세요)
# API 키는 https://fred.stlouisfed.org/docs/api/api_key.html 에서 발급받을 수 있습니다.
API_KEY="YOUR_FRED_API_KEY_HERE"

echo "SOFR Data Analyzer - 사용 예제"
echo "================================"
echo ""

# API 키 확인
if [ "$API_KEY" = "YOUR_FRED_API_KEY_HERE" ]; then
    echo "❌ API 키를 설정해주세요!"
    echo ""
    echo "1. https://fred.stlouisfed.org/ 에서 무료 계정 생성"
    echo "2. https://fred.stlouisfed.org/docs/api/api_key.html 에서 API 키 발급"
    echo "3. 이 스크립트의 API_KEY 변수에 발급받은 키를 입력"
    echo ""
    echo "또는 환경변수로 설정:"
    echo "  export FRED_API_KEY=your_api_key_here"
    exit 1
fi

echo "예제 1: 최근 1년 SOFR 데이터 조회 및 그래프 표시"
echo "------------------------------------------------"
echo "python3 sofr_analyzer.py --api-key $API_KEY"
echo ""
read -p "실행하시겠습니까? (y/n) " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    python3 sofr_analyzer.py --api-key "$API_KEY"
fi

echo ""
echo "예제 2: 최근 90일 데이터 조회"
echo "------------------------------------------------"
echo "python3 sofr_analyzer.py --api-key $API_KEY --days 90"
echo ""
read -p "실행하시겠습니까? (y/n) " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    python3 sofr_analyzer.py --api-key "$API_KEY" --days 90
fi

echo ""
echo "예제 3: 2024년 데이터 조회 및 그래프 저장"
echo "------------------------------------------------"
echo "python3 sofr_analyzer.py --api-key $API_KEY --start-date 2024-01-01 --end-date 2024-12-31 --save-graph sofr_2024.png"
echo ""
read -p "실행하시겠습니까? (y/n) " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    python3 sofr_analyzer.py --api-key "$API_KEY" --start-date 2024-01-01 --end-date 2024-12-31 --save-graph sofr_2024.png
    if [ -f sofr_2024.png ]; then
        echo "✅ 그래프가 sofr_2024.png 파일로 저장되었습니다."
    fi
fi

echo ""
echo "예제 4: 통계만 출력 (그래프 없음)"
echo "------------------------------------------------"
echo "python3 sofr_analyzer.py --api-key $API_KEY --days 30 --stats-only"
echo ""
read -p "실행하시겠습니까? (y/n) " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    python3 sofr_analyzer.py --api-key "$API_KEY" --days 30 --stats-only
fi

echo ""
echo "모든 예제가 완료되었습니다!"
