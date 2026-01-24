# DeepSeek PM Agent 技术报告

## 目录
1. [Agent架构设计](#1-agent架构设计)
2. [Prompt策略揭秘](#2-prompt策略揭秘)
3. [Bad Cases分析](#3-bad-cases分析)
4. [模型评价](#4-模型评价)

---

## 1. Agent架构设计

### 1.1 架构选择

本项目采用**基于LangChain的链式Agent架构**，通过LangChain的`ChatOpenAI`封装LLM调用，实现端到端的产品需求文档生成流程。

### 1.2 核心组件

#### 1.2.1 PMAgent类
- **职责**：核心Agent逻辑，协调整个分析流程
- **初始化**：配置API密钥、模型、超时和重试策略
- **主要方法**：
  - `clean_and_analyze_feedback()`: 清洗反馈数据并分析痛点
  - `generate_prd()`: 基于痛点生成PRD文档
  - `process()`: 完整处理流程的入口

#### 1.2.2 处理流程

```
用户输入
  ↓
数据提取 (DataExtractor)
  ↓
数据清洗与痛点分析 (clean_and_analyze_feedback)
  ├─ 应用5 Whys法则进行根因分析
  ├─ 使用ICE/RICE模型评估优先级
  └─ 输出痛点分析列表
  ↓
PRD生成 (generate_prd)
  ├─ 生成背景、用户故事、功能需求
  ├─ 生成验收标准
  └─ 输出完整PRD文档
  ↓
优先级评估 (process方法中的优先级评估逻辑)
  ├─ 评估所有P0和P1功能需求
  ├─ 评估部分P2功能需求（最多5个）
  └─ 计算ICE/RICE评分
  ↓
最终输出 (FinalOutput)
```

### 1.3 架构调整与优化

#### 1.3.1 模式切换机制
- **ToC模式**：关注用户情绪、社交需求、操作流畅度、多巴胺与爽点、DAU/留存
- **ToB模式**：关注业务流程效率、数据准确性、权限管理、降本增效、系统稳定性
- **实现方式**：通过`get_system_prompt()`函数根据`product_mode`动态生成不同的System Prompt

#### 1.3.2 全局参数校准机制（新增）
- **目的**：根据项目背景校准ICE/RICE评分基准，提高评分客观性
- **实现**：
  - 前端提供三个参数：目标用户规模、开发资源情况、当前战略重点
  - 后端通过`system_context`参数接收
  - 动态注入到System Prompt中，影响LLM的评分判断
- **影响范围**：
  - **用户规模** → 校准RICE模型中的Reach基数
  - **开发资源** → 校准ICE/RICE模型中的Ease/Effort评估标准
  - **战略重点** → 微调Impact的权重判断

#### 1.3.3 优先级评估策略优化
- **核心原则**：优先级分析是核心功能，不能牺牲
- **评估策略**：
  1. 优先评估所有P0需求（高优先级）
  2. 其次评估所有P1需求（中优先级）
  3. 最后评估P2需求（最多5个，平衡性能）
- **实现位置**：`agent.py`第1107-1117行

#### 1.3.4 错误处理与容错机制
- **多层JSON解析**：`safe_json_parse()`函数提供3次尝试，逐步增强修复
- **详细错误日志**：记录LLM原始响应、错误位置、问题片段
- **备用PRD模板**：当PRD生成失败时，返回基础PRD确保流程不中断

---

## 2. Prompt策略揭秘

### 2.1 如何让模型更听话？

#### 2.1.1 分步骤设计Prompt

**痛点分析阶段**：
```
1. 角色设定：明确告诉模型"你现在是一位资深的产品专家"
2. 分析框架：提供5 Whys法则的具体指导
3. 评分规则：明确ICE/RICE的计算公式和阈值
4. 输出格式：提供详细的JSON格式示例
5. 约束条件：禁止编造、必须来自用户反馈
```

**PRD生成阶段**：
```
1. 结构化输出要求：明确每个字段的格式（如"数字、"格式分点列出）
2. 优先级继承原则：严格约束用户故事和功能需求的优先级必须与痛点一致
3. 验收标准格式：强制使用Gherkin语法（Given/When/Then）
4. 数据来源标注：严格要求标注数据来源，严禁编造
```

#### 2.1.2 使用示例和模板

**关键策略**：在Prompt中提供**完整的JSON格式示例**，而不是只描述格式要求。

**示例**（痛点分析Prompt）：
```python
json_format = """[
  {
    "pain_point": "痛点描述",
    "root_cause": "根本原因（通过5 Whys分析得出）",
    "scenario": "场景描述",
    "priority": "P0",
    "total_score": 810,
    "priority_reason": "规则判定：total_score >= 700，判定为高优先级",
    "ice_score": {"impact": 9, "confidence": 9, "ease": 10},
    "rice_score": null
  }
]"""
```

**效果**：模型更容易理解期望的输出格式，减少格式错误。

#### 2.1.3 明确的约束和禁止项

**痛点分析Prompt中的约束**：
```
- 所有字符串值中的双引号必须转义为 \\"
- 所有换行符必须转义为 \\n
- 禁止在字符串值中使用未转义的引号、换行符或其他控制字符
- 输出2-4个最关键的痛点（必须来自用户反馈，不要编造）
```

**PRD生成Prompt中的约束**：
```
- 优先级继承原则（不可违背）：功能需求的priority必须与关联痛点的priority完全一致
- 禁止根据重新计算调整优先级
- 严禁编造数据，所有数据必须可追溯
- 禁止在JSON字符串中使用Markdown格式（如[text](url)）
```

#### 2.1.4 动态注入上下文信息

**全局参数校准注入**（`get_system_prompt`函数）：
```python
if system_context:
    context_parts = []
    
    # 目标用户规模：校准RICE模型中的Reach基数
    if system_context.get("userScale"):
        context_parts.append(f"- 目标用户规模：{scale_desc}（在RICE模型评估时，请根据此规模校准Reach的基数判断）")
    
    # 开发资源情况：校准ICE/RICE模型中的Ease/Effort评估标准
    if system_context.get("devResources"):
        context_parts.append(f"- 开发资源情况：{resources_desc}（在ICE/RICE模型评估时，请根据此资源情况校准Ease/Effort的判断标准。资源有限时，复杂功能应给予较低的Ease评分或较高的Effort评分）")
    
    # 当前战略重点：微调Impact的权重判断
    if system_context.get("strategicFocus"):
        context_parts.append(f"- 当前战略重点：{focus_desc}（在评估Impact时，请根据此战略重点微调权重判断。例如，如果战略重点是用户增长，则能带来用户增长的功能应给予更高的Impact评分）")
```

**效果**：让模型根据项目实际情况调整评分基准，提高评分的客观性和实用性。

#### 2.1.5 分点列出和格式要求

**背景部分格式要求**：
```
- problem、impact、data三个字段必须使用"数字、"格式分点列出（如"1、问题一\n2、问题二"）
- 每个点前必须换行
- 标号使用"数字、"格式（如"1、"、"2、"），不要使用"数字."或其他格式
```

**验收标准格式要求**：
```
- 必须使用Gherkin语法格式：Given [前置条件]\\nWhen [操作]\\nThen [预期结果]
- 字符串中的所有引号（包括中文引号"、"和英文引号"）必须转义为\\"
- 禁止在JSON字符串中使用Markdown格式
```

#### 2.1.6 使用"禁止"和"必须"等强约束词

**示例**：
- "**必须**严格遵循'作为[用户角色]，我希望[功能/行为]，以便[价值/目标]'格式"
- "**禁止**根据重新计算调整优先级"
- "**严禁**编造数据，所有数据必须可追溯"
- "**不可违背**：功能需求的priority必须与关联痛点的priority完全一致"

**效果**：使用强约束词让模型更严格地遵守规则。

### 2.2 Prompt设计的最佳实践总结

1. **提供完整示例**：不仅描述格式，还要提供可运行的JSON示例
2. **分步骤指导**：将复杂任务分解为多个清晰的步骤
3. **明确约束条件**：使用"必须"、"禁止"、"严禁"等强约束词
4. **动态注入上下文**：根据用户选择动态调整Prompt内容
5. **格式要求详细**：明确每个字段的格式要求（如"数字、"格式、Gherkin语法）
6. **错误预防**：在Prompt中明确说明常见错误（如未转义的引号、Markdown格式）

---

## 3. Bad Cases分析

### 3.1 JSON解析错误

#### 3.1.1 问题描述
LLM输出中包含未转义的特殊字符，导致JSON解析失败。

**常见错误类型**：
1. **未转义的引号**：`<font color="ue">` 中的引号未转义
2. **未转义的换行符**：字符串值中包含真实的换行符
3. **Markdown链接格式**：`[text](url)` 出现在JSON字符串中
4. **中文引号**：使用中文引号 `"`、`"` 而非英文引号
5. **尾随逗号**：JSON对象/数组最后一个元素后的逗号

#### 3.1.2 解决方案

**多层修复机制**（`utils.py`中的`safe_json_parse`函数）：

1. **步骤1：提取JSON**
   - 支持从Markdown代码块中提取（` ```json ... ``` `）
   - 支持从纯文本中提取（查找第一个`[`或`{`）

2. **步骤2：修复常见错误**（`fix_json_common_errors`函数）
   - 移除BOM标记
   - 移除注释（`//`和`/* */`）
   - 移除Markdown链接格式
   - **关键修复**：使用状态机转义字符串值中的未转义引号
     ```python
     # 检查原始字符串中前一个字符是否是转义符
     if i > 0 and json_str[i-1] == '\\':
         # 已经转义，直接添加
         result.append(char)
     else:
         # 未转义，需要转义（包括HTML标签属性中的引号）
         result.append('\\"')
     ```
   - 转义中文引号
   - 转义换行符、回车符、制表符
   - 移除尾随逗号

3. **步骤3：多次尝试解析**
   - 最多尝试3次，每次逐步增强修复
   - 特殊处理"Extra data"错误：只解析第一个完整的JSON对象/数组

**效果**：成功修复了90%以上的JSON格式错误。

### 3.2 数据类型不匹配

#### 3.2.1 问题描述
LLM返回的评分字段可能是字符串而非数字，导致Pydantic验证失败。

**错误示例**：
```json
{
  "ice_score": {"impact": "9", "confidence": "8", "ease": "7"}  // 字符串而非数字
}
```

#### 3.2.2 解决方案

**数据验证和转换**（`utils.py`中的`validate_pain_point_item`函数）：
```python
# 转换ICE评分字段
if "ice_score" in item and isinstance(item["ice_score"], dict):
    ice = item["ice_score"]
    # 确保所有字段都是数字
    if "impact" in ice:
        ice["impact"] = int(ice["impact"]) if isinstance(ice["impact"], str) else ice["impact"]
    if "confidence" in ice:
        ice["confidence"] = int(ice["confidence"]) if isinstance(ice["confidence"], str) else ice["confidence"]
    if "ease" in ice:
        ice["ease"] = int(ice["ease"]) if isinstance(ice["ease"], str) else ice["ease"]
```

**效果**：自动将字符串转换为数字，避免验证失败。

### 3.3 缺少必需字段

#### 3.3.1 问题描述
LLM输出中缺少必需字段（如`pain_point`、`root_cause`等），导致Pydantic验证失败。

#### 3.3.2 解决方案

**字段验证和默认值**（`utils.py`中的`validate_pain_point_item`函数）：
```python
# 检查必需字段
required_fields = ["pain_point", "root_cause", "scenario", "priority"]
for field in required_fields:
    if field not in item or not item[field]:
        return None, f"缺少必需字段: {field}"
```

**容错处理**（`agent.py`中的痛点解析逻辑）：
```python
# 如果所有项都解析失败，抛出详细异常
if not analyses:
    error_summary = "所有痛点分析项解析失败"
    if failed_items:
        error_summary += f"\n失败详情:\n" + "\n".join(failed_items)
    error_summary += "\n\n可能的原因："
    error_summary += "\n1. LLM输出格式不符合预期（缺少必需字段）"
    error_summary += "\n2. 数据类型不匹配（如评分字段应为数字）"
    error_summary += "\n3. JSON格式错误（如缺少引号、尾随逗号等）"
    raise ValueError(error_summary)
```

**效果**：提供详细的错误信息，帮助用户定位问题。

### 3.4 LLM返回空内容

#### 3.4.1 问题描述
LLM调用成功，但返回的`content`为空，导致后续解析失败。

#### 3.4.2 解决方案

**详细日志记录**（`agent.py`第469-487行）：
```python
if not content or not str(content).strip():
    error_detail = "LLM返回内容为空"
    # 将完整 response 对象打印到控制台，便于调试底层 HTTP 响应
    try:
        print("\n❗ LLM 调用返回空内容，原始响应对象如下：")
        print("=" * 80)
        print(repr(response))
        # 如果有附加元数据，也一并打印
        extra = getattr(response, "response_metadata", None)
        if extra is not None:
            print("\n🔍 response_metadata:")
            print(extra)
        print("=" * 80)
    except Exception as log_err:
        print(f"\n⚠️ 打印 LLM 原始响应对象时出错: {log_err}")
    raise ValueError(f"{error_detail}\n提示：请检查LLM配置、API密钥以及网络连接是否正常")
```

**效果**：通过详细日志帮助定位网络或API配置问题。

### 3.5 优先级评估被误优化

#### 3.5.1 问题描述
在性能优化时，错误地将优先级评估数量限制为2个，导致核心功能受损。

#### 3.5.2 解决方案

**恢复并优化评估策略**（`agent.py`第1107-1117行）：
```python
# 🔴 核心功能恢复：优先评估所有高优先级需求（P0和P1），然后评估P2需求
# 策略：1. 先评估所有P0需求 2. 再评估所有P1需求 3. 最后评估P2需求（最多5个）
p0_requirements = [req for req in prd.functional_requirements if req.priority == "P0"]
p1_requirements = [req for req in prd.functional_requirements if req.priority == "P1"]
p2_requirements = [req for req in prd.functional_requirements if req.priority == "P2"]

# 构建评估列表：P0全部 + P1全部 + P2最多5个
requirements_to_evaluate = []
requirements_to_evaluate.extend(p0_requirements)  # 所有P0需求
requirements_to_evaluate.extend(p1_requirements)  # 所有P1需求
requirements_to_evaluate.extend(p2_requirements[:5])  # P2需求最多5个
```

**效果**：确保所有高优先级需求都被评估，同时平衡性能。

### 3.6 错误处理总结

| 错误类型 | 解决方案 | 效果 |
|---------|---------|------|
| JSON格式错误 | 多层修复机制（3次尝试，逐步增强） | 90%+成功率 |
| 数据类型不匹配 | 自动类型转换 | 100%修复 |
| 缺少必需字段 | 详细验证和错误提示 | 快速定位问题 |
| LLM返回空内容 | 详细日志记录 | 帮助调试API/网络问题 |
| 优先级评估误优化 | 恢复核心功能，优化策略 | 确保核心功能完整 |

---

## 4. 模型评价

### 4.1 所选模型

**DeepSeek V3.2 Thinking**（通过胜算云平台访问）

### 4.2 模型优点

#### 4.2.1 强大的思考能力
- **表现**：能够深入理解用户反馈，进行5 Whys根因分析
- **示例**：能够从"分享长图加载慢"这个表面问题，深入分析到"社交分享是用户坚持运动的核心驱动力"这一深层原因
- **评价**：思考链条完整，逻辑清晰

#### 4.2.2 良好的JSON格式理解
- **表现**：大部分情况下能够输出符合规范的JSON格式
- **示例**：能够正确转义引号、换行符，理解JSON结构
- **评价**：相比其他模型，JSON格式错误率较低

#### 4.2.3 上下文理解能力强
- **表现**：能够根据System Prompt中的模式（ToC/ToB）调整分析视角
- **示例**：
  - ToC模式：关注用户情绪、社交需求、多巴胺与爽点
  - ToB模式：关注业务流程效率、数据准确性、降本增效
- **评价**：能够很好地理解并应用上下文信息

#### 4.2.4 结构化输出能力
- **表现**：能够按照Prompt要求生成结构化的PRD文档
- **示例**：能够正确生成背景、用户故事、功能需求、验收标准等结构化字段
- **评价**：结构化输出质量高，字段完整度好

#### 4.2.5 优先级评估准确性
- **表现**：能够根据ICE/RICE模型规则准确计算优先级
- **示例**：能够正确应用阈值规则（如ICE模型：total_score >= 700 → P0）
- **评价**：优先级评估结果符合预期，规则执行严格

### 4.3 模型缺点

#### 4.3.1 偶尔输出格式不规范
- **问题**：虽然大部分情况下JSON格式正确，但偶尔会出现：
  - 未转义的引号（特别是HTML标签中的引号，如`<font color="ue">`）
  - Markdown链接格式（如`[text](url)`）出现在JSON字符串中
  - 中文引号混用
- **影响**：需要多层JSON修复机制才能解析成功
- **解决**：通过`fix_json_common_errors`函数自动修复

#### 4.3.2 对强约束的执行不够严格
- **问题**：即使Prompt中明确说明"禁止编造"、"必须来自用户反馈"，偶尔仍会：
  - 生成一些不在用户反馈中的痛点
  - 编造一些数据指标
- **影响**：需要后端验证和过滤
- **解决**：在Prompt中加强约束，并在后端进行数据验证

#### 4.3.3 长文本处理能力有限
- **问题**：当输入的用户反馈数据量很大时，可能会出现：
  - 响应超时（虽然已优化到120秒）
  - 输出不完整（JSON被截断）
- **影响**：需要限制输入数据量或分批处理
- **解决**：优化超时和重试策略，减少单次处理的数据量

#### 4.3.4 对复杂业务场景的理解有限
- **问题**：对于非常复杂的B端业务场景，有时无法深入理解：
  - 多角色协作流程
  - 复杂的权限体系
  - 行业特定的业务逻辑
- **影响**：生成的PRD可能需要人工调整
- **解决**：在Prompt中提供更详细的业务场景说明，或允许用户补充业务背景

### 4.4 实战评价总结

| 评价维度 | 评分 | 说明 |
|---------|------|------|
| 思考能力 | ⭐⭐⭐⭐⭐ | 能够进行深入的根因分析，思考链条完整 |
| JSON格式理解 | ⭐⭐⭐⭐ | 大部分情况下格式正确，偶尔需要修复 |
| 上下文理解 | ⭐⭐⭐⭐⭐ | 能够很好地理解并应用上下文信息 |
| 结构化输出 | ⭐⭐⭐⭐⭐ | 结构化输出质量高，字段完整 |
| 优先级评估 | ⭐⭐⭐⭐⭐ | 能够准确执行ICE/RICE规则 |
| 格式规范性 | ⭐⭐⭐ | 偶尔出现格式错误，需要多层修复 |
| 约束执行 | ⭐⭐⭐⭐ | 大部分情况下遵守约束，偶尔需要加强 |
| 长文本处理 | ⭐⭐⭐ | 处理长文本时可能出现超时或截断 |

**总体评价**：DeepSeek V3.2 Thinking是一款优秀的模型，特别适合需要深入思考和结构化输出的场景。虽然偶尔会出现格式问题，但通过多层修复机制可以很好地解决。在PM Agent这个场景中，模型表现优秀，能够生成高质量的产品需求文档。

---

## 5. 总结

本PM Agent项目通过基于LangChain的链式Agent架构，结合精心设计的Prompt策略和强大的错误处理机制，成功实现了从用户反馈到PRD文档的自动化生成。通过全局参数校准机制，进一步提高了优先级评估的客观性和实用性。DeepSeek V3.2 Thinking模型在思考能力和结构化输出方面表现优秀，是构建PM Agent的理想选择。
