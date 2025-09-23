import csv
import json
from collections import defaultdict

def csv_to_json(csv_file, json_file):
    # 카테고리별로 종목들을 그룹화
    category_stocks = defaultdict(list)
    
    with open(csv_file, 'r', encoding='utf-8') as file:
        reader = csv.DictReader(file)
        
        for row in reader:
            category = row['카테고리']
            stock_name = row['종목명']
            stock_code = row['종목번호']
            
            # 종목명(종목번호) 형식으로 저장
            stock_info = f"{stock_name}({stock_code})"
            category_stocks[category].append(stock_info)
    
    # JSON 형식으로 변환
    result = {}
    for category, stocks in category_stocks.items():
        result[category] = stocks
    
    # JSON 파일로 저장
    with open(json_file, 'w', encoding='utf-8') as file:
        json.dump(result, file, ensure_ascii=False, indent=2)
    
    print(f"CSV 파일이 성공적으로 JSON으로 변환되었습니다: {json_file}")
    print(f"총 {len(result)} 개의 카테고리가 처리되었습니다.")
    
    # 샘플 데이터 출력
    print("\n=== 샘플 데이터 ===")
    for i, (category, stocks) in enumerate(result.items()):
        if i < 3:  # 처음 3개 카테고리만 출력
            print(f"{category}: {stocks[:3]}...")  # 각 카테고리의 처음 3개 종목만 출력
        else:
            break

if __name__ == "__main__":
    csv_to_json('category.csv', 'category.json')
