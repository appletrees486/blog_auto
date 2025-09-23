import time
import json
import random
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.common.keys import Keys

class NaverBlogCategoryCreator:
    def __init__(self, headless=False):
        # Chrome 옵션 설정
        self.options = webdriver.ChromeOptions()
        
        # Headless 모드 설정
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
        
        # User-Agent 설정
        self.options.add_argument('--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36')
        
        self.driver = None
        self.wait = None
        self.is_logged_in = False
        
        # 사용자 정보
        self.username = "kjwon0103"
        self.password = "Qlalfqjsgh1!"
        self.blog_id = "appletrees1004"
        
        # 카테고리 데이터
        self.categories = {}
        
    def start_driver(self):
        """드라이버 시작"""
        try:
            self.driver = webdriver.Chrome(options=self.options)
            
            # 추가적인 봇 탐지 방지 스크립트 실행
            stealth_script = """
            Object.defineProperty(navigator, 'webdriver', {get: () => undefined});
            delete window.chrome;
            Object.defineProperty(navigator, 'permissions', {
                get: () => ({
                    query: () => Promise.resolve({ state: 'granted' })
                })
            });
            Object.defineProperty(navigator, 'plugins', {
                get: () => [1, 2, 3, 4, 5]
            });
            Object.defineProperty(navigator, 'languages', {
                get: () => ['ko-KR', 'ko', 'en-US', 'en']
            });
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
    
    def load_categories(self, json_file="category.json"):
        """카테고리 JSON 파일 로드"""
        try:
            with open(json_file, 'r', encoding='utf-8') as f:
                self.categories = json.load(f)
            print(f"✅ {json_file}에서 {len(self.categories)}개의 상위 카테고리를 로드했습니다.")
            return True
        except Exception as e:
            print(f"❌ 카테고리 파일 로드 실패: {e}")
            return False
    
    def navigate_to_login(self):
        """네이버 로그인 페이지로 이동"""
        try:
            self.driver.get("https://nid.naver.com/nidlogin.login")
            print("네이버 로그인 페이지에 접속했습니다.")
            time.sleep(1)
            return True
        except Exception as e:
            print(f"로그인 페이지 접속 실패: {e}")
            return False
    
    def login_with_clipboard(self):
        """클립보드를 사용하여 로그인"""
        try:
            import pyperclip
            
            # 아이디 입력
            print("아이디 입력 중...")
            id_input = self.wait.until(EC.presence_of_element_located((By.ID, "id")))
            id_input.click()
            time.sleep(0.2)
            
            pyperclip.copy(self.username)
            ActionChains(self.driver).key_down(Keys.CONTROL).send_keys('v').key_up(Keys.CONTROL).perform()
            time.sleep(0.3)
            
            # 비밀번호 입력
            print("비밀번호 입력 중...")
            pw_input = self.wait.until(EC.presence_of_element_located((By.ID, "pw")))
            pw_input.click()
            time.sleep(0.2)
            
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
            # 로그인 버튼 찾기
            login_button = None
            
            try:
                login_button = self.driver.find_element(By.CLASS_NAME, "btn_login")
            except:
                pass
            
            if not login_button:
                try:
                    login_button = self.driver.find_element(By.CSS_SELECTOR, "input[type='submit']")
                except:
                    pass
            
            if not login_button:
                try:
                    login_button = self.driver.find_element(By.XPATH, "//button[contains(text(), '로그인')]")
                except:
                    pass
            
            if login_button:
                login_button.click()
                print("로그인 버튼을 클릭했습니다.")
                time.sleep(2)
                return True
            else:
                print("로그인 버튼을 찾을 수 없습니다.")
                return False
                
        except Exception as e:
            print(f"로그인 버튼 클릭 실패: {e}")
            return False
    
    def check_login_success(self):
        """로그인 성공 여부 확인"""
        try:
            current_url = self.driver.current_url
            print(f"현재 URL: {current_url}")
            
            # 로그인 성공 지표
            success_indicators = [
                "www.naver.com",
                "mail.naver.com",
                "blog.naver.com",
                "cafe.naver.com",
                "shopping.naver.com"
            ]
            
            # 로그인 실패 지표
            failure_indicators = [
                "nid.naver.com/nidlogin.login",
                "error",
                "fail"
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
                self.close_browser()
                continue
            
            # 3. 로그인 정보 입력
            if not self.login_with_clipboard():
                self.close_browser()
                continue
            
            # 4. 로그인 버튼 클릭
            if not self.click_login_button():
                self.close_browser()
                continue
            
            # 5. 로그인 성공 여부 확인
            success = self.check_login_success()
            
            if success:
                print("로그인 프로세스가 완료되었습니다.")
                return True
            else:
                print(f"로그인 시도 {attempt + 1} 실패")
                self.close_browser()
                
                if attempt < max_retries - 1:
                    print("잠시 후 다시 시도합니다...")
                    time.sleep(3)
        
        print("모든 로그인 시도가 실패했습니다.")
        return False
    
    def navigate_to_category_page(self):
        """블로그 카테고리 관리 페이지로 이동"""
        try:
            print("블로그 카테고리 관리 페이지로 이동 중...")
            category_url = f"https://admin.blog.naver.com/AdminMain.naver?blogId={self.blog_id}&Redirect=Categoryinfo"
            self.driver.get(category_url)
            time.sleep(2)
            
            current_url = self.driver.current_url
            print(f"현재 URL: {current_url}")
            
            if "admin.blog.naver.com" in current_url and "Categoryinfo" in current_url:
                print("블로그 카테고리 관리 페이지에 성공적으로 접속했습니다!")
                return True
            else:
                print("블로그 카테고리 관리 페이지 접속에 실패했습니다.")
                return False
                
        except Exception as e:
            print(f"블로그 카테고리 관리 페이지 접속 실패: {e}")
            return False
    
    def switch_to_category_frame(self):
        """카테고리 iframe으로 전환"""
        try:
            print("카테고리 iframe으로 전환 중...")
            
            # papermain iframe 찾기
            iframe = self.wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "#papermain")))
            
            # iframe으로 전환
            self.driver.switch_to.frame(iframe)
            print("✅ iframe 전환 성공!")
            
            # iframe 내부 로딩 대기 (최적화된 대기 시간)
            time.sleep(1.5)
            
            return True
            
        except Exception as e:
            print(f"iframe 전환 실패: {e}")
            return False
    
    def click_add_category_button(self):
        """카테고리 추가 버튼 클릭"""
        try:
            print("카테고리 추가 버튼 클릭 중...")
            
            # 최적화된 방법: 가장 빠른 방법부터 시도
            add_button = None
            
            # 방법 1: 가장 빠른 방법 (class로 직접 찾기)
            try:
                add_button = self.driver.find_element(By.CSS_SELECTOR, "a[class*='_addCategoryView']")
                print("✅ 카테고리 추가 버튼을 찾았습니다.")
            except:
                # 방법 2: 이미지 alt 텍스트로 찾기
                try:
                    add_button = self.driver.find_element(By.CSS_SELECTOR, "img[alt='카테고리 추가']")
                    print("✅ 카테고리 추가 버튼을 찾았습니다.")
                except:
                    print("❌ 카테고리 추가 버튼을 찾을 수 없습니다.")
                    return False
            
            if add_button:
                # JavaScript로 클릭 (더 안정적)
                self.driver.execute_script("arguments[0].click();", add_button)
                print("✅ 카테고리 추가 버튼을 클릭했습니다.")
                time.sleep(0.5)  # 최적화된 대기 시간
                return True
            else:
                return False
            
        except Exception as e:
            print(f"카테고리 추가 버튼 클릭 실패: {e}")
            return False
    
    def enter_category_name(self, category_name):
        """카테고리명 입력"""
        try:
            print(f"카테고리명 입력 중: {category_name}")
            
            # 카테고리명 입력 필드 찾기
            name_input = self.driver.find_element(By.CSS_SELECTOR, "#category_name")
            
            # 기존 내용 삭제
            name_input.clear()
            time.sleep(0.1)  # 최적화된 대기 시간
            
            # 카테고리명 입력
            name_input.send_keys(category_name)
            print(f"✅ 카테고리명 '{category_name}' 입력 완료")
            return True
            
        except Exception as e:
            print(f"카테고리명 입력 중 오류: {e}")
            return False
    
    def select_theme_category(self):
        """주제분류 선택"""
        try:
            print("주제분류 선택 중...")
            
            # 1. 주제분류 선택 영역 클릭
            try:
                theme_select = self.driver.find_element(By.CSS_SELECTOR, "#theme_select_bar")
                
                # JavaScript로 클릭 시도
                self.driver.execute_script("arguments[0].click();", theme_select)
                print("✅ 주제분류 선택 영역 클릭 완료")
                
                time.sleep(0.5)  # 최적화된 대기 시간
                
            except Exception as e:
                print(f"주제분류 선택 영역 클릭 실패: {e}")
                return False
            
            # 2. 비즈니스·경제 카테고리 선택
            try:
                # 비즈니스·경제 카테고리 찾기 (라디오 버튼)
                business_radio = self.driver.find_element(By.CSS_SELECTOR, "input[name='directorySeq'][value='33']")
                
                # JavaScript로 라디오 버튼 클릭
                self.driver.execute_script("arguments[0].click();", business_radio)
                print("✅ 비즈니스·경제 카테고리 선택 완료")
                
                time.sleep(0.3)  # 최적화된 대기 시간
                
                # 3. 확인 버튼 클릭하여 카테고리 저장
                try:
                    print("확인 버튼을 클릭하여 카테고리를 저장합니다...")
                    submit_button = self.driver.find_element(By.CSS_SELECTOR, "input[type='submit'][class*='_submit_button']")
                    
                    # JavaScript로 확인 버튼 클릭
                    self.driver.execute_script("arguments[0].click();", submit_button)
                    print("✅ 확인 버튼 클릭 완료")
                    
                    # 4. 확인 버튼 클릭 후 대기 및 새로고침으로 진행
                    print("저장 완료를 기다립니다...")
                    time.sleep(1.5)  # 최적화된 대기 시간
                    
                    # 새로고침을 통해 다음 카테고리 생성을 진행
                    try:
                        print("새로고침을 통해 다음 카테고리 생성을 진행합니다...")
                        
                        # iframe에서 기본 컨텍스트로 전환
                        self.driver.switch_to.default_content()
                        
                        # 페이지 새로고침
                        self.driver.refresh()
                        print("✅ 페이지 새로고침 완료")
                        
                        time.sleep(1.5)  # 최적화된 대기 시간
                        
                        # iframe으로 다시 전환
                        if self.switch_to_category_frame():
                            print("✅ 새로고침 후 iframe 전환 성공")
                            return True
                        else:
                            print("❌ 새로고침 후 iframe 전환 실패")
                            return False
                        
                    except Exception as refresh_error:
                        print(f"새로고침 중 오류: {refresh_error}")
                        return False
                    
                except Exception as submit_error:
                    print(f"확인 버튼 클릭 실패: {submit_error}")
                    return False
                
            except Exception as e:
                print(f"비즈니스·경제 카테고리 선택 실패: {e}")
                return False
            
            print("✅ 주제분류 선택 및 저장 완료")
            return True
            
        except Exception as e:
            print(f"주제분류 선택 중 오류: {e}")
            return False
    

    
    def create_single_category(self, category_name):
        """단일 카테고리 생성"""
        try:
            print(f"\n=== 카테고리 생성 시작: {category_name} ===")
            
            # 1. 카테고리 추가 버튼 클릭
            if not self.click_add_category_button():
                return False
            
            # 2. 카테고리명 입력
            if not self.enter_category_name(category_name):
                return False
            
            # 3. 주제분류 선택 및 저장
            if not self.select_theme_category():
                return False
            
            # 4. 카테고리 생성 완료 후 다음 카테고리 생성을 위한 준비
            print(f"=== 카테고리 생성 완료: {category_name} ===")
            return True
            
        except Exception as e:
            print(f"카테고리 생성 중 오류: {e}")
            return False
    
    def create_all_categories(self):
        """모든 상위 카테고리 생성 (하위 카테고리 제외)"""
        print(f"\n=== 전체 상위 카테고리 생성 시작 (총 {len(self.categories)}개) ===")
        
        success_count = 0
        fail_count = 0
        
        for i, (parent_category, sub_categories) in enumerate(self.categories.items(), 1):
            print(f"\n[{i}/{len(self.categories)}] 상위 카테고리 생성 중: {parent_category}")
            
            try:
                # 상위 카테고리만 생성
                if self.create_single_category(parent_category):
                    success_count += 1
                    print(f"✅ 상위 카테고리 '{parent_category}' 생성 성공")
                    
                    # 하위 카테고리 정보 출력 (생성하지는 않음)
                    if sub_categories:
                        print(f"  📝 하위 카테고리 {len(sub_categories)}개가 있습니다 (현재는 생성하지 않음)")
                    else:
                        print("  📝 하위 카테고리가 없습니다")
                    
                else:
                    fail_count += 1
                    print(f"❌ 상위 카테고리 '{parent_category}' 생성 실패")
                
                # 상위 카테고리 간 대기
                if i < len(self.categories):
                    wait_time = random.uniform(0.5, 1.5)  # 최적화된 대기 시간
                    print(f"다음 카테고리 생성까지 {wait_time:.1f}초 대기...")
                    time.sleep(wait_time)
                
            except Exception as e:
                fail_count += 1
                print(f"❌ 상위 카테고리 '{parent_category}' 생성 중 오류: {e}")
        
        print(f"\n=== 전체 상위 카테고리 생성 완료 ===")
        print(f"성공: {success_count}개, 실패: {fail_count}개")
        return success_count, fail_count
    
    def verify_categories(self):
        """생성된 상위 카테고리 확인"""
        try:
            print("\n=== 생성된 상위 카테고리 확인 중 ===")
            
            # 페이지 새로고침
            self.driver.refresh()
            time.sleep(2)
            
            # iframe으로 다시 전환
            if not self.switch_to_category_frame():
                return False
            
            # 생성된 카테고리 확인
            created_categories = []
            
            # 상위 카테고리만 확인
            for parent_category in self.categories.keys():
                try:
                    parent_element = self.driver.find_element(
                        By.XPATH, 
                        f"//div[contains(@class, 'list')]//span[contains(@class, '_categoryName') and text()='{parent_category}']"
                    )
                    if parent_element.is_displayed():
                        created_categories.append(parent_category)
                        print(f"✅ 상위 카테고리 '{parent_category}' 확인됨")
                    else:
                        print(f"❌ 상위 카테고리 '{parent_category}' 확인 실패")
                except:
                    print(f"❌ 상위 카테고리 '{parent_category}' 찾을 수 없음")
            
            print(f"\n총 {len(created_categories)}개의 상위 카테고리가 확인되었습니다.")
            return True
            
        except Exception as e:
            print(f"카테고리 확인 중 오류: {e}")
            return False
    
    def click_category_overview_button(self):
        """카테고리 전체보기 버튼 클릭"""
        try:
            print("카테고리 전체보기 버튼 클릭 중...")
            
            # 카테고리 전체보기 버튼 찾기 (개선된 방법들)
            overview_button = None
            
            # 방법 1: 정확한 HTML 구조에 맞춰서 찾기 (li.first-child 자체를 클릭)
            try:
                overview_button = self.driver.find_element(By.CSS_SELECTOR, "li.first-child")
                print("✅ 방법 1로 카테고리 전체보기 li 요소를 찾았습니다.")
            except Exception as e:
                print(f"❌ 방법 1 실패: {e}")
            
            # 방법 2: label 내부의 span으로 찾기
            if not overview_button:
                try:
                    overview_button = self.driver.find_element(By.XPATH, "//label//span[contains(text(), '카테고리 전체보기')]")
                    print("✅ 방법 2로 카테고리 전체보기 span을 찾았습니다.")
                except Exception as e:
                    print(f"❌ 방법 2 실패: {e}")
            
            # 방법 3: first-child 클래스를 가진 li 내부에서 찾기
            if not overview_button:
                try:
                    first_child_li = self.driver.find_element(By.CSS_SELECTOR, "li.first-child")
                    overview_button = first_child_li.find_element(By.XPATH, ".//span[contains(text(), '카테고리 전체보기')]")
                    print("✅ 방법 3으로 카테고리 전체보기 span을 찾았습니다.")
                except Exception as e:
                    print(f"❌ 방법 3 실패: {e}")
            
            # 방법 4: 모든 span 요소에서 정확한 텍스트로 찾기
            if not overview_button:
                try:
                    all_spans = self.driver.find_elements(By.TAG_NAME, "span")
                    print(f"페이지에서 {len(all_spans)}개의 span 요소를 찾았습니다.")
                    
                    for i, span in enumerate(all_spans):
                        try:
                            span_text = span.text.strip()
                            print(f"span {i+1}: '{span_text}'")
                            
                            if "카테고리 전체보기" in span_text:
                                overview_button = span
                                print(f"✅ 방법 4로 카테고리 전체보기 span을 찾았습니다: span {i+1} - '{span_text}'")
                                break
                        except Exception as span_error:
                            continue
                            
                except Exception as e:
                    print(f"방법 4 실패: {e}")
            
            # 방법 5: 페이지 소스에서 디버깅
            if not overview_button:
                try:
                    page_source = self.driver.page_source
                    print(f"현재 페이지 소스 길이: {len(page_source)}")
                    
                    if "카테고리 전체보기" in page_source:
                        print("✅ '카테고리 전체보기' 텍스트를 페이지에서 찾았습니다.")
                        print("페이지 소스에서 관련 부분:")
                        lines = page_source.split('\n')
                        for i, line in enumerate(lines):
                            if "카테고리 전체보기" in line:
                                print(f"라인 {i+1}: {line.strip()}")
                    else:
                        print("❌ '카테고리 전체보기' 텍스트를 페이지에서 찾을 수 없습니다.")
                        
                except Exception as e:
                    print(f"페이지 소스 확인 실패: {e}")
            
            if not overview_button:
                print("❌ 모든 방법으로 카테고리 전체보기 버튼을 찾을 수 없습니다.")
                return False
            
            # 찾은 요소 정보 출력
            print(f"찾은 요소 정보: 태그='{overview_button.tag_name}', 클래스='{overview_button.get_attribute('class')}', 텍스트='{overview_button.text}'")
            
            # 클릭 전 클래스 상태 확인
            if overview_button.tag_name == 'li':
                before_class = overview_button.get_attribute('class')
                print(f"클릭 전 클래스 상태: {before_class}")
                
                # 이미 tree-selected 상태라면, 다른 카테고리를 먼저 클릭하여 상태 해제
                if 'tree-selected' in before_class:
                    print("⚠️ 이미 tree-selected 상태입니다. 다른 카테고리를 클릭하여 상태를 해제합니다.")
                    
                    try:
                        # 다른 카테고리 찾기 (예: 두 번째 카테고리)
                        other_categories = self.driver.find_elements(By.CSS_SELECTOR, "li.tree-node:not(.first-child)")
                        if other_categories:
                            # 첫 번째 다른 카테고리 클릭
                            other_category = other_categories[0]
                            print(f"다른 카테고리 클릭: {other_category.text}")
                            self.driver.execute_script("arguments[0].click();", other_category)
                            time.sleep(0.5)
                            
                            # 카테고리 전체보기 버튼의 상태 재확인
                            updated_class = overview_button.get_attribute('class')
                            print(f"다른 카테고리 클릭 후 상태: {updated_class}")
                            
                            if 'tree-selected' not in updated_class:
                                print("✅ tree-selected 상태가 해제되었습니다.")
                            else:
                                print("⚠️ tree-selected 상태가 여전히 유지됩니다.")
                        else:
                            print("⚠️ 다른 카테고리를 찾을 수 없습니다.")
                            
                    except Exception as e:
                        print(f"다른 카테고리 클릭 중 오류: {e}")
            
            # JavaScript로 클릭 시도
            try:
                self.driver.execute_script("arguments[0].click();", overview_button)
                print("✅ JavaScript로 카테고리 전체보기 버튼을 클릭했습니다.")
            except Exception as e:
                print(f"JavaScript 클릭 실패: {e}")
                # 일반 클릭 시도
                try:
                    overview_button.click()
                    print("✅ 일반 클릭으로 카테고리 전체보기 버튼을 클릭했습니다.")
                except Exception as click_error:
                    print(f"일반 클릭도 실패: {click_error}")
                    return False
            
            # 클릭 후 상태 변화 확인 및 대기
            time.sleep(1)
            
            if overview_button.tag_name == 'li':
                # 클릭 후 클래스 상태 확인
                after_class = overview_button.get_attribute('class')
                print(f"클릭 후 클래스 상태: {after_class}")
                
                # tree-selected 클래스가 추가되었는지 확인
                if 'tree-selected' in after_class:
                    print("✅ tree-selected 클래스가 성공적으로 추가되었습니다!")
                else:
                    print("⚠️ tree-selected 클래스가 추가되지 않았습니다. 우회 방법을 시도합니다.")
                    
                    # 우회 방법 1: 강제로 tree-selected 클래스 추가
                    try:
                        print("우회 방법 1: JavaScript로 tree-selected 클래스 강제 추가...")
                        self.driver.execute_script("arguments[0].classList.add('tree-selected');", overview_button)
                        time.sleep(0.5)
                        
                        # 강제 추가 후 상태 확인
                        forced_class = overview_button.get_attribute('class')
                        print(f"강제 클래스 추가 후 상태: {forced_class}")
                        
                        if 'tree-selected' in forced_class:
                            print("✅ JavaScript로 tree-selected 클래스가 강제 추가되었습니다!")
                        else:
                            print("⚠️ JavaScript로도 클래스 추가가 실패했습니다.")
                            
                    except Exception as force_error:
                        print(f"강제 클래스 추가 중 오류: {force_error}")
                    
                    # 우회 방법 2: 대안적인 네비게이션 (카테고리 추가 버튼 재클릭)
                    try:
                        print("우회 방법 2: 카테고리 추가 버튼 재클릭으로 우회...")
                        
                        # 현재 페이지에서 카테고리 추가 버튼을 다시 클릭하여 새 카테고리 생성 모드로 진입
                        add_button = self.driver.find_element(By.CSS_SELECTOR, "a[class*='_addCategoryView']")
                        self.driver.execute_script("arguments[0].click();", add_button)
                        print("✅ 카테고리 추가 버튼을 다시 클릭하여 새 모드로 진입")
                        time.sleep(1)
                        
                    except Exception as url_error:
                        print(f"카테고리 추가 버튼 재클릭 중 오류: {url_error}")
            
            # 클릭 후 페이지 로딩 대기
            time.sleep(2)
            
            return True
            
        except Exception as e:
            print(f"카테고리 전체보기 버튼 클릭 중 오류: {e}")
            return False
    
    def close_browser(self):
        """브라우저 종료"""
        if self.driver:
            self.driver.quit()
            print("브라우저가 종료되었습니다.")

def main():
    print("=== 네이버 블로그 카테고리 자동 생성 프로그램 ===")
    print("사용자 정보:")
    print("- 네이버 ID: kjwon0103")
    print("- 블로그 ID: appletrees1004")
    print()
    print("📝 현재는 상위 카테고리만 생성합니다. 하위 카테고리는 생성하지 않습니다.")
    print("📝 카테고리 생성 후 '카테고리 전체보기' 버튼을 클릭하여 다음 카테고리를 생성합니다.")
    print()
    
    # 카테고리 생성기 인스턴스 생성
    creator = NaverBlogCategoryCreator(headless=False)
    
    try:
        # 1. 카테고리 데이터 로드
        if not creator.load_categories():
            print("❌ 카테고리 데이터 로드 실패!")
            return
        
        # 2. 로그인 실행
        if not creator.run_login():
            print("❌ 로그인 실패!")
            return
        
        print("✅ 로그인 성공!")
        
        # 3. 카테고리 관리 페이지로 이동
        if not creator.navigate_to_category_page():
            print("❌ 카테고리 관리 페이지 접속 실패!")
            return
        
        # 4. iframe으로 전환
        if not creator.switch_to_category_frame():
            print("❌ iframe 전환 실패!")
            return
        
        print("✅ iframe 전환 성공!")
        
        # 5. 상위 카테고리 생성 (루프 방식)
        print(f"\n🚀 총 {len(creator.categories)}개의 상위 카테고리를 생성합니다...")
        
        success_count = 0
        for i, (parent_category, sub_categories) in enumerate(creator.categories.items(), 1):
            print(f"\n📝 진행률: {i}/{len(creator.categories)} ({i/len(creator.categories)*100:.1f}%)")
            
            if creator.create_single_category(parent_category):
                success_count += 1
                print(f"✅ 성공: {parent_category}")
            else:
                print(f"❌ 실패: {parent_category}")
            
            # 다음 카테고리 생성 전 최적화된 대기 시간
            if i < len(creator.categories):
                time.sleep(0.5)  # 최적화된 대기 시간
        
        print(f"\n🎉 카테고리 생성 완료!")
        print(f"✅ 성공: {success_count}개")
        print(f"❌ 실패: {len(creator.categories) - success_count}개")
        
        # 6. 생성된 카테고리 확인
        if success_count > 0:
            print("\n🔍 생성된 카테고리 확인 중...")
            creator.verify_categories()
        
    except KeyboardInterrupt:
        print("\n\n⚠️ 사용자에 의해 프로그램이 중단되었습니다.")
    except Exception as e:
        print(f"\n❌ 프로그램 실행 중 오류 발생: {e}")
    finally:
        # 브라우저 종료
        creator.close_browser()
        print("\n🔒 브라우저를 종료했습니다.")

if __name__ == "__main__":
    main()
