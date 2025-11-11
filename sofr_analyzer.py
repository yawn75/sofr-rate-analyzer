#!/usr/bin/env python3
"""
Interest Rate Analyzer
======================

이 프로그램은 FRED (Federal Reserve Economic Data) API를 사용하여
SOFR, 2년물, 10년물 국채 금리 데이터를 가져와 비교 분석합니다.

사용법:
    python3 sofr_analyzer.py --api-key YOUR_FRED_API_KEY
    python3 sofr_analyzer.py --api-key YOUR_FRED_API_KEY --days 90
    python3 sofr_analyzer.py --api-key YOUR_FRED_API_KEY --start-date 2024-01-01 --end-date 2024-12-31
"""

import argparse
import json
import logging
import os
import sys
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple

import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import requests

try:
    from notion_client import Client as NotionClient
    NOTION_AVAILABLE = True
except ImportError:
    NOTION_AVAILABLE = False

# 로깅 설정
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)

# FRED API 설정
FRED_API_BASE_URL = "https://api.stlouisfed.org/fred/series/observations"

# 시리즈 ID 및 메타데이터
SERIES_CONFIG = {
    'SOFR': {
        'id': 'SOFR',
        'name': 'SOFR',
        'color': '#1f77b4',
        'label': 'SOFR (Overnight)'
    },
    'DGS2': {
        'id': 'DGS2',
        'name': '2-Year Treasury',
        'color': '#ff7f0e',
        'label': '2-Year Treasury'
    },
    'DGS10': {
        'id': 'DGS10',
        'name': '10-Year Treasury',
        'color': '#2ca02c',
        'label': '10-Year Treasury'
    }
}


class RateAnalyzer:
    """금리 데이터를 수집하고 분석하는 클래스"""

    def __init__(self, api_key: str):
        """
        초기화

        Args:
            api_key: FRED API 키
        """
        self.api_key = api_key
        self.data: Dict[str, List[Dict]] = {
            'SOFR': [],
            'DGS2': [],
            'DGS10': []
        }

    def fetch_series_data(
        self,
        series_id: str,
        start_date: str,
        end_date: str
    ) -> bool:
        """
        FRED API를 통해 특정 시리즈 데이터를 가져옵니다.

        Args:
            series_id: FRED 시리즈 ID (SOFR, DGS2, DGS10)
            start_date: 시작 날짜 (YYYY-MM-DD)
            end_date: 종료 날짜 (YYYY-MM-DD)

        Returns:
            성공 여부
        """
        try:
            # API 요청 파라미터
            params = {
                'series_id': SERIES_CONFIG[series_id]['id'],
                'api_key': self.api_key,
                'file_type': 'json',
                'observation_start': start_date,
                'observation_end': end_date
            }

            logger.info(f"{SERIES_CONFIG[series_id]['name']} 데이터 요청: {start_date} ~ {end_date}")

            # API 요청
            response = requests.get(FRED_API_BASE_URL, params=params, timeout=30)
            response.raise_for_status()

            # 응답 파싱
            data = response.json()

            if 'observations' not in data:
                logger.error(f"{series_id}: API 응답에 observations 데이터가 없습니다.")
                return False

            # 유효한 데이터만 필터링 (값이 '.'인 경우 제외)
            self.data[series_id] = [
                {
                    'date': obs['date'],
                    'value': float(obs['value'])
                }
                for obs in data['observations']
                if obs['value'] != '.'
            ]

            logger.info(f"{series_id}: {len(self.data[series_id])}개의 데이터 포인트")
            return True

        except requests.exceptions.RequestException as e:
            logger.error(f"{series_id} API 요청 중 오류 발생: {e}")
            return False
        except (KeyError, ValueError, json.JSONDecodeError) as e:
            logger.error(f"{series_id} 데이터 파싱 중 오류 발생: {e}")
            return False

    def fetch_all_data(
        self,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None,
        days: Optional[int] = None
    ) -> bool:
        """
        모든 시리즈 데이터를 가져옵니다.

        Args:
            start_date: 시작 날짜 (YYYY-MM-DD)
            end_date: 종료 날짜 (YYYY-MM-DD)
            days: 최근 N일간의 데이터 (start_date 대신 사용 가능)

        Returns:
            성공 여부
        """
        # 날짜 범위 설정
        if days:
            end_date = datetime.now().strftime('%Y-%m-%d')
            start_date = (datetime.now() - timedelta(days=days)).strftime('%Y-%m-%d')
        elif not start_date:
            # 기본값: 최근 1년
            end_date = datetime.now().strftime('%Y-%m-%d')
            start_date = (datetime.now() - timedelta(days=365)).strftime('%Y-%m-%d')
        elif not end_date:
            end_date = datetime.now().strftime('%Y-%m-%d')

        # 모든 시리즈 데이터 가져오기
        success = True
        for series_id in SERIES_CONFIG.keys():
            if not self.fetch_series_data(series_id, start_date, end_date):
                success = False

        return success

    def get_statistics(self, series_id: str) -> Dict[str, float]:
        """
        특정 시리즈 데이터의 통계를 계산합니다.

        Args:
            series_id: 시리즈 ID (SOFR, DGS2, DGS10)

        Returns:
            평균, 최소, 최대, 표준편차를 포함한 딕셔너리
        """
        if not self.data.get(series_id):
            return {}

        values = [d['value'] for d in self.data[series_id]]

        avg = sum(values) / len(values)
        min_val = min(values)
        max_val = max(values)

        # 표준편차 계산
        variance = sum((x - avg) ** 2 for x in values) / len(values)
        std_dev = variance ** 0.5

        # 최근 값
        latest = self.data[series_id][-1]['value'] if self.data[series_id] else 0

        return {
            'average': avg,
            'min': min_val,
            'max': max_val,
            'std_dev': std_dev,
            'latest': latest,
            'count': len(values)
        }

    def calculate_spread(self) -> List[Dict]:
        """
        10년물과 2년물의 장단기 금리차를 계산합니다.

        Returns:
            날짜별 스프레드 리스트
        """
        if not self.data['DGS10'] or not self.data['DGS2']:
            return []

        # 날짜를 키로 하는 딕셔너리 생성
        dgs10_dict = {d['date']: d['value'] for d in self.data['DGS10']}
        dgs2_dict = {d['date']: d['value'] for d in self.data['DGS2']}

        # 공통 날짜에 대해 스프레드 계산
        spread_data = []
        for date in sorted(set(dgs10_dict.keys()) & set(dgs2_dict.keys())):
            spread = dgs10_dict[date] - dgs2_dict[date]
            spread_data.append({
                'date': date,
                'spread': spread
            })

        return spread_data

    def print_statistics(self):
        """모든 시리즈의 통계를 콘솔에 출력합니다."""
        print("\n" + "="*70)
        print("금리 데이터 통계")
        print("="*70)

        for series_id, config in SERIES_CONFIG.items():
            stats = self.get_statistics(series_id)
            if not stats:
                continue

            print(f"\n[{config['name']}]")
            print(f"  데이터 포인트 수: {stats['count']}")
            print(f"  최근 금리: {stats['latest']:.3f}%")
            print(f"  평균: {stats['average']:.3f}%")
            print(f"  최소: {stats['min']:.3f}%")
            print(f"  최대: {stats['max']:.3f}%")
            print(f"  표준편차: {stats['std_dev']:.3f}%")

        # 스프레드 통계
        spread_data = self.calculate_spread()
        if spread_data:
            spreads = [d['spread'] for d in spread_data]
            print(f"\n[10년-2년 스프레드]")
            print(f"  최근 스프레드: {spreads[-1]:.3f}%")
            print(f"  평균 스프레드: {sum(spreads)/len(spreads):.3f}%")
            print(f"  최소 스프레드: {min(spreads):.3f}%")
            print(f"  최대 스프레드: {max(spreads):.3f}%")

            # 역전 발생 횟수
            inversions = sum(1 for s in spreads if s < 0)
            print(f"  역전 발생: {inversions}일 ({inversions/len(spreads)*100:.1f}%)")

        # 기간 정보
        if self.data['SOFR']:
            print(f"\n기간: {self.data['SOFR'][0]['date']} ~ {self.data['SOFR'][-1]['date']}")

        print("="*70 + "\n")

    def plot_comparison_graph(self, save_path: Optional[str] = None):
        """
        SOFR, 2년물, 10년물 금리와 장단기 스프레드를 시각화합니다.

        Args:
            save_path: 그래프를 저장할 파일 경로 (선택사항)
        """
        if not any(self.data.values()):
            logger.warning("그래프를 그릴 데이터가 없습니다.")
            return

        # 2개의 서브플롯 생성 (상하 배치)
        fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(16, 10))
        fig.suptitle('Interest Rate Analysis', fontsize=18, fontweight='bold', y=0.995)

        # ==========================================
        # 상단: 금리 비교 (SOFR, 2년물, 10년물)
        # ==========================================
        for series_id, config in SERIES_CONFIG.items():
            if not self.data[series_id]:
                continue

            dates = [datetime.strptime(d['date'], '%Y-%m-%d') for d in self.data[series_id]]
            values = [d['value'] for d in self.data[series_id]]

            ax1.plot(dates, values, linewidth=2, color=config['color'],
                    label=config['label'], alpha=0.85)

        # 상단 그래프 스타일링
        ax1.set_title('Interest Rates Comparison', fontsize=14, fontweight='bold', pad=10)
        ax1.set_ylabel('Rate (%)', fontsize=12, fontweight='bold')
        ax1.grid(True, alpha=0.3, linestyle='--')
        ax1.legend(fontsize=11, loc='best', framealpha=0.9)

        # 날짜 포맷
        ax1.xaxis.set_major_formatter(mdates.DateFormatter('%Y-%m-%d'))
        ax1.xaxis.set_major_locator(mdates.AutoDateLocator())
        plt.setp(ax1.xaxis.get_majorticklabels(), rotation=45, ha='right')

        # 통계 정보 텍스트 박스
        textstr = ""
        for series_id, config in SERIES_CONFIG.items():
            stats = self.get_statistics(series_id)
            if stats:
                textstr += f"{config['name']}: {stats['latest']:.3f}%\n"

        props = dict(boxstyle='round', facecolor='wheat', alpha=0.7)
        ax1.text(0.02, 0.98, textstr.strip(), transform=ax1.transAxes, fontsize=10,
                verticalalignment='top', bbox=props, family='monospace')

        # ==========================================
        # 하단: 장단기 금리차 (10년-2년 스프레드)
        # ==========================================
        spread_data = self.calculate_spread()
        if spread_data:
            spread_dates = [datetime.strptime(d['date'], '%Y-%m-%d') for d in spread_data]
            spreads = [d['spread'] for d in spread_data]

            # 스프레드 그래프
            ax2.plot(spread_dates, spreads, linewidth=2, color='#d62728',
                    label='10Y-2Y Spread', alpha=0.85)

            # 양수/음수 영역 색상 구분
            ax2.fill_between(spread_dates, spreads, 0,
                            where=[s >= 0 for s in spreads],
                            color='#2ca02c', alpha=0.3, label='Positive (Normal)')
            ax2.fill_between(spread_dates, spreads, 0,
                            where=[s < 0 for s in spreads],
                            color='#d62728', alpha=0.3, label='Negative (Inverted)')

            # 0 기준선
            ax2.axhline(y=0, color='black', linestyle='-', linewidth=1, alpha=0.5)

        # 하단 그래프 스타일링
        ax2.set_title('Yield Curve Spread (10-Year minus 2-Year)',
                     fontsize=14, fontweight='bold', pad=10)
        ax2.set_xlabel('Date', fontsize=12, fontweight='bold')
        ax2.set_ylabel('Spread (%)', fontsize=12, fontweight='bold')
        ax2.grid(True, alpha=0.3, linestyle='--')
        ax2.legend(fontsize=11, loc='best', framealpha=0.9)

        # 날짜 포맷
        ax2.xaxis.set_major_formatter(mdates.DateFormatter('%Y-%m-%d'))
        ax2.xaxis.set_major_locator(mdates.AutoDateLocator())
        plt.setp(ax2.xaxis.get_majorticklabels(), rotation=45, ha='right')

        # 스프레드 통계 텍스트 박스
        if spread_data:
            avg_spread = sum(spreads) / len(spreads)
            inversions = sum(1 for s in spreads if s < 0)
            spread_textstr = f"Latest: {spreads[-1]:.3f}%\n"
            spread_textstr += f"Average: {avg_spread:.3f}%\n"
            spread_textstr += f"Inversions: {inversions} days ({inversions/len(spreads)*100:.1f}%)"

            props2 = dict(boxstyle='round', facecolor='lightblue', alpha=0.7)
            ax2.text(0.02, 0.98, spread_textstr, transform=ax2.transAxes, fontsize=10,
                    verticalalignment='top', bbox=props2, family='monospace')

        plt.tight_layout()

        # 저장 또는 표시
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            logger.info(f"그래프를 {save_path}에 저장했습니다.")
        else:
            plt.show()

        plt.close()


class NotionIntegration:
    """Notion API를 통해 데이터와 그래프를 기록하는 클래스"""

    def __init__(self, token: str, database_id: Optional[str] = None, page_id: Optional[str] = None):
        """
        초기화

        Args:
            token: Notion Integration 토큰
            database_id: Notion 데이터베이스 ID (데이터 저장용)
            page_id: Notion 페이지 ID (그래프 및 통계 저장용)
        """
        if not NOTION_AVAILABLE:
            raise ImportError(
                "notion-client 라이브러리가 설치되지 않았습니다. "
                "pip install notion-client 를 실행하세요."
            )

        self.client = NotionClient(auth=token)
        self.database_id = database_id
        self.page_id = page_id
        logger.info("Notion 클라이언트 초기화 완료")

    def add_rate_data_to_database(self, data: Dict[str, List[Dict]]) -> bool:
        """
        금리 데이터를 Notion 데이터베이스에 추가합니다.

        Args:
            data: 시리즈별 데이터 딕셔너리 {'SOFR': [...], 'DGS2': [...], 'DGS10': [...]}

        Returns:
            성공 여부
        """
        if not self.database_id:
            logger.error("데이터베이스 ID가 설정되지 않았습니다.")
            return False

        try:
            # 날짜별로 데이터 그룹화
            date_map: Dict[str, Dict[str, float]] = {}

            for series_id, values in data.items():
                for item in values:
                    date = item['date']
                    value = item['value']

                    if date not in date_map:
                        date_map[date] = {}

                    date_map[date][series_id] = value

            # 각 날짜별로 데이터베이스에 행 추가
            added_count = 0
            for date, values in sorted(date_map.items()):
                properties = {
                    "Date": {"date": {"start": date}},
                }

                # 각 시리즈 데이터 추가
                if 'SOFR' in values:
                    properties["SOFR"] = {"number": values['SOFR']}
                if 'DGS2' in values:
                    properties["2Y Treasury"] = {"number": values['DGS2']}
                if 'DGS10' in values:
                    properties["10Y Treasury"] = {"number": values['DGS10']}

                # 스프레드 계산
                if 'DGS10' in values and 'DGS2' in values:
                    spread = values['DGS10'] - values['DGS2']
                    properties["10Y-2Y Spread"] = {"number": spread}

                self.client.pages.create(
                    parent={"database_id": self.database_id},
                    properties=properties
                )
                added_count += 1

            logger.info(f"Notion 데이터베이스에 {added_count}개 행 추가 완료")
            return True

        except Exception as e:
            logger.error(f"Notion 데이터베이스 추가 중 오류: {e}")
            return False

    def add_statistics_to_page(self, analyzer: 'RateAnalyzer') -> bool:
        """
        통계 정보를 Notion 페이지에 추가합니다.

        Args:
            analyzer: RateAnalyzer 인스턴스

        Returns:
            성공 여부
        """
        if not self.page_id:
            logger.error("페이지 ID가 설정되지 않았습니다.")
            return False

        try:
            # 통계 데이터 수집
            blocks = []

            # 제목 블록
            blocks.append({
                "object": "block",
                "type": "heading_1",
                "heading_1": {
                    "rich_text": [{
                        "type": "text",
                        "text": {"content": f"Interest Rate Analysis - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"}
                    }]
                }
            })

            # 각 시리즈별 통계
            for series_id, config in SERIES_CONFIG.items():
                stats = analyzer.get_statistics(series_id)
                if not stats:
                    continue

                # 시리즈 제목
                blocks.append({
                    "object": "block",
                    "type": "heading_2",
                    "heading_2": {
                        "rich_text": [{
                            "type": "text",
                            "text": {"content": config['name']}
                        }]
                    }
                })

                # 통계 테이블
                stats_text = (
                    f"데이터 포인트 수: {stats['count']}\n"
                    f"최근 금리: {stats['latest']:.3f}%\n"
                    f"평균: {stats['average']:.3f}%\n"
                    f"최소: {stats['min']:.3f}%\n"
                    f"최대: {stats['max']:.3f}%\n"
                    f"표준편차: {stats['std_dev']:.3f}%"
                )

                blocks.append({
                    "object": "block",
                    "type": "code",
                    "code": {
                        "rich_text": [{
                            "type": "text",
                            "text": {"content": stats_text}
                        }],
                        "language": "plain text"
                    }
                })

            # 스프레드 통계
            spread_data = analyzer.calculate_spread()
            if spread_data:
                spreads = [d['spread'] for d in spread_data]

                blocks.append({
                    "object": "block",
                    "type": "heading_2",
                    "heading_2": {
                        "rich_text": [{
                            "type": "text",
                            "text": {"content": "10년-2년 스프레드"}
                        }]
                    }
                })

                inversions = sum(1 for s in spreads if s < 0)
                spread_text = (
                    f"최근 스프레드: {spreads[-1]:.3f}%\n"
                    f"평균 스프레드: {sum(spreads)/len(spreads):.3f}%\n"
                    f"최소 스프레드: {min(spreads):.3f}%\n"
                    f"최대 스프레드: {max(spreads):.3f}%\n"
                    f"역전 발생: {inversions}일 ({inversions/len(spreads)*100:.1f}%)"
                )

                blocks.append({
                    "object": "block",
                    "type": "code",
                    "code": {
                        "rich_text": [{
                            "type": "text",
                            "text": {"content": spread_text}
                        }],
                        "language": "plain text"
                    }
                })

            # 기간 정보
            if analyzer.data['SOFR']:
                period_text = f"기간: {analyzer.data['SOFR'][0]['date']} ~ {analyzer.data['SOFR'][-1]['date']}"
                blocks.append({
                    "object": "block",
                    "type": "paragraph",
                    "paragraph": {
                        "rich_text": [{
                            "type": "text",
                            "text": {"content": period_text}
                        }]
                    }
                })

            # 페이지에 블록 추가
            self.client.blocks.children.append(
                block_id=self.page_id,
                children=blocks
            )

            logger.info("Notion 페이지에 통계 정보 추가 완료")
            return True

        except Exception as e:
            logger.error(f"Notion 페이지 업데이트 중 오류: {e}")
            return False

    def add_graph_info_to_page(self, graph_path: str) -> bool:
        """
        그래프 파일 정보를 Notion 페이지에 추가합니다.

        Args:
            graph_path: 그래프 파일 경로

        Returns:
            성공 여부
        """
        if not self.page_id:
            logger.error("페이지 ID가 설정되지 않았습니다.")
            return False

        try:
            blocks = [{
                "object": "block",
                "type": "callout",
                "callout": {
                    "rich_text": [{
                        "type": "text",
                        "text": {
                            "content": f"그래프가 로컬에 저장되었습니다: {graph_path}\n\n"
                                     "그래프 이미지를 Notion에 업로드하려면, 이미지를 수동으로 드래그 앤 드롭하거나 "
                                     "이미지 호스팅 서비스(예: Imgur, Cloudinary)를 사용하세요."
                        }
                    }],
                    "icon": {"emoji": "📊"}
                }
            }]

            self.client.blocks.children.append(
                block_id=self.page_id,
                children=blocks
            )

            logger.info("Notion 페이지에 그래프 정보 추가 완료")
            return True

        except Exception as e:
            logger.error(f"Notion 페이지 업데이트 중 오류: {e}")
            return False


def main():
    """메인 함수"""
    parser = argparse.ArgumentParser(
        description='SOFR, 2년물, 10년물 국채 금리 데이터를 수집하고 비교 분석합니다.',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
사용 예시:
  %(prog)s --api-key YOUR_KEY
  %(prog)s --api-key YOUR_KEY --days 90
  %(prog)s --api-key YOUR_KEY --start-date 2024-01-01 --end-date 2024-12-31
  %(prog)s --api-key YOUR_KEY --save-graph rates_comparison.png
        """
    )

    # API 키
    parser.add_argument(
        '--api-key',
        type=str,
        default=os.environ.get('FRED_API_KEY'),
        help='FRED API 키 (환경변수 FRED_API_KEY로도 설정 가능)'
    )

    # 날짜 범위 옵션
    date_group = parser.add_mutually_exclusive_group()
    date_group.add_argument(
        '--days',
        type=int,
        help='최근 N일간의 데이터 (기본값: 365일)'
    )
    date_group.add_argument(
        '--start-date',
        type=str,
        help='시작 날짜 (YYYY-MM-DD)'
    )

    parser.add_argument(
        '--end-date',
        type=str,
        help='종료 날짜 (YYYY-MM-DD, start-date와 함께 사용)'
    )

    # 그래프 옵션
    parser.add_argument(
        '--save-graph',
        type=str,
        help='그래프를 파일로 저장 (경로 지정)'
    )

    parser.add_argument(
        '--no-graph',
        action='store_true',
        help='그래프를 표시하지 않음 (통계만 출력)'
    )

    parser.add_argument(
        '--stats-only',
        action='store_true',
        help='통계만 출력 (그래프 없음)'
    )

    # Notion 연동 옵션
    notion_group = parser.add_argument_group('Notion 연동 옵션')
    notion_group.add_argument(
        '--use-notion',
        action='store_true',
        help='Notion에 데이터와 통계 저장'
    )
    notion_group.add_argument(
        '--notion-token',
        type=str,
        default=os.environ.get('NOTION_TOKEN'),
        help='Notion Integration 토큰 (환경변수 NOTION_TOKEN으로도 설정 가능)'
    )
    notion_group.add_argument(
        '--notion-database-id',
        type=str,
        default=os.environ.get('NOTION_DATABASE_ID'),
        help='Notion 데이터베이스 ID (데이터 저장용)'
    )
    notion_group.add_argument(
        '--notion-page-id',
        type=str,
        default=os.environ.get('NOTION_PAGE_ID'),
        help='Notion 페이지 ID (통계 및 그래프 정보 저장용)'
    )

    args = parser.parse_args()

    # API 키 확인
    if not args.api_key:
        logger.error("FRED API 키가 필요합니다. --api-key 옵션을 사용하거나 FRED_API_KEY 환경변수를 설정하세요.")
        logger.info("\nFRED API 키는 https://fred.stlouisfed.org/docs/api/api_key.html 에서 무료로 발급받을 수 있습니다.")
        sys.exit(1)

    # Rate Analyzer 초기화
    analyzer = RateAnalyzer(args.api_key)

    # 데이터 수집
    success = analyzer.fetch_all_data(
        start_date=args.start_date,
        end_date=args.end_date,
        days=args.days
    )

    if not success:
        logger.error("데이터를 가져오는데 실패했습니다.")
        sys.exit(1)

    # 통계 출력
    analyzer.print_statistics()

    # 그래프 생성 및 저장
    graph_path = None
    if not args.stats_only and not args.no_graph:
        # Notion 사용 시 그래프를 파일로 저장
        if args.use_notion and not args.save_graph:
            graph_path = f"rate_analysis_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
            analyzer.plot_comparison_graph(save_path=graph_path)
        else:
            analyzer.plot_comparison_graph(save_path=args.save_graph)
            graph_path = args.save_graph

    # Notion에 데이터 저장
    if args.use_notion:
        if not NOTION_AVAILABLE:
            logger.error("notion-client 라이브러리가 설치되지 않았습니다.")
            logger.info("pip install notion-client 를 실행하세요.")
            sys.exit(1)

        if not args.notion_token:
            logger.error("Notion 토큰이 필요합니다. --notion-token 옵션을 사용하거나 NOTION_TOKEN 환경변수를 설정하세요.")
            logger.info("\nNotion Integration 토큰 발급 방법:")
            logger.info("1. https://www.notion.so/my-integrations 접속")
            logger.info("2. 'New integration' 클릭하여 새 Integration 생성")
            logger.info("3. Internal Integration Token 복사")
            logger.info("4. 데이터베이스와 페이지에 Integration을 공유 (Share 버튼)")
            sys.exit(1)

        try:
            notion = NotionIntegration(
                token=args.notion_token,
                database_id=args.notion_database_id,
                page_id=args.notion_page_id
            )

            # 데이터베이스에 데이터 추가
            if args.notion_database_id:
                logger.info("Notion 데이터베이스에 데이터 저장 중...")
                notion.add_rate_data_to_database(analyzer.data)

            # 페이지에 통계 추가
            if args.notion_page_id:
                logger.info("Notion 페이지에 통계 정보 저장 중...")
                notion.add_statistics_to_page(analyzer)

                # 그래프 정보 추가
                if graph_path:
                    notion.add_graph_info_to_page(graph_path)

            logger.info("✅ Notion 저장 완료!")

        except Exception as e:
            logger.error(f"Notion 저장 중 오류 발생: {e}")
            sys.exit(1)


if __name__ == '__main__':
    main()
