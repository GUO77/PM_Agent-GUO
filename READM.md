# DeepSeek PM Agent - 后端核心模块

基于DeepSeek的智能产品经理Agent，支持ToB/ToC模式切换，自动分析用户反馈并生成PRD文档。

## 📁 项目结构

```
pm-agent-backend/
├── models.py              # Pydantic数据模型定义
├── agent.py               # 核心Agent逻辑（LangChain）
├── pdf_generator.py       # PDF生成器（Jinja2 + WeasyPrint）
├── data_processor.py      # 多格式数据处理工具
├── example_usage.py       # 使用示例
├── requirements.txt       # 依赖配置
└── README.md             # 本文件
```

## 🚀 快速开始

### 1. 安装依赖

```bash
# 创建虚拟环境（推荐）
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 安装依赖
pip install -r requirements.txt
```

**注意事项：**

- **WeasyPrint系统依赖**：
  - macOS: `brew install cairo pango gdk-pixbuf libffi`
  - Ubuntu: `sudo apt-get install libcairo2 libpango-1.0-0 libgdk-pixbuf2.0-0`
  - Windows: 推荐使用`xhtml2pdf`替代（需修改`pdf_generator.py`）

### 2. 配置API密钥

```python
# 方式1：环境变量
export DEEPSEEK_API_KEY="your-api-key-here"

# 方式2：直接在代码中设置
agent = PMAgent(api_key="your-api-key-here")
```

### 3. 运行示例

```bash
python example_usage.py
```

## 💡 核心功能

### 1. 多格式数据输入

支持以下格式的反馈数据：

- ✅ **JSON**：标准结构化数据
- ✅ **Excel**：.xlsx / .xls 格式
- ✅ **Word**：.docx / .doc 格式（支持表格和段落）
- ✅ **PDF**：自动提取文本内容

```python
from data_processor import load_feedback_data

# 自动识别格式
input_data = load_feedback_data('feedback.xlsx')
```

### 2. ToB/ToC模式切换

根据产品类型自动调整分析视角：

```python
# ToC模式：关注用户体验、情感满足、社交需求
input_data = InputData(
    product_info=ProductInfo(
        name="HealthTrack Pro",
        mode="ToC"  # 消费级应用
    ),
    feedback_data=[...]
)

# ToB模式：关注业务效率、ROI、合规性
input_data = InputData(
    product_info=ProductInfo(
        name="ERP系统",
        mode="ToB"  # 企业级应用
    ),
    feedback_data=[...]
)
```

### 3. 智能痛点分析

- **5 Whys根因分析**：深挖问题本质
- **RICE优先级评估**：覆盖面、影响度、信心、成本
- **场景建模**：Who、When、Where、What

```python
agent = PMAgent(api_key="your-key")
result = agent.process(input_data)

# 查看思考过程
for step in result.thinking_process:
    print(step)

# 查看痛点分析
for analysis in result.analysis_summary:
    print(f"[{analysis.priority}] {analysis.pain_point}")
```

### 4. PRD文档生成

自动生成包含以下要素的专业PRD：

- 📋 项目背景
- 👤 用户故事
- ⚙️ 功能需求清单
- ✅ 验收标准
- 📈 数据指标

### 5. 多格式导出

```python
# 导出JSON
with open('prd_result.json', 'w') as f:
    json.dump(result.dict(), f, ensure_ascii=False, indent=2)

# 生成PDF报告
from pdf_generator import PDFGenerator
pdf_gen = PDFGenerator()
pdf_gen.save_to_file(result, "prd_report.pdf")
```

## 📖 详细使用示例

### 示例1：基础流程

```python
from agent import PMAgent
from models import InputData, ProductInfo, FeedbackItem

# 1. 创建Agent
agent = PMAgent(
    api_key="your-deepseek-api-key",
    base_url="https://api.deepseek.com/v1"
)

# 2. 准备数据
input_data = InputData(
    product_info=ProductInfo(
        name="跑步App",
        description="健康运动记录应用",
        mode="ToC"
    ),
    feedback_data=[
        FeedbackItem(
            id="F001",
            source="AppStore",
            user_level="VIP",
            content="分享图片生成太慢，体验很差"
        )
    ]
)

# 3. 执行分析
result = agent.process(input_data)

# 4. 查看结果
print(f"识别痛点: {len(result.analysis_summary)}个")
print(f"PRD标题: {result.generated_prd.title}")
```

### 示例2：从Excel加载

```python
from data_processor import DataProcessor

# Excel格式要求：
# | id   | source   | user_level | content                    |
# |------|----------|------------|----------------------------|
# | F001 | AppStore | VIP        | 分享功能体验差...           |

input_data = DataProcessor.load_excel('feedback.xlsx')
result = agent.process(input_data)
```

### 示例3：数据预处理

```python
from data_processor import DataProcessor

# 清洗数据：去重、过滤短文本
cleaned = DataProcessor.preprocess_feedback(
    raw_feedback,
    min_length=15,
    remove_duplicates=True
)
```

### 示例4：生成PDF报告

```python
from pdf_generator import PDFGenerator

pdf_gen = PDFGenerator()

# 方式1：生成字节流
pdf_bytes = pdf_gen.generate(result, feedback_count=10)

# 方式2：直接保存到文件
pdf_gen.save_to_file(
    result, 
    filename="prd_report.pdf",
    feedback_count=10
)
```

## 🎯 数据模型说明

### InputData（输入数据）

```python
{
    "product_info": {
        "name": "产品名称",
        "description": "产品描述",
        "mode": "ToC"  # 或 "ToB"
    },
    "feedback_data": [
        {
            "id": "F001",
            "source": "来源",
            "user_level": "用户等级",
            "content": "反馈内容",
            "timestamp": "时间戳"
        }
    ]
}
```

### FinalOutput（输出结果）

```python
{
    "product_mode": "ToC",
    "analysis_summary": [
        {
            "pain_point": "痛点描述",
            "root_cause": "根本原因",
            "scenario": "场景描述",
            "priority": "P0",
            "rice_score": {
                "reach": 80,
                "impact": 90,
                "confidence": 85,
                "effort": 30
            }
        }
    ],
    "generated_prd": {
        "title": "PRD标题",
        "background": "背景描述",
        "user_stories": ["用户故事1", "用户故事2"],
        "functional_requirements": [
            {
                "id": "REQ-01",
                "name": "需求名称",
                "description": "需求描述",
                "acceptance_criteria": "验收标准"
            }
        ],
        "acceptance_criteria": ["标准1", "标准2"],
        "data_metrics": ["指标1", "指标2"]
    },
    "thinking_process": ["步骤1", "步骤2", ...]
}
```

## 🔧 高级配置

### 自定义Prompt

```python
# 在agent.py中修改get_system_prompt函数
def get_system_prompt(product_mode: str) -> str:
    # 自定义ToC/ToB的Prompt逻辑
    pass
```

### 调整生成参数

```python
agent = PMAgent(
    api_key="your-key",
    temperature=0.7,  # 控制创造性（0-1）
    model="deepseek-chat"  # 模型选择
)
```

### PDF样式定制

在`pdf_generator.py`中修改`HTML_TEMPLATE`的CSS部分即可自定义样式。

## ⚠️ 注意事项

1. **API费用**：DeepSeek API按使用量计费，建议在正式环境前先小规模测试
2. **中文支持**：PDF生成需要系统支持中文字体，WeasyPrint会自动查找
3. **数据隐私**：如涉及敏感数据，请确保在安全环境下运行
4. **并发限制**：DeepSeek API有速率限制，批量处理时注意控制并发

## 🐛 常见问题

### Q1: WeasyPrint安装失败？

**A:** Windows用户推荐使用`xhtml2pdf`替代：

```python
# 修改pdf_generator.py
from xhtml2pdf import pisa

def generate_pdf(html_content):
    result = BytesIO()
    pisa.CreatePDF(html_content, dest=result)
    return result.getvalue()
```

### Q2: LLM输出格式不稳定？

**A:** 在`agent.py`中增加了异常处理和备用方案，如仍有问题可调整temperature参数。

### Q3: 如何处理大量反馈？

**A:** 建议分批处理：

```python
# 分批处理大量反馈
batch_size = 50
for i in range(0, len(all_feedback), batch_size):
    batch = all_feedback[i:i+batch_size]
    result = agent.process(InputData(...))
```

## 📚 后续开发计划

- [ ] Streamlit前端界面（第二阶段）
- [ ] 支持更多LLM模型（Claude、GPT等）
- [ ] 增加可视化图表生成
- [ ] 支持PRD版本管理
- [ ] 添加单元测试

## 📄 License

本项目仅供学习参考使用。

## 🤝 贡献

欢迎提交Issue和Pull Request！

---

**项目作者**: DeepSeek PM Agent Team  
**文档版本**: v2.1  
**最后更新**: 2024-05-20
