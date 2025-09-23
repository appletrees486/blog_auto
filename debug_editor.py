#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
네이버 블로그 에디터 구조 디버깅 스크립트
"""

import time
from auto_blog import NaverBlogBot

def debug_editor_structure():
    """에디터 구조를 디버깅합니다."""
    print("=== 네이버 블로그 에디터 구조 디버깅 ===")
    
    # 봇 인스턴스 생성 (일반 모드)
    bot = NaverBlogBot(headless=False)
    
    try:
        # 로그인
        if bot.run_login():
            print("✅ 로그인 성공")
            
            # 블로그 글쓰기 페이지로 이동
            if not bot.navigate_to_blog_write():
                print("❌ 블로그 글쓰기 페이지 이동 실패")
                return False
            
            # iframe으로 전환
            if not bot.switch_to_blog_frame():
                print("❌ iframe 전환 실패")
                return False
            
            # 팝업 및 도움말 패널 닫기
            bot.close_popups_and_help()
            
            # 제목 입력
            title = "에디터 구조 디버깅 - " + time.strftime("%Y-%m-%d %H:%M:%S")
            if not bot.enter_blog_title(title):
                print("❌ 제목 입력 실패")
                return False
            
            # 간단한 내용 입력
            content = "에디터 구조를 확인하는 중입니다."
            if not bot.enter_blog_content(content):
                print("❌ 내용 입력 실패")
                return False
            
            # 에디터 툴바 요소들 찾기
            print("\n=== 에디터 툴바 요소 검색 ===")
            
            # 모든 툴바 아이콘 찾기
            toolbar_icons = bot.driver.find_elements(By.CSS_SELECTOR, ".se-toolbar-icon")
            print(f"툴바 아이콘 개수: {len(toolbar_icons)}")
            
            for i, icon in enumerate(toolbar_icons):
                try:
                    title_attr = icon.get_attribute("title")
                    class_attr = icon.get_attribute("class")
                    print(f"아이콘 {i+1}: title='{title_attr}', class='{class_attr}'")
                except:
                    print(f"아이콘 {i+1}: 정보를 가져올 수 없음")
            
            # 표 관련 요소 찾기
            print("\n=== 표 관련 요소 검색 ===")
            
            # 다양한 표 관련 선택자 시도
            table_selectors = [
                ".se-toolbar-icon[title*='표']",
                ".se-toolbar-icon[title*='table']",
                ".se-toolbar-icon[title*='Table']",
                "[data-command='table']",
                ".se-table-icon",
                ".se-toolbar-icon:contains('표')",
                ".se-toolbar-icon:contains('table')"
            ]
            
            for selector in table_selectors:
                try:
                    elements = bot.driver.find_elements(By.CSS_SELECTOR, selector)
                    if elements:
                        print(f"선택자 '{selector}'에서 {len(elements)}개 요소 발견")
                        for elem in elements:
                            print(f"  - title: {elem.get_attribute('title')}")
                            print(f"  - class: {elem.get_attribute('class')}")
                    else:
                        print(f"선택자 '{selector}': 요소 없음")
                except Exception as e:
                    print(f"선택자 '{selector}': 오류 - {e}")
            
            # 모든 툴바 버튼의 텍스트 확인
            print("\n=== 툴바 버튼 텍스트 확인 ===")
            toolbar_buttons = bot.driver.find_elements(By.CSS_SELECTOR, ".se-toolbar button, .se-toolbar .se-toolbar-icon")
            for i, button in enumerate(toolbar_buttons):
                try:
                    text = button.text
                    title = button.get_attribute("title")
                    if text or title:
                        print(f"버튼 {i+1}: text='{text}', title='{title}'")
                except:
                    pass
            
            print("\n=== 디버깅 완료 ===")
            print("브라우저를 열어두고 수동으로 표 버튼을 찾아보세요.")
            input("엔터를 눌러 계속...")
                
        else:
            print("❌ 로그인 실패")
            
    except Exception as e:
        print(f"❌ 디버깅 중 오류: {e}")
    
    finally:
        bot.close_driver()

if __name__ == "__main__":
    debug_editor_structure()
