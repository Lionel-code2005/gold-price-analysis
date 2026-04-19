import json
import os
from datetime import datetime

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
BASE_DIR = os.path.dirname(SCRIPT_DIR)
OUTPUT_DIR = os.path.join(BASE_DIR, "output")
DATA_DIR = os.path.join(BASE_DIR, "data")
PROCESSED_DATA_DIR = os.path.join(DATA_DIR, "processed")

IMPACT_ANALYSIS_FILE = os.path.join(PROCESSED_DATA_DIR, "impact_analysis.json")
DAILY_REPORT_FILE = os.path.join(OUTPUT_DIR, "daily_report.md")


def load_impact_analysis():
    with open(IMPACT_ANALYSIS_FILE, 'r', encoding='utf-8') as f:
        return json.load(f)


def generate_report(analysis_results):
    report = []
    report.append("# 黄金价格走势分析日报")
    report.append("")
    report.append(f"**生成时间**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    report.append("")
    report.append("---")
    report.append("")
    report.append("## 一、概览")
    report.append("")
    report.append(f"- **今日事件总数**: {analysis_results['total_events']}")
    report.append(f"- **利多事件**: {analysis_results['bullish_count']} 件")
    report.append(f"- **利空事件**: {analysis_results['bearish_count']} 件")
    report.append(f"- **中性事件**: {analysis_results['neutral_count']} 件")
    report.append(f"- **高影响力事件**: {analysis_results['high_impact_count']} 件")
    report.append("")
    report.append("## 二、事件类型分布")
    report.append("")

    for event_type, count in sorted(analysis_results["event_type_distribution"].items(), key=lambda x: -x[1]):
        report.append(f"- **{event_type}**: {count} 件")

    report.append("")
    report.append("## 三、相关国家/地区分布")
    report.append("")

    for country, count in sorted(analysis_results["country_distribution"].items(), key=lambda x: -x[1]):
        report.append(f"- **{country}**: {count} 件")

    report.append("")
    report.append("## 四、关键指标分布")
    report.append("")

    for indicator, count in sorted(analysis_results["indicator_distribution"].items(), key=lambda x: -x[1]):
        report.append(f"- **{indicator}**: {count} 件")

    report.append("")
    report.append("---")
    report.append("")
    report.append("## 五、今日Top 5 重要事件")
    report.append("")

    top_events = analysis_results["events"][:5]
    for i, event in enumerate(top_events, 1):
        report.append(f"### {i}. {event['title']}")
        report.append("")
        report.append(f"- **来源**: {event['source']}")
        report.append(f"- **发布时间**: {event['pub_time']}")
        report.append(f"- **事件类型**: {event['event_type']}")
        report.append(f"- **影响方向**: {event['impact_direction']}")
        report.append(f"- **影响程度**: {event['impact_level']}")
        report.append(f"- **影响机制**: {event['impact_mechanism']}")
        report.append("")

    report.append("---")
    report.append("")
    report.append("## 六、综合分析")
    report.append("")

    bullish = analysis_results['bullish_count']
    bearish = analysis_results['bearish_count']
    neutral = analysis_results['neutral_count']

    if bullish > bearish:
        overall = "偏多"
        reason = "利多事件数量多于利空事件，市场情绪偏向乐观"
    elif bearish > bullish:
        overall = "偏空"
        reason = "利空事件数量多于利多事件，市场存在一定压力"
    else:
        overall = "中性"
        reason = "利多与利空事件数量相当，市场观望情绪浓厚"

    report.append(f"### 6.1 整体判断: **{overall}**")
    report.append("")
    report.append(f"理由: {reason}")
    report.append("")
    report.append(f"- 利多事件占比: {bullish/analysis_results['total_events']*100:.1f}%")
    report.append(f"- 利空事件占比: {bearish/analysis_results['total_events']*100:.1f}%")
    report.append("")

    report.append("### 6.2 主要影响因素分析")
    report.append("")

    if analysis_results["event_type_distribution"]:
        top_type = max(analysis_results["event_type_distribution"].items(), key=lambda x: x[1])
        report.append(f"**事件类型**: {top_type[0]} 是当前最主要的事件类型，")
        report.append(f"共 {top_type[1]} 件，占比 {top_type[1]/analysis_results['total_events']*100:.1f}%")

        if top_type[0] in ["地缘政治", "货币政策"]:
            report.append(f"这对黄金价格产生直接性的影响。")
        report.append("")

    report.append("### 6.3 价格走势判断")
    report.append("")

    if bullish > bearish and analysis_results['high_impact_count'] > 0:
        report.append("**短期走势**: 预计金价将维持强势格局")
        report.append("")
        report.append("**支撑因素**: 美联储降息预期、地缘政治风险、央行购金需求")
    elif bearish > bullish:
        report.append("**短期走势**: 预计金价存在一定回调压力")
        report.append("")
        report.append("**风险因素**: 需要关注市场情绪变化")
    else:
        report.append("**短期走势**: 预计金价将维持震荡整理")
        report.append("")
        report.append("**建议**: 关注后续政策面和基本面变化")

    report.append("")
    report.append("---")
    report.append("")
    report.append("## 七、投资建议与风险提示")
    report.append("")

    report.append("### 投资建议")
    report.append("")
    report.append("1. **顺势而为**: 当前市场情绪偏多，可适度配置黄金资产")
    report.append("2. **分散风险**: 建议将黄金作为投资组合的组成部分（非全部）")
    report.append("3. **关注时机**: 可在价格回调时逢低吸纳")

    report.append("")
    report.append("### 风险提示")
    report.append("")
    report.append("1. **金价处于历史高位**: 存在短期冲高回落风险")
    report.append("2. **政策不确定性**: 美联储货币政策变化可能影响金价")
    report.append("3. **地缘政治变化**: 局势缓解可能导致避险情绪降温")

    report.append("")
    report.append("---")
    report.append("")
    report.append("*本报告由AI系统自动生成，仅供参考，不构成投资建议*")

    return "\n".join(report)


def save_report(report_content):
    os.makedirs(os.path.dirname(DAILY_REPORT_FILE), exist_ok=True)
    with open(DAILY_REPORT_FILE, 'w', encoding='utf-8') as f:
        f.write(report_content)


def main():
    print("Loading impact analysis...")
    analysis_results = load_impact_analysis()

    print("Generating report...")
    report_content = generate_report(analysis_results)

    print("Saving report...")
    save_report(report_content)
    print(f"Saved to {DAILY_REPORT_FILE}")

    return report_content


if __name__ == "__main__":
    main()