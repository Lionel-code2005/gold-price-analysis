import json
import os
import sys

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
BASE_DIR = os.path.dirname(SCRIPT_DIR)
DATA_DIR = os.path.join(BASE_DIR, "data")
PROCESSED_DATA_DIR = os.path.join(DATA_DIR, "processed")

CLEANED_DATA_FILE = os.path.join(PROCESSED_DATA_DIR, "news_cleaned.json")
STRUCTURED_DATA_FILE = os.path.join(PROCESSED_DATA_DIR, "news_structured.json")

def get_api_key():
    return os.environ.get("DASHSCOPE_API_KEY", "")

CHINESE_PROMPT = """你是一个金融分析师。从以下黄金相关新闻中抽取结构化信息。

【来源】{source}
【时间】{pub_time}
【标题】{title}
【正文】{content}

请输出JSON，包含（全部用中文）：
1. event_type: 事件类型(地缘政治/货币政策/经济数据/市场情绪/央行购金/其他)
2. country: 相关国家(用英文缩写如USA/China/Russia)
3. impact_direction: 影响方向(利多/利空/中性)
4. impact_level: 影响程度(高/中/低)
5. related_indicators: 相关指标(美元指数/通胀率/利率/黄金ETF/黄金价格等)
6. impact_mechanism: 影响机制(逻辑链，如：降息→美元跌→金价涨)
7. confidence: 置信度(0.0-1.0)

只输出JSON。"""

ENGLISH_PROMPT = """You are a financial analyst. Extract structured info from this gold news.

Source: {source}, Time: {pub_time}
Title: {title}
Content: {content}

Output JSON (use Chinese values for the fields):
1. event_type: 事件类型(地缘政治/货币政策/经济数据/市场情绪/央行购金/其他)
2. country: related countries(USA/China/Russia)
3. impact_direction: 影响方向(利多/利空/中性)
4. impact_level: 影响程度(高/中/低)
5. related_indicators: 相关指标(美元指数/通胀率/利率/黄金ETF/黄金价格)
6. impact_mechanism: 影响机制(如：美元跌→黄金涨)
7. confidence: 0.0-1.0

JSON only."""


def get_prompt(source):
    if '新浪' in source or '财经' in source or '中文' in source.lower():
        return CHINESE_PROMPT
    else:
        return ENGLISH_PROMPT


def load_cleaned_data():
    with open(CLEANED_DATA_FILE, 'r', encoding='utf-8') as f:
        return json.load(f)


def call_qwen(prompt):
    try:
        from dashscope import Generation
        api_key = get_api_key()
        if not api_key:
            print("Warning: DASHSCOPE_API_KEY not set, using fallback")
            return None
        response = Generation.call(
            model="qwen-turbo",
            api_key=api_key,
            messages=[
                {"role": "system", "content": "你是一个金融分析师，擅长分析黄金价格影响因素。"},
                {"role": "user", "content": prompt}
            ],
            temperature=0.3
        )
        if response.status_code == 200:
            return response.output.text
        else:
            print(f"API Error: {response.status_code}")
            return None
    except Exception as e:
        print(f"Error calling Qwen: {e}")
        return None


def parse_llm_response(response_text):
    import re
    try:
        json_match = re.search(r'\{.*\}', response_text, re.DOTALL)
        if json_match:
            return json.loads(json_match.group())
    except:
        pass
    return None


def extract_with_fallback(news_item):
    content = news_item.get('content', '')
    title = news_item.get('title', '')
    source = news_item.get('source', '')

    event_type = "市场情绪"
    country = ["全球"]
    impact_direction = "利多"
    impact_level = "中"
    related_indicators = ["黄金价格"]
    impact_mechanism = "金价上涨趋势延续，市场看涨情绪浓厚"
    confidence = 0.6

    keywords = content.lower()
    if any(kw in keywords for kw in ['美联储', '降息', '利率', 'fed', 'rate cut']):
        event_type = "货币政策"
        impact_direction = "利多"
        impact_level = "高"
        related_indicators = ["美元指数", "利率"]
        impact_mechanism = "美联储降息预期→美元走弱→黄金吸引力上升→金价上涨"
        confidence = 0.8

    if any(kw in keywords for kw in ['关税', '贸易战', 'tariff', 'trade war', '中美']):
        event_type = "地缘政治"
        impact_direction = "利多"
        impact_level = "高"
        related_indicators = ["美元指数", "贸易政策"]
        impact_mechanism = "贸易摩擦加剧避险情绪→资金流入黄金→金价上涨"
        confidence = 0.8

    if any(kw in keywords for kw in ['央行', '购金', 'central bank', '储备']):
        event_type = "央行购金"
        impact_direction = "利多"
        impact_level = "高"
        related_indicators = ["央行储备"]
        impact_mechanism = "各国央行增持黄金→需求增加→支撑金价"
        confidence = 0.85

    if any(kw in keywords for kw in ['新高', 'record high', '暴涨', 'surged']):
        event_type = "市场情绪"
        impact_direction = "利多"
        impact_level = "中"
        related_indicators = ["黄金价格"]
        impact_mechanism = "价格突破新高，技术性买盘跟进"
        confidence = 0.75

    if any(kw in keywords for kw in ['跌', 'fell', 'drop', 'profit taking']):
        impact_direction = "中性"

    if 'reuters' in source.lower():
        country = ["美国"]
    elif '新浪' in source:
        country = ["中国"]

    return {
        "event_type": event_type,
        "country": country,
        "impact_direction": impact_direction,
        "impact_level": impact_level,
        "related_indicators": related_indicators,
        "impact_mechanism": impact_mechanism,
        "confidence": confidence
    }


def extract_schema(news_items):
    results = []

    for i, item in enumerate(news_items):
        print(f"Processing news {i+1}/{len(news_items)}: {item['title'][:30]}...")

        prompt_template = get_prompt(item.get('source', ''))
        prompt = prompt_template.format(
            title=item['title'],
            content=item['content'],
            source=item['source'],
            pub_time=item['pub_time']
        )

        try:
            response = call_qwen(prompt)
            if response:
                parsed = parse_llm_response(response)
                if parsed:
                    structured = {**item, **parsed}
                    results.append(structured)
                    print(f"  -> Extracted: {parsed.get('event_type')}, {parsed.get('impact_direction')}")
                    continue
        except Exception as e:
            print(f"  -> LLM call failed: {e}")

        fallback = extract_with_fallback(item)
        structured = {**item, **fallback}
        results.append(structured)
        print(f"  -> Fallback: {fallback.get('event_type')}, {fallback.get('impact_direction')}")

    return results


def save_structured_data(structured_data):
    os.makedirs(os.path.dirname(STRUCTURED_DATA_FILE), exist_ok=True)
    with open(STRUCTURED_DATA_FILE, 'w', encoding='utf-8') as f:
        json.dump(structured_data, f, ensure_ascii=False, indent=2)


def main():
    print("Loading cleaned data...")
    news_items = load_cleaned_data()
    print(f"Loaded {len(news_items)} items")

    print("Extracting schema...")
    structured_data = extract_schema(news_items)

    print("Saving structured data...")
    save_structured_data(structured_data)
    print(f"Saved to {STRUCTURED_DATA_FILE}")

    return structured_data


if __name__ == "__main__":
    main()