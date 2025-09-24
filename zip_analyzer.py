#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ZIP 파일명 분석 모듈
주식 분석 ZIP 파일의 파일명을 파싱하여 분석월을 추출합니다.

파일명 규칙: 주식구분_기간_거래타입_분석개수_분석일시_batch_batch-id.zip
예시: 주봉_2025년 37주차_거래율_2개_20250924_083023_batch_1758670117.zip
"""

import re
import os
from datetime import datetime, date
from typing import Optional, Tuple, Dict, List
from week_calculator import WeekCalculator


class ZipAnalyzer:
    """ZIP 파일명 분석 클래스"""
    
    def __init__(self):
        """초기화"""
        self.week_calculator = WeekCalculator()
    
    def parse_zip_filename(self, filename: str) -> Optional[Dict[str, str]]:
        """
        ZIP 파일명을 파싱하여 주식구분, 기간, 거래타입을 추출
        
        Args:
            filename: ZIP 파일명 (확장자 포함/미포함 모두 가능)
            
        Returns:
            Optional[Dict[str, str]]: 파싱 결과 또는 None
            {
                'stock_type': '주봉',  # 주식구분
                'period': '2025년 37주차',  # 기간
                'trade_type': '거래율',  # 거래타입
                'analysis_month': '2025년 8월'  # 분석월
            }
        """
        # 확장자 제거
        base_name = os.path.splitext(filename)[0]
        
        # 중복 확장자 제거 (.zip.zip 형태 처리)
        if base_name.endswith('.zip'):
            base_name = os.path.splitext(base_name)[0]
        
        # 언더스코어로 분리
        parts = base_name.split('_')
        
        # 최소 3개 부분이 있어야 함 (주식구분_기간_거래타입)
        if len(parts) < 3:
            return None
        
        # 첫 3개 부분 추출
        stock_type = parts[0]
        period = parts[1]
        trade_type = parts[2]
        
        # 분석월 추출
        analysis_month = self._extract_analysis_month(stock_type, period)
        
        if analysis_month is None:
            return None
        
        return {
            'stock_type': stock_type,
            'period': period,
            'trade_type': trade_type,
            'analysis_month': analysis_month
        }
    
    def _extract_analysis_month(self, stock_type: str, period: str) -> Optional[str]:
        """
        주식구분과 기간을 기반으로 분석월을 추출
        
        Args:
            stock_type: 주식구분 (월봉, 일봉, 주봉)
            period: 기간 문자열
            
        Returns:
            Optional[str]: 분석월 문자열 (예: "2025년 8월") 또는 None
        """
        try:
            if stock_type == '월봉':
                return self._parse_monthly_period(period)
            elif stock_type == '일봉':
                return self._parse_daily_period(period)
            elif stock_type == '주봉':
                return self._parse_weekly_period(period)
            else:
                return None
        except Exception as e:
            print(f"분석월 추출 오류: {e}")
            return None
    
    def _parse_monthly_period(self, period: str) -> Optional[str]:
        """
        월봉 기간 파싱: "2025년 8월" 형태
        
        Args:
            period: 기간 문자열 (예: "2025년 8월")
            
        Returns:
            Optional[str]: 분석월 (예: "2025년 8월")
        """
        # 패턴: "2025년 8월"
        pattern = r'(\d{4})년\s*(\d{1,2})월'
        match = re.search(pattern, period)
        
        if match:
            year = int(match.group(1))
            month = int(match.group(2))
            return f"{year}년 {month}월"
        
        return None
    
    def _parse_daily_period(self, period: str) -> Optional[str]:
        """
        일봉 기간 파싱: "2025-09-18" 형태
        
        Args:
            period: 기간 문자열 (예: "2025-09-18")
            
        Returns:
            Optional[str]: 분석월 (예: "2025년 9월")
        """
        # 패턴: "2025-09-18"
        pattern = r'(\d{4})-(\d{1,2})-(\d{1,2})'
        match = re.search(pattern, period)
        
        if match:
            year = int(match.group(1))
            month = int(match.group(2))
            return f"{year}년 {month}월"
        
        return None
    
    def _parse_weekly_period(self, period: str) -> Optional[str]:
        """
        주봉 기간 파싱: "2025년 37주차" 형태
        
        Args:
            period: 기간 문자열 (예: "2025년 37주차")
            
        Returns:
            Optional[str]: 분석월 (예: "2025년 8월")
        """
        # 패턴: "2025년 37주차"
        pattern = r'(\d{4})년\s*(\d{1,2})주차'
        match = re.search(pattern, period)
        
        if match:
            year = int(match.group(1))
            week = int(match.group(2))
            
            # ISO 8601 주차를 월로 변환
            try:
                week_start_date = self.week_calculator.get_week_start_date(year, week)
                return f"{week_start_date.year}년 {week_start_date.month}월"
            except Exception as e:
                print(f"주차 계산 오류: {e}")
                return None
        
        return None
    
    def analyze_zip_files(self, directory_path: str) -> List[Dict[str, str]]:
        """
        디렉토리 내의 모든 ZIP 파일을 분석
        
        Args:
            directory_path: ZIP 파일들이 있는 디렉토리 경로
            
        Returns:
            List[Dict[str, str]]: 분석 결과 리스트
        """
        results = []
        
        if not os.path.exists(directory_path):
            print(f"디렉토리가 존재하지 않습니다: {directory_path}")
            return results
        
        # ZIP 파일 찾기
        zip_files = [f for f in os.listdir(directory_path) if f.endswith('.zip')]
        
        print(f"📁 {directory_path}에서 {len(zip_files)}개의 ZIP 파일을 찾았습니다.")
        
        for zip_file in zip_files:
            result = self.parse_zip_filename(zip_file)
            if result:
                result['filename'] = zip_file
                results.append(result)
                print(f"✅ {zip_file} → {result['analysis_month']}")
            else:
                print(f"❌ {zip_file} → 파싱 실패")
        
        return results
    
    def get_analysis_month_summary(self, results: List[Dict[str, str]]) -> Dict[str, List[Dict[str, str]]]:
        """
        분석 결과를 월별로 그룹화
        
        Args:
            results: analyze_zip_files()의 결과
            
        Returns:
            Dict[str, List[Dict[str, str]]]: 월별 그룹화된 결과
        """
        summary = {}
        
        for result in results:
            month = result['analysis_month']
            if month not in summary:
                summary[month] = []
            summary[month].append(result)
        
        return summary


def test_zip_analyzer():
    """ZIP 분석기 테스트"""
    print("📦 ZIP 파일명 분석기 테스트")
    print("=" * 50)
    
    analyzer = ZipAnalyzer()
    
    # 테스트 파일명들
    test_files = [
        "주봉_2025년 37주차_거래율_2개_20250924_083023_batch_1758670117.zip",
        "일봉_2025-09-18_거래대금_2개_20250924_083232_batch_1758670278.zip",
        "월봉_2025년 8월_거래대금_3개_20250922_114111_batch_1758508733.zip",
        "주봉_2025년 1주차_거래율_1개_20250101_120000_batch_1234567890.zip",
        "일봉_2025-12-31_거래대금_5개_20251231_235959_batch_9876543210.zip",
        "월봉_2025년 12월_거래율_2개_20251201_000000_batch_1111111111.zip"
    ]
    
    print("🔍 개별 파일 파싱 테스트:")
    for filename in test_files:
        result = analyzer.parse_zip_filename(filename)
        if result:
            print(f"  {filename}")
            print(f"    → 주식구분: {result['stock_type']}")
            print(f"    → 기간: {result['period']}")
            print(f"    → 거래타입: {result['trade_type']}")
            print(f"    → 분석월: {result['analysis_month']}")
            print()
        else:
            print(f"  ❌ {filename} → 파싱 실패")
            print()
    
    # docs 폴더 실제 파일들 테스트
    docs_path = "docs"
    if os.path.exists(docs_path):
        print(f"📁 {docs_path} 폴더 실제 파일 분석:")
        results = analyzer.analyze_zip_files(docs_path)
        
        if results:
            print(f"\n📊 분석 결과 요약:")
            summary = analyzer.get_analysis_month_summary(results)
            for month, files in summary.items():
                print(f"  {month}: {len(files)}개 파일")
                for file_info in files:
                    print(f"    - {file_info['filename']} ({file_info['stock_type']}, {file_info['trade_type']})")
        else:
            print("  분석된 파일이 없습니다.")


if __name__ == "__main__":
    test_zip_analyzer()
