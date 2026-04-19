import os
import sys

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
os.chdir(SCRIPT_DIR)

def main():
    print("=" * 50)
    print("Gold Price Analysis Pipeline")
    print("=" * 50)

    # Step 1: Clean data
    print("\n[Step 1/5] Cleaning data...")
    from src import clean_data
    cleaned = clean_data.main()
    print(f"  -> Cleaned {len(cleaned)} items")

    # Step 2: Extract schema
    print("\n[Step 2/5] Extracting schema...")
    from src import extract_schema
    structured = extract_schema.main()
    print(f"  -> Extracted {len(structured)} items")

    # Step 3: Analyze impact
    print("\n[Step 3/5] Analyzing impact...")
    from src import analyze_impact
    analysis = analyze_impact.main()
    print(f"  -> Total: {analysis['total_events']}, Bullish: {analysis['bullish_count']}, Bearish: {analysis['bearish_count']}")

    # Step 4: Generate report
    print("\n[Step 4/5] Generating report...")
    from src import generate_report
    report = generate_report.main()
    print("  -> Report generated")

    # Step 5: Visualize
    print("\n[Step 5/5] Creating visualizations...")
    from src import visualize
    visualize.main()
    print("  -> Visualizations created")

    print("\n" + "=" * 50)
    print("Pipeline complete!")
    print("=" * 50)
    print(f"\nOutput files:")
    print(f"  - Report: output/daily_report.md")
    print(f"  - Charts: output/charts/*.png")

if __name__ == "__main__":
    main()