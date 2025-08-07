import time
import pyperclip
import json
import random
from datetime import datetime
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.common.keys import Keys

# docs 분석기 import
try:
    from docs_analyzer import DocsAnalyzer
    DOCS_ANALYZER_AVAILABLE = True
except ImportError:
    DOCS_ANALYZER_AVAILABLE = False
    print("⚠️ docs_analyzer 모듈을 사용할 수 없습니다. docs 기능이 제한됩니다.")

class NaverBlogBot:
    def __init__(self, headless=False):
        # Chrome 옵션 설정
        self.options = webdriver.ChromeOptions()
        
        # Headless 모드 설정 (캡챠 문제로 기본값을 False로 변경)
        if headless:
            self.options.add_argument('--headless')
            print("Headless 모드로 실행됩니다.")
        else:
            print("일반 모드로 실행됩니다.")
        
        # 봇 탐지 방지를 위한 옵션들
        self.options.add_argument('--disable-blink-features=AutomationControlled')
        self.options.add_experimental_option("excludeSwitches", ["enable-automation"])
        self.options.add_experimental_option('useAutomationExtension', False)
        self.options.add_argument('--disable-dev-shm-usage')
        self.options.add_argument('--no-sandbox')
        self.options.add_argument('--disable-gpu')
        self.options.add_argument('--window-size=1200,800')
        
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
        
        # 사용자 정보 (실제 정보로 업데이트)
        self.username = "kjwon0103"
        self.password = "Qlalfqjsgh1!"
        self.blog_id = "appletrees1004"
        
        # docs 분석기 초기화
        if DOCS_ANALYZER_AVAILABLE:
            self.docs_analyzer = DocsAnalyzer()
        else:
            self.docs_analyzer = None
        
    def start_driver(self):
        """드라이버 시작"""
        try:
            self.driver = webdriver.Chrome(options=self.options)
            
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
            self.wait = WebDriverWait(self.driver, 10)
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
    
    def enter_blog_title(self, title):
        """블로그 제목 입력"""
        try:
            print(f"블로그 제목 입력 중: {title}")
            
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
            for char in title:
                actions.send_keys(char)
                actions.pause(0.005)  # 0.005초 대기 (더 빠르게)
            
            actions.perform()
            print(f"제목 '{title}'을 성공적으로 입력했습니다.")
            return True
            
        except Exception as e:
            print(f"제목 입력 중 오류: {e}")
            return False
    
    def enter_blog_content(self, content):
        """블로그 내용 입력"""
        try:
            print("블로그 내용 입력 중...")
            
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
            for char in content:
                actions.send_keys(char)
                actions.pause(0.005)  # 0.005초 대기 (더 빠르게)
            
            actions.perform()
            print("내용을 성공적으로 입력했습니다.")
            
            return True
            
        except Exception as e:
            print(f"내용 입력 중 오류: {e}")
            return False
    
    def click_save_button(self):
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
                    
                    # 발행 옵션 레이어에서 설정 변경
                    if self.configure_publish_options():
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
                        
                        # 발행 옵션 레이어에서 설정 변경
                        if self.configure_publish_options():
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
    
    def configure_publish_options(self):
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
            
            print("발행 옵션 설정 완료")
            return True
            
        except Exception as e:
            print(f"발행 옵션 설정 중 오류: {e}")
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
    
    def write_single_post(self, title, content, images=None):
        """단일 블로그 포스트 작성"""
        try:
            print(f"\n=== 블로그 포스트 작성 시작: {title} ===")
            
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
            
            # 내용 입력
            if not self.enter_blog_content(content):
                return False
            
            # 이미지 추가 (있는 경우) - "차트유형: 주봉" 다음 줄에 삽입
            if images:
                print(f"\n이미지 {len(images)}개 추가 중...")
                self.add_images_after_text(content, images, "차트유형: 주봉")
            
            # 발행 버튼 클릭 및 설정
            if not self.click_save_button():
                return False
            
            # 발행 완료 후 작성 페이지로 돌아가기
            if not self.return_to_write_page():
                print("⚠️ 작성 페이지로 돌아가지 못했습니다.")
            
            print(f"=== 블로그 포스트 작성 완료: {title} ===")
            return True
            
        except Exception as e:
            print(f"블로그 포스트 작성 중 오류: {e}")
            return False
    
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
                
                # 포스트 작성
                success = self.write_single_post(post['title'], post['content'], images)
                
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
                    # 마지막 내용 라인을 찾아 클릭
                    elements = self.driver.find_elements(By.XPATH, f"//*[contains(text(), '{last_content_line}')]")
                    if elements:
                        elements[-1].click()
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
                # 대상 텍스트를 포함하는 요소 찾기
                elements = self.driver.find_elements(By.XPATH, f"//*[contains(text(), '{target_text}')]")
                if elements:
                    # 마지막 요소 클릭 (가장 정확한 위치)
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
    
    def close_driver(self):
        """드라이버 종료"""
        if self.driver:
            self.driver.quit()
            print("드라이버가 종료되었습니다.")

def main():
    print("=== 네이버 블로그 자동화 프로그램 ===")
    print("사용자 정보:")
    print("- 네이버 ID: kjwon0103")
    print("- 블로그 ID: appletrees1004")
    print()
    
    # 실행 모드 선택
    print("실행 모드를 선택하세요:")
    print("1. 샘플 포스트 작성")
    print("2. Docs 문서 분석 및 작성")
    print("3. JSON 파일에서 포스트 작성")
    
    choice = input("\n선택 (1-3): ").strip()
    
    # 봇 인스턴스 생성 (일반 모드)
    bot = NaverBlogBot(headless=False)
    
    try:
        # 로그인 실행
        success = bot.run_login()
        
        if success:
            print("✅ 로그인 성공!")
            
            if choice == "1":
                # 샘플 포스트 데이터 생성
                sample_posts = bot.generate_sample_posts(3)  # 3개의 샘플 포스트
                
                # 대량 포스트 작성
                success_count, fail_count = bot.write_multiple_posts(sample_posts)
                
                print(f"\n🎉 샘플 포스트 작성 완료!")
                print(f"성공: {success_count}개, 실패: {fail_count}개")
                
            elif choice == "2":
                # Docs 문서 분석 및 작성
                if DOCS_ANALYZER_AVAILABLE:
                    bot.analyze_and_write_docs()
                else:
                    print("❌ Docs 분석기가 사용할 수 없습니다.")
                
            elif choice == "3":
                # JSON 파일에서 포스트 작성
                bot.load_and_write_from_json()
                
            else:
                print("❌ 잘못된 선택입니다.")
            
        else:
            print("❌ 로그인 실패!")
            
    except Exception as e:
        print(f"❌ 예상치 못한 오류가 발생했습니다: {e}")
    
    finally:
        # 드라이버 정리
        bot.close_driver()

if __name__ == "__main__":
    main() 