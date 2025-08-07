#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
네이버 블로그 자동화 프로그램 테스트 스크립트
"""

import time
from auto_blog import NaverBlogBot

def test_single_post():
    """단일 포스트 작성 테스트"""
    print("=== 단일 포스트 작성 테스트 ===")
    
    # 봇 인스턴스 생성 (일반 모드)
    bot = NaverBlogBot(headless=False)
    
    try:
        # 로그인
        if bot.run_login():
            print("✅ 로그인 성공")
            
            # 단일 포스트 작성
            title = "테스트 포스트 - " + time.strftime("%Y-%m-%d %H:%M:%S")
            content = f"""
이것은 테스트 포스트입니다.

작성 시간: {time.strftime("%Y-%m-%d %H:%M:%S")}
테스트 내용입니다.

감사합니다.
            """.strip()
            
            success = bot.write_single_post(title, content)
            
            if success:
                print("✅ 단일 포스트 작성 성공")
            else:
                print("❌ 단일 포스트 작성 실패")
        else:
            print("❌ 로그인 실패")
            
    except Exception as e:
        print(f"❌ 테스트 중 오류: {e}")
    
    finally:
        bot.close_driver()

def test_multiple_posts():
    """대량 포스트 작성 테스트"""
    print("\n=== 대량 포스트 작성 테스트 ===")
    
    # 봇 인스턴스 생성 (일반 모드)
    bot = NaverBlogBot(headless=False)
    
    try:
        # 로그인
        if bot.run_login():
            print("✅ 로그인 성공")
            
            # 테스트 포스트 데이터
            test_posts = [
                {
                    'title': f"테스트 포스트 1 - {time.strftime('%H:%M:%S')}",
                    'content': "첫 번째 테스트 포스트입니다."
                },
                {
                    'title': f"테스트 포스트 2 - {time.strftime('%H:%M:%S')}",
                    'content': "두 번째 테스트 포스트입니다."
                }
            ]
            
            # 대량 포스트 작성
            success_count, fail_count = bot.write_multiple_posts(test_posts)
            
            print(f"✅ 대량 포스트 작성 완료: 성공 {success_count}개, 실패 {fail_count}개")
        else:
            print("❌ 로그인 실패")
            
    except Exception as e:
        print(f"❌ 테스트 중 오류: {e}")
    
    finally:
        bot.close_driver()

def main():
    """메인 테스트 함수"""
    print("네이버 블로그 자동화 프로그램 테스트")
    print("=" * 50)
    
    # 테스트 선택
    print("1. 단일 포스트 작성 테스트")
    print("2. 대량 포스트 작성 테스트")
    print("3. 모든 테스트 실행")
    
    choice = input("\n테스트를 선택하세요 (1-3): ").strip()
    
    if choice == "1":
        test_single_post()
    elif choice == "2":
        test_multiple_posts()
    elif choice == "3":
        test_single_post()
        time.sleep(2)
        test_multiple_posts()
    else:
        print("잘못된 선택입니다.")

if __name__ == "__main__":
    main() 