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
            
            for paragraph in doc.paragraphs:
                if paragraph.text.strip():
                    text_content.append(paragraph.text.strip())
            
            return "\n".join(text_content)
        except Exception as e:
            print(f"❌ {file_path} 파일 읽기 실패: {e}")
            return ""
    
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
    
    def extract_content_sections(self, text):
        """텍스트에서 섹션을 추출합니다."""
        sections = []
        current_section = {"title": "", "content": []}
        
        lines = text.split('\n')
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
            
            # 제목 패턴 감지 (숫자로 시작하거나 특별한 키워드)
            if (re.match(r'^\d+\.', line) or 
                re.match(r'^[A-Z][A-Z\s]+$', line) or
                any(keyword in line.upper() for keyword in ['요약', '분석', '결론', '전망', '리뷰', 'REVIEW', 'SUMMARY', 'ANALYSIS'])):
                
                # 이전 섹션 저장
                if current_section["title"] and current_section["content"]:
                    sections.append(current_section.copy())
                
                # 새 섹션 시작
                current_section = {"title": line, "content": []}
            else:
                current_section["content"].append(line)
        
        # 마지막 섹션 저장
        if current_section["title"] and current_section["content"]:
            sections.append(current_section)
        
        return sections
    
    def generate_blog_post(self, file_info, content, sections, images=None):
        """블로그 포스트를 생성합니다."""
        if images is None:
            images = []
            
        # 기본 제목 생성
        if file_info['type'] == 'weekly':
            title = f"주간 분석 리포트 - {file_info['code']} ({file_info['date']})"
        else:
            title = f"분석 리포트 - {file_info['code']} ({file_info['date']})"
        
        # 블로그 내용 생성
        blog_content = f"""
📊 **{title}**

📅 **분석 일시**: {file_info['date']} {file_info['time']}
🏷️ **분석 유형**: {file_info['type'].upper()} 분석
📈 **종목 코드**: {file_info['code']}

"""
        
        # 이미지가 있으면 추가
        if images:
            blog_content += f"🖼️ **첨부 이미지**: {len(images)}개\n\n"
        
        blog_content += "---\n\n"
        
        # 섹션별로 내용 구성
        for i, section in enumerate(sections, 1):
            if section["title"] and section["content"]:
                blog_content += f"""
## {i}. {section["title"]}

"""
                # 내용을 문단으로 나누기
                content_text = "\n\n".join(section["content"])
                blog_content += f"{content_text}\n\n"
        
        # 마지막에 요약 추가
        blog_content += f"""
---

📝 **분석 요약**
- 분석 일시: {file_info['full_datetime']}
- 분석 유형: {file_info['type'].upper()}
- 종목 코드: {file_info['code']}
- 총 섹션 수: {len(sections)}개
- 첨부 이미지: {len(images)}개

이 분석은 {file_info['date']}에 수행된 {file_info['type']} 분석 리포트입니다.
투자 결정 시 참고 자료로 활용하시기 바랍니다.

⚠️ **투자 주의사항**: 이 분석은 참고용이며, 투자 결정은 개인의 판단에 따라 이루어져야 합니다.
"""
        
        return {
            'title': title,
            'content': blog_content.strip(),
            'file_info': file_info,
            'sections_count': len(sections),
            'images': images,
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
            
            # 문서 내용 추출
            text_content = self.extract_text_from_docx(file_path)
            if not text_content:
                continue
            
            # 섹션 추출
            sections = self.extract_content_sections(text_content)
            
            # 이미지 추출
            images = self.extract_images_from_docx(file_path)
            
            # 블로그 포스트 생성
            blog_post = self.generate_blog_post(file_info, text_content, sections, images)
            
            self.analyzed_posts.append(blog_post)
            
            print(f"✅ {file_path.name} 분석 완료")
            print(f"   - 제목: {blog_post['title']}")
            print(f"   - 섹션 수: {blog_post['sections_count']}개")
        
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