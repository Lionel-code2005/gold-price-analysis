import json
import os

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
BASE_DIR = os.path.dirname(SCRIPT_DIR)
DATA_DIR = os.path.join(BASE_DIR, "data")
PROCESSED_DATA_DIR = os.path.join(DATA_DIR, "processed")

STRUCTURED_DATA_FILE = os.path.join(PROCESSED_DATA_DIR, "news_structured.json")
IMPACT_ANALYSIS_FILE = os.path.join(PROCESSED_DATA_DIR, "impact_analysis.json")


def load_structured_data():
    with open(STRUCTURED_DATA_FILE, 'r', encoding='utf-8') as f:
        return json.load(f)


def calculate_impact_score(item):
    direction_score = {"利多": 1, "利空": -1, "中性": 0}
    level_score = {"高": 1.0, "中": 0.6, "低": 0.3}
    
    source_bonus = {"Reuters": 0.15, "路透": 0.15, "彭博": 0.15, "Bloomberg": 0.15}

    dir_val = direction_score.get(item.get("impact_direction"), 0)
    level_val = level_score.get(item.get("impact_level"), 0.5)
    
    base_score = dir_val * level_val
    
    source = item.get("source", "")
    bonus = 0
    for src, b in source_bonus.items():
        if src.lower() in source.lower():
            bonus = b
            break
    
    confidence = item.get("confidence", 0.7)
    confidence_bonus = (confidence - 0.7) * 0.2
    
    return round(base_score + bonus + confidence_bonus, 2)


def analyze_impact(structured_data):
    results = {
        "total_events": len(structured_data),
        "bullish_count": 0,
        "bearish_count": 0,
        "neutral_count": 0,
        "high_impact_count": 0,
        "event_type_distribution": {},
        "country_distribution": {},
        "indicator_distribution": {},
        "events": []
    }

    for item in structured_data:
        direction = item.get("impact_direction", "中性")
        level = item.get("impact_level", "低")
        event_type = item.get("event_type", "其他")
        country = item.get("country", ["全球"])
        indicators = item.get("related_indicators", [])

        if direction == "利多":
            results["bullish_count"] += 1
        elif direction == "利空":
            results["bearish_count"] += 1
        else:
            results["neutral_count"] += 1

        if level == "高":
            results["high_impact_count"] += 1

        results["event_type_distribution"][event_type] = results["event_type_distribution"].get(event_type, 0) + 1

        if isinstance(country, str):
            country_list = [c.strip() for c in country.split('/') if c.strip()]
        elif isinstance(country, list):
            country_list = [c.strip() if isinstance(c, str) else str(c) for c in country]
        else:
            country_list = []
        
        for c in country_list:
            results["country_distribution"][c] = results["country_distribution"].get(c, 0) + 1

        for ind in indicators:
            results["indicator_distribution"][ind] = results["indicator_distribution"].get(ind, 0) + 1

        impact_score = calculate_impact_score(item)
        event_summary = {
            "news_id": item.get("news_id"),
            "title": item.get("title"),
            "source": item.get("source"),
            "pub_time": item.get("pub_time"),
            "event_type": event_type,
            "impact_direction": direction,
            "impact_level": level,
            "impact_mechanism": item.get("impact_mechanism", ""),
            "impact_score": impact_score
        }
        results["events"].append(event_summary)

    results["events"].sort(key=lambda x: abs(x["impact_score"]), reverse=True)

    return results


def save_impact_analysis(analysis_results):
    os.makedirs(os.path.dirname(IMPACT_ANALYSIS_FILE), exist_ok=True)
    with open(IMPACT_ANALYSIS_FILE, 'w', encoding='utf-8') as f:
        json.dump(analysis_results, f, ensure_ascii=False, indent=2)


def main():
    print("Loading structured data...")
    structured_data = load_structured_data()
    print(f"Loaded {len(structured_data)} items")

    print("Analyzing impact...")
    analysis_results = analyze_impact(structured_data)

    print(f"Bullish: {analysis_results['bullish_count']}, Bearish: {analysis_results['bearish_count']}, Neutral: {analysis_results['neutral_count']}")
    print(f"High impact: {analysis_results['high_impact_count']}")

    print("Saving impact analysis...")
    save_impact_analysis(analysis_results)
    print(f"Saved to {IMPACT_ANALYSIS_FILE}")

    return analysis_results


if __name__ == "__main__":
    main()