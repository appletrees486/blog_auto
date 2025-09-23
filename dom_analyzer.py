#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import requests
from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
import time
import json

class DOMAnalyzer:
    def __init__(self):
        self.driver = None
        
    def analyze_url_with_requests(self, url):
        """requests + BeautifulSoup으로 DOM 분석 (정적 페이지용)"""
        try:
            print(f"URL 분석 중: {url}")
            
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
            }
            
            response = requests.get(url, headers=headers, timeout=10)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # 기본 정보
            result = {
                'url': url,
                'title': soup.title.string if soup.title else 'No title',
                'status_code': response.status_code,
                'content_length': len(response.content),
                'elements': {}
            }
            
            # 주요 요소들 분석
            result['elements']['headings'] = self._analyze_headings(soup)
            result['elements']['forms'] = self._analyze_forms(soup)
            result['elements']['tables'] = self._analyze_tables(soup)
            result['elements']['links'] = self._analyze_links(soup)
            result['elements']['images'] = self._analyze_images(soup)
            result['elements']['scripts'] = self._analyze_scripts(soup)
            
            return result
            
        except Exception as e:
            return {'error': str(e), 'url': url}
    
    def analyze_url_with_selenium(self, url, wait_time=5):
        """Selenium으로 DOM 분석 (동적 페이지용)"""
        try:
            print(f"Selenium으로 URL 분석 중: {url}")
            
            # Chrome 옵션 설정
            chrome_options = webdriver.ChromeOptions()
            chrome_options.add_argument('--headless')  # 헤드리스 모드
            chrome_options.add_argument('--no-sandbox')
            chrome_options.add_argument('--disable-dev-shm-usage')
            chrome_options.add_argument('--disable-gpu')
            chrome_options.add_argument('--window-size=1920,1080')
            
            # 드라이버 초기화
            service = Service(ChromeDriverManager().install())
            self.driver = webdriver.Chrome(service=service, options=chrome_options)
            
            # 페이지 로드
            self.driver.get(url)
            time.sleep(wait_time)  # 페이지 로딩 대기
            
            # iframe 분석 및 전환
            iframe_result = self._analyze_and_switch_to_iframe()
            
            # 기본 정보
            result = {
                'url': url,
                'title': self.driver.title,
                'current_url': self.driver.current_url,
                'page_source_length': len(self.driver.page_source),
                'iframe_analysis': iframe_result,
                'elements': {}
            }
            
            # 주요 요소들 분석
            result['elements']['headings'] = self._analyze_headings_selenium()
            result['elements']['forms'] = self._analyze_forms_selenium()
            result['elements']['tables'] = self._analyze_tables_selenium()
            result['elements']['links'] = self._analyze_links_selenium()
            result['elements']['images'] = self._analyze_images_selenium()
            result['elements']['buttons'] = self._analyze_buttons_selenium()
            result['elements']['inputs'] = self._analyze_inputs_selenium()
            
            # 특별한 요소들 (네이버 블로그 에디터 관련)
            result['elements']['naver_editor'] = self._analyze_naver_editor()
            
            return result
            
        except Exception as e:
            return {'error': str(e), 'url': url}
        finally:
            if self.driver:
                self.driver.quit()
    
    def _analyze_headings(self, soup):
        """제목 태그 분석"""
        headings = {}
        for i in range(1, 7):
            h_tags = soup.find_all(f'h{i}')
            headings[f'h{i}'] = [{'text': h.get_text().strip(), 'id': h.get('id'), 'class': h.get('class')} for h in h_tags]
        return headings
    
    def _analyze_forms(self, soup):
        """폼 요소 분석"""
        forms = soup.find_all('form')
        return [{'action': form.get('action'), 'method': form.get('method'), 'id': form.get('id')} for form in forms]
    
    def _analyze_tables(self, soup):
        """테이블 분석"""
        tables = soup.find_all('table')
        result = []
        for table in tables:
            rows = table.find_all('tr')
            result.append({
                'rows': len(rows),
                'class': table.get('class'),
                'id': table.get('id')
            })
        return result
    
    def _analyze_links(self, soup):
        """링크 분석"""
        links = soup.find_all('a')
        return [{'href': link.get('href'), 'text': link.get_text().strip()[:50]} for link in links[:20]]  # 처음 20개만
    
    def _analyze_images(self, soup):
        """이미지 분석"""
        images = soup.find_all('img')
        return [{'src': img.get('src'), 'alt': img.get('alt')} for img in images[:10]]  # 처음 10개만
    
    def _analyze_scripts(self, soup):
        """스크립트 분석"""
        scripts = soup.find_all('script')
        return [{'src': script.get('src'), 'type': script.get('type')} for script in scripts[:10]]
    
    # Selenium용 분석 메서드들
    def _analyze_headings_selenium(self):
        """Selenium으로 제목 태그 분석"""
        headings = {}
        for i in range(1, 7):
            try:
                elements = self.driver.find_elements(By.TAG_NAME, f'h{i}')
                headings[f'h{i}'] = [{'text': el.text, 'id': el.get_attribute('id'), 'class': el.get_attribute('class')} for el in elements]
            except:
                headings[f'h{i}'] = []
        return headings
    
    def _analyze_forms_selenium(self):
        """Selenium으로 폼 분석"""
        try:
            forms = self.driver.find_elements(By.TAG_NAME, 'form')
            return [{'action': form.get_attribute('action'), 'method': form.get_attribute('method'), 'id': form.get_attribute('id')} for form in forms]
        except:
            return []
    
    def _analyze_tables_selenium(self):
        """Selenium으로 테이블 분석"""
        try:
            tables = self.driver.find_elements(By.TAG_NAME, 'table')
            result = []
            for table in tables:
                rows = table.find_elements(By.TAG_NAME, 'tr')
                result.append({
                    'rows': len(rows),
                    'class': table.get_attribute('class'),
                    'id': table.get_attribute('id')
                })
            return result
        except:
            return []
    
    def _analyze_links_selenium(self):
        """Selenium으로 링크 분석"""
        try:
            links = self.driver.find_elements(By.TAG_NAME, 'a')
            return [{'href': link.get_attribute('href'), 'text': link.text[:50]} for link in links[:20]]
        except:
            return []
    
    def _analyze_images_selenium(self):
        """Selenium으로 이미지 분석"""
        try:
            images = self.driver.find_elements(By.TAG_NAME, 'img')
            return [{'src': img.get_attribute('src'), 'alt': img.get_attribute('alt')} for img in images[:10]]
        except:
            return []
    
    def _analyze_buttons_selenium(self):
        """Selenium으로 버튼 분석"""
        try:
            buttons = self.driver.find_elements(By.TAG_NAME, 'button')
            return [{'text': btn.text, 'id': btn.get_attribute('id'), 'class': btn.get_attribute('class')} for btn in buttons[:10]]
        except:
            return []
    
    def _analyze_inputs_selenium(self):
        """Selenium으로 입력 요소 분석"""
        try:
            inputs = self.driver.find_elements(By.TAG_NAME, 'input')
            return [{'type': inp.get_attribute('type'), 'id': inp.get_attribute('id'), 'class': inp.get_attribute('class')} for inp in inputs[:10]]
        except:
            return []
    
    def _analyze_and_switch_to_iframe(self):
        """iframe 분석 및 전환"""
        try:
            print("iframe 분석 중...")
            
            # 모든 iframe 찾기
            iframes = self.driver.find_elements(By.TAG_NAME, 'iframe')
            print(f"발견된 iframe 수: {len(iframes)}")
            
            iframe_info = []
            for i, iframe in enumerate(iframes):
                src = iframe.get_attribute('src')
                name = iframe.get_attribute('name')
                id_attr = iframe.get_attribute('id')
                
                info = {
                    'index': i,
                    'src': src,
                    'name': name,
                    'id': id_attr
                }
                iframe_info.append(info)
                print(f"iframe {i}: src={src}, name={name}, id={id_attr}")
            
            # 네이버 블로그 iframe 찾기 및 전환
            for i, iframe in enumerate(iframes):
                src = iframe.get_attribute('src')
                if src and ('blog.naver.com' in src or 'se2.naver.net' in src):
                    print(f"네이버 블로그 iframe 발견: {src}")
                    try:
                        self.driver.switch_to.frame(iframe)
                        print(f"iframe {i}로 전환 성공")
                        
                        # iframe 내부에서 실제 콘텐츠 확인
                        iframe_content = {
                            'switched_to': i,
                            'iframe_url': src,
                            'content_elements': self._analyze_iframe_content()
                        }
                        
                        return {
                            'iframes_found': iframe_info,
                            'switched_to_iframe': iframe_content
                        }
                        
                    except Exception as e:
                        print(f"iframe {i} 전환 실패: {e}")
                        continue
            
            # iframe 전환 실패 시 원래 프레임으로 돌아가기
            self.driver.switch_to.default_content()
            
            return {
                'iframes_found': iframe_info,
                'switched_to_iframe': None,
                'error': '적절한 iframe을 찾지 못했습니다.'
            }
            
        except Exception as e:
            return {'error': f'iframe 분석 중 오류: {e}'}
    
    def _analyze_iframe_content(self):
        """iframe 내부 콘텐츠 분석"""
        try:
            print("iframe 내부 콘텐츠 분석 중...")
            
            # 에디터 관련 요소들 찾기
            editor_elements = {
                'se-components-wrap': self.driver.find_elements(By.CLASS_NAME, 'se-components-wrap'),
                'se-component': self.driver.find_elements(By.CLASS_NAME, 'se-component'),
                'se-table-content': self.driver.find_elements(By.CLASS_NAME, 'se-table-content'),
                'se-module-text': self.driver.find_elements(By.CLASS_NAME, 'se-module-text'),
                'se-text-paragraph': self.driver.find_elements(By.CLASS_NAME, 'se-text-paragraph')
            }
            
            result = {}
            for key, elements in editor_elements.items():
                result[key] = {
                    'count': len(elements),
                    'sample_ids': [el.get_attribute('id') for el in elements[:3]],  # 처음 3개 ID만
                    'sample_texts': [el.text[:100] for el in elements[:3] if el.text]  # 처음 3개 텍스트 샘플
                }
                print(f"{key}: {len(elements)}개 발견")
            
            # 표 내용 상세 분석
            if result['se-table-content']['count'] > 0:
                result['table_details'] = self._analyze_table_details()
            
            # 텍스트 내용 상세 분석
            if result['se-text-paragraph']['count'] > 0:
                result['text_details'] = self._analyze_text_details()
            
            return result
            
        except Exception as e:
            return {'error': f'iframe 콘텐츠 분석 중 오류: {e}'}
    
    def _analyze_table_details(self):
        """표 상세 분석"""
        try:
            tables = self.driver.find_elements(By.CLASS_NAME, 'se-table-content')
            table_details = []
            
            for i, table in enumerate(tables):
                rows = table.find_elements(By.TAG_NAME, 'tr')
                row_data = []
                
                for j, row in enumerate(rows):
                    cells = row.find_elements(By.TAG_NAME, 'td')
                    cell_data = []
                    
                    for k, cell in enumerate(cells):
                        cell_text = cell.text.strip()
                        cell_data.append({
                            'column': k,
                            'text': cell_text,
                            'has_content': bool(cell_text)
                        })
                    
                    row_data.append({
                        'row': j,
                        'cells': cell_data,
                        'cell_count': len(cells)
                    })
                
                table_details.append({
                    'table_index': i,
                    'rows': row_data,
                    'total_rows': len(rows)
                })
            
            return table_details
            
        except Exception as e:
            return {'error': f'표 상세 분석 중 오류: {e}'}
    
    def _analyze_text_details(self):
        """텍스트 상세 분석"""
        try:
            paragraphs = self.driver.find_elements(By.CLASS_NAME, 'se-text-paragraph')
            text_details = []
            
            for i, para in enumerate(paragraphs):
                text = para.text.strip()
                if text:  # 빈 텍스트가 아닌 경우만
                    text_details.append({
                        'paragraph_index': i,
                        'text': text,
                        'length': len(text),
                        'is_heading': any(text.startswith(f'## {emoji}') for emoji in ['📊', '📈', '🤖'])
                    })
            
            return text_details
            
        except Exception as e:
            return {'error': f'텍스트 상세 분석 중 오류: {e}'}
    
    def _analyze_naver_editor(self):
        """네이버 블로그 에디터 특화 분석"""
        try:
            result = {}
            
            # 에디터 관련 요소들 찾기
            editor_elements = {
                'se-components-wrap': self.driver.find_elements(By.CLASS_NAME, 'se-components-wrap'),
                'se-component': self.driver.find_elements(By.CLASS_NAME, 'se-component'),
                'se-table-content': self.driver.find_elements(By.CLASS_NAME, 'se-table-content'),
                'se-module-text': self.driver.find_elements(By.CLASS_NAME, 'se-module-text'),
                'se-text-paragraph': self.driver.find_elements(By.CLASS_NAME, 'se-text-paragraph')
            }
            
            for key, elements in editor_elements.items():
                result[key] = {
                    'count': len(elements),
                    'sample_ids': [el.get_attribute('id') for el in elements[:3]]  # 처음 3개 ID만
                }
            
            return result
            
        except Exception as e:
            return {'error': str(e)}
    
    def save_analysis_result(self, result, filename='dom_analysis_result.json'):
        """분석 결과를 JSON 파일로 저장"""
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(result, f, ensure_ascii=False, indent=2)
            print(f"분석 결과가 {filename}에 저장되었습니다.")
        except Exception as e:
            print(f"결과 저장 중 오류: {e}")

def main():
    analyzer = DOMAnalyzer()
    
    # 사용 예시
    url = input("분석할 URL을 입력하세요: ").strip()
    if not url:
        print("URL이 입력되지 않았습니다.")
        return
    
    # http:// 또는 https://가 없으면 추가
    if not url.startswith(('http://', 'https://')):
        url = 'https://' + url
    
    print("\n=== DOM 분석 시작 ===")
    
    # 1. requests + BeautifulSoup으로 분석 (빠름, 정적 페이지용)
    print("\n1. 정적 분석 (requests + BeautifulSoup)")
    static_result = analyzer.analyze_url_with_requests(url)
    
    # 2. Selenium으로 분석 (느림, 동적 페이지용)
    print("\n2. 동적 분석 (Selenium)")
    dynamic_result = analyzer.analyze_url_with_selenium(url)
    
    # 결과 출력
    print("\n=== 분석 결과 ===")
    print(f"URL: {url}")
    
    if 'error' not in static_result:
        print(f"제목: {static_result['title']}")
        print(f"상태 코드: {static_result['status_code']}")
        print(f"콘텐츠 길이: {static_result['content_length']} bytes")
        
        print("\n--- 정적 분석 결과 ---")
        for element_type, elements in static_result['elements'].items():
            if isinstance(elements, dict):
                print(f"{element_type}: {len(elements)} 종류")
            else:
                print(f"{element_type}: {len(elements)}개")
    
    if 'error' not in dynamic_result:
        print(f"\n현재 URL: {dynamic_result['current_url']}")
        print(f"페이지 소스 길이: {dynamic_result['page_source_length']} bytes")
        
        print("\n--- 동적 분석 결과 ---")
        for element_type, elements in dynamic_result['elements'].items():
            if isinstance(elements, dict):
                if 'count' in elements:
                    print(f"{element_type}: {elements['count']}개")
                else:
                    print(f"{element_type}: {len(elements)} 종류")
            else:
                print(f"{element_type}: {len(elements)}개")
        
        # 네이버 에디터 특화 분석 결과
        if 'naver_editor' in dynamic_result['elements']:
            print("\n--- 네이버 에디터 분석 ---")
            editor_data = dynamic_result['elements']['naver_editor']
            for key, data in editor_data.items():
                if isinstance(data, dict) and 'count' in data:
                    print(f"{key}: {data['count']}개")
    
    # 결과 저장
    combined_result = {
        'url': url,
        'static_analysis': static_result,
        'dynamic_analysis': dynamic_result,
        'analysis_time': time.strftime('%Y-%m-%d %H:%M:%S')
    }
    
    analyzer.save_analysis_result(combined_result)

if __name__ == "__main__":
    main()
