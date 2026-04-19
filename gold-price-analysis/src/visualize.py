import json
import os
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
BASE_DIR = os.path.dirname(SCRIPT_DIR)
OUTPUT_DIR = os.path.join(BASE_DIR, "output")
DATA_DIR = os.path.join(BASE_DIR, "data")
PROCESSED_DATA_DIR = os.path.join(DATA_DIR, "processed")
CHARTS_DIR = os.path.join(OUTPUT_DIR, "charts")

IMPACT_ANALYSIS_FILE = os.path.join(PROCESSED_DATA_DIR, "impact_analysis.json")


plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'Arial Unicode MS']
plt.rcParams['axes.unicode_minus'] = False


def load_impact_analysis():
    with open(IMPACT_ANALYSIS_FILE, 'r', encoding='utf-8') as f:
        return json.load(f)


def plot_impact_distribution(analysis_results, save_path):
    bullish = analysis_results['bullish_count']
    bearish = analysis_results['bearish_count']
    neutral = analysis_results['neutral_count']

    labels = ['Bullish\n(Li Duo)', 'Bearish\n(Li Kong)', 'Neutral']
    sizes = [bullish, bearish, neutral]
    colors = ['#2ecc71', '#e74c3c', '#95a5a6']

    fig, ax = plt.subplots(figsize=(8, 6))
    bars = ax.bar(labels, sizes, color=colors, edgecolor='white', linewidth=2)

    for bar, size in zip(bars, sizes):
        height = bar.get_height()
        ax.annotate(f'{size}',
                    xy=(bar.get_x() + bar.get_width() / 2, height),
                    xytext=(0, 3),
                    textcoords="offset points",
                    ha='center', va='bottom',
                    fontsize=14, fontweight='bold')

    ax.set_title('Impact Direction Distribution\n(Impact on Gold Price)', fontsize=14, fontweight='bold')
    ax.set_ylabel('Number of Events', fontsize=12)
    ax.set_ylim(0, max(sizes) * 1.2 if max(sizes) > 0 else 1)

    plt.tight_layout()
    plt.savefig(save_path, dpi=150, bbox_inches='tight')
    plt.close()
    print(f"Saved: {save_path}")


def plot_event_type_pie(analysis_results, save_path):
    event_dist = analysis_results['event_type_distribution']

    if not event_dist:
        return

    labels = list(event_dist.keys())
    sizes = list(event_dist.values())
    colors = ['#3498db', '#e74c3c', '#2ecc71', '#f39c12', '#9b59b6', '#1abc9c']

    fig, ax = plt.subplots(figsize=(8, 8))
    wedges, texts, autotexts = ax.pie(sizes, labels=labels, autopct='%1.1f%%',
                                     colors=colors[:len(sizes)],
                                     explode=[0.02] * len(sizes),
                                     shadow=True, startangle=90)

    for text in texts:
        text.set_fontsize(10)
    for autotext in autotexts:
        autotext.set_fontsize(10)
        autotext.set_fontweight('bold')

    ax.set_title('Event Type Distribution', fontsize=14, fontweight='bold')

    plt.tight_layout()
    plt.savefig(save_path, dpi=150, bbox_inches='tight')
    plt.close()
    print(f"Saved: {save_path}")


def plot_country_distribution(analysis_results, save_path):
    country_dist = analysis_results['country_distribution']

    if not country_dist:
        return

    countries = list(country_dist.keys())
    counts = list(country_dist.values())

    countries = countries[:10]
    counts = counts[:10]

    fig, ax = plt.subplots(figsize=(10, 6))
    bars = ax.barh(countries, counts, color='#3498db', edgecolor='white')

    for bar, count in zip(bars, counts):
        width = bar.get_width()
        ax.annotate(f'{count}',
                    xy=(width, bar.get_y() + bar.get_height()/2),
                    xytext=(3, 0),
                    textcoords="offset points",
                    ha='left', va='center',
                    fontsize=11)

    ax.set_xlabel('Number of Events', fontsize=12)
    ax.set_title('Country/Region Distribution', fontsize=14, fontweight='bold')
    ax.invert_yaxis()

    plt.tight_layout()
    plt.savefig(save_path, dpi=150, bbox_inches='tight')
    plt.close()
    print(f"Saved: {save_path}")


def plot_timeline(analysis_results, save_path):
    import matplotlib.dates as mdates
    from datetime import datetime
    
    events = analysis_results.get('events', [])
    if not events:
        return
    
    date_score = {}
    for event in events:
        try:
            pub_time = event.get('pub_time', '')
            if pub_time:
                date = datetime.strptime(pub_time, '%Y-%m-%d')
                score = event.get('impact_score', 0)
                if date not in date_score:
                    date_score[date] = []
                date_score[date].append(score)
        except:
            continue
    
    if not date_score:
        return
    
    dates = sorted(date_score.keys())
    avg_scores = [sum(date_score[d])/len(date_score[d]) for d in dates]
    
    dates_str = [d.strftime('%Y-%m-%d') for d in dates]
    
    fig, ax = plt.subplots(figsize=(12, 5))
    colors = ['#2ecc71' if s > 0 else '#e74c3c' if s < 0 else '#95a5a6' for s in avg_scores]
    ax.bar(range(len(dates)), avg_scores, color=colors, edgecolor='white')
    ax.set_xticks(range(len(dates)))
    ax.set_xticklabels(dates_str, rotation=45, ha='right', fontsize=9)
    ax.set_ylabel('Average Impact Score', fontsize=11)
    ax.set_title('Event Timeline - Impact Score by Date', fontsize=13, fontweight='bold')
    ax.axhline(y=0, color='black', linewidth=0.5)
    plt.tight_layout()
    plt.savefig(save_path, dpi=150, bbox_inches='tight')
    plt.close()
    print(f"Saved: {save_path}")


def plot_indicator_trend(analysis_results, save_path):
    indicator_dist = analysis_results.get('indicator_distribution', {})
    
    if not indicator_dist:
        print(f"No indicator data, skip: {save_path}")
        return
    
    indicators = list(indicator_dist.keys())
    counts = list(indicator_dist.values())
    
    filtered = []
    filtered_counts = []
    for ind, cnt in zip(indicators, counts):
        if len(ind) > 1:
            filtered.append(ind)
            filtered_counts.append(cnt)
    
    if not filtered:
        print(f"No valid indicator data, skip: {save_path}")
        return
    
    filtered = filtered[:12]
    filtered_counts = filtered_counts[:12]
    
    fig, ax = plt.subplots(figsize=(10, 6))
    bars = ax.barh(range(len(filtered)), filtered_counts, color='#3498db', edgecolor='white')
    
    for bar, count in zip(bars, filtered_counts):
        width = bar.get_width()
        ax.annotate(f'{count}',
                    xy=(width, bar.get_y() + bar.get_height()/2),
                    xytext=(3, 0),
                    textcoords="offset points",
                    ha='left', va='center',
                    fontsize=10)
    
    ax.set_yticks(range(len(filtered)))
    ax.set_yticklabels(filtered, fontsize=9)
    ax.set_xlabel('Mentions Count', fontsize=11)
    ax.set_title('Key Indicators Distribution\n(USD Index, Gold Price, Interest Rate, etc.)', fontsize=13, fontweight='bold')
    ax.invert_yaxis()
    plt.tight_layout()
    plt.savefig(save_path, dpi=150, bbox_inches='tight')
    plt.close()
    print(f"Saved: {save_path}")


def plot_top_events(analysis_results, save_path):
    events = analysis_results['events'][:10]

    if not events:
        return

    titles = []
    labels = []
    for e in events:
        title = e['title'][:20] + '...' if len(e['title']) > 20 else e['title']
        direction = e.get('impact_direction', '中性')
        level = e.get('impact_level', '低')
        labels.append(f"{direction}({level})")
        titles.append(title)
    
    direction_map = {'利多': 1, '利空': -1, '中性': 0}
    level_map = {'高': 1.0, '中': 0.6, '低': 0.3}
    
    scores = []
    for e in events:
        d = direction_map.get(e.get('impact_direction'), 0)
        l = level_map.get(e.get('impact_level'), 0.3)
        scores.append(d * l)

    colors = ['#2ecc71' if s > 0 else '#e74c3c' if s < 0 else '#95a5a6' for s in scores]

    fig, ax = plt.subplots(figsize=(12, 8))
    bars = ax.barh(range(len(titles)), scores, color=colors, edgecolor='white')

    ax.set_yticks(range(len(titles)))
    ax.set_yticklabels([f"{t}\n({l})" for t, l in zip(titles, labels)], fontsize=8)
    ax.set_xlabel('Impact Score (Direction × Level)', fontsize=11)
    ax.set_title('Top 10 Events by Impact Score\n(利多(高)=1.0, 利空(高)=-1.0)', fontsize=13, fontweight='bold')
    ax.axvline(x=0, color='black', linewidth=0.5)
    ax.set_xlim(-1.2, 1.2)
    ax.invert_yaxis()

    plt.tight_layout()
    plt.savefig(save_path, dpi=150, bbox_inches='tight')
    plt.close()
    print(f"Saved: {save_path}")


def main():
    print("Loading impact analysis...")
    analysis_results = load_impact_analysis()

    print("Generating visualizations...")
    os.makedirs(CHARTS_DIR, exist_ok=True)

    plot_impact_distribution(analysis_results, os.path.join(CHARTS_DIR, 'impact_distribution.png'))
    plot_event_type_pie(analysis_results, os.path.join(CHARTS_DIR, 'event_type_pie.png'))
    plot_country_distribution(analysis_results, os.path.join(CHARTS_DIR, 'country_distribution.png'))
    plot_timeline(analysis_results, os.path.join(CHARTS_DIR, 'timeline.png'))
    plot_indicator_trend(analysis_results, os.path.join(CHARTS_DIR, 'indicator_trend.png'))
    plot_top_events(analysis_results, os.path.join(CHARTS_DIR, 'top_events.png'))

    print("Visualization complete!")


if __name__ == "__main__":
    main()