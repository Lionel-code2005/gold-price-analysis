import os

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
BASE_DIR = os.path.dirname(SCRIPT_DIR)

DASHSCOPE_API_KEY = os.getenv("DASHSCOPE_API_KEY", "")

DATA_DIR = os.path.join(BASE_DIR, "data")
RAW_DATA_DIR = os.path.join(DATA_DIR, "raw")
PROCESSED_DATA_DIR = os.path.join(DATA_DIR, "processed")
OUTPUT_DIR = os.path.join(BASE_DIR, "output")
CHARTS_DIR = os.path.join(OUTPUT_DIR, "charts")

os.makedirs(RAW_DATA_DIR, exist_ok=True)
os.makedirs(PROCESSED_DATA_DIR, exist_ok=True)
os.makedirs(CHARTS_DIR, exist_ok=True)

RAW_DATA_FILE = os.path.join(RAW_DATA_DIR, "news_raw.json")
CLEANED_DATA_FILE = os.path.join(PROCESSED_DATA_DIR, "news_cleaned.json")
STRUCTURED_DATA_FILE = os.path.join(PROCESSED_DATA_DIR, "news_structured.json")
IMPACT_ANALYSIS_FILE = os.path.join(PROCESSED_DATA_DIR, "impact_analysis.json")
DAILY_REPORT_FILE = os.path.join(OUTPUT_DIR, "daily_report.md")