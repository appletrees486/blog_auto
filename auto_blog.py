import time
import pyperclip
import json
import random
import os
import io
from datetime import datetime
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.common.keys import Keys
# PIL import (선택적)
PIL_AVAILABLE = False
try:
    from PIL import Image
    PIL_AVAILABLE = True
except ImportError:
    PIL_AVAILABLE = False
    print("⚠️ PIL(Pillow) 모듈을 사용할 수 없습니다. 이미지 관련 기능이 제한됩니다.")
    print("   pip install Pillow 로 설치하세요.")

# docs 분석기 import
try:
    from docs_analyzer import DocsAnalyzer
    DOCS_ANALYZER_AVAILABLE = True
except ImportError:
    DOCS_ANALYZER_AVAILABLE = False
    print("⚠️ docs_analyzer 모듈을 사용할 수 없습니다. docs 기능이 제한됩니다.")

# docs zip 처리기 import
try:
    from docs_zip_processor import DocsZipProcessor
    DOCS_ZIP_PROCESSOR_AVAILABLE = True
except ImportError:
    DOCS_ZIP_PROCESSOR_AVAILABLE = False
    print("⚠️ docs_zip_processor 모듈을 사용할 수 없습니다. docs zip 기능이 제한됩니다.")

class SeleniumDebugger:
    """셀레니움 디버깅을 위한 클래스"""
    
    def __init__(self, driver, debug_mode=False):
        self.driver = driver
        self.debug_mode = debug_mode
        self.screenshot_dir = "debug_screenshots"
        self.step_count = 0
        
        if self.debug_mode:
            os.makedirs(self.screenshot_dir, exist_ok=True)
            print(f"🐛 디버그 모드 활성화: {self.screenshot_dir} 폴더에 스크린샷 저장")
    
    def debug_step(self, step_name, description=""):
        """디버그 스텝 실행"""
        if not self.debug_mode:
            return
        
        self.step_count += 1
        # timestamp = datetime.now().strftime("%H%M%S_%f")[:-3]
        # filename = f"{self.screenshot_dir}/{self.step_count:03d}_{timestamp}_{step_name}.png"
        
        try:
            # iframe 내부 내용 캡처를 위해 iframe으로 전환
            # try:
            #     # 현재 iframe 상태 확인
            #     current_frame = self.driver.execute_script("return window.frameElement;")
            #     if not current_frame:
            #         # iframe이 아닌 경우 iframe으로 전환 시도
            #         iframe = self.driver.find_element(By.CSS_SELECTOR, "#mainFrame")
            #         self.driver.switch_to.frame(iframe)
            # except:
            #     # iframe 전환 실패 시 메인 프레임에서 스크린샷
            #     pass
            
            # self.driver.save_screenshot(filename)  # 스크린샷 저장 비활성화 (용량 절약)
            print(f"🐛 [{self.step_count:03d}] {step_name}: {description}")
            # print(f"   📸 스크린샷: {filename}")
        except Exception as e:
            print(f"🐛 디버그 스텝 실행 실패: {e}")
    
    def debug_action(self, action_name, element=None):
        """액션 전후 디버그"""
        if not self.debug_mode:
            return
        
        # 액션 전
        self.debug_step(f"before_{action_name}", f"{action_name} 실행 전")
        
        if element:
            try:
                # 요소 하이라이트
                self.driver.execute_script("arguments[0].style.border='3px solid red'", element)
                time.sleep(0.5)
            except:
                pass
    
    def debug_after_action(self, action_name, success=True):
        """액션 후 디버그"""
        if not self.debug_mode:
            return
        
        status = "성공" if success else "실패"
        self.debug_step(f"after_{action_name}", f"{action_name} {status}")
    
    def debug_table_operation(self, operation, table_index=0, details=""):
        """표 작업 디버그"""
        if not self.debug_mode:
            return
        
        self.debug_step(f"table_{operation}", f"표 {table_index + 1} {operation} - {details}")
        
        # 표 정보 출력
        try:
            tables = self.driver.find_elements(By.CSS_SELECTOR, "table.se-table-content")
            if tables and table_index < len(tables):
                table = tables[table_index]
                rows = len(table.find_elements(By.CSS_SELECTOR, "tr"))
                cols = len(table.find_elements(By.CSS_SELECTOR, "tr:first-child td"))
                print(f"   📊 현재 표 크기: {rows}행 x {cols}열")
                
                # 선택된 셀 확인
                selected_cells = table.find_elements(By.CSS_SELECTOR, "td.se-is-activated")
                if selected_cells:
                    print(f"   🎯 선택된 셀 수: {len(selected_cells)}개")
        except Exception as e:
            print(f"   ❌ 표 정보 확인 실패: {e}")
    
    def create_debug_video(self, output_file="debug_session.mp4"):
        """디버그 세션을 비디오로 생성 (선택사항)"""
        try:
            import cv2
            import numpy as np
            
            # 스크린샷들을 비디오로 변환
            screenshots = sorted([f for f in os.listdir(self.screenshot_dir) if f.endswith('.png')])
            
            if not screenshots:
                print("📹 생성할 스크린샷이 없습니다.")
                return
            
            # 첫 번째 이미지로 크기 확인
            if PIL_AVAILABLE:
                first_img = Image.open(os.path.join(self.screenshot_dir, screenshots[0]))
                width, height = first_img.size
            else:
                print("PIL이 없어서 비디오 생성이 불가능합니다.")
                return
            
            # 비디오 작성기 생성
            fourcc = cv2.VideoWriter_fourcc(*'mp4v')
            out = cv2.VideoWriter(output_file, fourcc, 2.0, (width, height))
            
            for screenshot in screenshots:
                img_path = os.path.join(self.screenshot_dir, screenshot)
                img = cv2.imread(img_path)
                if img is not None:
                    out.write(img)
            
            out.release()
            print(f"🎬 디버그 비디오 생성 완료: {output_file}")
            
        except ImportError:
            print("📹 OpenCV가 설치되지 않아 비디오 생성이 불가능합니다.")
            print("   pip install opencv-python 으로 설치하세요.")
        except Exception as e:
            print(f"📹 비디오 생성 실패: {e}")

class NaverBlogBot:
    def __init__(self, headless=False, debug_mode=False):
        # Chrome 옵션 설정
        self.options = webdriver.ChromeOptions()
        
        # Headless 모드 설정 (캡챠 문제로 기본값을 False로 변경)
        if headless:
            self.options.add_argument('--headless')
            print("Headless 모드로 실행됩니다.")
        else:
            print("일반 모드로 실행됩니다.")
        
        # 디버그 모드 설정
        self.debug_mode = debug_mode
        self.debugger = None
        
        # 사용자 정보 (실제 정보로 업데이트)
        self.username = "kjwon0103"
        self.password = "Qlalfqjsgh1!"
        self.blog_id = "appletrees1004"
        
        # 로그인 상태 초기화
        self.is_logged_in = False
        
        # docs zip 처리기 초기화
        if DOCS_ZIP_PROCESSOR_AVAILABLE:
            self.docs_zip_processor = DocsZipProcessor()
        else:
            self.docs_zip_processor = None
        
        # 봇 탐지 방지를 위한 옵션들
        self.options.add_argument('--disable-blink-features=AutomationControlled')
        self.options.add_experimental_option("excludeSwitches", ["enable-automation"])
        self.options.add_experimental_option('useAutomationExtension', False)
        self.options.add_argument('--disable-dev-shm-usage')
        self.options.add_argument('--no-sandbox')
    
    def initialize_driver_attributes(self, driver):
        """드라이버 관련 모든 속성을 한 곳에서 초기화"""
        self.driver = driver
        self.wait = WebDriverWait(driver, 10)
        
        # 디버그 모드 설정
        if self.debug_mode:
            self.debugger = SeleniumDebugger(driver, debug_mode=True)
    
    def reset_bot_state(self):
        """봇 상태를 초기화"""
        self.is_logged_in = False
        if hasattr(self, 'driver') and self.driver:
            try:
                self.driver.quit()
            except:
                pass
        self.driver = None
        self.wait = None
        self.debugger = None
    
    def create_driver(self):
        """새로운 드라이버 인스턴스를 생성합니다."""
        try:
            # 드라이버 옵션 설정
            self.setup_driver_options()
            
            # Chrome 드라이버 생성
            driver = webdriver.Chrome(options=self.options)
            
            # 드라이버 관련 속성 초기화
            self.initialize_driver_attributes(driver)
            
            return driver
        except Exception as e:
            print(f"❌ 드라이버 생성 실패: {e}")
            return None
    
    def setup_driver_options(self):
        """드라이버 옵션을 설정합니다."""
        self.options.add_argument('--disable-gpu')
        self.options.add_argument('--window-size=1200,800')
        
        # 개발자도구 디버깅을 위한 옵션들 (주석 처리)
        if self.debug_mode:
            # 원격 디버깅 포트 활성화 (주석 처리)
            # self.options.add_argument('--remote-debugging-port=9222')
            # 개발자도구 자동 열기 (비활성화 - 창 닫힘 방지)
            # self.options.add_argument('--auto-open-devtools-for-tabs')
            # 디버깅 정보 출력
            self.options.add_argument('--enable-logging')
            self.options.add_argument('--v=1')
            # 창 닫힘 방지
            self.options.add_argument('--disable-web-security')
            self.options.add_argument('--disable-features=VizDisplayCompositor')
            # print("🔧 개발자도구 디버깅 모드 활성화")
            # print("   - 원격 디버깅 포트: 9222")
            # print("   - 수동으로 F12 키로 개발자도구 열기")
            # print("   - 브라우저에서 chrome://inspect 접속 가능")
        
        # 성능 최적화 옵션
        self.options.add_argument('--disable-web-security')
        self.options.add_argument('--allow-running-insecure-content')
        self.options.add_argument('--disable-features=VizDisplayCompositor')
        self.options.add_argument('--disable-extensions')
        self.options.add_argument('--disable-plugins')
        self.options.add_argument('--disable-images')  # 이미지 로딩 비활성화로 속도 향상
        
        # User-Agent 설정
        self.options.add_argument('--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36')
        
        self.driver = None
        self.wait = None
        self.is_logged_in = False
        
        # docs 분석기 초기화
        if DOCS_ANALYZER_AVAILABLE:
            self.docs_analyzer = DocsAnalyzer()
        else:
            self.docs_analyzer = None
        
    def start_driver(self):
        """드라이버 시작"""
        try:
            # 드라이버 옵션 설정
            self.setup_driver_options()
            
            # Chrome 드라이버 생성
            self.driver = webdriver.Chrome(options=self.options)
            
            # 드라이버 관련 속성 초기화
            self.initialize_driver_attributes(self.driver)
            
            # 추가적인 봇 탐지 방지 스크립트 실행
            stealth_script = """
            // webdriver 속성 제거
            Object.defineProperty(navigator, 'webdriver', {get: () => undefined});
            
            // chrome 속성 제거
            delete window.chrome;
            
            // permissions 속성 수정
            Object.defineProperty(navigator, 'permissions', {
                get: () => ({
                    query: () => Promise.resolve({ state: 'granted' })
                })
            });
            
            // plugins 속성 수정
            Object.defineProperty(navigator, 'plugins', {
                get: () => [1, 2, 3, 4, 5]
            });
            
            // languages 속성 수정
            Object.defineProperty(navigator, 'languages', {
                get: () => ['ko-KR', 'ko', 'en-US', 'en']
            });
            
            // platform 속성 수정
            Object.defineProperty(navigator, 'platform', {
                get: () => 'Win32'
            });
            """
            
            self.driver.execute_script(stealth_script)
            
            # 디버거 초기화 (이미 initialize_driver_attributes에서 처리됨)
            if self.debug_mode:
                self.debugger.debug_step("driver_start", "드라이버 시작 완료")
                
                # 개발자도구 열기
                # self.open_devtools()
            
            print("드라이버가 성공적으로 시작되었습니다.")
            return True
        except Exception as e:
            print(f"드라이버 시작 실패: {e}")
            return False
    
    def navigate_to_login(self):
        """네이버 로그인 페이지로 이동"""
        try:
            self.driver.get("https://nid.naver.com/nidlogin.login")
            print("네이버 로그인 페이지에 접속했습니다.")
            
            # 페이지 로딩 대기 (단축)
            time.sleep(1)
            
            return True
        except Exception as e:
            print(f"로그인 페이지 접속 실패: {e}")
            return False
    
    def login_with_clipboard(self):
        """클립보드를 사용하여 로그인"""
        try:
            # 아이디 입력
            print("아이디 입력 중...")
            id_input = self.wait.until(EC.presence_of_element_located((By.ID, "id")))
            
            # 클릭
            id_input.click()
            time.sleep(0.2)
            
            # 클립보드에 아이디 복사 후 붙여넣기
            pyperclip.copy(self.username)
            ActionChains(self.driver).key_down(Keys.CONTROL).send_keys('v').key_up(Keys.CONTROL).perform()
            time.sleep(0.3)
            
            # 비밀번호 입력
            print("비밀번호 입력 중...")
            pw_input = self.wait.until(EC.presence_of_element_located((By.ID, "pw")))
            
            # 비밀번호 필드 클릭
            pw_input.click()
            time.sleep(0.2)
            
            # 클립보드에 비밀번호 복사 후 붙여넣기
            pyperclip.copy(self.password)
            ActionChains(self.driver).key_down(Keys.CONTROL).send_keys('v').key_up(Keys.CONTROL).perform()
            time.sleep(0.3)
            
            print("로그인 정보 입력 완료")
            return True
            
        except Exception as e:
            print(f"로그인 정보 입력 실패: {e}")
            return False
    
    def click_login_button(self):
        """로그인 버튼 클릭"""
        try:
            # 로그인 버튼 찾기 (여러 방법으로 시도)
            login_button = None
            
            # 방법 1: class로 찾기
            try:
                login_button = self.driver.find_element(By.CLASS_NAME, "btn_login")
            except:
                pass
            
            # 방법 2: type="submit"으로 찾기
            if not login_button:
                try:
                    login_button = self.driver.find_element(By.CSS_SELECTOR, "input[type='submit']")
                except:
                    pass
            
            # 방법 3: 텍스트로 찾기
            if not login_button:
                try:
                    login_button = self.driver.find_element(By.XPATH, "//button[contains(text(), '로그인')]")
                except:
                    pass
            
            if login_button:
                login_button.click()
                print("로그인 버튼을 클릭했습니다.")
                time.sleep(1)  # 로그인 처리 대기 (단축)
                return True
            else:
                print("로그인 버튼을 찾을 수 없습니다.")
                return False
                
        except Exception as e:
            print(f"로그인 버튼 클릭 실패: {e}")
            return False
    
    def check_captcha(self):
        """캡챠가 나타났는지 확인"""
        try:
            # 캡챠 관련 요소들 확인
            captcha_selectors = [
                "iframe[src*='captcha']",
                ".captcha",
                "#captcha",
                "img[src*='captcha']",
                ".recaptcha",
                "#recaptcha"
            ]
            
            for selector in captcha_selectors:
                try:
                    captcha_element = self.driver.find_element(By.CSS_SELECTOR, selector)
                    if captcha_element.is_displayed():
                        print("캡챠가 감지되었습니다!")
                        return True
                except:
                    continue
            
            # 페이지 소스에서 캡챠 관련 텍스트 확인 (더 정확하게)
            page_source = self.driver.page_source.lower()
            
            # 실제 캡챠 관련 키워드만 확인
            captcha_keywords = ['captcha', '캡챠', 'recaptcha', '보안문자']
            
            # 로그인 실패 메시지 확인
            error_keywords = ['로그인에 실패', '아이디 또는 비밀번호', '잘못된 정보', '인증']
            
            # security는 너무 일반적이므로 제외
            for keyword in captcha_keywords + error_keywords:
                if keyword in page_source:
                    print(f"캡챠 또는 오류 관련 키워드 '{keyword}'가 감지되었습니다!")
                    return True
            
            return False
            
        except Exception as e:
            print(f"캡챠 확인 중 오류: {e}")
            return False
    
    def handle_captcha(self):
        """캡챠 대응 처리"""
        try:
            print("캡챠 대응을 시작합니다...")
            
            # Headless 모드에서는 캡챠 처리 불가
            if '--headless' in self.options.arguments:
                print("Headless 모드에서는 캡챠를 처리할 수 없습니다.")
                print("일반 모드로 다시 시도해주세요.")
                return False
            
            # 사용자에게 수동 입력 요청
            print("캡챠가 나타났습니다. 수동으로 입력해주세요.")
            print("캡챠 입력이 완료되면 Enter 키를 눌러주세요.")
            
            # 사용자 입력 대기
            input("캡챠 입력 완료 후 Enter를 눌러주세요: ")
            
            # 잠시 대기 후 로그인 상태 다시 확인
            time.sleep(2)
            
            # 로그인 상태 확인
            current_url = self.driver.current_url
            print(f"캡챠 입력 후 현재 URL: {current_url}")
            
            # 로그인 성공 여부 확인
            if "nid.naver.com/nidlogin.login" not in current_url:
                print("캡챠 입력 후 로그인이 성공했습니다!")
                self.is_logged_in = True
                return True
            else:
                print("캡챠 입력 후에도 로그인이 실패했습니다.")
                return False
            
        except Exception as e:
            print(f"캡챠 대응 중 오류: {e}")
            return False
    
    def check_login_success(self):
        """로그인 성공 여부 확인"""
        try:
            # 먼저 캡챠 확인
            if self.check_captcha():
                return self.handle_captcha()
            
            # 로그인 후 리다이렉트된 URL 확인
            current_url = self.driver.current_url
            print(f"현재 URL: {current_url}")
            
            # 로그인 성공 여부를 더 정확하게 확인
            success_indicators = [
                "www.naver.com",  # 네이버 메인 페이지
                "mail.naver.com",  # 네이버 메일
                "blog.naver.com",  # 네이버 블로그
                "cafe.naver.com",  # 네이버 카페
                "shopping.naver.com"  # 네이버 쇼핑
            ]
            
            # 로그인 실패 지표
            failure_indicators = [
                "nid.naver.com/nidlogin.login",  # 로그인 페이지
                "error",  # 오류 페이지
                "fail"  # 실패 페이지
            ]
            
            # 성공 지표 확인
            for indicator in success_indicators:
                if indicator in current_url:
                    print("로그인이 성공적으로 완료되었습니다!")
                    self.is_logged_in = True
                    return True
            
            # 실패 지표 확인
            for indicator in failure_indicators:
                if indicator in current_url:
                    print("로그인이 실패했습니다.")
                    return False
            
            # 페이지 제목으로도 확인
            try:
                page_title = self.driver.title.lower()
                if "네이버" in page_title and "로그인" not in page_title:
                    print("로그인이 성공적으로 완료되었습니다!")
                    self.is_logged_in = True
                    return True
            except:
                pass
            
            print("로그인 상태를 확인할 수 없습니다.")
            return False
                
        except Exception as e:
            print(f"로그인 상태 확인 실패: {e}")
            return False
    
    def run_login(self, max_retries=3):
        """전체 로그인 프로세스 실행"""
        print("네이버 로그인 자동화를 시작합니다...")
        
        for attempt in range(max_retries):
            print(f"\n=== 로그인 시도 {attempt + 1}/{max_retries} ===")
            
            # 1. 드라이버 시작
            if not self.start_driver():
                continue
            
            # 2. 로그인 페이지로 이동
            if not self.navigate_to_login():
                self.close_driver()
                continue
            
            # 3. 로그인 정보 입력
            if not self.login_with_clipboard():
                self.close_driver()
                continue
            
            # 4. 로그인 버튼 클릭
            if not self.click_login_button():
                self.close_driver()
                continue
            
            # 5. 로그인 성공 여부 확인
            success = self.check_login_success()
            
            if success:
                print("로그인 프로세스가 완료되었습니다.")
                return True
            else:
                print(f"로그인 시도 {attempt + 1} 실패")
                self.close_driver()
                
                if attempt < max_retries - 1:
                    print("잠시 후 다시 시도합니다...")
                    time.sleep(3)
        
        print("모든 로그인 시도가 실패했습니다.")
        return False
    
    def navigate_to_blog_write(self):
        """블로그 글쓰기 페이지로 이동"""
        try:
            print("블로그 글쓰기 페이지로 이동 중...")
            blog_url = f"https://blog.naver.com/{self.blog_id}?Redirect=Write&"
            self.driver.get(blog_url)
            time.sleep(1.5)  # 페이지 로딩 대기
            
            current_url = self.driver.current_url
            print(f"현재 URL: {current_url}")
            
            if "blog.naver.com" in current_url and "Write" in current_url:
                print("블로그 글쓰기 페이지에 성공적으로 접속했습니다!")
                return True
            else:
                print("블로그 글쓰기 페이지 접속에 실패했습니다.")
                return False
                
        except Exception as e:
            print(f"블로그 글쓰기 페이지 접속 실패: {e}")
            return False
    
    def switch_to_blog_frame(self):
        """블로그 글쓰기 iframe으로 전환"""
        try:
            print("블로그 글쓰기 iframe으로 전환 중...")
            
            # mainFrame iframe 찾기
            iframe = self.wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "#mainFrame")))
            
            # iframe으로 전환
            self.driver.switch_to.frame(iframe)
            print("iframe으로 성공적으로 전환되었습니다.")
            
            # iframe 내부 로딩 대기
            time.sleep(0.5)
            return True
            
        except Exception as e:
            print(f"iframe 전환 실패: {e}")
            return False
    
    def close_popups_and_help(self):
        """팝업 및 도움말 패널 닫기"""
        try:
            print("팝업 및 도움말 패널 확인 중...")
            
            # 팝업 취소 버튼 닫기
            try:
                popup_cancel = self.driver.find_element(By.CSS_SELECTOR, ".se-popup-button-cancel")
                if popup_cancel.is_displayed():
                    print("팝업 취소 버튼을 클릭합니다.")
                    popup_cancel.click()
                    time.sleep(0.3)
            except:
                print("팝업 취소 버튼이 없습니다.")
            
            # 도움말 패널 닫기 버튼 닫기
            try:
                help_close = self.driver.find_element(By.CSS_SELECTOR, ".se-help-panel-close-button")
                if help_close.is_displayed():
                    print("도움말 패널 닫기 버튼을 클릭합니다.")
                    help_close.click()
                    time.sleep(0.3)
            except:
                print("도움말 패널 닫기 버튼이 없습니다.")
            
            # 도움말 제목 클릭하여 닫기
            try:
                help_title = self.driver.find_element(By.CSS_SELECTOR, ".se-help-title")
                if help_title.is_displayed():
                    print("도움말 제목을 클릭하여 닫습니다.")
                    help_title.click()
                    time.sleep(0.3)
            except:
                print("도움말 제목이 없습니다.")
            
            # 도움말 캐러셀 완전히 닫기
            try:
                # 도움말 캐러셀 컨테이너 숨기기
                help_carousel = self.driver.find_element(By.CSS_SELECTOR, ".se-help-carousel-container")
                if help_carousel.is_displayed():
                    print("도움말 캐러셀을 숨깁니다.")
                    self.driver.execute_script("arguments[0].style.display = 'none';", help_carousel)
                    time.sleep(0.3)
            except:
                print("도움말 캐러셀이 없습니다.")
            
            # 도움말 패널 전체 숨기기
            try:
                help_panel = self.driver.find_element(By.CSS_SELECTOR, ".se-help-panel")
                if help_panel.is_displayed():
                    print("도움말 패널을 숨깁니다.")
                    self.driver.execute_script("arguments[0].style.display = 'none';", help_panel)
                    time.sleep(0.3)
            except:
                print("도움말 패널이 없습니다.")
            
            # ESC 키로 팝업 닫기 시도
            try:
                ActionChains(self.driver).send_keys(Keys.ESCAPE).perform()
                time.sleep(0.3)
                print("ESC 키로 팝업 닫기 시도")
            except:
                pass
            
            print("팝업 및 도움말 패널 처리 완료")
            return True
            
        except Exception as e:
            print(f"팝업 및 도움말 패널 처리 중 오류: {e}")
            return False
    
    def clean_text_for_blog(self, text):
        """블로그용 텍스트에서 이모지와 특수문자를 제거합니다."""
        import re
        
        # 이모지 제거 (유니코드 이모지 범위)
        text = re.sub(r'[\U0001F600-\U0001F64F]', '', text)  # 감정 이모지
        text = re.sub(r'[\U0001F300-\U0001F5FF]', '', text)  # 기타 기호
        text = re.sub(r'[\U0001F680-\U0001F6FF]', '', text)  # 교통 기호
        text = re.sub(r'[\U0001F1E0-\U0001F1FF]', '', text)  # 국기
        text = re.sub(r'[\U00002600-\U000026FF]', '', text)  # 기타 기호
        text = re.sub(r'[\U00002700-\U000027BF]', '', text)  # Dingbats
        
        # 특정 이모지들 직접 제거
        emojis_to_remove = ['📊', '📈', '🤖', '📋', '📝', '💡', '🔍', '📌', '⭐', '✅', '❌', '⚠️', '🎯', '📊', '📈', '📉', '💰', '💎', '🚀', '📊', '📈', '📉', '💰', '💎', '🚀']
        for emoji in emojis_to_remove:
            text = text.replace(emoji, '')
        
        # 마크다운 헤더 제거 (##, ### 등)
        text = re.sub(r'^#{1,6}\s*', '', text, flags=re.MULTILINE)
        
        # 불필요한 공백 정리
        text = re.sub(r'\n\s*\n', '\n\n', text)  # 여러 줄바꿈을 두 개로 정리
        text = re.sub(r'^\s+', '', text, flags=re.MULTILINE)  # 줄 시작 공백 제거
        text = re.sub(r'\s+$', '', text, flags=re.MULTILINE)  # 줄 끝 공백 제거
        
        return text.strip()
    
    def load_processed_status(self):
        """처리 상태 파일을 로드합니다."""
        try:
            if os.path.exists("processed_zips.json"):
                with open("processed_zips.json", "r", encoding="utf-8") as f:
                    return json.load(f)
            else:
                return {"processed_files": [], "last_processed": None, "total_processed": 0}
        except Exception as e:
            print(f"⚠️ 처리 상태 로드 실패: {e}")
            return {"processed_files": [], "last_processed": None, "total_processed": 0}
    
    def save_processed_status(self, status):
        """처리 상태 파일을 저장합니다."""
        try:
            with open("processed_zips.json", "w", encoding="utf-8") as f:
                json.dump(status, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"⚠️ 처리 상태 저장 실패: {e}")
    
    def mark_zip_as_processed(self, zip_filename):
        """ZIP 파일을 처리 완료로 표시합니다."""
        status = self.load_processed_status()
        if zip_filename not in status["processed_files"]:
            status["processed_files"].append(zip_filename)
            status["total_processed"] = len(status["processed_files"])
            status["last_processed"] = datetime.now().isoformat()
            self.save_processed_status(status)
            print(f"✅ 처리 완료 기록: {zip_filename}")
    
    def get_unprocessed_zips(self):
        """처리되지 않은 ZIP 파일들을 반환합니다."""
        try:
            # docs_zip_processor를 사용해서 ZIP 파일 찾기
            if not self.docs_zip_processor:
                print("❌ docs zip 처리기가 사용할 수 없습니다.")
                return []
            
            # 모든 ZIP 파일 찾기 (docs_zip_processor 사용)
            all_zip_files = self.docs_zip_processor.find_all_zip_files()
            
            if not all_zip_files:
                print("❌ docs 폴더에 zip 파일이 없습니다.")
                return []
            
            # 처리 상태 로드
            status = self.load_processed_status()
            processed_files = set(status["processed_files"])
            
            print(f"🔍 디버깅 정보:")
            print(f"   로드된 상태: {status}")
            print(f"   처리된 파일 목록: {list(processed_files)}")
            
            # 처리되지 않은 파일들만 필터링
            unprocessed_files = []
            for file_path in all_zip_files:
                file_name = os.path.basename(file_path)
                print(f"   파일 확인: {file_name} -> 처리됨: {file_name in processed_files}")
                if file_name not in processed_files:
                    unprocessed_files.append(file_path)
            
            print(f"📊 ZIP 파일 현황:")
            print(f"   전체: {len(all_zip_files)}개")
            print(f"   처리 완료: {len(processed_files)}개")
            print(f"   미처리: {len(unprocessed_files)}개")
            
            if unprocessed_files:
                print(f"📋 미처리 파일 목록:")
                for i, file_path in enumerate(unprocessed_files, 1):
                    print(f"   {i}. {os.path.basename(file_path)}")
            
            return unprocessed_files
            
        except Exception as e:
            print(f"❌ 미처리 ZIP 파일 검색 중 오류: {e}")
            return []

    def enter_blog_title(self, title):
        """블로그 제목 입력"""
        try:
            # 제목에서 이모지와 특수문자 제거
            clean_title = self.clean_text_for_blog(title)
            print(f"블로그 제목 입력 중: {clean_title}")
            
            # 제목 입력 필드 찾기
            title_field = self.wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, ".se-section-documentTitle")))
            print("제목 입력 필드를 찾았습니다.")
            
            # 제목 필드 클릭
            title_field.click()
            time.sleep(0.3)
            
            # 기존 내용 삭제
            ActionChains(self.driver).key_down(Keys.CONTROL).send_keys('a').key_up(Keys.CONTROL).perform()
            time.sleep(0.2)
            
            # ActionChains로 빠르게 입력
            actions = ActionChains(self.driver)
            for char in clean_title:
                actions.send_keys(char)
                actions.pause(0.005)  # 0.005초 대기 (더 빠르게)
            
            actions.perform()
            print(f"제목 '{clean_title}'을 성공적으로 입력했습니다.")
            return True
            
        except Exception as e:
            print(f"제목 입력 중 오류: {e}")
            return False
    
    def enter_blog_content(self, content):
        """블로그 내용 입력"""
        try:
            print("블로그 내용 입력 중...")
            
            # 내용에서 이모지와 특수문자 제거
            clean_content = self.clean_text_for_blog(content)
            
            # 내용 입력 필드 찾기
            content_field = self.wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, ".se-section-text")))
            print("내용 입력 필드를 찾았습니다.")
            
            # 내용 필드 클릭
            content_field.click()
            time.sleep(0.3)
            
            # 기존 내용 삭제
            ActionChains(self.driver).key_down(Keys.CONTROL).send_keys('a').key_up(Keys.CONTROL).perform()
            time.sleep(0.2)
            
            # ActionChains로 빠르게 입력
            actions = ActionChains(self.driver)
            for char in clean_content:
                actions.send_keys(char)
                actions.pause(0.005)  # 0.005초 대기 (더 빠르게)
            
            actions.perform()
            
            # 마지막에 빈 줄 추가 (Enter 키 한 번)
            ActionChains(self.driver).send_keys(Keys.ENTER).perform()
            time.sleep(0.5)
            
            print("내용을 성공적으로 입력했습니다.")
            
            return True
            
        except Exception as e:
            print(f"내용 입력 중 오류: {e}")
            return False
    
    def format_text_as_subtitle(self, text):
        """텍스트를 소제목으로 포맷팅합니다."""
        try:
            print(f"'{text}'를 소제목으로 포맷팅 중...")
            
            # 텍스트 선택
            ActionChains(self.driver).key_down(Keys.CONTROL).send_keys('a').key_up(Keys.CONTROL).perform()
            time.sleep(0.5)
            
            # 문단 서식 버튼 클릭
            format_button = self.driver.find_element(By.CSS_SELECTOR, "button.se-text-format-toolbar-button")
            self.driver.execute_script("arguments[0].click();", format_button)
            time.sleep(0.5)
            
            # 소제목 옵션 클릭
            subtitle_button = self.driver.find_element(By.CSS_SELECTOR, "button.se-toolbar-option-text-format-sectionTitle-button")
            self.driver.execute_script("arguments[0].click();", subtitle_button)
            time.sleep(0.5)
            
            print("소제목 포맷팅 완료")
            return True
            
        except Exception as e:
            print(f"소제목 포맷팅 중 오류: {e}")
            return False
    
    def click_save_button(self, analysis_month=None, tags=None):
        """발행 버튼 클릭 및 설정"""
        try:
            print("발행 버튼 클릭 중...")
            
            # 첫 번째 발행 버튼 찾기
            publish_button = None
            
            # 방법 1: 발행 버튼 클래스
            try:
                publish_button = self.driver.find_element(By.CSS_SELECTOR, ".publish_btn__m9KHH")
            except:
                pass
            
            # 방법 2: 발행 텍스트로 찾기
            if not publish_button:
                try:
                    publish_button = self.driver.find_element(By.XPATH, "//button[contains(text(), '발행')]")
                except:
                    pass
            
            # 방법 3: 기존 공개 버튼 클래스 (백업)
            if not publish_button:
                try:
                    publish_button = self.driver.find_element(By.CSS_SELECTOR, ".publish_btn__bzc5B")
                except:
                    pass
            
            if publish_button:
                # 버튼이 보이는지 확인하고 스크롤
                try:
                    # 버튼이 화면에 보이도록 스크롤
                    self.driver.execute_script("arguments[0].scrollIntoView(true);", publish_button)
                    time.sleep(0.5)
                    
                    # JavaScript로 클릭 시도
                    self.driver.execute_script("arguments[0].click();", publish_button)
                    print("JavaScript로 발행 버튼을 클릭했습니다.")
                    time.sleep(2)  # 발행 레이어 로딩 대기
                    
                    # 발행 옵션 레이어에서 설정 변경 (분석월, 태그 전달)
                    if self.configure_publish_options(analysis_month, tags):
                        # 최종 발행 버튼 클릭
                        if self.click_final_publish_button():
                            return True
                    
                    return False
                    
                except Exception as js_error:
                    print(f"JavaScript 클릭 실패: {js_error}")
                    
                    # 일반 클릭 시도
                    try:
                        publish_button.click()
                        print("일반 클릭으로 발행 버튼을 클릭했습니다.")
                        time.sleep(2)  # 발행 레이어 로딩 대기
                        
                        # 발행 옵션 레이어에서 설정 변경 (분석월, 태그 전달)
                        if self.configure_publish_options(analysis_month, tags):
                            # 최종 발행 버튼 클릭
                            if self.click_final_publish_button():
                                return True
                        
                        return False
                    except Exception as click_error:
                        print(f"일반 클릭도 실패: {click_error}")
                        return False
            else:
                print("발행 버튼을 찾을 수 없습니다.")
                return False
                
        except Exception as e:
            print(f"발행 버튼 클릭 중 오류: {e}")
            return False
    
    def select_category_by_month(self, analysis_month):
        """분석월에 따라 카테고리를 자동 선택"""
        try:
            print(f"카테고리 선택 중: {analysis_month}")
            
            # 1. 카테고리 목록 버튼 클릭
            category_button = self.driver.find_element(By.CSS_SELECTOR, "button[aria-label='카테고리 목록 버튼']")
            category_button.click()
            time.sleep(1)
            
            # 2. 카테고리 목록 로딩 대기
            category_list = self.wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "ul.list__RcvVA")))
            
            # 3. 해당 월 카테고리 찾기
            target_category = None
            category_items = category_list.find_elements(By.CSS_SELECTOR, "li.item__sAGX9")
            
            print(f"총 {len(category_items)}개의 카테고리 발견")
            
            for item in category_items:
                try:
                    text_span = item.find_element(By.CSS_SELECTOR, "span[data-testid^='categoryItemText_']")
                    category_text = text_span.text.strip()
                    print(f"  카테고리: '{category_text}'")
                    
                    # 정확한 매칭 시도
                    if category_text == analysis_month:
                        target_category = item
                        print(f"  ✅ 정확한 매칭된 카테고리 발견: '{category_text}'")
                        break
                    
                    # 부분 매칭 시도 (분석월이 카테고리 텍스트에 포함되는지)
                    elif analysis_month in category_text:
                        target_category = item
                        print(f"  ✅ 부분 매칭된 카테고리 발견: '{category_text}'")
                        break
                    
                    # 접미사 매칭 시도 (카테고리 텍스트가 분석월로 끝나는지)
                    elif category_text.endswith(analysis_month):
                        target_category = item
                        print(f"  ✅ 접미사 매칭된 카테고리 발견: '{category_text}'")
                        break
                        
                except Exception as e:
                    print(f"  카테고리 텍스트 추출 실패: {e}")
                    continue
            
            # 4. 카테고리 선택 (폴백: 마지막 카테고리)
            if not target_category:
                print(f"⚠️ '{analysis_month}' 카테고리를 찾을 수 없어 마지막 카테고리를 선택합니다.")
                if category_items:
                    target_category = category_items[-1]
                    last_text = target_category.find_element(By.CSS_SELECTOR, "span[data-testid^='categoryItemText_']").text.strip()
                    print(f"  마지막 카테고리 선택: '{last_text}'")
                else:
                    print("❌ 선택할 카테고리가 없습니다.")
                    return False
            
            # 5. 라디오 버튼 클릭
            radio_button = target_category.find_element(By.CSS_SELECTOR, "input[type='radio']")
            self.driver.execute_script("arguments[0].click();", radio_button)
            
            print(f"✅ 카테고리 선택 완료: {analysis_month}")
            return True
            
        except Exception as e:
            print(f"❌ 카테고리 선택 실패: {e}")
            return False

    def configure_publish_options(self, analysis_month=None, tags=None):
        """발행 옵션 레이어에서 설정 변경"""
        try:
            print("발행 옵션 설정 중...")
            
            # 발행 레이어가 나타날 때까지 대기
            time.sleep(2)
            
            # 1. 공개 설정을 비공개로 변경 (더 안정적인 방법)
            try:
                # 먼저 현재 선택된 라디오 버튼 확인
                public_radio = self.driver.find_element(By.ID, "open_public")
                private_radio = self.driver.find_element(By.ID, "open_private")
                
                if public_radio.is_selected():
                    print("현재 전체공개로 설정되어 있습니다. 비공개로 변경합니다.")
                    
                    # 방법 1: 라벨을 통한 클릭
                    try:
                        private_label = self.driver.find_element(By.CSS_SELECTOR, "label[for='open_private']")
                        self.driver.execute_script("arguments[0].click();", private_label)
                        print("라벨을 통해 비공개 설정을 클릭했습니다.")
                    except Exception as label_error:
                        print(f"라벨 클릭 실패: {label_error}")
                        
                        # 방법 2: 직접 라디오 버튼 클릭
                        try:
                            self.driver.execute_script("arguments[0].click();", private_radio)
                            print("라디오 버튼을 직접 클릭했습니다.")
                        except Exception as radio_error:
                            print(f"라디오 버튼 클릭 실패: {radio_error}")
                            
                            # 방법 3: checked 속성 직접 변경
                            try:
                                self.driver.execute_script("""
                                    arguments[0].checked = true;
                                    arguments[1].checked = false;
                                    // change 이벤트 발생
                                    arguments[0].dispatchEvent(new Event('change', { bubbles: true }));
                                """, private_radio, public_radio)
                                print("checked 속성을 직접 변경했습니다.")
                            except Exception as attr_error:
                                print(f"속성 변경 실패: {attr_error}")
                else:
                    print("공개 설정이 이미 비공개로 되어 있습니다.")
                    
            except Exception as e:
                print(f"공개 설정 변경 실패: {e}")
            
            # 잠시 대기
            time.sleep(0.5)
            
            # 2. 댓글허용 체크 해제
            try:
                comment_checkbox = self.driver.find_element(By.ID, "publish-option-comment")
                if comment_checkbox.is_selected():
                    # 라벨을 통한 클릭 시도
                    try:
                        comment_label = self.driver.find_element(By.CSS_SELECTOR, "label[for='publish-option-comment']")
                        self.driver.execute_script("arguments[0].click();", comment_label)
                        print("댓글허용을 해제했습니다.")
                    except:
                        # 직접 체크박스 클릭
                        self.driver.execute_script("arguments[0].click();", comment_checkbox)
                        print("댓글허용을 해제했습니다.")
                else:
                    print("댓글허용이 이미 해제되어 있습니다.")
            except Exception as e:
                print(f"댓글허용 설정 변경 실패: {e}")
            
            # 3. 공감허용 체크 해제 (활성화된 경우)
            try:
                sympathy_checkbox = self.driver.find_element(By.ID, "publish-option-sympathy")
                if not sympathy_checkbox.get_attribute("disabled") and sympathy_checkbox.is_selected():
                    try:
                        sympathy_label = self.driver.find_element(By.CSS_SELECTOR, "label[for='publish-option-sympathy']")
                        self.driver.execute_script("arguments[0].click();", sympathy_label)
                        print("공감허용을 해제했습니다.")
                    except:
                        self.driver.execute_script("arguments[0].click();", sympathy_checkbox)
                        print("공감허용을 해제했습니다.")
            except Exception as e:
                print(f"공감허용 설정 변경 실패: {e}")
            
            # 4. 검색허용 체크 해제 (활성화된 경우)
            try:
                search_checkbox = self.driver.find_element(By.ID, "publish-option-search")
                if not search_checkbox.get_attribute("disabled") and search_checkbox.is_selected():
                    try:
                        search_label = self.driver.find_element(By.CSS_SELECTOR, "label[for='publish-option-search']")
                        self.driver.execute_script("arguments[0].click();", search_label)
                        print("검색허용을 해제했습니다.")
                    except:
                        self.driver.execute_script("arguments[0].click();", search_checkbox)
                        print("검색허용을 해제했습니다.")
            except Exception as e:
                print(f"검색허용 설정 변경 실패: {e}")
            
            # 5. 블로그/카페 공유 체크 해제 (활성화된 경우)
            try:
                scrap_checkbox = self.driver.find_element(By.ID, "publish-option-scrap")
                if not scrap_checkbox.get_attribute("disabled") and scrap_checkbox.is_selected():
                    try:
                        scrap_label = self.driver.find_element(By.CSS_SELECTOR, "label[for='publish-option-scrap']")
                        self.driver.execute_script("arguments[0].click();", scrap_label)
                        print("블로그/카페 공유를 해제했습니다.")
                    except:
                        self.driver.execute_script("arguments[0].click();", scrap_checkbox)
                        print("블로그/카페 공유를 해제했습니다.")
            except Exception as e:
                print(f"블로그/카페 공유 설정 변경 실패: {e}")
            
            # 6. 외부 공유 허용 체크 해제 (활성화된 경우)
            try:
                outside_checkbox = self.driver.find_element(By.ID, "publish-option-outside")
                if not outside_checkbox.get_attribute("disabled") and outside_checkbox.is_selected():
                    try:
                        outside_label = self.driver.find_element(By.CSS_SELECTOR, "label[for='publish-option-outside']")
                        self.driver.execute_script("arguments[0].click();", outside_label)
                        print("외부 공유 허용을 해제했습니다.")
                    except:
                        self.driver.execute_script("arguments[0].click();", outside_checkbox)
                        print("외부 공유 허용을 해제했습니다.")
            except Exception as e:
                print(f"외부 공유 허용 설정 변경 실패: {e}")
            
            # 7. 카테고리 선택 (분석월이 있는 경우)
            if analysis_month:
                print(f"카테고리 자동 선택 시도: {analysis_month}")
                if not self.select_category_by_month(analysis_month):
                    print("⚠️ 카테고리 선택 실패, 기본 카테고리 유지")
            else:
                print("분석월이 없어 카테고리 선택을 건너뜁니다.")
            
            # 8. 태그 입력 (태그가 있는 경우)
            if tags and tags.strip():
                print(f"태그 입력 시도: {tags}")
                if not self.add_tags_to_blog(tags):
                    print("⚠️ 태그 입력 실패, 태그 없이 계속 진행")
            else:
                print("입력할 태그가 없어 태그 입력을 건너뜁니다.")
            
            print("발행 옵션 설정 완료")
            return True
            
        except Exception as e:
            print(f"발행 옵션 설정 중 오류: {e}")
            return False
    
    def add_tags_to_blog(self, tags):
        """발행 패널에서 태그를 입력합니다."""
        try:
            if not tags or not tags.strip():
                print("⚠️ 입력할 태그가 없습니다.")
                return True
            
            print(f"🏷️ 태그 입력 중: {tags}")
            
            # 태그 입력 필드 찾기
            tag_input = None
            
            # 방법 1: ID로 찾기
            try:
                tag_input = self.driver.find_element(By.ID, "tag-input")
            except:
                pass
            
            # 방법 2: 클래스로 찾기
            if not tag_input:
                try:
                    tag_input = self.driver.find_element(By.CSS_SELECTOR, ".tag_input__rvUB5")
                except:
                    pass
            
            if not tag_input:
                print("❌ 태그 입력 필드를 찾을 수 없습니다.")
                return False
            
            # 태그 입력 필드가 보이도록 스크롤
            self.driver.execute_script("arguments[0].scrollIntoView(true);", tag_input)
            time.sleep(0.5)
            
            # 태그 입력 필드 클릭
            tag_input.click()
            time.sleep(0.5)
            
            # 쉼표로 구분된 태그들을 하나씩 입력
            tag_list = [tag.strip() for tag in tags.split(',') if tag.strip()]
            
            for i, tag in enumerate(tag_list):
                if not tag:
                    continue
                    
                print(f"   태그 {i+1}/{len(tag_list)} 입력: {tag}")
                
                # 태그 입력
                tag_input.clear()
                tag_input.send_keys(tag)
                time.sleep(0.3)
                
                # 엔터 키로 태그 추가
                tag_input.send_keys(Keys.ENTER)
                time.sleep(0.5)
                
                # 태그가 추가되었는지 확인
                try:
                    # 추가된 태그 요소 확인
                    added_tag = self.driver.find_element(By.CSS_SELECTOR, f"span[aria-label='{tag}']")
                    if added_tag:
                        print(f"   ✅ 태그 '{tag}' 추가 완료")
                except:
                    print(f"   ⚠️ 태그 '{tag}' 추가 확인 실패 (계속 진행)")
            
            print(f"✅ 총 {len(tag_list)}개 태그 입력 완료")
            return True
            
        except Exception as e:
            print(f"❌ 태그 입력 중 오류: {e}")
            return False
    
    def click_final_publish_button(self):
        """최종 발행 버튼 클릭"""
        try:
            print("최종 발행 버튼 클릭 중...")
            
            # 최종 발행 버튼 찾기
            final_publish_button = None
            
            # 방법 1: data-testid로 찾기
            try:
                final_publish_button = self.driver.find_element(By.CSS_SELECTOR, "[data-testid='seOnePublishBtn']")
            except:
                pass
            
            # 방법 2: 클래스로 찾기
            if not final_publish_button:
                try:
                    final_publish_button = self.driver.find_element(By.CSS_SELECTOR, ".confirm_btn__WEaBq")
                except:
                    pass
            
            # 방법 3: 텍스트로 찾기
            if not final_publish_button:
                try:
                    final_publish_button = self.driver.find_element(By.XPATH, "//button[contains(text(), '발행')]")
                except:
                    pass
            
            if final_publish_button:
                # JavaScript로 클릭 시도
                try:
                    self.driver.execute_script("arguments[0].click();", final_publish_button)
                    print("JavaScript로 최종 발행 버튼을 클릭했습니다.")
                    time.sleep(3)  # 발행 처리 시간 대기
                    return True
                except Exception as js_error:
                    print(f"JavaScript 클릭 실패: {js_error}")
                    
                    # 일반 클릭 시도
                    try:
                        final_publish_button.click()
                        print("일반 클릭으로 최종 발행 버튼을 클릭했습니다.")
                        time.sleep(3)  # 발행 처리 시간 대기
                        return True
                    except Exception as click_error:
                        print(f"일반 클릭도 실패: {click_error}")
                        return False
            else:
                print("최종 발행 버튼을 찾을 수 없습니다.")
                return False
                
        except Exception as e:
            print(f"최종 발행 버튼 클릭 중 오류: {e}")
            return False
    
    def write_single_post(self, title, content, images=None, tables=None, analysis_month=None, tags=None):
        """단일 블로그 포스트 작성"""
        try:
            print(f"\n=== 블로그 포스트 작성 시작: {title} ===")
            if analysis_month:
                print(f"분석월: {analysis_month}")
            
            # 블로그 글쓰기 페이지로 이동
            if not self.navigate_to_blog_write():
                return False
            
            # iframe으로 전환
            if not self.switch_to_blog_frame():
                return False
            
            # 팝업 및 도움말 패널 닫기
            self.close_popups_and_help()
            
            # 제목 입력
            if not self.enter_blog_title(title):
                return False
            
            # 내용과 표를 구조화된 방식으로 처리
            if not self.write_content_with_structured_tables(content, tables):
                return False
            
            # 이미지 추가 (있는 경우) - "차트유형: 주봉" 다음 줄에 삽입
            if images:
                print(f"\n이미지 {len(images)}개 추가 중...")
                self.add_images_after_text(content, images, "차트유형: 주봉")
            
            # 발행 버튼 클릭 및 설정 (분석월, 태그 전달)
            if not self.click_save_button(analysis_month, tags):
                return False
            
            # 발행 완료 후 작성 페이지로 돌아가기
            if not self.return_to_write_page():
                print("⚠️ 작성 페이지로 돌아가지 못했습니다.")
            
            print(f"=== 블로그 포스트 작성 완료: {title} ===")
            return True
            
        except Exception as e:
            print(f"블로그 포스트 작성 중 오류: {e}")
            return False
    
    def write_content_with_tables_in_order(self, content, tables):
        """내용과 표를 올바른 순서로 작성합니다."""
        try:
            print("내용과 표를 순서대로 작성 중...")
            
            # HTML 표 태그를 제거한 순수 텍스트 내용
            content_without_tables = self.remove_table_html_from_content(content)
            
            # 먼저 전체 텍스트 내용 입력
            if not self.enter_blog_content(content_without_tables):
                return False
            
            # 표가 있는 경우 순서대로 추가
            if tables:
                print(f"\n표 {len(tables)}개를 순서대로 추가 중...")
                
                for i, table in enumerate(tables):
                    print(f"표 {i+1} 추가 중...")
                    
                    # 표 데이터 준비
                    rows = len(table['rows'])
                    cols = len(table['rows'][0]) if table['rows'] else 0
                    
                    # 표를 블로그에 추가
                    if not self.add_table_to_blog(table['rows'], rows, cols, i):
                        print(f"⚠️ 표 {i+1} 추가 실패")
                        continue
                    
                    # 표 간 대기 시간
                    time.sleep(2)
            
            return True
            
        except Exception as e:
            print(f"내용과 표 작성 중 오류: {e}")
            return False
    
    def write_content_with_structured_tables(self, content, tables):
        """구조화된 방식으로 내용과 표를 작성합니다."""
        try:
            print("구조화된 방식으로 내용과 표를 작성 중...")
            
            # HTML 표 태그를 제거한 순수 텍스트 내용
            content_without_tables = self.remove_table_html_from_content(content)
            
            # 먼저 전체 텍스트 내용 입력
            if not self.enter_blog_content(content_without_tables):
                return False
            
            # 표가 있는 경우 순서대로 삽입
            if tables:
                print(f"\n표 {len(tables)}개를 순서대로 삽입 중...")
                
                # 각 표를 순서대로 삽입
                for i, table in enumerate(tables):
                    print(f"표 {i+1} 삽입 중...")
                    
                    # 표 삽입 위치 결정
                    if i == 0:
                        # 첫 번째 표: "분석 개요" 다음에 삽입
                        target_text = "분석 개요"
                    elif i == 1:
                        # 두 번째 표: "거래대금 기준" 또는 "거래율 기준" 다음에 삽입 (둘 중 하나)
                        # 실제 존재하는 텍스트를 동적으로 찾음
                        target_text = self.find_available_text([
                            "거래대금 기준 상위 50개 종목 순위",
                            "거래율 기준 상위 50개 종목 순위"
                        ])
                    else:
                        # 나머지 표들: 마지막에 추가
                        target_text = None
                    
                    if target_text:
                        # 특정 텍스트 다음에 표 삽입
                        if not self.insert_table_after_text(target_text, table, i):
                            print(f"⚠️ 표 {i+1} 삽입 실패")
                    else:
                        # 마지막에 표 추가
                        if isinstance(table, dict) and 'rows' in table:
                            table_data = table['rows']
                        else:
                            table_data = table
                        
                        rows = len(table_data)
                        cols = len(table_data[0]) if table_data else 0
                        if not self.add_table_to_blog(table_data, rows, cols, i):
                            print(f"⚠️ 표 {i+1} 추가 실패")
            
            # 표가 없는 섹션들도 소제목으로 변경
            print("\n표가 없는 섹션들을 소제목으로 변경 중...")
            sections_to_convert = ["시장 분석 요약"]
            
            for section in sections_to_convert:
                print(f"'{section}' 섹션을 소제목으로 변경 시도...")
                self.convert_text_to_subtitle(section)
            
            return True
            
        except Exception as e:
            print(f"구조화된 내용과 표 작성 중 오류: {e}")
            return False
    
    def find_available_text(self, text_list):
        """주어진 텍스트 목록 중에서 실제로 존재하는 첫 번째 텍스트를 반환합니다."""
        try:
            for text in text_list:
                print(f"텍스트 존재 확인 중: '{text}'")
                
                # 여러 방법으로 텍스트 검색
                elements = []
                
                # 방법 1: P 태그 내부 span에서 이모지 포함 정확한 매치
                try:
                    emoji_p_elements = self.driver.find_elements(By.XPATH, f"//p[.//span[text()='📊 {text}']]")
                    if emoji_p_elements:
                        elements.extend(emoji_p_elements)
                        print(f"  ✅ 📊 이모지 정확한 매치 발견: '{text}'")
                except:
                    pass
                
                try:
                    emoji_p_elements2 = self.driver.find_elements(By.XPATH, f"//p[.//span[text()='📈 {text}']]")
                    if emoji_p_elements2:
                        elements.extend(emoji_p_elements2)
                        print(f"  ✅ 📈 이모지 정확한 매치 발견: '{text}'")
                except:
                    pass
                
                # 방법 2: P 태그 내부에서 텍스트 포함 검색
                try:
                    contains_p_elements = self.driver.find_elements(By.XPATH, f"//p[contains(., '{text}')]")
                    if contains_p_elements:
                        elements.extend(contains_p_elements)
                        print(f"  ✅ 텍스트 포함 매치 발견: '{text}'")
                except:
                    pass
                
                # 방법 3: P 태그 내부 span에서 정확한 텍스트 매치
                try:
                    exact_p_elements = self.driver.find_elements(By.XPATH, f"//p[.//span[text()='{text}']]")
                    if exact_p_elements:
                        elements.extend(exact_p_elements)
                        print(f"  ✅ 정확한 텍스트 매치 발견: '{text}'")
                except:
                    pass
                
                if elements:
                    print(f"✅ 사용 가능한 텍스트 발견: '{text}'")
                    return text
                else:
                    print(f"❌ 텍스트를 찾을 수 없음: '{text}'")
            
            print("❌ 모든 텍스트를 찾을 수 없음")
            return text_list[0]  # 기본값으로 첫 번째 텍스트 반환
            
        except Exception as e:
            print(f"텍스트 검색 중 오류: {e}")
            return text_list[0]  # 기본값으로 첫 번째 텍스트 반환
    
    def insert_table_after_text(self, target_text, table, table_index=0):
        """특정 텍스트 다음에 표를 삽입합니다."""
        try:
            print(f"'{target_text}' 다음에 표 삽입 중...")
            
            # 내용 입력 필드 찾기
            content_field = self.driver.find_element(By.CSS_SELECTOR, ".se-section-text")
            
            # 대상 텍스트를 찾아 클릭 (분할된 텍스트 처리)
            try:
                # 여러 방법으로 텍스트 검색
                elements = []
                
                print(f"  텍스트 검색 시도: '{target_text}'")
                
                # 방법 1: P 태그 내부 span에서 이모지 포함 정확한 매치 (가장 우선)
                try:
                    emoji_p_elements = self.driver.find_elements(By.XPATH, f"//p[.//span[text()='📊 {target_text}']]")
                    if emoji_p_elements:
                        elements.extend(emoji_p_elements)
                        print(f"  ✅ 📊 이모지 정확한 매치 발견: '{target_text}'")
                except:
                    pass
                
                try:
                    emoji_p_elements2 = self.driver.find_elements(By.XPATH, f"//p[.//span[text()='📈 {target_text}']]")
                    if emoji_p_elements2:
                        elements.extend(emoji_p_elements2)
                        print(f"  ✅ 📈 이모지 정확한 매치 발견: '{target_text}'")
                except:
                    pass
                
                # 방법 1-1: 이모지 포함 텍스트에서 부분 매치 (거래율/거래대금용)
                try:
                    emoji_contains_p_elements = self.driver.find_elements(By.XPATH, f"//p[contains(., '📈 {target_text}')]")
                    if emoji_contains_p_elements:
                        elements.extend(emoji_contains_p_elements)
                        print(f"  ✅ 📈 이모지 부분 매치 발견: '{target_text}'")
                except:
                    pass
                
                try:
                    emoji_contains_p_elements2 = self.driver.find_elements(By.XPATH, f"//p[contains(., '📊 {target_text}')]")
                    if emoji_contains_p_elements2:
                        elements.extend(emoji_contains_p_elements2)
                        print(f"  ✅ 📊 이모지 부분 매치 발견: '{target_text}'")
                except:
                    pass
                
                # 방법 2: P 태그 내부 span에서 섹션 제목 검색 (## 포함)
                try:
                    section_p_elements = self.driver.find_elements(By.XPATH, f"//p[.//span[contains(text(), '## {target_text}')]]")
                    elements.extend(section_p_elements)
                except:
                    pass
                
                # 방법 3: P 태그 내부 span에서 정확한 텍스트 매치
                try:
                    exact_p_elements = self.driver.find_elements(By.XPATH, f"//p[.//span[text()='{target_text}']]")
                    elements.extend(exact_p_elements)
                except:
                    pass
                
                # 방법 4: P 태그 내부에서 텍스트 포함 검색 (더 포괄적)
                try:
                    contains_p_elements = self.driver.find_elements(By.XPATH, f"//p[contains(., '{target_text}')]")
                    elements.extend(contains_p_elements)
                except:
                    pass
                
                # 방법 5: P 태그 내부 span에서 이모지 포함 검색
                try:
                    emoji_contains_p_elements = self.driver.find_elements(By.XPATH, f"//p[contains(., '📊 {target_text}')]")
                    elements.extend(emoji_contains_p_elements)
                except:
                    pass
                
                try:
                    emoji_contains_p_elements2 = self.driver.find_elements(By.XPATH, f"//p[contains(., '📈 {target_text}')]")
                    elements.extend(emoji_contains_p_elements2)
                except:
                    pass
                
                
                if elements:
                    # P 태그 기반 우선순위 (더 안정적)
                    target_element = None
                    
                    # 1순위: P 태그 내부 span에서 이모지 포함 정확한 매치
                    for elem in elements:
                        # P 태그 내부의 span 텍스트 확인
                        spans = elem.find_elements(By.TAG_NAME, "span")
                        for span in spans:
                            span_text = span.text.strip()
                            if span_text == f"📊 {target_text}" or span_text == f"📈 {target_text}":
                                target_element = elem
                                break
                        if target_element:
                            break
                    
                    # 2순위: P 태그 내부 span에서 섹션 제목 정확한 매치
                    if not target_element:
                        for elem in elements:
                            spans = elem.find_elements(By.TAG_NAME, "span")
                            for span in spans:
                                span_text = span.text.strip()
                                if span_text == f"## {target_text}":
                                    target_element = elem
                                    break
                            if target_element:
                                break
                    
                    # 3순위: P 태그 내부 span에서 정확한 텍스트 매치
                    if not target_element:
                        for elem in elements:
                            spans = elem.find_elements(By.TAG_NAME, "span")
                            for span in spans:
                                span_text = span.text.strip()
                                if span_text == target_text:
                                    target_element = elem
                                    break
                            if target_element:
                                break
                    
                    # 4순위: P 태그 내부에서 텍스트 포함 매치
                    if not target_element:
                        for elem in elements:
                            if target_text in elem.text:
                                target_element = elem
                                break
                    
                    # 5순위: 마지막 요소 사용
                    if not target_element:
                        target_element = elements[-1]
                    
                    # 요소가 보이도록 스크롤
                    self.driver.execute_script("arguments[0].scrollIntoView(true);", target_element)
                    time.sleep(0.5)
                    
                    # 요소 클릭
                    target_element.click()
                    time.sleep(0.5)
                    
                    # Enter 키를 눌러 다음 줄로 이동
                    ActionChains(self.driver).send_keys(Keys.ENTER).perform()
                    time.sleep(0.5)
                    
                    print(f"'{target_text}' 다음 줄에 커서 위치 설정 완료")
                else:
                    print(f"'{target_text}' 텍스트를 찾을 수 없어 기본 위치에 표 추가")
                    return self.add_table_to_blog(table['rows'], len(table['rows']), len(table['rows'][0]) if table['rows'] else 0, table_index)
                    
            except Exception as e:
                print(f"커서 위치 설정 중 오류: {e}")
                print("기본 위치에 표 추가")
                return self.add_table_to_blog(table['rows'], len(table['rows']), len(table['rows'][0]) if table['rows'] else 0, table_index)
            
            # 표 추가 (올바른 인덱스 사용)
            if isinstance(table, dict) and 'rows' in table:
                table_data = table['rows']
            else:
                table_data = table
            
            rows = len(table_data)
            cols = len(table_data[0]) if table_data else 0
            success = self.add_table_to_blog(table_data, rows, cols, table_index)
            
            if success:
                print(f"'{target_text}' 다음에 표 삽입 완료")
                
                # 소제목으로 변경
                if target_text in ["분석 개요", "거래대금 기준 상위 50개 종목 순위", "거래율 기준 상위 50개 종목 순위","시장 분석 요약"]:
                    self.convert_text_to_subtitle(target_text)
            else:
                print(f"'{target_text}' 다음에 표 삽입 실패")
            
            return success
            
        except Exception as e:
            print(f"'{target_text}' 다음 표 삽입 중 오류: {e}")
            return False
    
    def remove_table_html_from_content(self, content):
        """내용에서 HTML 표 태그를 제거합니다."""
        import re
        # HTML 표 태그 제거
        content = re.sub(r'<table[^>]*>.*?</table>', '', content, flags=re.DOTALL)
        # 표 제목도 제거
        content = re.sub(r'### 📊 표 \d+\n\n', '', content)
        return content
    
    def return_to_write_page(self):
        """발행 완료 후 작성 페이지로 돌아가기"""
        try:
            print("작성 페이지로 돌아가는 중...")
            
            # 현재 URL 확인
            current_url = self.driver.current_url
            print(f"현재 URL: {current_url}")
            
            # 이미 작성 페이지에 있는 경우
            if "Redirect=Write" in current_url:
                print("이미 작성 페이지에 있습니다.")
                return True
            
            # 발행 완료 후 리다이렉트된 경우, 다시 작성 페이지로 이동
            if "blog.naver.com" in current_url and "Redirect=Write" not in current_url:
                print("발행 완료 후 리다이렉트되었습니다. 작성 페이지로 다시 이동합니다.")
                return self.navigate_to_blog_write()
            
            # 다른 페이지에 있는 경우
            print("작성 페이지로 이동합니다.")
            return self.navigate_to_blog_write()
            
        except Exception as e:
            print(f"작성 페이지로 돌아가기 중 오류: {e}")
            return False
    
    def write_multiple_posts(self, posts_data):
        """대량 블로그 포스트 작성"""
        print(f"\n=== 대량 블로그 포스트 작성 시작 (총 {len(posts_data)}개) ===")
        
        success_count = 0
        fail_count = 0
        
        for i, post in enumerate(posts_data, 1):
            print(f"\n[{i}/{len(posts_data)}] 포스트 작성 중...")
            
            try:
                # 각 포스트 사이에 랜덤 대기 시간 (봇 탐지 방지)
                if i > 1:
                    wait_time = random.uniform(2, 5)
                    print(f"다음 포스트 작성까지 {wait_time:.1f}초 대기...")
                    time.sleep(wait_time)
                
                # 이미지 정보 추출
                images = post.get('images', [])
                
                # 표 정보 추출
                tables = post.get('tables', [])
                
                # 태그 정보 추출
                tags = post.get('tags', '')
                
                # 포스트 작성
                success = self.write_single_post(post['title'], post['content'], images, tables, None, tags)
                
                if success:
                    success_count += 1
                    print(f"✅ 포스트 '{post['title']}' 작성 성공")
                else:
                    fail_count += 1
                    print(f"❌ 포스트 '{post['title']}' 작성 실패")
                
            except Exception as e:
                fail_count += 1
                print(f"❌ 포스트 '{post['title']}' 작성 중 오류: {e}")
        
        print(f"\n=== 대량 블로그 포스트 작성 완료 ===")
        print(f"성공: {success_count}개, 실패: {fail_count}개")
        return success_count, fail_count
    
    def analyze_and_write_docs(self):
        """docs 문서를 분석하고 블로그에 작성"""
        if not self.docs_analyzer:
            print("❌ docs 분석기가 사용할 수 없습니다.")
            return False
        
        print("📄 Docs 문서 분석 및 블로그 작성을 시작합니다...")
        
        # docs 문서 분석
        posts = self.docs_analyzer.analyze_docs()
        
        if not posts:
            print("❌ 분석할 docs 문서가 없습니다.")
            return False
        
        # 분석 결과 저장
        self.docs_analyzer.save_analysis_result()
        
        # 블로그에 작성
        success_count, fail_count = self.write_multiple_posts(posts)
        
        print(f"\n🎉 Docs 문서 블로그 작성 완료!")
        print(f"성공: {success_count}개, 실패: {fail_count}개")
        
        return success_count > 0
    
    def process_docs_zip_and_write(self):
        """docs 폴더의 zip 파일을 처리하고 블로그에 작성"""
        if not self.docs_zip_processor:
            print("❌ docs zip 처리기가 사용할 수 없습니다.")
            return False
        
        print("📦 Docs zip 파일 처리 및 블로그 작성을 시작합니다...")
        
        # zip 파일 처리
        blog_post = self.docs_zip_processor.process_zip_file()
        
        if not blog_post:
            print("❌ zip 파일 처리에 실패했습니다.")
            return False
        
        # ZIP 파일명에서 분석월 추출
        analysis_month = None
        try:
            from zip_analyzer import ZipAnalyzer
            zip_analyzer = ZipAnalyzer()
            
            # ZIP 파일명 추출 (docs_zip_processor에서 처리된 파일명)
            zip_filename = blog_post.get('zip_filename', '')
            if zip_filename:
                print(f"ZIP 파일명 분석 중: {zip_filename}")
                zip_result = zip_analyzer.parse_zip_filename(zip_filename)
                if zip_result:
                    analysis_month = zip_result['analysis_month']
                    print(f"✅ 분석월 추출 성공: {analysis_month}")
                else:
                    print("⚠️ ZIP 파일명 분석 실패")
            else:
                print("⚠️ ZIP 파일명을 찾을 수 없습니다.")
        except Exception as e:
            print(f"⚠️ 분석월 추출 중 오류: {e}")
        
        try:
            # 블로그 글쓰기 페이지로 이동
            if not self.navigate_to_blog_write():
                return False
            
            # iframe으로 전환
            if not self.switch_to_blog_frame():
                return False
            
            # 팝업 및 도움말 패널 닫기
            self.close_popups_and_help()
            
            # 제목 입력
            if not self.enter_blog_title(blog_post['title']):
                return False
            
            # 내용과 표를 구조화된 방식으로 처리
            if not self.write_content_with_structured_tables(blog_post['content'], blog_post['tables']):
                return False
            
            # 첨부파일 추가 (total_analysis docx 파일)
            if blog_post.get('attachment_file'):
                # 파일명 인코딩 문제 해결
                try:
                    # UTF-8로 디코딩 시도
                    filename = os.path.basename(blog_post['attachment_file'])
                    decoded_filename = filename.encode('cp949').decode('utf-8')
                    print(f"\n📎 첨부파일 추가 중: {decoded_filename}")
                except (UnicodeDecodeError, UnicodeEncodeError):
                    # 인코딩 실패 시 원본 파일명 사용
                    print(f"\n📎 첨부파일 추가 중: {os.path.basename(blog_post['attachment_file'])}")
                
                if not self.add_file_to_blog(blog_post['attachment_file']):
                    print("⚠️ 첨부파일 추가 실패")
                else:
                    print("✅ 첨부파일 추가 완료")
            
            # 태그 정보 추출
            tags = blog_post.get('tags', '')
            
            # 발행 버튼 클릭 및 설정 (분석월, 태그 전달)
            if not self.click_save_button(analysis_month, tags):
                return False
            
            # 발행 완료 후 작성 페이지로 돌아가기
            if not self.return_to_write_page():
                print("⚠️ 작성 페이지로 돌아가지 못했습니다.")
            
            print(f"=== 블로그 포스트 작성 완료: {blog_post['title']} ===")
            if analysis_month:
                print(f"✅ 카테고리 자동 선택 완료: {analysis_month}")
            
            # 임시 파일 정리
            self.docs_zip_processor.cleanup_extracted_files()
            
            return True
            
        except Exception as e:
            print(f"❌ 블로그 작성 중 오류: {e}")
            return False
    
    def process_multiple_zips(self):
        """여러 ZIP 파일을 각각 독립적으로 처리"""
        if not self.docs_zip_processor:
            print("❌ docs zip 처리기가 사용할 수 없습니다.")
            return False
        
        print("📦 Docs 폴더의 여러 ZIP 파일 다중 처리를 시작합니다...")
        
        # 미처리 ZIP 파일들 가져오기
        unprocessed_zips = self.get_unprocessed_zips()
        
        if not unprocessed_zips:
            print("✅ 처리할 ZIP 파일이 없습니다.")
            return True
        
        print(f"🚀 총 {len(unprocessed_zips)}개의 미처리 ZIP 파일을 처리합니다.")
        
        success_count = 0
        fail_count = 0
        
        for i, zip_path in enumerate(unprocessed_zips, 1):
            zip_filename = os.path.basename(zip_path)
            print(f"\n{'='*60}")
            print(f"📝 [{i}/{len(unprocessed_zips)}] 처리 중: {zip_filename}")
            print(f"{'='*60}")
            
            try:
                # 새로운 브라우저 세션 시작
                print("🌐 새로운 브라우저 세션 시작...")
                
                # 봇 상태 초기화
                self.reset_bot_state()
                time.sleep(3)  # 완전 종료 대기
                
                # 새로운 드라이버 시작
                self.driver = self.create_driver()
                time.sleep(3)  # 드라이버 초기화 대기
                
                # 로그인
                if not self.run_login():
                    print(f"❌ [{i}/{len(unprocessed_zips)}] 로그인 실패")
                    fail_count += 1
                    # 로그인 실패 시 드라이버 종료
                    try:
                        self.driver.quit()
                    except:
                        pass
                    continue
                
                # ZIP 파일 처리 (기존 로직 사용)
                print(f"📦 ZIP 파일 처리 중: {zip_filename}")
                
                # docs_zip_processor의 extracted_folder를 현재 ZIP 파일로 설정
                self.docs_zip_processor.extracted_folder = "docs/extracted"
                
                # 단일 ZIP 파일 처리
                blog_post = self.docs_zip_processor.process_single_zip_file(zip_path)
                
                if not blog_post:
                    print(f"❌ [{i}/{len(unprocessed_zips)}] ZIP 파일 처리 실패")
                    fail_count += 1
                    # 처리 실패 시 드라이버 종료
                    try:
                        self.driver.quit()
                    except:
                        pass
                    continue
                
                print(f"✅ ZIP 파일 처리 완료: {blog_post['title']}")
                
                # ZIP 파일명에서 분석월 추출
                analysis_month = None
                try:
                    from zip_analyzer import ZipAnalyzer
                    zip_analyzer = ZipAnalyzer()
                    zip_result = zip_analyzer.parse_zip_filename(zip_filename)
                    if zip_result:
                        analysis_month = zip_result['analysis_month']
                        print(f"✅ 분석월 추출 성공: {analysis_month}")
                except Exception as e:
                    print(f"⚠️ 분석월 추출 중 오류: {e}")
                
                # 블로그 글쓰기 페이지로 이동
                if not self.navigate_to_blog_write():
                    print(f"❌ [{i}/{len(unprocessed_zips)}] 블로그 글쓰기 페이지 이동 실패")
                    fail_count += 1
                    # 실패 시 드라이버 종료
                    try:
                        self.driver.quit()
                    except:
                        pass
                    continue
                
                # iframe으로 전환
                if not self.switch_to_blog_frame():
                    print(f"❌ [{i}/{len(unprocessed_zips)}] iframe 전환 실패")
                    fail_count += 1
                    # 실패 시 드라이버 종료
                    try:
                        self.driver.quit()
                    except:
                        pass
                    continue
                
                # 팝업 및 도움말 패널 닫기
                self.close_popups_and_help()
                
                # 제목 입력
                if not self.enter_blog_title(blog_post['title']):
                    print(f"❌ [{i}/{len(unprocessed_zips)}] 제목 입력 실패")
                    fail_count += 1
                    # 실패 시 드라이버 종료
                    try:
                        self.driver.quit()
                    except:
                        pass
                    continue
                
                # 내용과 표를 구조화된 방식으로 처리
                if not self.write_content_with_structured_tables(blog_post['content'], blog_post['tables']):
                    print(f"❌ [{i}/{len(unprocessed_zips)}] 내용 입력 실패")
                    fail_count += 1
                    # 실패 시 드라이버 종료
                    try:
                        self.driver.quit()
                    except:
                        pass
                    continue
                
                # 첨부파일 추가 (total_analysis docx 파일)
                if blog_post.get('attachment_file'):
                    # 파일명 인코딩 문제 해결
                    try:
                        # UTF-8로 디코딩 시도
                        filename = os.path.basename(blog_post['attachment_file'])
                        decoded_filename = filename.encode('cp949').decode('utf-8')
                        print(f"\n📎 첨부파일 추가 중: {decoded_filename}")
                    except (UnicodeDecodeError, UnicodeEncodeError):
                        # 인코딩 실패 시 원본 파일명 사용
                        print(f"\n📎 첨부파일 추가 중: {os.path.basename(blog_post['attachment_file'])}")
                    
                    if not self.add_file_to_blog(blog_post['attachment_file']):
                        print("⚠️ 첨부파일 추가 실패")
                    else:
                        print("✅ 첨부파일 추가 완료")
                
                # 태그 정보 추출
                tags = blog_post.get('tags', '')
                
                # 발행 버튼 클릭 및 설정 (분석월, 태그 전달)
                if not self.click_save_button(analysis_month, tags):
                    print(f"❌ [{i}/{len(unprocessed_zips)}] 발행 실패")
                    fail_count += 1
                    # 실패 시 드라이버 종료
                    try:
                        self.driver.quit()
                    except:
                        pass
                    continue
                
                # 발행 완료 후 작성 페이지로 돌아가기
                if not self.return_to_write_page():
                    print("⚠️ 작성 페이지로 돌아가지 못했습니다.")
                
                # 처리 완료 표시
                self.mark_zip_as_processed(zip_filename)
                
                print(f"✅ [{i}/{len(unprocessed_zips)}] 블로그 포스트 작성 완료: {blog_post['title']}")
                if analysis_month:
                    print(f"✅ 카테고리 자동 선택 완료: {analysis_month}")
                
                success_count += 1
                
                # 임시 파일 정리
                self.docs_zip_processor.cleanup_extracted_files()
                
                # 현재 세션 완료 후 드라이버 종료
                try:
                    self.driver.quit()
                    print("🔒 브라우저 세션 종료")
                except:
                    pass
                
                # 다음 파일 처리 전 대기 (봇 탐지 방지)
                if i < len(unprocessed_zips):
                    import random
                    wait_time = random.uniform(5, 10)  # 대기 시간 증가
                    print(f"⏳ 다음 파일 처리까지 {wait_time:.1f}초 대기...")
                    time.sleep(wait_time)
                
            except Exception as e:
                print(f"❌ [{i}/{len(unprocessed_zips)}] 처리 중 오류: {e}")
                fail_count += 1
                # 오류 발생 시 드라이버 종료
                try:
                    if hasattr(self, 'driver') and self.driver:
                        self.driver.quit()
                except:
                    pass
                continue
        
        print(f"\n🎉 다중 처리 완료!")
        print(f"성공: {success_count}개, 실패: {fail_count}개")
        
        # 모든 처리가 완료되면 processed_zips.json 파일 삭제
        if success_count > 0:
            try:
                if os.path.exists("processed_zips.json"):
                    os.remove("processed_zips.json")
                    print("🗑️ processed_zips.json 파일이 삭제되었습니다. (다음 실행 시 모든 파일을 다시 처리합니다)")
            except Exception as e:
                print(f"⚠️ processed_zips.json 파일 삭제 중 오류: {e}")
        
        return success_count > 0
    
    def reset_processed_status(self):
        """처리 상태를 초기화합니다."""
        try:
            # processed_zips.json 파일이 존재하면 삭제
            if os.path.exists("processed_zips.json"):
                os.remove("processed_zips.json")
                print("🗑️ processed_zips.json 파일이 삭제되었습니다.")
            
            # 새로운 상태로 초기화
            status = {"processed_files": [], "last_processed": None, "total_processed": 0}
            self.save_processed_status(status)
            print("✅ 처리 상태가 완전히 초기화되었습니다.")
        except Exception as e:
            print(f"❌ 처리 상태 초기화 실패: {e}")
    
    def load_and_write_from_json(self, json_file="analysis_result.json"):
        """JSON 파일에서 포스트를 로드하고 블로그에 작성"""
        try:
            with open(json_file, 'r', encoding='utf-8') as f:
                posts = json.load(f)
            
            print(f"📄 {json_file}에서 {len(posts)}개의 포스트를 로드했습니다.")
            
            # 블로그에 작성
            success_count, fail_count = self.write_multiple_posts(posts)
            
            print(f"\n🎉 JSON 파일 블로그 작성 완료!")
            print(f"성공: {success_count}개, 실패: {fail_count}개")
            
            return success_count > 0
            
        except Exception as e:
            print(f"❌ JSON 파일 로드 실패: {e}")
            return False
    
    def generate_sample_posts(self, count=5):
        """샘플 블로그 포스트 데이터 생성"""
        sample_titles = [
            "오늘의 일상 이야기",
            "맛있는 음식 추천",
            "여행 후기와 추억",
            "책 읽는 즐거움",
            "운동하는 방법",
            "요리 레시피 공유",
            "영화 감상평",
            "음악 추천",
            "건강 관리 팁",
            "취미 생활 이야기"
        ]
        
        sample_contents = [
            "오늘은 정말 좋은 하루였습니다. 아침에 일어나서 커피를 마시고, 산책을 다녀왔어요. 날씨가 너무 좋아서 기분이 상쾌했습니다.",
            "이번에 새로 발견한 맛집을 소개해드릴게요. 정말 맛있어서 여러분도 꼭 가보시길 추천합니다.",
            "지난 주에 다녀온 여행지에서의 추억을 정리해봤습니다. 정말 잊을 수 없는 시간이었어요.",
            "최근에 읽은 책이 너무 좋아서 여러분과 공유하고 싶습니다. 꼭 읽어보시길 바랍니다.",
            "건강을 위해 시작한 운동 루틴을 공유해드릴게요. 함께 건강해져요!"
        ]
        
        posts = []
        for i in range(count):
            title = f"{sample_titles[i % len(sample_titles)]} #{i+1}"
            content = f"{sample_contents[i % len(sample_contents)]}\n\n이 글은 자동으로 작성된 테스트 포스트입니다. 작성 시간: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
            posts.append({
                'title': title,
                'content': content
            })
        
        return posts
    
    def add_image_to_blog(self, image_path):
        """블로그에 이미지를 추가합니다."""
        try:
            print(f"이미지 추가 중: {image_path}")
            
            # 이미지 버튼 찾기
            image_button = self.driver.find_element(By.CSS_SELECTOR, "button[data-name='image']")
            print("이미지 버튼을 찾았습니다.")
            
            # 이미지 버튼 클릭
            image_button.click()
            time.sleep(1)
            
            # 파일 입력 필드 찾기
            file_input = self.driver.find_element(By.CSS_SELECTOR, "input[type='file']")
            print("파일 입력 필드를 찾았습니다.")
            
            # 이미지 파일 경로를 절대 경로로 변환
            import os
            abs_image_path = os.path.abspath(image_path)
            
            # 파일 경로 입력
            file_input.send_keys(abs_image_path)
            print(f"이미지 파일 경로 입력: {abs_image_path}")
            
            # 이미지 업로드 대기
            time.sleep(3)
            
            print("이미지 추가 완료")
            return True
            
        except Exception as e:
            print(f"이미지 추가 중 오류: {e}")
            return False
    
    def add_file_to_blog(self, file_path):
        """블로그에 파일을 첨부합니다."""
        try:
            # 파일명 인코딩 문제 해결
            try:
                # UTF-8로 디코딩 시도
                filename = os.path.basename(file_path)
                decoded_filename = filename.encode('cp949').decode('utf-8')
                print(f"파일 첨부 중: {os.path.dirname(file_path)}\\{decoded_filename}")
            except (UnicodeDecodeError, UnicodeEncodeError):
                # 인코딩 실패 시 원본 파일명 사용
                print(f"파일 첨부 중: {file_path}")
            
            # 본문의 가장 마지막 위치 선택
            if not self.select_last_paragraph():
                print("⚠️ 마지막 위치 선택 실패, 기본 위치에서 파일 첨부")
            
            # 파일 버튼 찾기
            file_button = self.driver.find_element(By.CSS_SELECTOR, "button[data-name='file']")
            print("파일 버튼을 찾았습니다.")
            
            # 파일 버튼 클릭
            file_button.click()
            time.sleep(2)  # 팝업 레이어가 나타날 때까지 대기
            
            # 파일 업로드 팝업 레이어 확인
            try:
                popup_layer = self.driver.find_element(By.CSS_SELECTOR, ".se-popup-container.__se-pop-layer")
                print("파일 업로드 팝업 레이어가 나타났습니다.")
            except:
                print("❌ 파일 업로드 팝업 레이어를 찾을 수 없습니다.")
                return False
            
            # "내 컴퓨터" 버튼 클릭
            try:
                local_computer_button = self.driver.find_element(By.CSS_SELECTOR, "button.se-popup-file-source-button-local")
                print("'내 컴퓨터' 버튼을 찾았습니다.")
                
                # "내 컴퓨터" 버튼 클릭
                local_computer_button.click()
                print("'내 컴퓨터' 버튼을 클릭했습니다.")
                time.sleep(2)  # 윈도우 파일 업로드 창이 나타날 때까지 대기
                
            except Exception as e:
                print(f"❌ '내 컴퓨터' 버튼 클릭 실패: {e}")
                return False
            
            # 파일 입력 필드 찾기 (윈도우 파일 업로드 창에서)
            file_input = None
            selectors = [
                "input[type='file']",
                "input[accept*='.docx']",
                "input[accept*='.doc']",
                "input[accept*='application']",
                "input[accept*='*']",
                "input[type='file'][style*='display: none']",
                "input[type='file'][style*='visibility: hidden']"
            ]
            
            # 여러 번 시도
            for attempt in range(5):
                print(f"파일 입력 필드 검색 시도 {attempt + 1}/5...")
                
                for selector in selectors:
                    try:
                        file_input = self.driver.find_element(By.CSS_SELECTOR, selector)
                        print(f"파일 입력 필드를 찾았습니다: {selector}")
                        break
                    except:
                        continue
                
                if file_input:
                    break
                
                time.sleep(1)  # 1초 대기 후 재시도
            
            if not file_input:
                print("❌ 파일 입력 필드를 찾을 수 없습니다.")
                print("사용 가능한 모든 input 요소 확인 중...")
                
                # 모든 input 요소 확인
                all_inputs = self.driver.find_elements(By.TAG_NAME, "input")
                print(f"발견된 input 요소 수: {len(all_inputs)}")
                
                for i, inp in enumerate(all_inputs):
                    try:
                        input_type = inp.get_attribute("type")
                        input_accept = inp.get_attribute("accept")
                        input_style = inp.get_attribute("style")
                        print(f"  Input {i+1}: type='{input_type}', accept='{input_accept}', style='{input_style}'")
                    except:
                        pass
                
                return False
            
            # 파일 경로를 절대 경로로 변환
            abs_file_path = os.path.abspath(file_path)
            
            if not os.path.exists(abs_file_path):
                print(f"❌ 파일이 존재하지 않습니다: {abs_file_path}")
                return False
            
            # 파일 경로 입력
            file_input.send_keys(abs_file_path)
            print(f"파일 경로 입력: {abs_file_path}")
            
            # 파일 업로드 대기
            time.sleep(5)  # 파일 업로드 시간 대기
            
            print("파일 첨부 완료")
            return True
            
        except Exception as e:
            print(f"파일 첨부 중 오류: {e}")
            return False
    
    def select_last_empty_paragraph(self):
        """마지막 빈 줄의 P태그를 선택합니다."""
        try:
            print("마지막 빈 줄의 P태그 선택 중...")
            
            # 모든 P태그 찾기
            paragraphs = self.driver.find_elements(By.CSS_SELECTOR, "p.se-text-paragraph")
            
            if not paragraphs:
                print("❌ P태그를 찾을 수 없습니다.")
                return False
            
            # 마지막 P태그 찾기 (빈 줄)
            last_paragraph = None
            for p in reversed(paragraphs):
                try:
                    # P태그 내부의 span 확인
                    spans = p.find_elements(By.CSS_SELECTOR, "span.__se-node")
                    if spans:
                        span_text = spans[0].text.strip()
                        # 빈 텍스트이거나 공백만 있는 경우
                        if not span_text or span_text == "":
                            last_paragraph = p
                            print(f"빈 P태그 발견: {p.get_attribute('id')}")
                            break
                except:
                    continue
            
            if not last_paragraph:
                print("❌ 빈 P태그를 찾을 수 없습니다.")
                return False
            
            # P태그 클릭하여 선택
            last_paragraph.click()
            time.sleep(0.5)
            
            print("마지막 빈 줄 P태그 선택 완료")
            return True
            
        except Exception as e:
            print(f"마지막 빈 줄 P태그 선택 중 오류: {e}")
            return False
    
    def select_last_paragraph(self):
        """본문의 가장 마지막 P태그를 선택합니다. (빈 P태그가 아닌 실제 마지막 P태그)"""
        try:
            print("본문의 가장 마지막 위치 선택 중...")
            
            # 모든 P태그 찾기
            paragraphs = self.driver.find_elements(By.CSS_SELECTOR, "p.se-text-paragraph")
            
            if not paragraphs:
                print("❌ P태그를 찾을 수 없습니다.")
                return False
            
            # 가장 마지막 P태그 선택 (빈 P태그가 아닌 실제 마지막 P태그)
            last_paragraph = paragraphs[-1]  # 가장 마지막 P태그
            
            try:
                # 마지막 P태그의 텍스트 확인
                spans = last_paragraph.find_elements(By.CSS_SELECTOR, "span.__se-node")
                if spans:
                    span_text = spans[0].text.strip()
                    print(f"마지막 P태그 텍스트: '{span_text}'")
                
                print(f"마지막 P태그 발견: {last_paragraph.get_attribute('id')}")
            except:
                print("마지막 P태그 정보 확인 실패, 계속 진행")
            
            # P태그 클릭하여 선택 (클릭 가로채기 방지)
            try:
                # JavaScript를 사용하여 클릭 가로채기 방지
                self.driver.execute_script("arguments[0].scrollIntoView(true);", last_paragraph)
                time.sleep(0.5)
                
                # ActionChains를 사용하여 더 안전한 클릭
                ActionChains(self.driver).move_to_element(last_paragraph).click().perform()
                time.sleep(0.5)
                print("마지막 P태그 클릭 성공")
            except Exception as e:
                print(f"P태그 클릭 실패: {e}, JavaScript 클릭 시도")
                try:
                    # JavaScript로 클릭 시도
                    self.driver.execute_script("arguments[0].click();", last_paragraph)
                    time.sleep(0.5)
                    print("JavaScript 클릭 성공")
                except Exception as e2:
                    print(f"JavaScript 클릭도 실패: {e2}")
                    return False
            
            # 마지막 P태그의 끝으로 커서 이동
            try:
                # 마지막 P태그 내부의 텍스트 끝으로 커서 이동
                spans = last_paragraph.find_elements(By.CSS_SELECTOR, "span.__se-node")
                if spans:
                    # 마지막 span의 끝으로 커서 이동
                    last_span = spans[-1]
                    ActionChains(self.driver).move_to_element(last_span).click().perform()
                    time.sleep(0.3)
                    
                    # 텍스트 끝으로 커서 이동
                    ActionChains(self.driver).key_down(Keys.END).perform()
                    time.sleep(0.3)
                    
                    # 새로운 줄 추가 (첨부파일을 위한 공간 확보)
                    ActionChains(self.driver).key_down(Keys.ENTER).perform()
                    time.sleep(0.3)
                    
                    print("마지막 P태그 끝에 커서 위치 설정 완료")
                else:
                    print("span을 찾을 수 없어 기본 위치 사용")
            except Exception as e:
                print(f"커서 위치 설정 실패: {e}, 기본 위치 사용")
            
            print("본문의 가장 마지막 위치 선택 완료")
            return True
            
        except Exception as e:
            print(f"마지막 위치 선택 중 오류: {e}")
            return False
    
    def add_images_to_blog(self, images):
        """여러 이미지를 블로그에 추가합니다."""
        if not images:
            return True
        
        print(f"총 {len(images)}개의 이미지를 추가합니다.")
        
        success_count = 0
        for i, image in enumerate(images, 1):
            print(f"\n[{i}/{len(images)}] 이미지 추가 중...")
            
            try:
                success = self.add_image_to_blog(image['path'])
                if success:
                    success_count += 1
                    print(f"✅ 이미지 '{image['name']}' 추가 성공")
                else:
                    print(f"❌ 이미지 '{image['name']}' 추가 실패")
                
                # 이미지 간 대기
                time.sleep(2)
                
            except Exception as e:
                print(f"❌ 이미지 '{image['name']}' 추가 중 오류: {e}")
        
        print(f"\n이미지 추가 완료: 성공 {success_count}개, 실패 {len(images) - success_count}개")
        return success_count > 0
    
    def add_images_after_section(self, content, images, target_section):
        """특정 섹션 다음에 이미지를 삽입합니다."""
        if not images:
            return True
        
        try:
            print(f"'{target_section}' 섹션 다음에 이미지 삽입 중...")
            
            # 내용에서 대상 섹션 찾기
            lines = content.split('\n')
            target_line_index = -1
            
            for i, line in enumerate(lines):
                if target_section in line:
                    target_line_index = i
                    break
            
            if target_line_index == -1:
                print(f"⚠️ '{target_section}' 섹션을 찾을 수 없어 마지막에 이미지를 추가합니다.")
                return self.add_images_to_blog(images)
            
            # 섹션의 끝 위치 찾기 (다음 섹션 시작 전까지)
            section_end_index = target_line_index
            for i in range(target_line_index + 1, len(lines)):
                if lines[i].strip().startswith('## '):
                    section_end_index = i - 1
                    break
                section_end_index = i
            
            # 섹션 끝 위치에 커서 이동
            print(f"섹션 끝 위치 ({section_end_index + 1}번째 줄)로 커서 이동...")
            
            # 내용 입력 필드 찾기
            content_field = self.driver.find_element(By.CSS_SELECTOR, ".se-section-text")
            
            # 섹션 끝으로 스크롤
            self.driver.execute_script("arguments[0].scrollIntoView(true);", content_field)
            time.sleep(0.5)
            
            # 섹션 끝 위치로 커서 이동 (대략적인 위치)
            # 섹션 내용의 끝 부분을 클릭하여 커서 위치 설정
            try:
                # 섹션 내용의 마지막 부분을 찾아 클릭
                section_content = lines[target_line_index:section_end_index + 1]
                last_content_line = ""
                for line in reversed(section_content):
                    if line.strip() and not line.strip().startswith('##'):
                        last_content_line = line.strip()
                        break
                
                if last_content_line:
                    # P 태그 기반으로 마지막 내용 라인을 찾아 클릭
                    elements = self.driver.find_elements(By.XPATH, f"//p[contains(., '{last_content_line}')]")
                    if elements:
                        # 가장 적절한 P 태그 선택
                        target_element = None
                        for elem in elements:
                            spans = elem.find_elements(By.TAG_NAME, "span")
                            for span in spans:
                                if last_content_line in span.text:
                                    target_element = elem
                                    break
                            if target_element:
                                break
                        
                        if not target_element:
                            target_element = elements[-1]
                        
                        target_element.click()
                        time.sleep(0.5)
                        # Enter 키를 눌러 새 줄 추가
                        ActionChains(self.driver).send_keys(Keys.ENTER).perform()
                        time.sleep(0.5)
                        print(f"섹션 끝에 커서 위치 설정 완료")
                    else:
                        print("섹션 끝 위치를 찾을 수 없어 기본 위치에 이미지 추가")
                        return self.add_images_to_blog(images)
                else:
                    print("섹션 내용을 찾을 수 없어 기본 위치에 이미지 추가")
                    return self.add_images_to_blog(images)
                    
            except Exception as e:
                print(f"커서 위치 설정 중 오류: {e}")
                print("기본 위치에 이미지 추가")
                return self.add_images_to_blog(images)
            
            # 이미지 추가
            success_count = 0
            for i, image in enumerate(images, 1):
                print(f"\n[{i}/{len(images)}] 이미지 추가 중...")
                
                try:
                    success = self.add_image_to_blog(image['path'])
                    if success:
                        success_count += 1
                        print(f"✅ 이미지 '{image['name']}' 추가 성공")
                    else:
                        print(f"❌ 이미지 '{image['name']}' 추가 실패")
                    
                    # 이미지 간 대기
                    time.sleep(2)
                    
                except Exception as e:
                    print(f"❌ 이미지 '{image['name']}' 추가 중 오류: {e}")
            
            print(f"\n섹션 다음 이미지 추가 완료: 성공 {success_count}개, 실패 {len(images) - success_count}개")
            return success_count > 0
            
        except Exception as e:
            print(f"섹션 다음 이미지 삽입 중 오류: {e}")
            print("기본 방법으로 이미지 추가")
            return self.add_images_to_blog(images)
    
    def add_images_after_text(self, content, images, target_text):
        """특정 텍스트 바로 다음 줄에 이미지를 삽입합니다."""
        if not images:
            return True
        
        try:
            print(f"'{target_text}' 다음 줄에 이미지 삽입 중...")
            
            # 내용에서 대상 텍스트 찾기
            lines = content.split('\n')
            target_line_index = -1
            
            for i, line in enumerate(lines):
                if target_text in line:
                    target_line_index = i
                    break
            
            if target_line_index == -1:
                print(f"⚠️ '{target_text}' 텍스트를 찾을 수 없어 마지막에 이미지를 추가합니다.")
                return self.add_images_to_blog(images)
            
            # 대상 텍스트가 있는 줄 바로 다음 줄에 커서 이동
            next_line_index = target_line_index + 1
            print(f"'{target_text}' 다음 줄 ({next_line_index + 1}번째 줄)에 커서 이동...")
            
            # 내용 입력 필드 찾기
            content_field = self.driver.find_element(By.CSS_SELECTOR, ".se-section-text")
            
            # 대상 텍스트가 있는 위치로 스크롤
            self.driver.execute_script("arguments[0].scrollIntoView(true);", content_field)
            time.sleep(0.5)
            
            # 대상 텍스트를 찾아 클릭
            try:
                # P 태그 기반으로 대상 텍스트를 포함하는 요소 찾기
                elements = self.driver.find_elements(By.XPATH, f"//p[contains(., '{target_text}')]")
                if elements:
                    # 가장 적절한 P 태그 선택
                    target_element = None
                    for elem in elements:
                        spans = elem.find_elements(By.TAG_NAME, "span")
                        for span in spans:
                            if target_text in span.text:
                                target_element = elem
                                break
                        if target_element:
                            break
                    
                    if not target_element:
                        target_element = elements[-1]
                    
                    target_element.click()
                    time.sleep(0.5)
                    
                    # Enter 키를 눌러 다음 줄로 이동
                    ActionChains(self.driver).send_keys(Keys.ENTER).perform()
                    time.sleep(0.5)
                    
                    print(f"'{target_text}' 다음 줄에 커서 위치 설정 완료")
                else:
                    print("대상 텍스트를 찾을 수 없어 기본 위치에 이미지 추가")
                    return self.add_images_to_blog(images)
                    
            except Exception as e:
                print(f"커서 위치 설정 중 오류: {e}")
                print("기본 위치에 이미지 추가")
                return self.add_images_to_blog(images)
            
            # 이미지 추가
            success_count = 0
            for i, image in enumerate(images, 1):
                print(f"\n[{i}/{len(images)}] 이미지 추가 중...")
                
                try:
                    success = self.add_image_to_blog(image['path'])
                    if success:
                        success_count += 1
                        print(f"✅ 이미지 '{image['name']}' 추가 성공")
                    else:
                        print(f"❌ 이미지 '{image['name']}' 추가 실패")
                    
                    # 이미지 간 대기
                    time.sleep(2)
                    
                except Exception as e:
                    print(f"❌ 이미지 '{image['name']}' 추가 중 오류: {e}")
            
            print(f"\n텍스트 다음 이미지 추가 완료: 성공 {success_count}개, 실패 {len(images) - success_count}개")
            return success_count > 0
            
        except Exception as e:
            print(f"텍스트 다음 이미지 삽입 중 오류: {e}")
            print("기본 방법으로 이미지 추가")
            return self.add_images_to_blog(images)
    
    def create_table(self, rows, cols, table_index=0):
        """네이버 블로그 에디터에서 표를 생성합니다."""
        try:
            print(f"표 생성 중: {rows}행 x {cols}열")
            
            # 디버깅: 표 생성 시작
            if self.debugger:
                self.debugger.debug_table_operation("create_start", table_index, f"{rows}행 x {cols}열 생성 시작")
            
            # 표 버튼 찾기 (실제 테스트에서 확인된 선택자 사용)
            table_button = None
            selectors = [
                ".se-table-toolbar-button",  # 실제 테스트에서 확인된 선택자
                "[data-command='table']",
                ".se-toolbar-icon[title*='표']",
                ".se-toolbar-icon[title*='table']",
                "button[title*='표']",
                "button[title*='table']"
            ]
            
            for selector in selectors:
                try:
                    table_button = self.driver.find_element(By.CSS_SELECTOR, selector)
                    print(f"표 버튼을 찾았습니다: {selector}")
                    
                    # 디버깅: 표 버튼 발견
                    if self.debugger:
                        self.debugger.debug_action("table_button_found", table_button)
                    break
                except:
                    continue
            
            if not table_button:
                print("표 버튼을 찾을 수 없습니다.")
                if self.debugger:
                    self.debugger.debug_step("table_button_not_found", "표 버튼을 찾을 수 없음")
                return False
            
            # 표 버튼 클릭 (JavaScript로 클릭하여 가로채기 방지)
            if self.debugger:
                self.debugger.debug_action("table_button_click", table_button)
            
            # JavaScript로 클릭하여 가로채기 방지
            self.driver.execute_script("arguments[0].click();", table_button)
            time.sleep(2)  # 표 생성 대기 시간 증가
            
            # 디버깅: 표 생성 후
            if self.debugger:
                self.debugger.debug_table_operation("create_after_click", table_index, "3x3 기본 표 생성됨")
            
            # 네이버 블로그는 표 버튼 클릭 시 자동으로 3x3 표가 생성됨
            # 항상 목표 크기로 조정 (확장 또는 축소)
            if rows != 3 or cols != 3:
                print(f"표 크기 조정 필요: {rows}행 x {cols}열 (기본 3x3에서 조정)")
                self.adjust_table_size(rows, cols, table_index)
            
            # 디버깅: 표 생성 완료
            if self.debugger:
                self.debugger.debug_table_operation("create_complete", table_index, f"{rows}행 x {cols}열 생성 완료")
            
            print("표 생성 완료")
            return True
            
        except Exception as e:
            print(f"표 생성 중 오류: {e}")
            if self.debugger:
                self.debugger.debug_step("create_table_error", f"오류: {e}")
            return False
    
    def adjust_table_size(self, rows, cols, table_index=0):
        """표 크기를 조정합니다 (3x3 기본 표에서 확장/축소)."""
        try:
            print(f"표 {table_index + 1} 크기 조정: {rows}행 x {cols}열")
            
            # 표가 생성된 후 표 편집 툴바가 나타남
            time.sleep(1)  # 표 편집 툴바 로딩 대기
            
            # 현재 표의 행/열 수 확인 (마지막 표 = 새로 생성된 표)
            current_tables = self.driver.find_elements(By.CSS_SELECTOR, "table.se-table-content")
            current_table = current_tables[-1]  # 마지막 표 (새로 생성된 표)
            current_rows = len(current_table.find_elements(By.CSS_SELECTOR, "tr"))
            current_cols = len(current_table.find_elements(By.CSS_SELECTOR, "tr:first-child td"))
            
            print(f"현재 표 크기: {current_rows}행 x {current_cols}열")
            print(f"목표 표 크기: {rows}행 x {cols}열")
            
            # 행 수 조정
            if rows < current_rows:
                # 행 삭제 (뒤에서부터)
                rows_to_delete = list(range(rows, current_rows))
                print(f"삭제할 행: {[r+1 for r in rows_to_delete]}")
                self.delete_table_rows(table_index, rows_to_delete)
            elif rows > current_rows:
                # 행 추가
                for i in range(rows - current_rows):
                    self._add_table_row()
            
            # 열 수 조정
            if cols < current_cols:
                # 열 삭제 (뒤에서부터)
                cols_to_delete = list(range(cols, current_cols))
                print(f"삭제할 열: {[c+1 for c in cols_to_delete]}")
                for col_idx in reversed(cols_to_delete):
                    self._delete_table_column(col_idx)
            elif cols > current_cols:
                # 열 추가
                for i in range(cols - current_cols):
                    self._add_table_column()
            
            print(f"표 {table_index + 1} 크기 조정 완료")
            return True
            
        except Exception as e:
            print(f"표 {table_index + 1} 크기 조정 중 오류: {e}")
            return False
    
    def _add_table_row(self):
        """표에 행을 추가합니다."""
        try:
            # 행 추가 버튼 찾기
            row_add_buttons = self.driver.find_elements(By.CSS_SELECTOR, "button.se-cell-add-button")
            
            for button in row_add_buttons:
                try:
                    span = button.find_element(By.CSS_SELECTOR, "span.se-blind")
                    if "행 추가" in span.text or "행 다음에" in span.text:
                        self.driver.execute_script("arguments[0].click();", button)
                        time.sleep(0.5)
                        print("행 추가 완료")
                        return True
                except:
                    continue
            
            print("행 추가 버튼을 찾을 수 없습니다.")
            return False
            
        except Exception as e:
            print(f"행 추가 중 오류: {e}")
            return False
    
    def _add_table_column(self):
        """표에 열을 추가합니다."""
        try:
            # 열 추가 버튼 찾기
            col_add_buttons = self.driver.find_elements(By.CSS_SELECTOR, "button.se-cell-add-button")
            
            for button in col_add_buttons:
                try:
                    span = button.find_element(By.CSS_SELECTOR, "span.se-blind")
                    if "열 추가" in span.text or "열 다음에" in span.text:
                        self.driver.execute_script("arguments[0].click();", button)
                        time.sleep(0.5)
                        print("열 추가 완료")
                        return True
                except:
                    continue
            
            print("열 추가 버튼을 찾을 수 없습니다.")
            return False
            
        except Exception as e:
            print(f"열 추가 중 오류: {e}")
            return False
    
    def _delete_table_column(self, col_index):
        """표에서 특정 열을 삭제합니다."""
        try:
            # 현재 페이지의 모든 표 찾기
            tables = self.driver.find_elements(By.CSS_SELECTOR, "table.se-table-content")
            target_table = tables[-1]  # 마지막 표 (새로 생성된 표)
            
            # 해당 열의 모든 셀을 드래그로 선택
            col_cells = target_table.find_elements(By.CSS_SELECTOR, f"tr td:nth-child({col_index + 1})")
            if not col_cells:
                print(f"열 {col_index + 1}을 찾을 수 없습니다.")
                return False
            
            # 첫 번째 셀에서 마지막 셀까지 드래그
            first_cell = col_cells[0]
            last_cell = col_cells[-1]
            
            # 드래그 앤 드롭으로 열 선택
            ActionChains(self.driver).click_and_hold(first_cell).move_to_element(last_cell).release().perform()
            time.sleep(0.5)
            
            # 삭제 버튼 클릭
            return self.click_table_delete_button()
            
        except Exception as e:
            print(f"열 삭제 중 오류: {e}")
            return False
    
    def select_table_rows_for_deletion(self, table_index, start_row, end_row):
        """표의 특정 행들을 선택합니다."""
        try:
            print(f"표 {table_index + 1}에서 행 {start_row + 1}~{end_row + 1} 선택 중...")
            
            # 디버깅: 행 선택 시작
            if self.debugger:
                self.debugger.debug_table_operation("select_rows_start", table_index, f"행 {start_row + 1}~{end_row + 1} 선택 시작")
            
            # 현재 페이지의 모든 표 찾기
            tables = self.driver.find_elements(By.CSS_SELECTOR, "table.se-table-content")
            
            if not tables or table_index >= len(tables):
                print("표를 찾을 수 없습니다.")
                if self.debugger:
                    self.debugger.debug_step("table_not_found", f"표 {table_index + 1}을 찾을 수 없음")
                return False
            
            # 지정된 인덱스의 표 선택
            target_table = tables[table_index]
            
            # 디버깅: 표 발견
            if self.debugger:
                self.debugger.debug_table_operation("table_found", table_index, "표 발견됨")
            
            # 방법 1: 표 포커스 후 행 선택 버튼 사용 (새로운 방법)
            try:
                print("방법 1: 표 포커스 후 행 선택 버튼 사용")
                
                # 표를 클릭하여 포커스
                target_table.click()
                time.sleep(0.5)
                
                # 디버깅: 표 포커스 완료
                if self.debugger:
                    self.debugger.debug_step("table_focused", "표 포커스 완료")
                
                # 행 선택 버튼이 나타날 때까지 대기
                try:
                    row_select_button = self.wait.until(
                        EC.element_to_be_clickable((By.CSS_SELECTOR, f"button.se-cell-select-button span.se-blind"))
                    )
                    print("행 선택 버튼이 나타났습니다.")
                except:
                    print("행 선택 버튼이 나타나지 않았습니다.")
                    return False
                
                # 특정 행의 선택 버튼 클릭
                row_selector = f"button.se-cell-select-button"
                row_buttons = self.driver.find_elements(By.CSS_SELECTOR, row_selector)
                
                # 해당 행 번호의 버튼 찾기
                target_row_button = None
                for button in row_buttons:
                    # 버튼 내부의 span 텍스트 확인
                    try:
                        span_text = button.find_element(By.CSS_SELECTOR, "span.se-blind").text
                        if f"{start_row}행 선택" in span_text:
                            target_row_button = button
                            print(f"행 {start_row} 선택 버튼을 찾았습니다: {span_text}")
                            break
                    except:
                        continue
                
                if not target_row_button:
                    print(f"행 {start_row} 선택 버튼을 찾을 수 없습니다.")
                    return False
                
                # 행 선택 버튼 클릭 (JavaScript 사용)
                self.driver.execute_script("arguments[0].click();", target_row_button)
                time.sleep(0.5)
                
                print(f"행 {start_row} 선택 버튼 클릭 완료")
                
                # 디버깅: 행 선택 완료
                if self.debugger:
                    self.debugger.debug_step("row_selected", f"행 {start_row} 선택 완료")
                
            except Exception as e:
                print(f"행 선택 버튼 방법 실패: {e}")
                
                # 방법 2: 기존 드래그 방식 (백업)
                try:
                    print("방법 2: 드래그 앤 드롭으로 선택 시도")
                    
                    # 시작 행의 첫 번째 셀
                    start_cell = target_table.find_element(By.CSS_SELECTOR, f"tr:nth-child({start_row + 1}) td:first-child")
                    
                    # 끝 행의 마지막 셀
                    end_cell = target_table.find_element(By.CSS_SELECTOR, f"tr:nth-child({end_row + 1}) td:last-child")
                    
                    # 드래그 앤 드롭으로 행 선택
                    ActionChains(self.driver).click_and_hold(start_cell).move_to_element(end_cell).release().perform()
                    time.sleep(0.5)
                    
                    print("드래그 앤 드롭으로 행 선택 완료")
                    
                except Exception as e2:
                    print(f"드래그 앤 드롭도 실패: {e2}")
                    return False
            
            # 디버깅: 선택 완료
            if self.debugger:
                self.debugger.debug_table_operation("selection_complete", table_index, f"행 {start_row + 1} 선택 완료")
            
            # DOM 디버깅: 표 상태 확인
            if self.debug_mode:
                self.debug_table_dom(table_index)
            
            print(f"행 {start_row + 1} 선택 완료")
            return True
            
        except Exception as e:
            print(f"행 선택 중 오류: {e}")
            if self.debugger:
                self.debugger.debug_step("select_rows_error", f"오류: {e}")
            return False
    
    def verify_cells_selected(self, table_index):
        """선택된 셀들이 있는지 확인합니다."""
        try:
            # se-is-activated 클래스가 있는 셀들 확인
            activated_cells = self.driver.find_elements(By.CSS_SELECTOR, "td.se-is-activated")
            print(f"선택된 셀 수: {len(activated_cells)}개")
            
            # 디버깅: 선택 상태 상세 확인
            if self.debugger:
                if activated_cells:
                    self.debugger.debug_step("cells_selected", f"{len(activated_cells)}개 셀 선택됨")
                else:
                    self.debugger.debug_step("no_cells_selected", "선택된 셀이 없음")
            
            return len(activated_cells) > 0
            
        except Exception as e:
            print(f"선택 상태 확인 중 오류: {e}")
            if self.debugger:
                self.debugger.debug_step("verify_cells_error", f"오류: {e}")
            return False
    
    def click_table_delete_button(self):
        """표 삭제 버튼을 클릭합니다."""
        try:
            print("표 삭제 버튼 클릭 중...")
            
            # 방법 1: 자동으로 나타난 컨텍스트 메뉴 사용 (우선순위)
            try:
                # 컨텍스트 메뉴가 이미 나타났는지 확인
                if self.wait_for_context_menu():
                    print("컨텍스트 메뉴가 자동으로 나타났습니다.")
                    
                    # 디버깅: 컨텍스트 메뉴 열림 확인
                    if self.debugger:
                        self.debugger.debug_step("context_menu_auto_opened", "컨텍스트 메뉴 자동 열림")
                    
                    # 컨텍스트 메뉴에서 삭제 버튼 찾기 (여러 선택자 시도)
                    delete_button = None
                    selectors = [
                        "button.se-cell-context-menu-button-delete",
                        "button.se-cell-context-menu-button.se-context-menu-button-delete",
                        "ul.se-cell-context-menu.se-is-on button.se-cell-context-menu-button-delete",
                        "ul.se-cell-context-menu.se-is-on li:last-child button",
                        "ul.se-cell-context-menu.se-is-on button[class*='delete']"
                    ]
                    
                    for selector in selectors:
                        try:
                            delete_button = self.driver.find_element(By.CSS_SELECTOR, selector)
                            print(f"삭제 버튼을 찾았습니다: {selector}")
                            break
                        except:
                            pass
                    
                    if not delete_button:
                        print("모든 선택자로 삭제 버튼을 찾을 수 없습니다.")
                        return False
                    
                    # 디버깅: 삭제 버튼 발견 확인
                    if self.debugger:
                        self.debugger.debug_action("delete_button_found", delete_button)
                    
                    # 삭제 버튼 클릭
                    self.driver.execute_script("arguments[0].click();", delete_button)
                    print("컨텍스트 메뉴의 삭제 버튼 클릭 성공")
                    
                    # 디버깅: 삭제 버튼 클릭 완료
                    if self.debugger:
                        self.debugger.debug_step("delete_button_clicked", "삭제 버튼 클릭 완료")
                    
                    return True
                else:
                    print("컨텍스트 메뉴가 자동으로 나타나지 않았습니다.")
                    
            except Exception as e:
                print(f"자동 컨텍스트 메뉴 실패: {e}")
            
            # 방법 2: 수동으로 우클릭하여 컨텍스트 메뉴 열기
            try:
                print("방법 2: 수동 우클릭으로 컨텍스트 메뉴 열기")
                
                # 선택된 셀 중 하나를 우클릭하여 컨텍스트 메뉴 열기
                selected_cell = self.driver.find_element(By.CSS_SELECTOR, "td.se-is-activated")
                ActionChains(self.driver).context_click(selected_cell).perform()
                
                # 컨텍스트 메뉴가 나타날 때까지 대기
                if not self.wait_for_context_menu():
                    print("컨텍스트 메뉴가 나타나지 않았습니다.")
                    return False
                
                # 디버깅: 컨텍스트 메뉴 열림 확인
                if self.debugger:
                    self.debugger.debug_step("context_menu_opened", "컨텍스트 메뉴 열림")
                
                # 컨텍스트 메뉴에서 삭제 버튼 찾기 (여러 선택자 시도)
                delete_button = None
                selectors = [
                    "button.se-cell-context-menu-button-delete",
                    "button.se-cell-context-menu-button.se-context-menu-button-delete",
                    "ul.se-cell-context-menu.se-is-on button.se-cell-context-menu-button-delete",
                    "ul.se-cell-context-menu.se-is-on li:last-child button",
                    "ul.se-cell-context-menu.se-is-on button[class*='delete']"
                ]
                
                for selector in selectors:
                    try:
                        delete_button = self.driver.find_element(By.CSS_SELECTOR, selector)
                        print(f"삭제 버튼을 찾았습니다: {selector}")
                        break
                    except:
                        pass
                
                if not delete_button:
                    print("모든 선택자로 삭제 버튼을 찾을 수 없습니다.")
                    return False
                
                # 삭제 버튼 클릭
                self.driver.execute_script("arguments[0].click();", delete_button)
                print("컨텍스트 메뉴의 삭제 버튼 클릭 성공")
                
                return True
            except Exception as e:
                print(f"수동 컨텍스트 메뉴 실패: {e}")
                if self.debugger:
                    self.debugger.debug_step("context_menu_delete_failed", f"오류: {e}")
            
            # 방법 3: 우측 편집 메뉴의 삭제 버튼
            try:
                delete_button = self.driver.find_element(By.CSS_SELECTOR, "button[title='삭제']")
                self.driver.execute_script("arguments[0].click();", delete_button)
                print("우측 메뉴의 삭제 버튼 클릭")
                return True
            except Exception as e:
                print(f"우측 메뉴 삭제 실패: {e}")
            
            print("모든 삭제 방법이 실패했습니다.")
            return False
            
        except Exception as e:
            print(f"삭제 버튼 클릭 중 오류: {e}")
            if self.debugger:
                self.debugger.debug_step("delete_button_error", f"오류: {e}")
            return False
    
    def wait_for_context_menu(self, timeout=3):
        """컨텍스트 메뉴가 활성화될 때까지 대기합니다."""
        try:
            # 컨텍스트 메뉴가 활성화되는지 확인 (se-is-on 클래스)
            context_menu = self.wait.until(
                EC.presence_of_element_located((By.CSS_SELECTOR, "ul.se-cell-context-menu.se-is-on"))
            )
            print("컨텍스트 메뉴가 활성화되었습니다.")
            return True
        except Exception as e:
            print(f"컨텍스트 메뉴 활성화 대기 실패: {e}")
            return False
    
    def delete_table_rows(self, table_index, rows_to_delete):
        """표의 특정 행들을 삭제합니다."""
        try:
            print(f"표 {table_index + 1}에서 행 삭제 중: {rows_to_delete}")
            
            # 1. 행 선택
            if not self.select_table_rows_for_deletion(table_index, rows_to_delete[0], rows_to_delete[-1]):
                return False
            
            # 2. 선택 확인
            if not self.verify_cells_selected(table_index):
                print("선택된 셀이 없습니다.")
                return False
            
            # 3. 삭제 실행
            if not self.click_table_delete_button():
                return False
            
            # 4. 삭제 완료 대기
            time.sleep(1)
            
            print(f"행 {rows_to_delete} 삭제 완료")
            return True
            
        except Exception as e:
            print(f"행 삭제 중 오류: {e}")
            return False
    
    def delete_table_row_or_column(self, table_index=0, delete_type="row", position=0):
        """표의 행 또는 열을 삭제합니다. (기존 호환성 유지)"""
        try:
            print(f"표 {table_index + 1}에서 {delete_type} 삭제 중...")
            
            if delete_type == "row":
                # 단일 행 삭제
                return self.delete_table_rows(table_index, [position])
            else:
                # 열 삭제는 기존 방식 유지
                return self._delete_table_column_legacy(table_index, position)
            
        except Exception as e:
            print(f"{delete_type} 삭제 중 오류: {e}")
            return False
    
    def _delete_table_column_legacy(self, table_index, position):
        """열 삭제 (기존 방식)"""
        try:
            # 현재 페이지의 모든 표 찾기
            tables = self.driver.find_elements(By.CSS_SELECTOR, "table.se-table-content")
            
            if not tables or table_index >= len(tables):
                print("표를 찾을 수 없습니다.")
                return False
            
            # 지정된 인덱스의 표 선택
            target_table = tables[table_index]
            
            # 열 삭제: 해당 열의 모든 셀을 드래그로 선택
            col_cells = target_table.find_elements(By.CSS_SELECTOR, f"tr td:nth-child({position + 1})")
            if not col_cells:
                print(f"열 {position + 1}을 찾을 수 없습니다.")
                return False
            
            # 첫 번째 셀에서 마지막 셀까지 드래그
            first_cell = col_cells[0]
            last_cell = col_cells[-1]
            
            # 드래그 앤 드롭으로 열 선택
            ActionChains(self.driver).click_and_hold(first_cell).move_to_element(last_cell).release().perform()
            time.sleep(0.5)
            
            # 삭제 버튼 클릭
            return self.click_table_delete_button()
            
        except Exception as e:
            print(f"열 삭제 중 오류: {e}")
            return False
    
    def remove_empty_table_rows(self, table_data, table_index=0):
        """표에서 빈 행을 제거합니다."""
        try:
            print(f"표 {table_index + 1}에서 빈 행 제거 중...")
            
            # 현재 페이지의 모든 표 찾기
            tables = self.driver.find_elements(By.CSS_SELECTOR, "table.se-table-content")
            
            if not tables or table_index >= len(tables):
                print("표를 찾을 수 없습니다.")
                return False
            
            # 지정된 인덱스의 표 선택
            target_table = tables[table_index]
            
            # 표의 행 수 확인
            rows = target_table.find_elements(By.CSS_SELECTOR, "tr")
            print(f"총 {len(rows)}개 행 발견")
            
            # 빈 행 인덱스 수집
            empty_rows = []
            for row_idx in range(len(rows)):
                try:
                    # 해당 행의 모든 셀 확인
                    cells = rows[row_idx].find_elements(By.CSS_SELECTOR, "td")
                    is_empty = True
                    
                    for cell in cells:
                        cell_text = cell.text.strip()
                        if cell_text:
                            is_empty = False
                            break
                    
                    if is_empty:
                        empty_rows.append(row_idx)
                        print(f"빈 행 발견: {row_idx + 1}번째 행")
                        
                except Exception as e:
                    print(f"행 {row_idx + 1} 확인 실패: {e}")
                    continue
            
            # 빈 행이 없으면 종료
            if not empty_rows:
                print("삭제할 빈 행이 없습니다.")
                return True
            
            # 뒤에서부터 빈 행 삭제 (인덱스가 변경되지 않도록)
            for row_idx in reversed(empty_rows):
                try:
                    print(f"빈 행 {row_idx + 1} 삭제 중...")
                    
                    # 개선된 삭제 방식 사용
                    if self.delete_table_rows(table_index, [row_idx]):
                        print(f"빈 행 {row_idx + 1} 삭제 완료")
                    else:
                        print(f"빈 행 {row_idx + 1} 삭제 실패")
                        
                except Exception as e:
                    print(f"빈 행 {row_idx + 1} 삭제 중 오류: {e}")
                    continue
            
            print("빈 행 제거 완료")
            return True
            
        except Exception as e:
            print(f"빈 행 제거 중 오류: {e}")
            return False
    
    def fill_table_data(self, table_data, table_index=0):
        """표에 데이터를 입력합니다."""
        try:
            print(f"표 {table_index + 1} 데이터 입력 중...")
            
            # 현재 페이지의 모든 표 찾기
            tables = self.driver.find_elements(By.CSS_SELECTOR, "table.se-table-content")
            
            if not tables:
                print("표를 찾을 수 없습니다.")
                return False
            
            # 지정된 인덱스의 표 선택 (마지막 표가 새로 생성된 표)
            target_table = tables[table_index] if table_index < len(tables) else tables[-1]
            print(f"표 {table_index + 1} 선택: 총 {len(tables)}개 표 중 {table_index + 1}번째")
            
            # 표의 각 셀에 데이터 입력
            for row_idx, row_data in enumerate(table_data):
                for col_idx, cell_data in enumerate(row_data):
                    # 셀 데이터에서 이모지와 특수문자 제거
                    clean_cell_data = self.clean_text_for_blog(str(cell_data))
                    
                    # 셀 선택자 (특정 표 내에서 찾기)
                    cell_selectors = [
                        f"tr:nth-child({row_idx + 1}) td:nth-child({col_idx + 1}) .se-module-text",
                        f"tr:nth-child({row_idx + 1}) td:nth-child({col_idx + 1}) .se-text-paragraph",
                        f"tr:nth-child({row_idx + 1}) td:nth-child({col_idx + 1}) .__se-node",
                        f"tr:nth-child({row_idx + 1}) td:nth-child({col_idx + 1})"
                    ]
                    
                    cell = None
                    for selector in cell_selectors:
                        try:
                            cell = target_table.find_element(By.CSS_SELECTOR, selector)
                            print(f"셀을 찾았습니다: {selector}")
                            break
                        except:
                            continue
                    
                    if not cell:
                        print(f"셀 ({row_idx}, {col_idx})를 찾을 수 없습니다.")
                        continue
                    
                    try:
                        # 셀 클릭
                        cell.click()
                        time.sleep(0.3)
                        
                        # 셀 내용 지우기 (더 안전한 방법)
                        ActionChains(self.driver).key_down(Keys.CONTROL).send_keys('a').key_up(Keys.CONTROL).perform()
                        time.sleep(0.1)
                        ActionChains(self.driver).send_keys(Keys.DELETE).perform()
                        time.sleep(0.1)
                        
                        # 데이터 입력 (ActionChains 사용)
                        actions = ActionChains(self.driver)
                        for char in clean_cell_data:
                            actions.send_keys(char)
                            actions.pause(0.01)  # 0.01초 대기
                        actions.perform()
                        time.sleep(0.2)
                        
                        print(f"셀 ({row_idx}, {col_idx})에 '{clean_cell_data}' 입력 완료")
                        
                    except Exception as e:
                        print(f"셀 ({row_idx}, {col_idx}) 입력 실패: {e}")
                        continue
            
            print(f"표 {table_index + 1} 데이터 입력 완료")
            
            # 빈 행 제거
            self.remove_empty_table_rows(table_data, table_index)
            
            return True
            
        except Exception as e:
            print(f"표 {table_index + 1} 데이터 입력 중 오류: {e}")
            return False
    
    def apply_table_style(self, style_value="table_layout3", table_index=0):
        """표에 스타일을 적용합니다."""
        try:
            print(f"표 {table_index + 1}에 스타일 적용 중: {style_value}")
            
            # 디버깅: 스타일 적용 시작
            if self.debugger:
                self.debugger.debug_table_operation("style_start", table_index, f"스타일 {style_value} 적용 시작")
            
            # 표 스타일 버튼 찾기
            style_button = None
            selectors = [
                ".se-table-style-toolbar-button",
                "button[data-name='table-style']",
                ".se-property-toolbar-drop-down-button[data-name='table-style']"
            ]
            
            for selector in selectors:
                try:
                    style_button = self.driver.find_element(By.CSS_SELECTOR, selector)
                    print(f"표 스타일 버튼을 찾았습니다: {selector}")
                    break
                except:
                    continue
            
            if not style_button:
                print("표 스타일 버튼을 찾을 수 없습니다.")
                if self.debugger:
                    self.debugger.debug_step("style_button_not_found", "표 스타일 버튼을 찾을 수 없음")
                return False
            
            # 표 스타일 버튼 클릭 (JavaScript로 클릭하여 가로채기 방지)
            if self.debugger:
                self.debugger.debug_action("style_button_click", style_button)
            
            # JavaScript로 클릭하여 가로채기 방지
            self.driver.execute_script("arguments[0].click();", style_button)
            time.sleep(2)  # 드롭다운 메뉴 로딩 대기
            
            # 원하는 스타일 선택
            style_option = None
            style_selectors = [
                f"button[data-value='{style_value}']",
                f".se-toolbar-option-table-style-{style_value}-button",
                f"button[data-log='prt.tableskin{style_value.split('_')[-1]}']"
            ]
            
            for selector in style_selectors:
                try:
                    style_option = self.driver.find_element(By.CSS_SELECTOR, selector)
                    print(f"표 스타일 옵션을 찾았습니다: {selector}")
                    break
                except:
                    continue
            
            if not style_option:
                print(f"표 스타일 옵션을 찾을 수 없습니다: {style_value}")
                if self.debugger:
                    self.debugger.debug_step("style_option_not_found", f"스타일 옵션 {style_value}를 찾을 수 없음")
                return False
            
            # 스타일 옵션 클릭 (JavaScript로 클릭하여 가로채기 방지)
            if self.debugger:
                self.debugger.debug_action("style_option_click", style_option)
            
            # JavaScript로 클릭하여 가로채기 방지
            self.driver.execute_script("arguments[0].click();", style_option)
            time.sleep(1)  # 스타일 적용 대기
            
            # 디버깅: 스타일 적용 완료
            if self.debugger:
                self.debugger.debug_table_operation("style_complete", table_index, f"스타일 {style_value} 적용 완료")
            
            print(f"표 {table_index + 1} 스타일 적용 완료")
            return True
            
        except Exception as e:
            print(f"표 {table_index + 1} 스타일 적용 중 오류: {e}")
            if self.debugger:
                self.debugger.debug_step("apply_style_error", f"오류: {e}")
            return False

    def apply_table_header_style(self, table_index=0):
        """표의 첫 번째 행에 굵기와 가운데 정렬을 적용합니다."""
        try:
            print(f"표 {table_index + 1} 첫 번째 행 스타일 적용 중...")
            
            # 디버깅: 헤더 스타일 적용 시작
            if self.debugger:
                self.debugger.debug_table_operation("header_style_start", table_index, "첫 번째 행 스타일 적용 시작")
            
            # 현재 표들 찾기
            tables = self.driver.find_elements(By.CSS_SELECTOR, "table.se-table-content")
            if not tables:
                print(f"표를 찾을 수 없습니다.")
                return False
            
            # 방금 생성된 표를 직접 찾기 (마지막 표 사용)
            target_table = tables[-1]
            print(f"방금 생성된 표를 사용합니다 (총 {len(tables)}개 표 중 마지막)")
            
            # 표를 클릭해서 컨트롤바 활성화
            print("표를 클릭해서 컨트롤바 활성화 중...")
            self.driver.execute_script("arguments[0].click();", target_table)
            time.sleep(1)  # 클릭 후 대기
            
            # 표 컨트롤바가 나타날 때까지 대기
            print("표 컨트롤바 로딩 대기 중...")
            time.sleep(3)  # 표 컨트롤바 로딩 대기 (시간 증가)
            
            # 첫 번째 행 선택 버튼 찾기
            first_row_button = None
            
            # 표 컨테이너 찾기 - 여러 방법으로 시도
            table_container = None
            
            # 방법 1: 직접 표에서 상위 컨테이너 찾기
            try:
                table_container = target_table.find_element(By.XPATH, "./ancestor::div[contains(@class, 'se-table-container')]")
                print("방법 1: 표에서 직접 컨테이너 찾기 성공")
            except:
                print("방법 1: 표에서 직접 컨테이너 찾기 실패")
            
            # 방법 2: 전체 페이지에서 모든 컨테이너 찾아서 해당 표와 연결된 것 찾기
            if not table_container:
                try:
                    table_containers = self.driver.find_elements(By.CSS_SELECTOR, ".se-table-container")
                    print(f"전체 페이지에서 {len(table_containers)}개 컨테이너 발견")
                    
                    # 각 컨테이너가 해당 표를 포함하는지 확인
                    for i, container in enumerate(table_containers):
                        try:
                            # 컨테이너 내부에 target_table이 있는지 확인
                            if container.find_element(By.CSS_SELECTOR, "table.se-table-content") == target_table:
                                table_container = container
                                print(f"방법 2: 컨테이너 {i+1}번에서 해당 표 발견")
                                break
                        except:
                            continue
                except Exception as e:
                    print(f"방법 2: 컨테이너 찾기 실패: {e}")
            
            # 방법 3: 마지막 컨테이너 사용 (최신 표일 가능성 높음)
            if not table_container:
                try:
                    table_containers = self.driver.find_elements(By.CSS_SELECTOR, ".se-table-container")
                    if table_containers:
                        table_container = table_containers[-1]
                        print(f"방법 3: 마지막 컨테이너 사용 (총 {len(table_containers)}개 중)")
                except Exception as e:
                    print(f"방법 3: 마지막 컨테이너 찾기 실패: {e}")
            
            # 컨테이너를 찾았는지 확인
            if table_container:
                print("표 컨테이너를 찾았습니다. 행 선택 버튼을 찾는 중...")
                # 행 선택 버튼들 찾기
                row_buttons = table_container.find_elements(By.CSS_SELECTOR, ".se-cell-controlbar-row .se-cell-select-button")
                
                if row_buttons:
                    print(f"행 선택 버튼 {len(row_buttons)}개 발견")
                    
                    # 버튼 텍스트가 비어있을 경우 추가 대기
                    empty_text_count = 0
                    for button in row_buttons:
                        try:
                            span = button.find_element(By.CSS_SELECTOR, "span.se-blind")
                            if not span.text.strip():
                                empty_text_count += 1
                        except:
                            pass
                    
                    # 모든 버튼 텍스트가 비어있으면 추가 대기
                    if empty_text_count == len(row_buttons):
                        print("모든 버튼 텍스트가 비어있습니다. 추가 대기 중...")
                        time.sleep(2)
                        print("추가 대기 완료. 버튼 텍스트 재확인 중...")
                    
                    # 모든 버튼의 텍스트를 확인하고 첫 번째 행 찾기
                    for i, button in enumerate(row_buttons):
                        try:
                            span = button.find_element(By.CSS_SELECTOR, "span.se-blind")
                            span_text = span.text
                            print(f"버튼 {i+1}번 텍스트: '{span_text}'")
                            
                            # 첫 번째 행 선택 버튼 찾기 (0행 선택 또는 1행 선택)
                            if "0행 선택" in span_text or "1행 선택" in span_text:
                                # 더 정확한 매칭: 0행 선택이 우선, 없으면 1행 선택
                                if "0행 선택" in span_text:
                                    first_row_button = button
                                    print(f"첫 번째 행 선택 버튼을 찾았습니다 (버튼 {i+1}번): '{span_text}'")
                                    break
                                elif not first_row_button and "1행 선택" in span_text:
                                    first_row_button = button
                                    print(f"첫 번째 행 선택 버튼을 찾았습니다 (버튼 {i+1}번): '{span_text}'")
                        except Exception as e:
                            print(f"버튼 {i+1}번 텍스트 확인 실패: {e}")
                            continue
                else:
                    print("컨테이너에서 행 선택 버튼을 찾을 수 없습니다.")
            else:
                print("표 컨테이너를 찾을 수 없습니다. 대안 방법을 시도합니다.")
                
                # 대안: 전체 페이지에서 첫 번째 행 선택 버튼 찾기
                try:
                    all_row_buttons = self.driver.find_elements(By.CSS_SELECTOR, ".se-cell-controlbar-row .se-cell-select-button")
                    print(f"전체 페이지에서 행 선택 버튼 {len(all_row_buttons)}개 발견")
                    
                    for i, button in enumerate(all_row_buttons):
                        try:
                            span = button.find_element(By.CSS_SELECTOR, "span.se-blind")
                            span_text = span.text
                            print(f"대안 버튼 {i+1}번 텍스트: '{span_text}'")
                            
                            # 첫 번째 행 선택 버튼 찾기 (0행 선택 또는 1행 선택)
                            if "0행 선택" in span_text or "1행 선택" in span_text:
                                # 더 정확한 매칭: 0행 선택이 우선, 없으면 1행 선택
                                if "0행 선택" in span_text:
                                    first_row_button = button
                                    print(f"대안 방법으로 첫 번째 행 선택 버튼을 찾았습니다 (버튼 {i+1}번): '{span_text}'")
                                    break
                                elif not first_row_button and "1행 선택" in span_text:
                                    first_row_button = button
                                    print(f"대안 방법으로 첫 번째 행 선택 버튼을 찾았습니다 (버튼 {i+1}번): '{span_text}'")
                        except Exception as e:
                            print(f"대안 버튼 {i+1}번 텍스트 확인 실패: {e}")
                            continue
                except Exception as e:
                    print(f"대안 방법으로 버튼 찾기 실패: {e}")
            
            if not first_row_button:
                print("첫 번째 행 선택 버튼을 찾을 수 없습니다.")
                if self.debugger:
                    self.debugger.debug_step("first_row_button_not_found", "첫 번째 행 선택 버튼을 찾을 수 없음")
                return False
            
            # 첫 번째 행 선택
            if self.debugger:
                self.debugger.debug_action("first_row_select", first_row_button)
            
            self.driver.execute_script("arguments[0].click();", first_row_button)
            time.sleep(1)  # 행 선택 대기
            
            # 굵기 버튼 찾기 및 클릭
            bold_button = None
            bold_selectors = [
                ".se-bold-toolbar-button",
                "button[data-name='bold']",
                ".se-property-toolbar-toggle-button[data-name='bold']"
            ]
            
            for selector in bold_selectors:
                try:
                    bold_button = self.driver.find_element(By.CSS_SELECTOR, selector)
                    print("굵기 버튼을 찾았습니다.")
                    break
                except:
                    continue
            
            if bold_button:
                if self.debugger:
                    self.debugger.debug_action("bold_button_click", bold_button)
                
                self.driver.execute_script("arguments[0].click();", bold_button)
                time.sleep(0.5)
                print("굵기 적용 완료")
            else:
                print("굵기 버튼을 찾을 수 없습니다.")
            
            # 정렬 버튼 찾기 및 클릭
            align_button = None
            align_selectors = [
                ".se-align-left-toolbar-button",
                "button[data-name='align-drop-down-with-justify']",
                ".se-property-toolbar-drop-down-button[data-name='align']"
            ]
            
            for selector in align_selectors:
                try:
                    align_button = self.driver.find_element(By.CSS_SELECTOR, selector)
                    print("정렬 버튼을 찾았습니다.")
                    break
                except:
                    continue
            
            if not align_button:
                print("정렬 버튼을 찾을 수 없습니다.")
                if self.debugger:
                    self.debugger.debug_step("align_button_not_found", "정렬 버튼을 찾을 수 없음")
                return False
            
            # 정렬 버튼 클릭
            if self.debugger:
                self.debugger.debug_action("align_button_click", align_button)
            
            self.driver.execute_script("arguments[0].click();", align_button)
            time.sleep(1)  # 정렬 드롭다운 메뉴 로딩 대기
            
            # 가운데 정렬 옵션 찾기 및 클릭
            center_align_button = None
            center_align_selectors = [
                "button[data-value='center']",
                ".se-toolbar-option-align-center-button",
                "button[data-log='prt.center']"
            ]
            
            for selector in center_align_selectors:
                try:
                    center_align_button = self.driver.find_element(By.CSS_SELECTOR, selector)
                    print("가운데 정렬 옵션을 찾았습니다.")
                    break
                except:
                    continue
            
            if not center_align_button:
                print("가운데 정렬 옵션을 찾을 수 없습니다.")
                if self.debugger:
                    self.debugger.debug_step("center_align_not_found", "가운데 정렬 옵션을 찾을 수 없음")
                return False
            
            # 가운데 정렬 옵션 클릭
            if self.debugger:
                self.debugger.debug_action("center_align_click", center_align_button)
            
            self.driver.execute_script("arguments[0].click();", center_align_button)
            time.sleep(1)  # 정렬 적용 대기
            
            # 디버깅: 헤더 스타일 적용 완료
            if self.debugger:
                self.debugger.debug_table_operation("header_style_complete", table_index, "첫 번째 행 스타일 적용 완료")
            
            print(f"표 {table_index + 1} 첫 번째 행 스타일 적용 완료")
            return True
            
        except Exception as e:
            print(f"표 {table_index + 1} 첫 번째 행 스타일 적용 중 오류: {e}")
            if self.debugger:
                self.debugger.debug_step("apply_header_style_error", f"오류: {e}")
            return False

    def add_table_to_blog(self, table_data, rows, cols, table_index=0):
        """블로그에 표를 추가합니다."""
        try:
            print(f"블로그에 표 {table_index + 1} 추가: {rows}행 x {cols}열")
            
            # 표 생성 (크기 조정 포함)
            if not self.create_table(rows, cols, table_index):
                return False
            
            # 표 스타일 적용
            if not self.apply_table_style("table_layout3", table_index):
                print(f"표 {table_index + 1} 스타일 적용 실패, 계속 진행...")
            
            # 표 데이터 입력 (스타일 적용 후)
            if not self.fill_table_data(table_data, table_index):
                return False
            
            # 표 첫 번째 행 스타일 적용 (데이터 입력 후 - 컨트롤바가 안정화된 상태)
            print(f"표 {table_index + 1} 데이터 입력 완료 후 헤더 스타일 적용 시도...")
            if not self.apply_table_header_style(table_index):
                print(f"표 {table_index + 1} 헤더 스타일 적용 실패, 계속 진행...")
            
            print(f"표 {table_index + 1} 추가 완료")
            return True
            
        except Exception as e:
            print(f"표 {table_index + 1} 추가 중 오류: {e}")
            return False

    def open_devtools(self):
        """개발자도구를 엽니다. (주석 처리됨)"""
        try:
            if not self.debug_mode:
                return
            
            # print("🔧 개발자도구 열기 중...")
            
            # 방법 1: F12 키로 개발자도구 열기 (지연 실행) - 주석 처리
            # try:
            #     time.sleep(2)  # 페이지 로딩 대기
            #     ActionChains(self.driver).key_down(Keys.F12).key_up(Keys.F12).perform()
            #     time.sleep(1)
            #     print("✅ F12 키로 개발자도구 열기 성공")
            # except Exception as e:
            #     print(f"⚠️ F12 키로 개발자도구 열기 실패: {e}")
            
            # 방법 2: 원격 디버깅 정보 출력 - 주석 처리
            # print("🌐 원격 디버깅 정보:")
            # print("   - 포트: 9222")
            # print("   - URL: http://localhost:9222")
            # print("   - Chrome Inspect: chrome://inspect")
            # print("   - 현재 탭: http://localhost:9222/json")
            # print("   - 수동으로 F12 키를 눌러 개발자도구를 열 수 있습니다.")
            
            print("🔧 개발자도구 열기 기능이 비활성화되었습니다.")
            
        except Exception as e:
            print(f"❌ 개발자도구 열기 중 오류: {e}")
    
    def get_dom_info(self, selector=None):
        """DOM 정보를 가져옵니다."""
        try:
            if not self.debug_mode:
                return None
            
            if selector:
                # 특정 요소의 DOM 정보
                element = self.driver.find_element(By.CSS_SELECTOR, selector)
                dom_info = {
                    'tag': element.tag_name,
                    'text': element.text,
                    'attributes': element.get_property('attributes'),
                    'computed_styles': self.driver.execute_script("""
                        var element = arguments[0];
                        var styles = window.getComputedStyle(element);
                        var result = {};
                        for (var i = 0; i < styles.length; i++) {
                            var prop = styles[i];
                            result[prop] = styles.getPropertyValue(prop);
                        }
                        return result;
                    """, element)
                }
            else:
                # 전체 페이지 DOM 정보
                dom_info = {
                    'title': self.driver.title,
                    'url': self.driver.current_url,
                    'page_source_length': len(self.driver.page_source),
                    'elements_count': len(self.driver.find_elements(By.CSS_SELECTOR, "*"))
                }
            
            print(f"🔍 DOM 정보: {dom_info}")
            return dom_info
            
        except Exception as e:
            print(f"❌ DOM 정보 가져오기 실패: {e}")
            return None
    
    def highlight_element(self, selector, color="red", duration=3):
        """요소를 하이라이트합니다."""
        try:
            if not self.debug_mode:
                return
            
            element = self.driver.find_element(By.CSS_SELECTOR, selector)
            
            # 원래 스타일 저장
            original_style = self.driver.execute_script("""
                var element = arguments[0];
                return {
                    border: element.style.border,
                    backgroundColor: element.style.backgroundColor,
                    outline: element.style.outline
                };
            """, element)
            
            # 하이라이트 스타일 적용
            self.driver.execute_script(f"""
                var element = arguments[0];
                element.style.border = '3px solid {color}';
                element.style.backgroundColor = 'yellow';
                element.style.outline = '2px dashed {color}';
            """, element)
            
            print(f"🎯 요소 하이라이트: {selector}")
            
            # 지정된 시간 후 원래 스타일 복원
            if duration > 0:
                time.sleep(duration)
                self.driver.execute_script("""
                    var element = arguments[0];
                    var originalStyle = arguments[1];
                    element.style.border = originalStyle.border;
                    element.style.backgroundColor = originalStyle.backgroundColor;
                    element.style.outline = originalStyle.outline;
                """, element, original_style)
            
        except Exception as e:
            print(f"❌ 요소 하이라이트 실패: {e}")
    
    def debug_table_dom(self, table_index=0):
        """표의 DOM 구조를 디버깅합니다."""
        try:
            if not self.debug_mode:
                return
            
            print(f"🔍 표 {table_index + 1} DOM 디버깅...")
            
            # 표 찾기
            tables = self.driver.find_elements(By.CSS_SELECTOR, "table.se-table-content")
            if not tables or table_index >= len(tables):
                print("❌ 표를 찾을 수 없습니다.")
                return
            
            table = tables[table_index]
            
            # 표 정보
            rows = table.find_elements(By.CSS_SELECTOR, "tr")
            cols = table.find_elements(By.CSS_SELECTOR, "tr:first-child td")
            
            print(f"📊 표 구조: {len(rows)}행 x {len(cols)}열")
            
            # 각 행의 셀 정보
            for row_idx, row in enumerate(rows):
                cells = row.find_elements(By.CSS_SELECTOR, "td")
                print(f"   행 {row_idx + 1}: {len(cells)}개 셀")
                
                for col_idx, cell in enumerate(cells):
                    cell_text = cell.text.strip()
                    is_selected = "se-is-activated" in cell.get_attribute("class")
                    print(f"     셀 ({row_idx}, {col_idx}): '{cell_text}' {'[선택됨]' if is_selected else ''}")
            
            # 선택된 셀들 하이라이트
            selected_cells = table.find_elements(By.CSS_SELECTOR, "td.se-is-activated")
            if selected_cells:
                print(f"🎯 선택된 셀 {len(selected_cells)}개 하이라이트")
                for cell in selected_cells:
                    self.highlight_element(f"td.se-is-activated", "red", 2)
            
        except Exception as e:
            print(f"❌ 표 DOM 디버깅 실패: {e}")
    
    def convert_text_to_subtitle(self, target_text):
        """특정 텍스트를 소제목으로 변경합니다."""
        try:
            print(f"'{target_text}'를 소제목으로 변경 중...")
            
            # 1. P 태그에서 텍스트 찾기 (여러 방법 시도)
            p_elements = self.driver.find_elements(By.CSS_SELECTOR, "p.se-text-paragraph")
            target_p = None
            
            for p in p_elements:
                try:
                    span = p.find_element(By.CSS_SELECTOR, "span.__se-node")
                    span_text = span.text.strip()
                    
                    # 정확한 매치 또는 마크다운 헤더 제거 후 매치
                    if (span_text == target_text or 
                        span_text == f"## {target_text}" or
                        span_text == f"# {target_text}" or
                        span_text == f"### {target_text}"):
                        target_p = p
                        print(f"텍스트 발견: '{span_text}'")
                        break
                except:
                    continue
            
            if not target_p:
                print(f"'{target_text}' 텍스트를 찾을 수 없습니다.")
                return False
            
            # 2. 텍스트 선택 (드래그)
            span = target_p.find_element(By.CSS_SELECTOR, "span.__se-node")
            ActionChains(self.driver).click_and_hold(span).move_to_element(span).release().perform()
            time.sleep(0.5)
            
            print(f"'{target_text}' 텍스트 선택 완료")
            
            # 3. 서식 툴바 클릭
            try:
                format_button = self.driver.find_element(By.CSS_SELECTOR, "button.se-text-format-toolbar-button")
                self.driver.execute_script("arguments[0].click();", format_button)
                time.sleep(0.5)
                print("서식 툴바 클릭 완료")
            except Exception as e:
                print(f"서식 툴바 클릭 실패: {e}")
                return False
            
            # 4. 소제목 옵션 클릭
            try:
                subtitle_button = self.driver.find_element(By.CSS_SELECTOR, "button.se-toolbar-option-text-format-sectionTitle-button")
                self.driver.execute_script("arguments[0].click();", subtitle_button)
                time.sleep(0.5)
                print("소제목 옵션 클릭 완료")
            except Exception as e:
                print(f"소제목 옵션 클릭 실패: {e}")
                return False
            
            print(f"'{target_text}' 소제목 변경 완료")
            return True
            
        except Exception as e:
            print(f"소제목 변경 중 오류: {e}")
            return False
    
    def close_driver(self):
        """드라이버 종료"""
        self.reset_bot_state()
        print("드라이버가 종료되었습니다.")

def install_dependencies(deps):
    """누락된 의존성을 자동으로 설치합니다."""
    import subprocess
    import sys
    
    print(f"\n🔧 누락된 의존성 자동 설치 중: {', '.join(deps)}")
    
    try:
        # pip install 명령어 실행
        result = subprocess.run([
            sys.executable, "-m", "pip", "install"
        ] + deps, 
        capture_output=True, 
        text=True, 
        check=True
        )
        
        print("✅ 의존성 설치 완료!")
        return True
        
    except subprocess.CalledProcessError as e:
        print(f"❌ 의존성 설치 실패: {e}")
        print(f"에러 출력: {e.stderr}")
        return False
    except Exception as e:
        print(f"❌ 설치 중 예상치 못한 오류: {e}")
        return False

def check_dependencies():
    """필수 의존성을 체크합니다."""
    print("🔍 필수 의존성 체크 중...")
    
    missing_deps = []
    
    # Selenium 체크
    try:
        import selenium
        print("✅ Selenium: OK")
    except ImportError:
        missing_deps.append("selenium")
        print("❌ Selenium: 누락")
    
    # pyperclip 체크
    try:
        import pyperclip
        print("✅ pyperclip: OK")
    except ImportError:
        missing_deps.append("pyperclip")
        print("❌ pyperclip: 누락")
    
    # PIL 체크 (선택사항)
    if PIL_AVAILABLE:
        print("✅ Pillow: OK")
    else:
        print("⚠️ Pillow: 누락 (선택사항 - 이미지 기능 제한)")
    
    # docs_analyzer 체크
    if DOCS_ANALYZER_AVAILABLE:
        print("✅ docs_analyzer: OK")
    else:
        print("⚠️ docs_analyzer: 선택사항 (누락되어도 실행 가능)")
    
    # 필수 의존성만 체크 (PIL 제외)
    if missing_deps:
        print(f"\n❌ 누락된 필수 의존성: {', '.join(missing_deps)}")
        
        # 자동 설치 시도
        print("자동으로 설치를 시도합니다...")
        if install_dependencies(missing_deps):
            print("✅ 자동 설치 완료!")
            print("⚠️ 설치된 모듈을 사용하려면 프로그램을 다시 시작해주세요.")
            print("다시 실행: python auto_blog.py")
            return False  # 재시작 필요
        else:
            print("❌ 자동 설치 실패. 수동으로 설치해주세요:")
            print(f"pip install {' '.join(missing_deps)}")
            return False
    
    print("✅ 모든 필수 의존성이 설치되어 있습니다.")
    return True

def main():
    print("=== 네이버 블로그 자동화 프로그램 ===")
    print("사용자 정보:")
    print("- 네이버 ID: kjwon0103")
    print("- 블로그 ID: appletrees1004")
    print()
    
    # 의존성 체크
    if not check_dependencies():
        print("\n❌ 필수 의존성이 누락되어 프로그램을 실행할 수 없습니다.")
        print("위의 설치 명령어를 실행한 후 다시 시도해주세요.")
        return
    
    # Docs zip 파일 다중 처리 모드로 실행
    print("🚀 Docs zip 파일 다중 처리 모드로 실행합니다...")
    
    # 봇 인스턴스 생성 (디버그 모드 활성화)
    bot = NaverBlogBot(headless=False, debug_mode=True)
    
    try:
        # 로그인 실행
        success = bot.run_login()
        
        if success:
            print("✅ 로그인 성공!")
            
            # Docs zip 파일 다중 처리 (모든 미처리 파일)
            if DOCS_ZIP_PROCESSOR_AVAILABLE:
                bot.process_multiple_zips()
            else:
                print("❌ Docs zip 처리기가 사용할 수 없습니다.")
            
        else:
            print("❌ 로그인 실패!")
            
    except Exception as e:
        print(f"❌ 예상치 못한 오류가 발생했습니다: {e}")
    
    finally:
        # 드라이버 정리
        bot.close_driver()

if __name__ == "__main__":
    main() 