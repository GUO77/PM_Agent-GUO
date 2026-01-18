# PM Agent 逻辑文档

本文档详细说明PM Agent的分析生成逻辑、页面显示逻辑和PDF生成逻辑。

## 一、分析生成逻辑 (agent.py)

### 1.1 核心流程 (`process` 方法)

**位置**: `agent.py` 第 `741-851` 行

**流程步骤**:
1. **数据提取** (第 `768-777` 行)
   - 如果提供了文件路径，调用 `DataExtractor.extract_metrics` 提取业务指标
   - 提取的数据包括：留存率、流失率、用户行为指标等
   - 格式化为字符串供LLM使用

2. **痛点分析** (第 `779-782` 行)
   - 调用 `clean_and_analyze_feedback` 方法
   - 传入参数：`feedback_data`, `product_mode`, `priority_model`
   - 返回：`List[PainPointAnalysis]`

3. **PRD生成** (第 `785-809` 行)
   - 调用 `generate_prd` 方法
   - 传入参数：痛点分析结果、产品信息、产品模式、用户指标、优先级模型
   - 返回：`PRDDocument`

4. **优先级评估** (第 `822-850` 行，可选)
   - 为每个功能需求计算ICE或RICE评分
   - 根据 `priority_model` 选择计算方法
   - 失败不影响主流程

### 1.2 痛点分析逻辑 (`clean_and_analyze_feedback`)

**位置**: `agent.py` 第 `287-456` 行

**Prompt结构**:
```
System Prompt: 根据product_mode (ToC/ToB) 选择不同的专家角色
Human Prompt: 
  - 用户反馈内容: {feedback_summary}
  - 要求:
    1. 应用"5 Whys"法则进行根本原因分析（基于用户反馈中的具体问题）
    2. 构建场景描述（必须基于用户反馈）
    3. 基于{priority_model}模型评估痛点优先级
    4. 输出2-4个最关键的痛点（必须来自用户反馈，不要编造）
```

**关键约束** (第 `315-328` 行):
- **重要**: 必须完全基于用户提供的反馈内容进行分析
- **禁止**: 不要编造内容，不要分析工具本身
- **JSON格式**: 根据 `priority_model` 动态生成格式示例（ICE或RICE）

**思考步骤**:
- 步骤1: "📊 步骤1：开始数据清洗与痛点挖掘..."
- 步骤2: "🔍 步骤2：应用5 Whys法则进行根因分析，使用{priority_model}模型评估痛点优先级..."
- 步骤3: 根据用户选择的模型显示正确的步骤描述

### 1.3 PRD生成逻辑 (`generate_prd`)

**位置**: `agent.py` 第 `466-736` 行

**Prompt结构**:
```
System Prompt: 根据product_mode (ToC/ToB) 选择不同的专家角色
Human Prompt:
  - 产品名称: {{product_name}}
  - 产品描述: {{product_desc}}
  - 用户数据指标: {{user_metrics}}
  - 痛点分析: {{pain_points}} (已使用{model_name}模型评估优先级)
  
  重要提示:
  - 所有内容必须基于用户反馈和痛点分析，不要编造
  - 所有优先级评估必须基于{model_name}模型
  - 用户故事和功能需求的优先级必须与关联痛点的{model_name}评分保持一致
  - 确保所有字段都有内容，不要留空
  - 背景、用户故事、功能需求都必须与用户反馈相关
```

**关键约束** (第 `550-563` 行):
- **重要**: 必须完全基于用户提供的反馈和痛点分析生成PRD
- **禁止**: 不要编造内容，不要分析工具本身
- **关联性**: 所有内容必须与用户输入相关

**思考步骤** (第 `482-483` 行):
- 根据用户选择的模型动态显示:
  - 如果选择ICE: "📝 步骤3：基于痛点生成PRD文档，计算ICE评分..."
  - 如果选择RICE: "📝 步骤3：基于痛点生成PRD文档，计算RICE评分..."
  - 否则: "📝 步骤3：基于痛点生成PRD文档，计算优先级评分..."
- 步骤4: "🎯 步骤4：PRD文档生成完成"

**输出结构**:
- `title`: PRD标题
- `background_structured`: 结构化背景（问题、影响、数据、数据来源）
- `user_stories_structured`: 结构化用户故事（ID、故事、优先级、关联痛点）
- `functional_requirements`: 功能需求列表（ID、名称、描述、验收标准、优先级、关联关系、依赖）
- `acceptance_criteria_structured`: 结构化验收标准（标准、优先级、是否全局）
- `data_metrics`: 数据指标列表

### 1.4 优先级评估逻辑

**ICE模型** (`_calculate_ice`, 第 `99-175` 行):
- 公式: `Score = Impact × Confidence × Ease`
- 参数范围: 1-10
- 如果参数未提供，使用LLM智能推断

**RICE模型** (`_calculate_rice`, 第 `177-263` 行):
- 公式: `Score = (Reach × Impact × Confidence) / (Effort × 100)`
- 参数:
  - Reach: 具体数值（如5000 users/month）
  - Impact: 1-3量表
  - Confidence: 百分比（如80%）
  - Effort: 人月（如2 person-months）
- 如果参数未提供，使用LLM智能推断

## 二、页面显示逻辑 (PRDPanel.tsx)

### 2.1 组件结构

**位置**: `/Users/guoyaxian/Documents/cursor/pm-agent/src/components/dashboard/PRDPanel.tsx`

**主要Tabs**:
1. **背景** (`background`)
2. **痛点** (`painpoints`)
3. **用户故事** (`stories`)
4. **功能需求** (`requirements`)
5. **验收标准** (`criteria`)

### 2.2 背景显示逻辑 (第 `327-440` 行)

**结构化背景显示**:
- **问题描述** (第 `332-362` 行):
  - 去除HTML标签: `text.replace(/<[^>]*>/g, '')`
  - 按换行分割段落
  - 清理冗余标号: 去除开头的数字+标点、符号、标点
  - 使用"数字、"格式标号，颜色 `#0F1729`，400字重
  - 每个新标号前换行

- **业务影响** (第 `364-399` 行):
  - 同样的清理逻辑
  - 额外清理: 去除连续的句号、开头的句号

- **数据支撑** (第 `401-440` 行):
  - 同样的清理逻辑
  - 高亮显示关键指标数值（使用主色蓝色 `#007BFF`）
  - 标号用 `#0F1729`

**清理规则** (第 `346-348` 行, 第 `380-385` 行):
```typescript
let cleaned = para.trim()
  .replace(/^\d+[\.、•·▪▫]\s*/, '')  // 去除开头的数字+标点
  .replace(/^[•·▪▫]\s*/, '')  // 去除开头的符号
  .replace(/^[、，。]\s*/, '')  // 去除开头的标点
  .replace(/\s*[、，。]\s*$/, '')  // 去除结尾的标点
  .replace(/\s*\.\s*\./g, '.')  // 去除连续的句号
  .replace(/^\.\s*/, '');  // 去除开头的句号
```

### 2.3 功能需求显示逻辑 (第 `547-650` 行)

**验收标准清理** (第 `598-614` 行):
- 去除HTML标签
- 去除开头的数字+标点、符号、标点
- 使用"数字、"格式标号
- 高亮显示关键指标数值（蓝色）

### 2.4 痛点显示逻辑 (第 `250-325` 行)

**条件渲染**:
- 如果存在 `ice_score_structured`，显示ICE评分
- 如果存在 `rice_score_structured`，显示RICE评分
- 显示评分详情（Impact、Confidence、Ease/Reach、Effort）
- 显示总分

## 三、PDF生成逻辑 (pdf_generator.py)

### 3.1 核心方法 (`generate_pdf`)

**位置**: `pdf_generator.py` 第 `525-575` 行

**流程**:
1. 准备数据 (第 `530-560` 行)
   - 提取痛点分析、PRD文档
   - 计算优先级统计（P0/P1/P2数量）
   - 准备时间戳

2. 渲染HTML (第 `562-565` 行)
   - 使用Jinja2模板引擎
   - 传入数据到模板

3. 生成PDF (第 `567-575` 行)
   - 使用WeasyPrint将HTML转换为PDF
   - 返回BytesIO对象

### 3.2 HTML模板结构

**位置**: `pdf_generator.py` 第 `16-525` 行

**主要部分**:
1. **封面** (第 `230-240` 行):
   - PRD标题
   - 产品模式标签（ToC/ToB）
   - 生成时间
   - 居中显示（使用flexbox）

2. **目录** (第 `242-254` 行):
   - 执行摘要
   - 痛点分析
   - 需求背景
   - 用户故事
   - 功能需求清单
   - 验收标准
   - 数据指标

3. **执行摘要** (第 `256-261` 行):
   - 反馈数量
   - 痛点统计（P0/P1/P2数量）

4. **痛点分析** (第 `263-284` 行):
   - 显示每个痛点的详细信息
   - 显示RICE/ICE评分（如果存在）

5. **需求背景** (第 `286-308` 行):
   - 结构化显示：问题描述、业务影响、数据支撑
   - 使用 `clean_html` 过滤器去除HTML标签

6. **用户故事** (第 `310-331` 行):
   - 结构化显示：优先级、故事内容、关联痛点
   - 如果结构化数据不存在，使用旧格式

7. **功能需求清单** (第 `333-380` 行):
   - 表格显示：需求编号、需求名称、描述、优先级、关联关系
   - 显示验收标准（如果存在）

8. **验收标准** (第 `382-420` 行):
   - 区分总体验收标准和功能级验收标准
   - 显示优先级

### 3.3 数据清理 (`clean_html` 函数)

**位置**: `pdf_generator.py` 第 `476-485` 行

**功能**:
- 去除所有HTML标签
- 保留纯文本内容
- 注册为Jinja2过滤器

**使用**:
- 在模板中使用 `| clean_html` 过滤器
- 例如: `{{ prd.background_structured.problem | clean_html }}`

## 四、关键约束和注意事项

### 4.1 Prompt约束

1. **必须基于用户输入**:
   - 所有分析必须基于用户提供的反馈内容
   - 禁止编造内容
   - 禁止分析工具本身

2. **优先级模型一致性**:
   - 用户选择的模型（ICE/RICE）必须全局应用
   - 痛点、用户故事、功能需求、验收标准的优先级必须一致

3. **数据验证**:
   - 背景数据必须标注来源
   - 如果无法标注，标记为"需验证"

### 4.2 显示格式规范

1. **标号格式**:
   - 使用"数字、"格式（如"1、"、"2、"）
   - 颜色: `#0F1729`
   - 字重: 400
   - 每个新标号前换行

2. **清理规则**:
   - 去除HTML标签
   - 去除冗余的标号和标点
   - 去除连续的句号
   - 去除开头的标点

3. **高亮规则**:
   - 关键指标数值使用主色蓝色 `#007BFF`
   - 标号使用 `#0F1729`

### 4.3 错误处理

1. **LLM调用失败**:
   - 添加try-except块
   - 记录错误到思考过程
   - 使用备用方案或默认值

2. **数据解析失败**:
   - 单个项目解析失败不影响整体流程
   - 记录警告信息
   - 继续处理其他项目

3. **超时处理**:
   - LLM调用设置120秒超时
   - 前端API调用设置5分钟超时
   - 使用AbortController处理超时

## 五、数据流图

```
用户输入 (反馈数据/文件)
    ↓
[数据提取] → 业务指标
    ↓
[痛点分析] → PainPointAnalysis列表
    ↓
[PRD生成] → PRDDocument
    ↓
[优先级评估] (可选) → 功能需求评分
    ↓
FinalOutput
    ↓
    ├─→ [前端显示] → PRDPanel组件
    └─→ [PDF生成] → PDF文件
```

## 六、关键文件位置

- **分析生成逻辑**: `/Users/guoyaxian/Desktop/pm-agent/agent.py`
- **页面显示逻辑**: `/Users/guoyaxian/Documents/cursor/pm-agent/src/components/dashboard/PRDPanel.tsx`
- **PDF生成逻辑**: `/Users/guoyaxian/Desktop/pm-agent/pdf_generator.py`
- **数据模型**: `/Users/guoyaxian/Desktop/pm-agent/models.py`
- **API接口**: `/Users/guoyaxian/Desktop/pm-agent/app.py`
- **前端API调用**: `/Users/guoyaxian/Documents/cursor/pm-agent/src/lib/api.ts`
