# Interest Rate Analyzer

SOFR, 2년물, 10년물 미국 국채 금리를 수집하고 비교 분석하는 Python 프로그램입니다.

## 주요 기능

- **다중 금리 데이터 수집**: SOFR (초단기), 2년물, 10년물 국채 금리
- **장단기 금리차 분석**: 10년-2년 스프레드 계산 및 역전(Inversion) 감지
- **2개 서브플롯 시각화**:
  - 상단: SOFR + 2년물 + 10년물 금리 비교
  - 하단: 10년-2년 장단기 금리차 (경기 침체 예측 지표)
- **상세 통계 분석**: 각 지표별 평균, 최소, 최대, 표준편차
- **유연한 날짜 범위**: 최근 N일 또는 특정 기간 지정
- **그래프 저장**: 고해상도 PNG 파일로 저장 가능
- **Notion 연동 (선택사항)**: 데이터와 통계를 Notion 데이터베이스 및 페이지에 자동 저장

## 설치

### 1. 의존성 설치

```bash
pip3 install -r requirements.txt
```

### 2. FRED API 키 발급

FRED API 키는 무료로 발급받을 수 있습니다:

1. https://fred.stlouisfed.org/ 접속
2. 계정 생성 (무료)
3. API Keys 페이지에서 키 발급: https://fred.stlouisfed.org/docs/api/api_key.html

### 3. Notion 설정 (선택사항)

Notion에 데이터를 저장하려면 다음 단계를 따르세요:

#### 3.1. Notion Integration 생성

1. https://www.notion.so/my-integrations 접속
2. "New integration" 클릭
3. Integration 이름 설정 (예: "SOFR Rate Analyzer")
4. Workspace 선택
5. "Internal Integration Token" 복사

#### 3.2. Notion 데이터베이스 생성

다음 속성을 가진 데이터베이스를 생성하세요:
- **Date** (타입: Date) - 날짜
- **SOFR** (타입: Number) - SOFR 금리
- **2Y Treasury** (타입: Number) - 2년물 금리
- **10Y Treasury** (타입: Number) - 10년물 금리
- **10Y-2Y Spread** (타입: Number) - 장단기 금리차

데이터베이스 생성 후:
1. 우측 상단 "Share" 버튼 클릭
2. 생성한 Integration 검색 후 초대
3. URL에서 데이터베이스 ID 복사: `https://notion.so/{workspace}/{DATABASE_ID}?v=...`

#### 3.3. Notion 페이지 생성 (선택사항)

통계 정보를 저장할 페이지:
1. 새 페이지 생성
2. Integration과 페이지 공유
3. URL에서 페이지 ID 복사: `https://notion.so/{PAGE_ID}`

## 사용법

### 기본 사용 (최근 1년 데이터)

```bash
python3 sofr_analyzer.py --api-key YOUR_FRED_API_KEY
```

### 최근 N일 데이터 조회

```bash
# 최근 90일
python3 sofr_analyzer.py --api-key YOUR_FRED_API_KEY --days 90

# 최근 30일
python3 sofr_analyzer.py --api-key YOUR_FRED_API_KEY --days 30
```

### 특정 날짜 범위 조회

```bash
python3 sofr_analyzer.py --api-key YOUR_FRED_API_KEY \
  --start-date 2024-01-01 \
  --end-date 2024-12-31
```

### 그래프를 파일로 저장

```bash
python3 sofr_analyzer.py --api-key YOUR_FRED_API_KEY \
  --save-graph rates_comparison.png
```

### 통계만 출력 (그래프 없음)

```bash
python3 sofr_analyzer.py --api-key YOUR_FRED_API_KEY --stats-only
```

### 환경변수로 API 키 설정

```bash
# 환경변수 설정
export FRED_API_KEY=your_api_key_here

# 실행 (--api-key 옵션 불필요)
python3 sofr_analyzer.py --days 90
```

### Notion 연동 사용

```bash
# 데이터베이스와 페이지 모두 사용
python3 sofr_analyzer.py --api-key YOUR_KEY --use-notion \
  --notion-token YOUR_NOTION_TOKEN \
  --notion-database-id YOUR_DATABASE_ID \
  --notion-page-id YOUR_PAGE_ID \
  --days 30

# 데이터베이스만 사용 (데이터 저장만)
python3 sofr_analyzer.py --api-key YOUR_KEY --use-notion \
  --notion-token YOUR_TOKEN \
  --notion-database-id YOUR_DB_ID

# 페이지만 사용 (통계 기록만)
python3 sofr_analyzer.py --api-key YOUR_KEY --use-notion \
  --notion-token YOUR_TOKEN \
  --notion-page-id YOUR_PAGE_ID

# 환경변수로 Notion 설정
export NOTION_TOKEN=your_notion_token
export NOTION_DATABASE_ID=your_database_id
export NOTION_PAGE_ID=your_page_id

python3 sofr_analyzer.py --use-notion --days 7
```

## 명령줄 옵션

### 기본 옵션

| 옵션 | 설명 |
|------|------|
| `--api-key` | FRED API 키 (환경변수 FRED_API_KEY로도 설정 가능) |
| `--days N` | 최근 N일간의 데이터 조회 |
| `--start-date` | 시작 날짜 (YYYY-MM-DD 형식) |
| `--end-date` | 종료 날짜 (YYYY-MM-DD 형식, start-date와 함께 사용) |
| `--save-graph` | 그래프를 파일로 저장할 경로 |
| `--no-graph` | 그래프를 표시하지 않음 |
| `--stats-only` | 통계만 출력 |

### Notion 연동 옵션

| 옵션 | 설명 |
|------|------|
| `--use-notion` | Notion 연동 활성화 |
| `--notion-token` | Notion Integration 토큰 (환경변수 NOTION_TOKEN으로도 설정 가능) |
| `--notion-database-id` | Notion 데이터베이스 ID - 데이터 저장용 (환경변수 NOTION_DATABASE_ID) |
| `--notion-page-id` | Notion 페이지 ID - 통계 및 그래프 정보 저장용 (환경변수 NOTION_PAGE_ID) |

## 출력 예시

```
======================================================================
금리 데이터 통계
======================================================================

[SOFR]
  데이터 포인트 수: 250
  최근 금리: 4.580%
  평균: 4.234%
  최소: 3.850%
  최대: 5.350%
  표준편차: 0.423%

[2-Year Treasury]
  데이터 포인트 수: 250
  최근 금리: 4.250%
  평균: 4.156%
  최소: 3.620%
  최대: 5.100%
  표준편차: 0.398%

[10-Year Treasury]
  데이터 포인트 수: 250
  최근 금리: 4.350%
  평균: 4.278%
  최소: 3.790%
  최대: 4.980%
  표준편차: 0.312%

[10년-2년 스프레드]
  최근 스프레드: 0.100%
  평균 스프레드: 0.122%
  최소 스프레드: -0.850%
  최대 스프레드: 0.450%
  역전 발생: 45일 (18.0%)

기간: 2024-01-01 ~ 2024-12-31
======================================================================
```

## 그래프 설명

프로그램은 2개의 서브플롯으로 구성된 비교 그래프를 생성합니다:

### 상단 그래프: Interest Rates Comparison
- SOFR (파란색): 초단기 금리
- 2-Year Treasury (주황색): 단기 국채 금리
- 10-Year Treasury (녹색): 장기 국채 금리
- 좌측 상단에 최근 금리 값 표시

### 하단 그래프: Yield Curve Spread
- 빨간색 선: 10년물 - 2년물 금리차
- 녹색 영역: 양수 스프레드 (정상 수익률 곡선)
- 빨간색 영역: 음수 스프레드 (역전, 경기 침체 신호)
- 통계 정보: 최근 스프레드, 평균, 역전 발생 빈도

## 금리 지표 설명

### SOFR (Secured Overnight Financing Rate)
- 미국 연방준비제도가 발표하는 초단기 금리 지표
- 2021년 이후 LIBOR를 대체하는 벤치마크 금리
- 데이터 시작: 2018-04-03

### 2년물 국채 (2-Year Treasury)
- 단기 금리의 대표 지표
- 연준의 통화정책과 밀접한 관계
- 시장의 단기 금리 전망 반영

### 10년물 국채 (10-Year Treasury)
- 장기 금리의 벤치마크
- 경제 성장 전망과 인플레이션 기대 반영
- 모기지 금리 등에 영향

### 장단기 금리차 (Yield Curve Spread)
- 10년물 - 2년물 금리차
- **역전 현상** (음수): 역사적으로 경기 침체 예측 지표
- 정상 상태: 양수 (장기 금리 > 단기 금리)

## 데이터 출처

- **데이터 제공**: Federal Reserve Bank of St. Louis (FRED)
- **시리즈 ID**:
  - SOFR: SOFR
  - 2년물: DGS2 (1976년부터)
  - 10년물: DGS10 (1962년부터)
- **업데이트 주기**: 매일 (영업일 기준)
- **API 문서**: https://fred.stlouisfed.org/docs/api/

## Notion 연동 기능 상세

### 데이터베이스 저장
- 날짜별로 각 금리를 행으로 저장
- SOFR, 2년물, 10년물 금리 및 스프레드 자동 계산
- 기존 데이터와 중복되지 않도록 새로운 행 추가

### 페이지 저장
- **분석 타임스탬프**: 언제 분석이 실행되었는지 기록
- **각 금리별 통계**: 데이터 포인트 수, 최근값, 평균, 최소, 최대, 표준편차
- **스프레드 분석**: 최근 스프레드, 평균, 최소, 최대, 역전 발생 횟수 및 비율
- **분석 기간**: 데이터의 시작일과 종료일
- **그래프 파일 경로**: 로컬에 저장된 그래프 파일 위치

### 그래프 처리
`--use-notion` 옵션 사용 시:
- 그래프가 자동으로 `rate_analysis_YYYYMMDD_HHMMSS.png` 형식으로 저장됨
- Notion 페이지에 파일 경로가 callout 블록으로 추가됨
- 이미지를 Notion에 업로드하려면 수동으로 드래그 앤 드롭하거나 이미지 호스팅 서비스 사용

### 활용 예시

**일일 자동 모니터링:**
```bash
# crontab 설정 예시 - 매일 오전 9시 실행
0 9 * * * cd /path/to/SOFR && python3 sofr_analyzer.py --use-notion --days 1
```

**주간 리포트 생성:**
```bash
# 매주 월요일 오전 9시
0 9 * * 1 cd /path/to/SOFR && python3 sofr_analyzer.py --use-notion --days 7 --save-graph weekly_report.png
```

## 라이선스

MIT License

## 문의

이슈나 문의사항이 있으시면 GitHub Issues를 이용해주세요.
