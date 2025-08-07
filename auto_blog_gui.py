import time
import pyperclip
import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.chrome.options import Options
import threading

class NaverBlogAutoGUI:
    def __init__(self):
        self.driver = None
        self.wait = None
        self.is_running = False
        
        # GUI 창 생성
        self.root = tk.Tk()
        self.root.title("네이버 블로그 자동화")
        self.root.geometry("600x700")
        self.root.resizable(True, True)
        
        # 스타일 설정
        style = ttk.Style()
        style.theme_use('clam')
        
        self.create_widgets()
        
    def create_widgets(self):
        """GUI 위젯 생성"""
        # 메인 프레임
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # 제목
        title_label = ttk.Label(main_frame, text="네이버 블로그 자동화", font=("Arial", 16, "bold"))
        title_label.grid(row=0, column=0, columnspan=2, pady=(0, 20))
        
        # 로그인 정보 프레임
        login_frame = ttk.LabelFrame(main_frame, text="로그인 정보", padding="10")
        login_frame.grid(row=1, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10))
        
        # 아이디
        ttk.Label(login_frame, text="아이디:").grid(row=0, column=0, sticky=tk.W, pady=5)
        self.id_entry = ttk.Entry(login_frame, width=30)
        self.id_entry.grid(row=0, column=1, sticky=(tk.W, tk.E), padx=(10, 0), pady=5)
        self.id_entry.insert(0, "")
        
        # 비밀번호
        ttk.Label(login_frame, text="비밀번호:").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.pw_entry = ttk.Entry(login_frame, width=30, show="*")
        self.pw_entry.grid(row=1, column=1, sticky=(tk.W, tk.E), padx=(10, 0), pady=5)
        self.pw_entry.insert(0, "")
        
        # 블로그 아이디
        ttk.Label(login_frame, text="블로그 아이디:").grid(row=2, column=0, sticky=tk.W, pady=5)
        self.blog_id_entry = ttk.Entry(login_frame, width=30)
        self.blog_id_entry.grid(row=2, column=1, sticky=(tk.W, tk.E), padx=(10, 0), pady=5)
        self.blog_id_entry.insert(0, "")
        
        # 블로그 글 정보 프레임
        blog_frame = ttk.LabelFrame(main_frame, text="블로그 글 정보", padding="10")
        blog_frame.grid(row=2, column=0, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 10))
        
        # 제목 입력
        ttk.Label(blog_frame, text="블로그 제목:").grid(row=0, column=0, sticky=tk.W, pady=5)
        self.blog_title_entry = ttk.Entry(blog_frame, width=50)
        self.blog_title_entry.grid(row=0, column=1, sticky=(tk.W, tk.E), padx=(10, 0), pady=5)
        self.blog_title_entry.insert(0, "")
        
        # 내용 입력
        ttk.Label(blog_frame, text="블로그 내용:").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.blog_content_text = scrolledtext.ScrolledText(blog_frame, width=50, height=15, wrap=tk.WORD)
        self.blog_content_text.grid(row=1, column=1, sticky=(tk.W, tk.E, tk.N, tk.S), padx=(10, 0), pady=5)
        self.blog_content_text.insert(tk.END, "")
        
        # 버튼 프레임
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=3, column=0, columnspan=2, pady=20)
        
        # 시작 버튼
        self.start_button = ttk.Button(button_frame, text="블로그 글 작성 시작", command=self.start_automation)
        self.start_button.pack(side=tk.LEFT, padx=5)
        
        # 중지 버튼
        self.stop_button = ttk.Button(button_frame, text="중지", command=self.stop_automation, state=tk.DISABLED)
        self.stop_button.pack(side=tk.LEFT, padx=5)
        
        # 브라우저 닫기 버튼 (초기에는 숨김)
        self.close_browser_button = ttk.Button(button_frame, text="브라우저 닫기", command=self.close_browser, state=tk.DISABLED)
        self.close_browser_button.pack(side=tk.LEFT, padx=5)
        
        # 로그 프레임
        log_frame = ttk.LabelFrame(main_frame, text="실행 로그", padding="10")
        log_frame.grid(row=4, column=0, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 10))
        
        # 로그 텍스트
        self.log_text = scrolledtext.ScrolledText(log_frame, width=70, height=10, wrap=tk.WORD)
        self.log_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # 그리드 가중치 설정
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(2, weight=1)
        login_frame.columnconfigure(1, weight=1)
        blog_frame.columnconfigure(1, weight=1)
        blog_frame.rowconfigure(1, weight=1)
        log_frame.columnconfigure(0, weight=1)
        log_frame.rowconfigure(0, weight=1)
        
    def log_message(self, message):
        """로그 메시지 추가"""
        self.log_text.insert(tk.END, f"{time.strftime('%H:%M:%S')} - {message}\n")
        self.log_text.see(tk.END)
        self.root.update()
        
    def start_automation(self):
        """자동화 시작"""
        if self.is_running:
            return
            
        # 입력값 검증
        username = self.id_entry.get().strip()
        password = self.pw_entry.get().strip()
        blog_id = self.blog_id_entry.get().strip()
        blog_title = self.blog_title_entry.get().strip()
        blog_content = self.blog_content_text.get("1.0", tk.END).strip()
        
        if not username or not password:
            messagebox.showerror("오류", "아이디와 비밀번호를 입력해주세요.")
            return
            
        if not blog_id:
            messagebox.showerror("오류", "블로그 아이디를 입력해주세요.")
            return
            
        if not blog_title:
            messagebox.showerror("오류", "블로그 제목을 입력해주세요.")
            return
            
        if not blog_content:
            messagebox.showerror("오류", "블로그 내용을 입력해주세요.")
            return
        
        # UI 상태 변경
        self.is_running = True
        self.start_button.config(state=tk.DISABLED)
        self.stop_button.config(state=tk.NORMAL)
        
        # 별도 스레드에서 자동화 실행
        self.automation_thread = threading.Thread(target=self.run_automation, 
                                                args=(username, password, blog_id, blog_title, blog_content))
        self.automation_thread.daemon = True
        self.automation_thread.start()
        
    def stop_automation(self):
        """자동화 중지"""
        self.is_running = False
        if self.driver:
            try:
                self.driver.quit()
            except:
                pass
        self.log_message("자동화가 중지되었습니다.")
        self.start_button.config(state=tk.NORMAL)
        self.stop_button.config(state=tk.DISABLED)
    
    def complete_automation(self):
        """자동화 완료 (브라우저 유지)"""
        self.is_running = False
        self.log_message("자동화가 완료되었습니다. 브라우저는 유지됩니다.")
        self.start_button.config(state=tk.NORMAL)
        self.stop_button.config(state=tk.DISABLED)
        
        # 브라우저 닫기 버튼 활성화
        self.add_close_browser_button()
    
    def add_close_browser_button(self):
        """브라우저 닫기 버튼 활성화"""
        self.close_browser_button.config(state=tk.NORMAL)
        self.log_message("브라우저 닫기 버튼이 활성화되었습니다.")
    
    def close_browser(self):
        """브라우저 닫기"""
        if self.driver:
            try:
                self.driver.quit()
                self.log_message("브라우저가 닫혔습니다.")
            except Exception as e:
                self.log_message(f"브라우저 닫기 중 오류: {e}")
            finally:
                self.driver = None
                self.close_browser_button.config(state=tk.DISABLED)
        
    def run_automation(self, username, password, blog_id, blog_title, blog_content):
        """자동화 실행"""
        try:
            self.log_message("네이버 로그인 자동화를 시작합니다...")
            
            # 드라이버 시작
            if not self.start_driver():
                return
                
            # 로그인
            if not self.run_login(username, password):
                return
                
            # 블로그 글 작성
            if not self.write_blog_post(blog_title, blog_content, blog_id):
                return
                
            self.log_message("블로그 글 작성이 완료되었습니다!")
            self.log_message("브라우저 창을 수동으로 닫으시면 됩니다.")
            messagebox.showinfo("완료", "블로그 글 작성이 완료되었습니다!\n\n브라우저 창을 수동으로 닫으시면 됩니다.")
            
            # UI 상태만 복원하고 드라이버는 유지
            self.root.after(0, self.complete_automation)
            
        except Exception as e:
            self.log_message(f"오류 발생: {e}")
            messagebox.showerror("오류", f"자동화 중 오류가 발생했습니다:\n{e}")
            # 오류 발생 시에만 드라이버 종료
            self.root.after(0, self.stop_automation)
            
    def start_driver(self):
        """Chrome 드라이버 시작"""
        try:
            self.log_message("드라이버를 시작하는 중...")
            
            # Chrome 옵션 설정
            self.options = Options()
            self.options.add_argument('--disable-blink-features=AutomationControlled')
            self.options.add_experimental_option("excludeSwitches", ["enable-automation"])
            self.options.add_experimental_option('useAutomationExtension', False)
            self.options.add_argument('--disable-dev-shm-usage')
            self.options.add_argument('--no-sandbox')
            self.options.add_argument('--disable-gpu')
            self.options.add_argument('--window-size=1200,800')
            self.options.add_argument('--disable-web-security')
            self.options.add_argument('--allow-running-insecure-content')
            self.options.add_argument('--disable-features=VizDisplayCompositor')
            self.options.add_argument('--disable-extensions')
            self.options.add_argument('--disable-plugins')
            self.options.add_argument('--disable-images')
            self.options.add_argument('--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36')
            
            # 드라이버 생성
            self.driver = webdriver.Chrome(options=self.options)
            self.wait = WebDriverWait(self.driver, 10)
            
            # 스텔스 스크립트 실행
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
            
            self.log_message("드라이버가 성공적으로 시작되었습니다.")
            return True
            
        except Exception as e:
            self.log_message(f"드라이버 시작 실패: {e}")
            return False
            
    def navigate_to_login(self):
        """네이버 로그인 페이지로 이동"""
        try:
            self.log_message("네이버 로그인 페이지로 이동 중...")
            self.driver.get("https://nid.naver.com/nidlogin.login")
            time.sleep(1.5)
            self.log_message("네이버 로그인 페이지에 접속했습니다.")
            return True
        except Exception as e:
            self.log_message(f"로그인 페이지 접속 실패: {e}")
            return False
            
    def login_with_clipboard(self, username, password):
        """클립보드를 사용한 로그인"""
        try:
            self.log_message("아이디 입력 중...")
            id_input = self.wait.until(EC.presence_of_element_located((By.ID, "id")))
            id_input.click()
            time.sleep(0.3)
            pyperclip.copy(username)
            ActionChains(self.driver).key_down(Keys.CONTROL).send_keys('v').key_up(Keys.CONTROL).perform()
            time.sleep(0.5)
            
            self.log_message("비밀번호 입력 중...")
            pw_input = self.wait.until(EC.presence_of_element_located((By.ID, "pw")))
            pw_input.click()
            time.sleep(0.3)
            pyperclip.copy(password)
            ActionChains(self.driver).key_down(Keys.CONTROL).send_keys('v').key_up(Keys.CONTROL).perform()
            time.sleep(0.5)
            
            self.log_message("로그인 정보 입력 완료")
            return True
            
        except Exception as e:
            self.log_message(f"로그인 정보 입력 실패: {e}")
            return False
            
    def click_login_button(self):
        """로그인 버튼 클릭"""
        try:
            self.log_message("로그인 버튼을 클릭합니다.")
            login_button = self.wait.until(EC.element_to_be_clickable((By.ID, "log.login")))
            login_button.click()
            time.sleep(1.5)
            return True
        except Exception as e:
            self.log_message(f"로그인 버튼 클릭 실패: {e}")
            return False
            
    def check_captcha(self):
        """캡챠 확인"""
        try:
            page_source = self.driver.page_source.lower()
            if 'captcha' in page_source:
                return True
                
            # iframe 확인
            iframes = self.driver.find_elements(By.TAG_NAME, "iframe")
            for iframe in iframes:
                try:
                    iframe_src = iframe.get_attribute("src")
                    if iframe_src and "captcha" in iframe_src.lower():
                        return True
                except:
                    continue
                    
            return False
        except:
            return False
            
    def handle_captcha(self):
        """캡챠 처리"""
        try:
            self.log_message("캡챠가 감지되었습니다. 수동으로 입력해주세요.")
            messagebox.showinfo("캡챠", "캡챠가 나타났습니다. 수동으로 입력해주세요.")
            
            # 사용자 입력 대기
            input("캡챠 입력 완료 후 Enter를 눌러주세요: ")
            return True
        except:
            return False
            
    def check_login_success(self):
        """로그인 성공 확인"""
        try:
            if self.check_captcha():
                return self.handle_captcha()
                
            current_url = self.driver.current_url
            self.log_message(f"현재 URL: {current_url}")
            
            if "naver.com" in current_url and "nid.naver.com" not in current_url:
                self.log_message("로그인이 성공적으로 완료되었습니다!")
                return True
            else:
                self.log_message("로그인에 실패했습니다.")
                return False
                
        except Exception as e:
            self.log_message(f"로그인 확인 중 오류: {e}")
            return False
            
    def run_login(self, username, password):
        """로그인 프로세스 실행"""
        try:
            if not self.navigate_to_login():
                return False
                
            if not self.login_with_clipboard(username, password):
                return False
                
            if not self.click_login_button():
                return False
                
            if not self.check_login_success():
                return False
                
            self.log_message("로그인 프로세스가 완료되었습니다.")
            return True
            
        except Exception as e:
            self.log_message(f"로그인 프로세스 실패: {e}")
            return False
            
    def navigate_to_blog_write(self, username):
        """블로그 글쓰기 페이지로 이동"""
        try:
            self.log_message("블로그 글쓰기 페이지로 이동 중...")
            blog_url = f"https://blog.naver.com/{username}?Redirect=Write&"
            self.driver.get(blog_url)
            time.sleep(2)
            
            current_url = self.driver.current_url
            self.log_message(f"현재 URL: {current_url}")
            
            if "blog.naver.com" in current_url and "Write" in current_url:
                self.log_message("블로그 글쓰기 페이지에 성공적으로 접속했습니다!")
                
                # iframe으로 전환
                self.switch_to_blog_frame()
                
                # 팝업 및 도움말 패널 닫기
                self.close_popups_and_help()
                
                return True
            else:
                self.log_message("블로그 글쓰기 페이지 접속에 실패했습니다.")
                return False
                
        except Exception as e:
            self.log_message(f"블로그 글쓰기 페이지 접속 실패: {e}")
            return False
            
    def switch_to_blog_frame(self):
        """블로그 글쓰기 iframe으로 전환"""
        try:
            self.log_message("블로그 글쓰기 iframe으로 전환 중...")
            
            iframe = self.wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "#mainFrame")))
            self.driver.switch_to.frame(iframe)
            self.log_message("iframe으로 성공적으로 전환되었습니다.")
            
            time.sleep(1)
            return True
            
        except Exception as e:
            self.log_message(f"iframe 전환 실패: {e}")
            return False
            
    def close_popups_and_help(self):
        """팝업 및 도움말 패널 닫기"""
        try:
            self.log_message("팝업 및 도움말 패널 확인 중...")
            
            # 팝업 취소 버튼 닫기
            try:
                popup_cancel = self.driver.find_element(By.CSS_SELECTOR, ".se-popup-button-cancel")
                if popup_cancel.is_displayed():
                    self.log_message("팝업 취소 버튼을 클릭합니다.")
                    popup_cancel.click()
                    time.sleep(0.5)
            except:
                self.log_message("팝업 취소 버튼이 없습니다.")
            
            # 도움말 패널 닫기 버튼 닫기
            try:
                help_close = self.driver.find_element(By.CSS_SELECTOR, ".se-help-panel-close-button")
                if help_close.is_displayed():
                    self.log_message("도움말 패널 닫기 버튼을 클릭합니다.")
                    help_close.click()
                    time.sleep(0.5)
            except:
                self.log_message("도움말 패널 닫기 버튼이 없습니다.")
            
            self.log_message("팝업 및 도움말 패널 처리 완료")
            return True
            
        except Exception as e:
            self.log_message(f"팝업 및 도움말 패널 처리 중 오류: {e}")
            return False
            
    def enter_blog_title(self, title):
        """블로그 제목 입력"""
        try:
            self.log_message("블로그 제목 입력 중...")
            
            title_field = self.wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, ".se-section-documentTitle")))
            self.log_message("제목 입력 필드를 찾았습니다.")
            
            title_field.click()
            time.sleep(0.5)
            
            # ActionChains로 0.01초에 1글자씩 입력
            actions = ActionChains(self.driver)
            
            for char in title:
                actions.send_keys(char)
                actions.pause(0.01)
            
            actions.perform()
            self.log_message(f"제목 '{title}'을 성공적으로 입력했습니다.")
            return True
            
        except Exception as e:
            self.log_message(f"제목 입력 중 오류: {e}")
            return False
            
    def enter_blog_content(self, content):
        """블로그 내용 입력"""
        try:
            self.log_message("블로그 내용 입력 중...")
            
            content_field = self.wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, ".se-section-text")))
            self.log_message("내용 입력 필드를 찾았습니다.")
            
            content_field.click()
            time.sleep(0.5)
            
            # ActionChains로 0.01초에 1글자씩 입력
            actions = ActionChains(self.driver)
            
            for char in content:
                actions.send_keys(char)
                actions.pause(0.01)
            
            actions.perform()
            self.log_message("내용을 성공적으로 입력했습니다.")
            
            # 저장 버튼 클릭
            self.click_save_button()
            
            return True
            
        except Exception as e:
            self.log_message(f"내용 입력 중 오류: {e}")
            return False
            
    def click_save_button(self):
        """저장 버튼 클릭"""
        try:
            self.log_message("저장 버튼 클릭 중...")
            
            save_button = self.wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, ".save_btn__bzc5B")))
            self.log_message("저장 버튼을 찾았습니다.")
            
            save_button.click()
            time.sleep(1)
            
            self.log_message("저장 버튼을 성공적으로 클릭했습니다.")
            return True
            
        except Exception as e:
            self.log_message(f"저장 버튼 클릭 중 오류: {e}")
            return False
            
    def write_blog_post(self, title, content, blog_id):
        """블로그 글 작성"""
        try:
            if not self.navigate_to_blog_write(blog_id):
                return False
                
            if not self.enter_blog_title(title):
                return False
                
            if not self.enter_blog_content(content):
                return False
                
            self.log_message("블로그 글 작성이 완료되었습니다!")
            return True
            
        except Exception as e:
            self.log_message(f"블로그 글 작성 실패: {e}")
            return False
            
    def run(self):
        """GUI 실행"""
        self.root.mainloop()

def main():
    app = NaverBlogAutoGUI()
    app.run()

if __name__ == "__main__":
    main() 