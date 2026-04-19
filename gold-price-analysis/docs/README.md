# 黄金价格走势分析系统

## 一、项目概述

本系统从国际新闻和国际形势信息中提取结构化洞察，分析对黄金价格走势的影响，并生成可读的分析报告与可视化结果。

---

## 二、数据源说明

### 2.1 数据来源

| 来源 | 数量 | URL | 说明 |
|------|------|-----|------|
| 新浪财经 | 7条 | finance.sina.com.cn | 国内权威财经媒体，金价数据准确，报道及时 |
| Reuters | 7条 | reuters.com | 国际金融资讯权威机构，影响力大，英文标杆 |

### 2.2 数据选择理由

**为什么选择新浪财经？**
1. **权威性**：新浪财经是国内主流财经媒体，数据来源可靠
2. **本地化**：中文报道，便于理解国内黄金市场动态
3. **价格数据**：包含国内金店价格、投资金条价格等独家数据
4. **覆盖全面**：涉及黄金饰品、投资金条、黄金ETF等多品类

**为什么选择Reuters？**
1. **国际影响力**：全球最大的新闻机构之一，金融市场消息权威
2. **英文标准**：国际金融市场标准信息来源，便于对标国际金价
3. **分析深度**：有专业分析师观点和机构预测数据
4. **政策敏感度**：对美联储政策、贸易战等地缘政治事件报道及时

**为什么中英文混合？**
- 兼顾国内外市场动态
- 便于对比分析国内外金价走势差异
- 符合题目要求"中英文混合更佳"

### 2.3 数据获取方式

**手动复制粘贴流程**：
1. 打开目标URL（新浪财经/Reuters）
2. 复制文章标题(title)
3. 复制正文内容(content)（摘要或主要内容）
4. 记录来源(source)和发布时间(pub_time)
5. 保存为JSON格式到 `data/raw/news_raw.json`

### 2.4 数据质量

| 检查项 | 状态 |
|--------|------|
| 数据量：14条（满足10-20条要求） | ✅ |
| 字段完整：title, content, source, pub_time, url | ✅ |
| 中英文混合：7条中文+7条英文 | ✅ |
| 内容实质性：有具体金价数据和分析 | ✅ |
| 时间跨度：2025年3月-2026年1月 | ✅ |

---

## 三、系统架构

```
├── data/
│   ├── raw/news_raw.json          # 原始数据（14条新闻）
│   └── processed/
│       ├── news_cleaned.json     # 清洗后数据
│       ├── news_structured.json # 结构化抽取结果
│       └── impact_analysis.json # 影响力分析结果
├── src/
│   ├── clean_data.py            # 数据清洗
│   ├── extract_schema.py      # 结构化抽取（LLM/关键词）
│   ├── analyze_impact.py     # 影响力分析
│   ├── generate_report.py    # 报告生成
│   ├── visualize.py         # 可视化
│   └── run.py              # 主流程入口
├── output/
│   ├── daily_report.md       # 分析日报
│   └── charts/             # 可视化图表
├── docs/README.md           # 说明文档
└── requirements.txt        # 依赖
```

---

## 四、Schema设计

### 4.1 字段设计

| 字段 | 类型 | 说明 | 设计理由 |
|------|------|------|----------|
| event_type | 枚举 | 事件类型（地缘政治/货币政策/经济数据/市场情绪/央行购金） | 区分不同类型事件，便于分类统计 |
| country | 列表 | 相关国家，如USA/China/Russia | 分析地缘政治影响范围 |
| impact_direction | 枚举 | 影响方向（利多/利空/中性） | 直接服务于投资决策 |
| impact_level | 枚举 | 影响程度（高/中/低） | 区分事件重要性 |
| related_indicators | 列表 | 相关指标（美元指数/通胀率/利率/黄金ETF�� | 关联关键经济指标 |
| impact_mechanism | 字符串 | 影响机制（逻辑链） | 体现逻辑链，满足"分析必须有逻辑支撑" |
| confidence | 浮点数 | 置信度(0.0-1.0) | 用于结果校验和可信度评估 |

### 4.2 设计理由总结

- **event_type**：便于按类型统计事件分布，了解主要影响因素
- **impact_direction/level**：直接服务于投资决策，区分优先级
- **impact_mechanism**：体现逻辑链，让分析有据可依
- **confidence**：校验LLM抽取结果的可靠性

---

## 五、AI使用方式

### 5.1 千问模型调用

**使用场景**：结构化信息抽取

```python
from dashscope import Generation

response = Generation.call(
    model="qwen-turbo",
    api_key=os.environ.get("DASHSCOPE_API_KEY"),
    messages=[
        {"role": "system", "content": "你是一个金融分析师，擅长分析黄金价格影响因素。"},
        {"role": "user", "content": prompt}
    ],
    temperature=0.3  # 低温度，更确定的输出
)
```

### 5.2 Prompt设计

```python
EXTRACT_PROMPT = """你是一个金融分析师。请从以下黄金相关新闻中抽取结构化信息。

新闻内容：
标题：{title}
正文：{content}
来源：{source}
发布时间：{pub_time}

请分析这条新闻对黄金价格的影响，并按以下JSON格式输出：
{{
  "event_type": "事件类型(地缘政治/货币政策/经济数据/市场情绪/央行购金/其他)",
  "country": ["相关国家，如USA/China/Russia等"],
  "impact_direction": "影响方向(利多/利空/中性)",
  "impact_level": "影响程度(高/中/低)",
  "related_indicators": ["相关指标，如美元指数/通胀率/利率/黄金ETF等"],
  "impact_mechanism": "影响机制说明(逻辑链)",
  "confidence": 置信度(0.0-1.0)
}}

只输出JSON，不要其他内容。"""
```

**Prompt设计思路**：
1. 设定角色：金融分析师
2. 提供输入：标题、正文、来源、时间
3. 指定输出格式：JSON结构化
4. 说明字段要求：7个必填字段

### 5.3 错误处理机制

**Fallback机制**（关键词匹配）：

当LLM调用失败时，使用关键词匹配作为备选方案：

| 关键词 | 事件类型 | 影响方向 | 影响程度 |
|--------|----------|----------|----------|
| 美联储/降息/利率/Fed/rate cut | 货币政策 | 利多 | 高 |
| 关税/贸易战/tariff/trade war/中美 | 地缘政治 | 利多 | 高 |
| 央行/购金/central bank/储备 | 央行购金 | 利多 | 高 |
| 新高/record high/暴涨/surged | 市场情绪 | 利多 | 中 |
| 跌/fell/drop/profit taking | - | 中性 | - |

**错误处理流程**：
```
LLM调用
    ↓ 失败
检查API Key是否存在
    ↓ 否 → 关键词fallback
尝试关键词匹配
    ↓ 成功
返回结构化结果
```

---

## 六、核心流程说明

### 6.1 完整处理流程

```
Step 1: 数据清洗 (clean_data.py)
├── 加载原始数据 (14条)
├── 去除重复标题
├── 标准化字段格式
└── 输出：清洗后数据

Step 2: 结构化抽取 (extract_schema.py)
├── 逐条读取新闻（分批处理，非一次性）
├── 调用千问API提取结构化信息
├── 失败则使用关键词fallback
├── 输出：结构化JSON + confidence

Step 3: 影响力分析 (analyze_impact.py)
├── 计算影响力评分
│   score = direction_score × level_score
│   利多=1, 利空=-1, 中性=0
│   高=1.0, 中=0.6, 低=0.3
├── 统计分布（类型/国家/指标）
└── 输出：影响力分析结果

Step 4: 报告生成 (generate_report.py)
├── 生成Markdown格式报告
├── 包含Top 5重要事件
├── 综合分析和投资���议
└── 输出：daily_report.md

Step 5: 可视化 (visualize.py)
├── 影响方向分布图
├── 事件类型饼图
├── 国家分布图
├── Top事件排名图
└── 输出：4张PNG图表
```

### 6.2 分批处理说明

**为什么要逐条处理而非批量？**
1. **避免API超时**：批量调用可能超长文本限制
2. **独立分析**：每条新闻独立分析，避免上下文干扰
3. **错误隔离**：单条失败不影响其他
4. **日志清晰**：便于追踪每条处理结果

---

## 七、数据清洗说明

### 7.1 清洗逻辑

```python
def clean_data(data):
    # 1. 去除重复标题
    seen_titles = set()
    for item in data:
        if title in seen_titles:
            continue
        seen_titles.add(title)
    
    # 2. 标准化字段
    cleaned_item = {
        'news_id': ...,
        'title': item.get('title', '').strip(),
        'content': item.get('content', '').strip(),
        'source': item.get('source', '').strip(),
        'pub_time': item.get('pub_time', '').strip(),
        'url': item.get('url', '').strip()
    }
    
    return cleaned
```

### 7.2 清洗内容

- ✅ 去除重复标题的新闻
- ✅ 去除首尾空白
- ✅ 保留URL用于追溯来源

---

## 八、结果校验说明

### 8.1 置信度使用

LLM返回的confidence字段用于校验：

| confidence范围 | 含义 | 处理方式 |
|-----------------|------|----------|
| 0.8-1.0 | 高可信 | 直接采用 |
| 0.5-0.8 | 中可信 | 建议复核 |
| 0.0-0.5 | 低可信 | 标记需人工审核 |

### 8.2 统计校验

- 利多/利空/中性 总和 = 总事件数
- 事件类型分布总和 = 总事件数
- 置信度平均值 > 0.6 为合格

---

## 九、影响因素分析逻辑

### 9.1 判断逻辑

基于关键词判断事件对黄金价格的影响：

**利多因素**（价格上涨）：
- 美联储降息 → 美元走弱 → 黄金吸引力上升
- 地缘政治风险 → 避险需求上升 → 黄金需求增加
- 央行购金 → 实物需求增加 → 支撑金价
- 关税战/贸易摩擦 → 避险情绪升温 → 资金流入黄金

**利空因素**（价格下跌）：
- 美联储加息 → 美元走强 → 黄金承压
- 经济复苏 → 避险需求下降
- 地缘政治缓和 → 避险情绪降温

**中性因素**：
- 震荡整理、盈利了结、观望情绪

### 9.2 影响力评分公式

```
impact_score = direction_score × level_score

direction_score:
  利多 = +1
  利空 = -1
  中性 = 0

level_score:
  高 = 1.0
  中 = 0.6
  低 = 0.3

最终得分范围：-1.0 ~ +1.0
```

---

## 十、使用方法

### 10.1 安装依赖

```bash
pip install -r requirements.txt
```

### 10.2 配置API Key

```bash
# Windows
set DASHSCOPE_API_KEY=your-api-key

# Linux/Mac
export DASHSCOPE_API_KEY=your-api-key
```

### 10.3 运行

```bash
cd gold-price-analysis
python run.py
```

### 10.4 查看结果

- 分析日报：`output/daily_report.md`
- 可视化图表：`output/charts/*.png`

---

## 十一、输出示例

见以下文件：
- `output/daily_report.md` - 完整分析日报
- `output/charts/impact_distribution.png` - 影响方向分布图
- `output/charts/event_type_pie.png` - 事件类型饼图
- `output/charts/country_distribution.png` - 国家分布图
- `output/charts/top_events.png` - Top事件排名图

---

## 十二、注意事项

1. 数据需手动复制粘贴到 `data/raw/news_raw.json`
2. LLM API Key需要配置才能使用千问抽取
3. 不配置API Key时，系统使用关键词匹配fallback模式
4. confidence字段可用于结果校验
5. 本系统仅供学习参考，不构成投资建议