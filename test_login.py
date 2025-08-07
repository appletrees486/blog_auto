#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
로그인 테스트 스크립트
"""

from auto_blog import NaverBlogBot

def test_login():
    """로그인 테스트"""
    print("=== 로그인 테스트 ===")
    
    # 봇 인스턴스 생성 (일반 모드)
    bot = NaverBlogBot(headless=False)
    
    try:
        # 로그인 실행
        success = bot.run_login()
        
        if success:
            print("✅ 로그인 성공!")
            
            # 현재 URL 확인
            current_url = bot.driver.current_url
            print(f"현재 URL: {current_url}")
            
            # 페이지 제목 확인
            page_title = bot.driver.title
            print(f"페이지 제목: {page_title}")
            
            # 잠시 대기
            print("5초간 대기 중...")
            import time
            time.sleep(5)
            
        else:
            print("❌ 로그인 실패!")
            
    except Exception as e:
        print(f"❌ 테스트 중 오류: {e}")
    
    finally:
        # 드라이버 정리
        bot.close_driver()

if __name__ == "__main__":
    test_login() 