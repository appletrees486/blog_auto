#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Docs 문서 분석 및 블로그 포스트 변환 스크립트
"""

import os
import re
import json
from datetime import datetime
from docx import Document
from pathlib import Path

class DocsAnalyzer:
    def __init__(self, docs_folder="docs"):
        self.docs_folder = docs_folder
        self.analyzed_posts = []
        
    def get_docx_files(self):
        """docs 폴더에서 모든 .docx 파일을 찾습니다."""
        docs_path = Path(self.docs_folder)
        if not docs_path.exists():
            print(f"❌ {self.docs_folder} 폴더가 존재하지 않습니다.")
            return []
        
        docx_files = list(docs_path.glob("*.docx"))
        print(f"📁 {len(docx_files)}개의 .docx 파일을 찾았습니다.")
        return docx_files
    
    def extract_text_from_docx(self, file_path):
        """Word 문서에서 텍스트를 추출합니다."""
        try:
            doc = Document(file_path)
            text_content = []
            
            # 첫 번째 단락(제목)을 제외하고 나머지 단락들만 처리
            for i, paragraph in enumerate(doc.paragraphs):
                if paragraph.text.strip() and i > 0:  # 첫 번째 단락(제목)은 제외
                    text_content.append(paragraph.text.strip())
            
            return "\n".join(text_content)
        except Exception as e:
            print(f"❌ {file_path} 파일 읽기 실패: {e}")
            return ""
    
    def extract_tables_from_docx(self, file_path):
        """Word 문서에서 표를 추출합니다."""
        try:
            doc = Document(file_path)
            tables = []
            
            for table_idx, table in enumerate(doc.tables):
                table_data = {
                    'index': table_idx,
                    'rows': [],
                    'html': '',
                    'markdown': ''
                }
                
                # 표 데이터 추출
                for row in table.rows:
                    row_data = []
                    for cell in row.cells:
                        cell_text = cell.text.strip().replace('\n', ' ').replace('\r', '')
                        row_data.append(cell_text)
                    table_data['rows'].append(row_data)
                
                # HTML 표 생성
                table_data['html'] = self.generate_table_html(table_data['rows'])
                
                # 마크다운 표 생성
                table_data['markdown'] = self.generate_table_markdown(table_data['rows'])
                
                tables.append(table_data)
                print(f"표 {table_idx + 1} 추출 완료: {len(table_data['rows'])}행")
            
            return tables
            
        except Exception as e:
            print(f"❌ {file_path} 표 추출 실패: {e}")
            return []
    
    def generate_table_html(self, rows):
        """표 데이터를 HTML 테이블로 변환합니다."""
        if not rows:
            return ""
        
        html = '<table border="1" style="border-collapse: collapse; width: 100%; margin: 10px 0;">\n'
        
        for i, row in enumerate(rows):
            if i == 0:
                # 첫 번째 행은 헤더로 처리
                html += '  <thead>\n    <tr>\n'
                for cell in row:
                    html += f'      <th style="padding: 8px; background-color: #f5f5f5; border: 1px solid #ddd;">{cell}</th>\n'
                html += '    </tr>\n  </thead>\n  <tbody>\n'
            else:
                # 나머지 행은 데이터로 처리
                html += '    <tr>\n'
                for cell in row:
                    html += f'      <td style="padding: 8px; border: 1px solid #ddd;">{cell}</td>\n'
                html += '    </tr>\n'
        
        html += '  </tbody>\n</table>'
        return html
    
    def generate_table_markdown(self, rows):
        """표 데이터를 마크다운 테이블로 변환합니다."""
        if not rows:
            return ""
        
        markdown_lines = []
        
        for i, row in enumerate(rows):
            # 각 셀을 파이프(|)로 구분
            markdown_row = '| ' + ' | '.join(row) + ' |'
            markdown_lines.append(markdown_row)
            
            # 첫 번째 행 다음에 구분선 추가
            if i == 0:
                separator = '| ' + ' | '.join(['---'] * len(row)) + ' |'
                markdown_lines.append(separator)
        
        return '\n'.join(markdown_lines)
    
    def extract_title_from_docx(self, file_path):
        """DOCX 파일에서 제목을 추출합니다."""
        try:
            doc = Document(file_path)
            
            # 첫 번째 문단을 제목으로 간주
            for paragraph in doc.paragraphs:
                if paragraph.text.strip():
                    return paragraph.text.strip()
            
            return None
            
        except Exception as e:
            print(f"❌ {file_path.name} 제목 추출 실패: {e}")
            return None
    
    def extract_images_from_docx(self, file_path):
        """Word 문서에서 이미지를 추출합니다."""
        try:
            doc = Document(file_path)
            images = []
            
            # 문서의 모든 이미지 추출
            for rel in doc.part.rels.values():
                if "image" in rel.target_ref:
                    try:
                        image_data = rel.target_part.blob
                        image_name = rel.target_ref.split('/')[-1]
                        
                        # 이미지 파일 저장
                        import os
                        from pathlib import Path
                        
                        # images 폴더 생성
                        images_dir = Path("images")
                        images_dir.mkdir(exist_ok=True)
                        
                        # 이미지 파일 경로
                        image_path = images_dir / image_name
                        
                        # 이미지 저장
                        with open(image_path, 'wb') as f:
                            f.write(image_data)
                        
                        images.append({
                            'name': image_name,
                            'path': str(image_path),
                            'data': image_data
                        })
                        
                        print(f"이미지 추출: {image_name}")
                        
                    except Exception as e:
                        print(f"이미지 추출 실패: {e}")
                        continue
            
            return images
            
        except Exception as e:
            print(f"❌ {file_path} 이미지 추출 실패: {e}")
            return []
    
    def analyze_filename(self, filename):
        """파일명에서 정보를 추출합니다."""
        # 파일명 패턴: analysis_weekly_005930_20250806_152915.docx
        pattern = r"analysis_(\w+)_(\d+)_(\d{8})_(\d{6})"
        match = re.search(pattern, filename)
        
        if match:
            analysis_type = match.group(1)  # weekly
            code = match.group(2)           # 005930
            date_str = match.group(3)       # 20250806
            time_str = match.group(4)       # 152915
            
            # 날짜 파싱
            date_obj = datetime.strptime(date_str, "%Y%m%d")
            time_obj = datetime.strptime(time_str, "%H%M%S")
            
            return {
                'type': analysis_type,
                'code': code,
                'date': date_obj.strftime("%Y년 %m월 %d일"),
                'time': time_obj.strftime("%H시 %M분"),
                'full_date': date_obj.strftime("%Y-%m-%d"),
                'full_datetime': f"{date_obj.strftime('%Y-%m-%d')} {time_obj.strftime('%H:%M:%S')}"
            }
        
        return {
            'type': 'unknown',
            'code': 'unknown',
            'date': datetime.now().strftime("%Y년 %m월 %d일"),
            'time': datetime.now().strftime("%H시 %M분"),
            'full_date': datetime.now().strftime("%Y-%m-%d"),
            'full_datetime': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
    
    def clean_text(self, text):
        """텍스트에서 이모지와 특수문자를 제거합니다."""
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

    def extract_content_sections(self, text):
        """텍스트에서 섹션을 추출합니다."""
        sections = []
        current_section = {"title": "", "content": []}
        
        lines = text.split('\n')
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
            
            # 섹션 제목 패턴 감지 (이모지로 시작하는 경우만)
            if (line.startswith('📊') or 
                line.startswith('📈') or
                line.startswith('🤖')):
                
                # 이전 섹션 저장 (제목이 있으면 내용이 없어도 저장)
                if current_section["title"]:
                    sections.append(current_section.copy())
                
                # 새 섹션 시작 (이모지 제거)
                clean_title = self.clean_text(line)
                current_section = {"title": clean_title, "content": []}
            else:
                # 일반 텍스트도 정리
                clean_line = self.clean_text(line)
                if clean_line:  # 빈 줄이 아닌 경우만 추가
                    current_section["content"].append(clean_line)
        
        # 마지막 섹션 저장
        if current_section["title"]:
            sections.append(current_section)
        
        return sections
    
    def analyze_docx_structure(self, file_path):
        """DOCX 파일의 실제 구조를 분석하여 텍스트와 표의 순서를 파악합니다."""
        try:
            doc = Document(file_path)
            structure = []
            
            # 모든 요소를 순서대로 분석
            for element in doc.element.body:
                if element.tag.endswith('p'):  # 문단
                    para = None
                    for paragraph in doc.paragraphs:
                        if paragraph._element == element:
                            para = paragraph
                            break
                    
                    if para and para.text.strip():
                        # 텍스트 정리
                        clean_text = self.clean_text(para.text.strip())
                        if clean_text:  # 빈 텍스트가 아닌 경우만 추가
                            structure.append({
                                'type': 'text',
                                'content': clean_text,
                                'is_section_title': (para.text.strip().startswith('📊') or 
                                                    para.text.strip().startswith('📈') or 
                                                    para.text.strip().startswith('🤖'))
                            })
                
                elif element.tag.endswith('tbl'):  # 표
                    table = None
                    for tbl in doc.tables:
                        if tbl._element == element:
                            table = tbl
                            break
                    
                    if table:
                        # 표 데이터 추출
                        table_data = []
                        for row in table.rows:
                            row_data = []
                            for cell in row.cells:
                                cell_text = cell.text.strip().replace('\n', ' ').replace('\r', '')
                                # 표 셀에서도 이모지와 특수문자 제거
                                clean_cell_text = self.clean_text(cell_text)
                                row_data.append(clean_cell_text)
                            table_data.append(row_data)
                        
                        structure.append({
                            'type': 'table',
                            'content': table_data,
                            'rows': len(table_data),
                            'cols': len(table_data[0]) if table_data else 0
                        })
            
            return structure
            
        except Exception as e:
            print(f"❌ {file_path} 구조 분석 실패: {e}")
            return []
    
    def generate_blog_post_from_structure(self, file_info, structure, images=None, docx_title=None):
        """구조 분석 결과를 바탕으로 블로그 포스트를 생성합니다."""
        if images is None:
            images = []
            
        # DOCX에서 추출한 제목 사용 (있는 경우)
        if docx_title:
            title = docx_title
        else:
            # 기본 제목 생성
            if file_info['type'] == 'weekly':
                title = f"주간 분석 리포트 - {file_info['code']} ({file_info['date']})"
            else:
                title = f"분석 리포트 - {file_info['code']} ({file_info['date']})"
        
        # 구조를 순서대로 처리하여 블로그 내용 생성
        blog_content = ""
        tables = []
        table_index = 0
        title_used_in_content = False  # 제목이 본문에 사용되었는지 추적
        
        for item in structure:
            if item['type'] == 'text':
                # 제목과 동일한 텍스트가 본문에 포함되지 않도록 체크
                if not title_used_in_content and item['content'] == title:
                    title_used_in_content = True
                    continue  # 제목과 동일한 텍스트는 본문에서 제외
                
                if item['is_section_title']:
                    # 섹션 제목 (이모지와 특수문자 제거된 상태)
                    blog_content += f"## {item['content']}\n\n"
                else:
                    # 일반 텍스트
                    blog_content += f"{item['content']}\n\n"
            
            elif item['type'] == 'table':
                # 표 데이터를 HTML로 변환
                table_html = self.generate_table_html(item['content'])
                blog_content += f"{table_html}\n\n"
                
                # 표 정보를 tables 배열에 추가 (auto_blog.py에서 사용)
                tables.append({
                    'index': table_index,
                    'rows': item['content'],
                    'html': table_html,
                    'markdown': self.generate_table_markdown(item['content'])
                })
                table_index += 1
        
        return {
            'title': title,
            'content': blog_content.strip(),
            'file_info': file_info,
            'sections_count': len([item for item in structure if item['type'] == 'text' and item['is_section_title']]),
            'images': images,
            'tables': tables,
            'original_filename': file_info.get('original_filename', '')
        }
    
    def generate_blog_post(self, file_info, content, sections, images=None, tables=None, docx_title=None):
        """블로그 포스트를 생성합니다. (기존 방식 - 호환성 유지)"""
        if images is None:
            images = []
        if tables is None:
            tables = []
            
        # DOCX에서 추출한 제목 사용 (있는 경우)
        if docx_title:
            title = docx_title
        else:
            # 기본 제목 생성
            if file_info['type'] == 'weekly':
                title = f"주간 분석 리포트 - {file_info['code']} ({file_info['date']})"
            else:
                title = f"분석 리포트 - {file_info['code']} ({file_info['date']})"
        
        # DOCX 내용을 순서에 맞게 구성
        blog_content = ""
        title_used_in_content = False  # 제목이 본문에 사용되었는지 추적
        
        # 섹션별로 내용 구성 (DOCX 순서 유지)
        for i, section in enumerate(sections):
            if section["title"]:
                # 제목과 동일한 텍스트가 본문에 포함되지 않도록 체크
                if not title_used_in_content and section["title"] == title:
                    title_used_in_content = True
                    continue  # 제목과 동일한 텍스트는 본문에서 제외
                
                # 섹션 제목 추가 (이모지와 특수문자 제거된 상태)
                blog_content += f"## {section['title']}\n\n"
                
                # 해당 섹션에 표가 있는지 확인하고 표를 먼저 추가
                table_added = False
                for table in tables:
                    if table['index'] == i:
                        blog_content += f"{table['html']}\n\n"
                        table_added = True
                        break
                
                # 섹션 내용 추가 (있는 경우)
                if section["content"]:
                    content_text = "\n\n".join(section["content"])
                    blog_content += f"{content_text}\n\n"
                
                # 표가 섹션에 없었다면 섹션 내용 뒤에 추가
                if not table_added and tables and i < len(tables):
                    table = tables[i]
                    blog_content += f"{table['html']}\n\n"
        
        return {
            'title': title,
            'content': blog_content.strip(),
            'file_info': file_info,
            'sections_count': len(sections),
            'images': images,
            'tables': tables,
            'original_filename': file_info.get('original_filename', '')
        }
    
    def analyze_docs(self):
        """docs 폴더의 모든 문서를 분석합니다."""
        print("🔍 Docs 문서 분석을 시작합니다...")
        
        docx_files = self.get_docx_files()
        if not docx_files:
            return []
        
        for file_path in docx_files:
            print(f"\n📄 {file_path.name} 분석 중...")
            
            # 파일명에서 정보 추출
            file_info = self.analyze_filename(file_path.name)
            file_info['original_filename'] = file_path.name
            
            # DOCX에서 제목 추출
            docx_title = self.extract_title_from_docx(file_path)
            
            # 새로운 구조 분석 방식 사용
            structure = self.analyze_docx_structure(file_path)
            if not structure:
                print(f"❌ {file_path.name} 구조 분석 실패")
                continue
            
            # 이미지 추출
            images = self.extract_images_from_docx(file_path)
            
            # 구조 분석 결과를 바탕으로 블로그 포스트 생성
            blog_post = self.generate_blog_post_from_structure(file_info, structure, images, docx_title)
            
            self.analyzed_posts.append(blog_post)
            
            print(f"✅ {file_path.name} 분석 완료")
            print(f"   - 제목: {blog_post['title']}")
            print(f"   - 섹션 수: {blog_post['sections_count']}개")
            print(f"   - 표 수: {len(blog_post['tables'])}개")
            print(f"   - 구조 요소 수: {len(structure)}개")
        
        print(f"\n🎉 총 {len(self.analyzed_posts)}개의 블로그 포스트가 생성되었습니다.")
        return self.analyzed_posts
    
    def save_analysis_result(self, output_file="analysis_result.json"):
        """분석 결과를 JSON 파일로 저장합니다."""
        if not self.analyzed_posts:
            print("❌ 저장할 분석 결과가 없습니다.")
            return
        
        try:
            # JSON 직렬화를 위해 이미지 데이터 제거
            posts_for_json = []
            for post in self.analyzed_posts:
                post_copy = post.copy()
                if 'images' in post_copy:
                    # 이미지 데이터는 제거하고 경로만 유지
                    images_info = []
                    for img in post_copy['images']:
                        images_info.append({
                            'name': img['name'],
                            'path': img['path']
                        })
                    post_copy['images'] = images_info
                posts_for_json.append(post_copy)
            
            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(posts_for_json, f, ensure_ascii=False, indent=2)
            print(f"✅ 분석 결과가 {output_file}에 저장되었습니다.")
        except Exception as e:
            print(f"❌ 분석 결과 저장 실패: {e}")
    
    def get_blog_posts(self):
        """분석된 블로그 포스트 목록을 반환합니다."""
        return self.analyzed_posts

def main():
    """메인 함수"""
    print("=== Docs 문서 분석기 ===")
    
    analyzer = DocsAnalyzer()
    
    # 문서 분석
    posts = analyzer.analyze_docs()
    
    if posts:
        # 결과 저장
        analyzer.save_analysis_result()
        
        # 결과 미리보기
        print("\n📋 생성된 블로그 포스트 미리보기:")
        for i, post in enumerate(posts, 1):
            print(f"\n{i}. {post['title']}")
            print(f"   섹션 수: {post['sections_count']}개")
            print(f"   원본 파일: {post['original_filename']}")
    
    return posts

if __name__ == "__main__":
    main() 