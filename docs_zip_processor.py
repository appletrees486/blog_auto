import zipfile
import os
import json
from pathlib import Path
from docx import Document
from datetime import datetime

class DocsZipProcessor:
    """docs 폴더의 zip 파일을 처리하는 클래스"""
    
    def __init__(self, docs_folder="docs"):
        self.docs_folder = docs_folder
        self.extracted_folder = os.path.join(docs_folder, "extracted")
        
    def find_all_zip_files(self):
        """docs 폴더에서 모든 zip 파일을 찾습니다."""
        try:
            if not os.path.exists(self.docs_folder):
                print(f"❌ docs 폴더가 존재하지 않습니다: {self.docs_folder}")
                return []
            
            zip_files = []
            for file in os.listdir(self.docs_folder):
                if file.endswith('.zip'):
                    file_path = os.path.join(self.docs_folder, file)
                    file_time = os.path.getmtime(file_path)
                    zip_files.append((file_path, file_time, file))
            
            if not zip_files:
                print("❌ docs 폴더에 zip 파일이 없습니다.")
                return []
            
            # 최신 파일 순으로 정렬
            zip_files.sort(key=lambda x: x[1], reverse=True)
            
            print(f"✅ 총 {len(zip_files)}개의 zip 파일 발견:")
            for i, (file_path, file_time, file) in enumerate(zip_files, 1):
                print(f"   {i}. {file}")
            
            return [file_path for file_path, _, _ in zip_files]
            
        except Exception as e:
            print(f"❌ zip 파일 검색 중 오류: {e}")
            return []
    
    def find_latest_zip_file(self):
        """docs 폴더에서 가장 최근의 zip 파일을 찾습니다."""
        zip_files = self.find_all_zip_files()
        if zip_files:
            latest_zip = zip_files[0]
            print(f"✅ 최신 zip 파일 선택: {os.path.basename(latest_zip)}")
            return latest_zip
        return None
    
    def extract_zip_file(self, zip_path):
        """zip 파일을 압축 해제합니다."""
        try:
            print(f"📦 zip 파일 압축 해제 중: {os.path.basename(zip_path)}")
            
            # 압축 해제 폴더 생성
            os.makedirs(self.extracted_folder, exist_ok=True)
            
            # 기존 압축 해제 폴더 정리
            if os.path.exists(self.extracted_folder):
                import shutil
                shutil.rmtree(self.extracted_folder)
                os.makedirs(self.extracted_folder, exist_ok=True)
            
            # zip 파일 압축 해제 (한글 파일명 인코딩 문제 해결)
            with zipfile.ZipFile(zip_path, 'r') as zip_ref:
                # 파일명 인코딩을 위한 정보 리스트 추출
                for file_info in zip_ref.infolist():
                    # 파일명 인코딩 처리
                    try:
                        # CP949로 인코딩된 파일명을 UTF-8로 디코딩 시도
                        filename = file_info.filename.encode('cp437').decode('cp949')
                    except (UnicodeDecodeError, UnicodeEncodeError):
                        try:
                            # UTF-8로 디코딩 시도
                            filename = file_info.filename.encode('cp437').decode('utf-8')
                        except (UnicodeDecodeError, UnicodeEncodeError):
                            # 모든 시도 실패 시 원본 파일명 사용
                            filename = file_info.filename
                    
                    # 파일명 업데이트
                    file_info.filename = filename
                    
                    # 파일 추출
                    zip_ref.extract(file_info, self.extracted_folder)
            
            print(f"✅ 압축 해제 완료: {self.extracted_folder}")
            return True
            
        except Exception as e:
            print(f"❌ zip 파일 압축 해제 실패: {e}")
            # 인코딩 문제로 실패한 경우, 기본 방법으로 재시도
            try:
                print("🔄 기본 방법으로 재시도 중...")
                with zipfile.ZipFile(zip_path, 'r') as zip_ref:
                    zip_ref.extractall(self.extracted_folder)
                print(f"✅ 기본 방법으로 압축 해제 완료: {self.extracted_folder}")
                return True
            except Exception as e2:
                print(f"❌ 기본 방법으로도 압축 해제 실패: {e2}")
                return False
    
    def find_docx_files(self):
        """압축 해제된 폴더에서 docx 파일들을 찾습니다."""
        try:
            print("📄 docx 파일 검색 중...")
            
            summary_file = None
            total_file = None
            tag_file = None
            
            def safe_listdir(folder_path):
                """폴더 내 파일 목록을 안전하게 가져오는 함수"""
                try:
                    return os.listdir(folder_path)
                except UnicodeDecodeError:
                    # 인코딩 문제가 있는 경우 다른 방법으로 시도
                    import glob
                    return [os.path.basename(f) for f in glob.glob(os.path.join(folder_path, "*"))]
            
            # summary_analysis 폴더에서 파일 찾기
            summary_folder = os.path.join(self.extracted_folder, "summary_analysis")
            if os.path.exists(summary_folder):
                files = safe_listdir(summary_folder)
                for file in files:
                    if file.endswith('.docx'):
                        summary_file = os.path.join(summary_folder, file)
                        print(f"✅ summary 파일 발견: {file}")
                        break
            
            # total_analysis 폴더에서 파일 찾기
            total_folder = os.path.join(self.extracted_folder, "total_analysis")
            if os.path.exists(total_folder):
                files = safe_listdir(total_folder)
                for file in files:
                    if file.endswith('.docx'):
                        total_file = os.path.join(total_folder, file)
                        print(f"✅ total 파일 발견: {file}")
                        break
            
            # tag.docx 파일 찾기 (루트 폴더에서)
            files = safe_listdir(self.extracted_folder)
            for file in files:
                if file.lower() == 'tag.docx':
                    tag_file = os.path.join(self.extracted_folder, file)
                    print(f"✅ tag 파일 발견: {file}")
                    break
            
            if not summary_file:
                print("❌ summary_analysis 폴더에 docx 파일이 없습니다.")
            
            if not total_file:
                print("❌ total_analysis 폴더에 docx 파일이 없습니다.")
            
            if not tag_file:
                print("⚠️ tag.docx 파일이 없습니다. 태그 기능을 사용할 수 없습니다.")
            
            return summary_file, total_file, tag_file
            
        except Exception as e:
            print(f"❌ docx 파일 검색 중 오류: {e}")
            return None, None, None
    
    def read_docx_content(self, docx_path):
        """docx 파일의 내용을 읽어서 반환합니다."""
        try:
            print(f"📖 docx 파일 읽기 중: {os.path.basename(docx_path)}")
            
            doc = Document(docx_path)
            
            # 제목 추출 (첫 번째 단락)
            title = ""
            if doc.paragraphs:
                title = doc.paragraphs[0].text.strip()
            
            # 전체 텍스트 내용 (제목 제외)
            content = ""
            tables = []
            
            # 첫 번째 단락(제목)을 제외하고 나머지 단락들만 처리
            for i, para in enumerate(doc.paragraphs):
                text = para.text.strip()
                if text and i > 0:  # 첫 번째 단락(제목)은 제외
                    content += text + "\n"
            
            # 테이블 데이터 추출
            for table in doc.tables:
                table_data = []
                for row in table.rows:
                    row_data = []
                    for cell in row.cells:
                        cell_text = cell.text.strip()
                        row_data.append(cell_text)
                    table_data.append(row_data)
                tables.append(table_data)
            
            print(f"✅ docx 파일 읽기 완료: 제목='{title}', 단락={len(doc.paragraphs)}개, 표={len(tables)}개")
            print(f"   - 제목 제외한 본문 길이: {len(content)} 문자")
            
            return {
                'title': title,
                'content': content,
                'tables': tables,
                'file_path': docx_path
            }
            
        except Exception as e:
            print(f"❌ docx 파일 읽기 실패: {e}")
            return None
    
    def read_tag_file(self, tag_path):
        """tag.docx 파일에서 태그를 읽어서 쉼표로 구분된 문자열로 반환합니다."""
        try:
            print(f"🏷️ tag 파일 읽기 중: {os.path.basename(tag_path)}")
            
            doc = Document(tag_path)
            
            # 전체 텍스트 내용 추출
            content = ""
            for para in doc.paragraphs:
                text = para.text.strip()
                if text:
                    content += text + " "
            
            # 공백 제거 및 정리
            content = content.strip()
            
            # 쉼표로 구분된 태그들을 정리
            if content:
                # 쉼표로 분리하고 각 태그의 앞뒤 공백 제거
                tags = [tag.strip() for tag in content.split(',') if tag.strip()]
                tags_text = ', '.join(tags)
                print(f"✅ 태그 추출 완료: {len(tags)}개 태그")
                print(f"   - 태그: {tags_text}")
                return tags_text
            else:
                print("⚠️ tag 파일에 내용이 없습니다.")
                return ""
            
        except Exception as e:
            print(f"❌ tag 파일 읽기 실패: {e}")
            return ""
    
    def process_single_zip_file(self, zip_path):
        """단일 zip 파일을 처리하여 블로그 포스트 데이터를 생성합니다."""
        try:
            print(f"🚀 zip 파일 처리 시작: {os.path.basename(zip_path)}")
            
            # 1. zip 파일 압축 해제
            if not self.extract_zip_file(zip_path):
                return None
            
            # 2. docx 파일들 찾기
            summary_file, total_file, tag_file = self.find_docx_files()
            if not summary_file:
                print("❌ summary 파일이 없어서 처리할 수 없습니다.")
                return None
            
            # 3. summary 파일 읽기 (블로그 글용)
            summary_data = self.read_docx_content(summary_file)
            if not summary_data:
                return None
            
            # 4. tag 파일 읽기 (태그용)
            tags = ""
            if tag_file:
                tags = self.read_tag_file(tag_file)
            
            # 5. 블로그 포스트 데이터 생성
            blog_post = {
                'title': summary_data['title'],
                'content': summary_data['content'],
                'tables': summary_data['tables'],
                'attachment_file': total_file,  # 첨부파일 경로
                'tags': tags,  # 태그 추가
                'zip_filename': os.path.basename(zip_path),  # ZIP 파일명 추가
                'created_at': datetime.now().isoformat()
            }
            
            print("✅ zip 파일 처리 완료!")
            print(f"   - 블로그 제목: {blog_post['title']}")
            print(f"   - 첨부파일: {os.path.basename(blog_post['attachment_file']) if blog_post['attachment_file'] else '없음'}")
            
            return blog_post
            
        except Exception as e:
            print(f"❌ zip 파일 처리 중 오류: {e}")
            return None
    
    def process_zip_file(self):
        """zip 파일을 처리하여 블로그 포스트 데이터를 생성합니다. (기존 호환성 유지)"""
        try:
            print("🚀 docs zip 파일 처리 시작...")
            
            # 1. 최신 zip 파일 찾기
            zip_path = self.find_latest_zip_file()
            if not zip_path:
                return None
            
            # 2. 단일 zip 파일 처리
            return self.process_single_zip_file(zip_path)
            
        except Exception as e:
            print(f"❌ zip 파일 처리 중 오류: {e}")
            return None
    
    def process_all_zip_files(self):
        """모든 zip 파일을 처리하여 블로그 포스트 데이터 리스트를 생성합니다."""
        try:
            print("🚀 docs 폴더의 모든 zip 파일 batch 처리 시작...")
            
            # 1. 모든 zip 파일 찾기
            zip_files = self.find_all_zip_files()
            if not zip_files:
                print("❌ 처리할 zip 파일이 없습니다.")
                return []
            
            # 2. 각 zip 파일을 순서대로 처리
            blog_posts = []
            for i, zip_path in enumerate(zip_files, 1):
                print(f"\n📦 [{i}/{len(zip_files)}] 처리 중: {os.path.basename(zip_path)}")
                
                try:
                    # 단일 zip 파일 처리
                    blog_post = self.process_single_zip_file(zip_path)
                    if blog_post:
                        blog_posts.append(blog_post)
                        print(f"✅ [{i}/{len(zip_files)}] 처리 완료: {blog_post['title']}")
                    else:
                        print(f"❌ [{i}/{len(zip_files)}] 처리 실패: {os.path.basename(zip_path)}")
                except Exception as e:
                    print(f"❌ [{i}/{len(zip_files)}] 처리 중 오류: {e}")
                finally:
                    # 각 파일 처리 후 임시 파일 정리 (성공/실패 관계없이)
                    self.cleanup_extracted_files()
            
            print(f"\n🎉 batch 처리 완료! 총 {len(blog_posts)}개 포스트 생성")
            return blog_posts
            
        except Exception as e:
            print(f"❌ batch 처리 중 오류: {e}")
            return []
    
    def cleanup_extracted_files(self):
        """압축 해제된 임시 파일들을 정리합니다."""
        try:
            if os.path.exists(self.extracted_folder):
                import shutil
                shutil.rmtree(self.extracted_folder)
                print("🧹 임시 파일 정리 완료")
        except Exception as e:
            print(f"⚠️ 임시 파일 정리 중 오류: {e}")

if __name__ == "__main__":
    # 테스트
    processor = DocsZipProcessor()
    result = processor.process_zip_file()
    if result:
        print("처리 결과:")
        print(f"제목: {result['title']}")
        print(f"내용 길이: {len(result['content'])} 문자")
        print(f"표 개수: {len(result['tables'])}개")
        print(f"첨부파일: {result['attachment_file']}")
