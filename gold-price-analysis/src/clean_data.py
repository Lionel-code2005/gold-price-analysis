import json
import os
import sys
import re

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
BASE_DIR = os.path.dirname(SCRIPT_DIR)
DATA_DIR = os.path.join(BASE_DIR, "data")
RAW_DATA_DIR = os.path.join(DATA_DIR, "raw")
PROCESSED_DATA_DIR = os.path.join(DATA_DIR, "processed")

RAW_DATA_FILE = os.path.join(RAW_DATA_DIR, "news_raw.json")
CLEANED_DATA_FILE = os.path.join(PROCESSED_DATA_DIR, "news_cleaned.json")

REQUIRED_FIELDS = ['title', 'content', 'source', 'pub_time']
MIN_CONTENT_LENGTH = 20
MIN_TITLE_LENGTH = 5


def load_raw_data():
    with open(RAW_DATA_FILE, 'r', encoding='utf-8') as f:
        return json.load(f)


def is_valid_content(content):
    if not content or len(content.strip()) < MIN_CONTENT_LENGTH:
        return False
    
    chinese_count = len(re.findall(r'[\u4e00-\u9fa5]', content))
    english_count = len(re.findall(r'[a-zA-Z]', content))
    
    if chinese_count + english_count < MIN_CONTENT_LENGTH:
        return False
    
    return True


def is_fake_data(item):
    title = item.get('title', '')
    content = item.get('content', '')
    
    fake_indicators = ['test', '测试', 'xxx', '占位', 'placeholder', 'fake', 'mock data', 'test data']
    combined = (title + content).lower()
    
    for indicator in fake_indicators:
        if indicator in combined:
            return True
    
    if title == content:
        return True
    
    if len(content) < 20:
        return True
    
    return False


def is_complete(item):
    for field in REQUIRED_FIELDS:
        value = item.get(field, '').strip()
        if not value:
            print(f"  [WARN] Missing required field: {field}")
            return False
    
    if not is_valid_content(item.get('content', '')):
        print(f"  [WARN] Content too short or invalid")
        return False
    
    if len(item.get('title', '')) < MIN_TITLE_LENGTH:
        print(f"  [WARN] Title too short")
        return False
    
    return True


def clean_text(text):
    text = text.strip()
    text = re.sub(r'\s+', ' ', text)
    text = re.sub(r'[\x00-\x1f\x7f-\x9f]', '', text)
    text = re.sub(r'[\u3000]', ' ', text)
    return text


def clean_data(data):
    cleaned = []
    stats = {
        'total': len(data),
        'duplicates': 0,
        'incomplete': 0,
        'fake': 0,
        'dirty': 0,
        'cleaned': 0
    }
    
    seen_titles = set()
    
    for item in data:
        original_id = item.get('news_id', '')
        
        title = clean_text(item.get('title', ''))
        content = clean_text(item.get('content', ''))
        
        if not title:
            stats['dirty'] += 1
            print(f"  [SKIP] Empty title")
            continue
        
        if title in seen_titles:
            stats['duplicates'] += 1
            print(f"  [SKIP] Duplicate title: {title[:30]}...")
            continue
        seen_titles.add(title)
        
        cleaned_item = {
            'news_id': original_id,
            'title': title,
            'content': content,
            'source': item.get('source', '').strip(),
            'pub_time': item.get('pub_time', '').strip(),
            'url': item.get('url', '').strip()
        }
        
        if not is_complete(cleaned_item):
            stats['incomplete'] += 1
            print(f"  [SKIP] Incomplete data: {title[:30]}...")
            continue
        
        if is_fake_data(cleaned_item):
            stats['fake'] += 1
            print(f"  [SKIP] Fake data detected: {title[:30]}...")
            continue
        
        cleaned.append(cleaned_item)
        stats['cleaned'] += 1
    
    print(f"\n[Clean Stats]")
    print(f"  Total input: {stats['total']}")
    print(f"  Duplicates removed: {stats['duplicates']}")
    print(f"  Incomplete skipped: {stats['incomplete']}")
    print(f"  Fake data filtered: {stats['fake']}")
    print(f"  Dirty data cleaned: {stats['dirty']}")
    print(f"  Final count: {stats['cleaned']}")
    
    return cleaned


def save_cleaned_data(cleaned_data):
    os.makedirs(os.path.dirname(CLEANED_DATA_FILE), exist_ok=True)
    with open(CLEANED_DATA_FILE, 'w', encoding='utf-8') as f:
        json.dump(cleaned_data, f, ensure_ascii=False, indent=2)


def main():
    print("Loading raw data...")
    raw_data = load_raw_data()
    print(f"Loaded {len(raw_data)} raw news items")

    print("\nCleaning data...")
    cleaned_data = clean_data(raw_data)

    print("\nSaving cleaned data...")
    save_cleaned_data(cleaned_data)
    print(f"Saved to {CLEANED_DATA_FILE}")

    return cleaned_data


if __name__ == "__main__":
    main()