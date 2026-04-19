import os
import sys

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
BASE_DIR = os.path.dirname(SCRIPT_DIR)
os.chdir(BASE_DIR)
sys.path.insert(0, BASE_DIR)

from src import clean_data, extract_schema, analyze_impact, generate_report, visualize


def main():
    print("=" * 50)
    print("Gold Price Analysis Pipeline")
    print("=" * 50)

    print("\n[Step 1/5] Cleaning data...")
    cleaned = clean_data.main()
    print(f"  -> Cleaned {len(cleaned)} items")

    print("\n[Step 2/5] Extracting schema...")
    structured = extract_schema.main()
    print(f"  -> Extracted {len(structured)} items")

    print("\n[Step 3/5] Analyzing impact...")
    analysis = analyze_impact.main()
    print(f"  -> Total events: {analysis['total_events']}")
    print(f"  -> Bullish: {analysis['bullish_count']}, Bearish: {analysis['bearish_count']}, Neutral: {analysis['neutral_count']}")

    print("\n[Step 4/5] Generating report...")
    report = generate_report.main()
    print("  -> Report generated")

    print("\n[Step 5/5] Creating visualizations...")
    visualize.main()
    print("  -> Visualizations created")

    print("\n" + "=" * 50)
    print("Pipeline complete!")
    print("=" * 50)
    print(f"\nOutput files:")
    print(f"  - Daily Report: src/config.py.DAILY_REPORT_FILE")
    print(f"  - Charts: src/config.py.CHARTS_DIR/")


if __name__ == "__main__":
    main()