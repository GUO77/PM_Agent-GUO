# 功能需求生成逻辑文档

本文档详细说明系统如何从痛点分析生成功能需求的完整逻辑。

## 一、功能需求生成流程

### 1.1 数据输入

**输入数据**:
- `analyses`: 痛点分析列表（`List[PainPointAnalysis]`）
- `product_info`: 产品信息（包含name、description、mode）
- `product_mode`: 产品模式（ToC/ToB）
- `user_metrics`: 用户数据指标（从文件提取的业务数据）
- `priority_model`: 优先级评估模型（ICE/RICE）

### 1.2 核心方法

**位置**: `agent.py` 第 `475-736` 行

**方法**: `generate_prd`

## 二、Prompt结构

### 2.1 System Prompt

根据`product_mode`选择不同的专家角色：
- **ToC**: C端产品专家，关注用户情绪、社交需求、操作流畅度、多巴胺与爽点、DAU/留存
- **ToB**: B端/SaaS产品专家，关注业务流程效率、数据准确性、权限管理、降本增效、系统稳定性

### 2.2 Human Prompt结构

```
基于以下痛点分析，为产品"{{product_name}}"生成一份专业的PRD文档。

产品描述：{{product_desc}}

用户数据指标（优先使用）：
{{user_metrics}}

痛点分析（已使用{model_name}模型评估优先级）：
{{pain_points}}

重要提示：
- 所有内容必须基于用户反馈和痛点分析，不要编造
- 所有优先级评估必须基于{model_name}模型
- 用户故事和功能需求的优先级必须与关联痛点的{model_name}评分保持一致
- 确保所有字段都有内容，不要留空
- 背景、用户故事、功能需求都必须与用户反馈相关

请生成包含以下内容的PRD：
1. 标题：简洁明确的需求主题
2. 背景：{background_instruction}
3. 用户故事：{user_story_instruction}
4. 功能需求：{functional_requirement_instruction}
5. 验收标准：{acceptance_criteria_instruction}
6. 数据指标：需要跟踪的关键指标
```

### 2.3 功能需求指令详情

**位置**: `agent.py` 第 `549-558` 行

**指令内容**:
```
4. 功能需求：3-5个具体的功能点，每个包含：
   - id: 需求编号（如REQ-01）
   - name: 需求名称
   - description: 详细描述
   - acceptance_criteria: 验收标准列表（必须是多条件列表，每个条件需包含可测量指标，如"响应时间<2s"、"成功率>95%"）
   - priority: 优先级（P0/P1/P2），必须完全等于其关联痛点的priority，禁止根据重新计算调整优先级
   - related_user_story_id: 关联的用户故事索引（从0开始）
   - related_pain_point_id: 关联的痛点ID（格式：pp-1, pp-2等）
   - dependencies: 依赖的需求ID列表（如["REQ-01"]）
   - 优先级继承原则（不可违背）：功能需求的priority必须与关联痛点的priority完全一致，禁止自行调整
```

## 三、功能需求生成逻辑

### 3.1 生成步骤

1. **痛点摘要构建** (第 `507-509` 行)
   ```python
   pain_points_summary = "\n".join([
       f"{i+1}. [{a.priority}] {a.pain_point}\n   根因: {a.root_cause}\n   场景: {a.scenario}"
       for i, a in enumerate(analyses)
   ])
   ```
   - 将每个痛点格式化为：优先级、痛点描述、根因、场景
   - 痛点编号从1开始（对应pp-1, pp-2等）

2. **LLM调用** (第 `629-637` 行)
   - 传入参数：
     - `product_name`: 产品名称
     - `product_desc`: 产品描述
     - `pain_points`: 痛点摘要
     - `user_metrics`: 用户数据指标
     - `priority_model`: 优先级模型
   - LLM根据Prompt生成完整的PRD JSON

3. **JSON解析** (第 `644-735` 行)
   - 使用`safe_json_parse`解析LLM返回的JSON
   - 验证和清理数据
   - 确保所有字段格式正确

### 3.2 功能需求字段处理

**位置**: `agent.py` 第 `656-681` 行

**处理逻辑**:

1. **acceptance_criteria字段**:
   ```python
   if "acceptance_criteria" in req:
       if isinstance(req["acceptance_criteria"], str):
           req["acceptance_criteria"] = [req["acceptance_criteria"]]  # 字符串转列表
       elif not isinstance(req["acceptance_criteria"], list):
           req["acceptance_criteria"] = []  # 非列表类型设为空列表
   else:
       req["acceptance_criteria"] = []  # 缺失字段设为空列表
   ```

2. **dependencies字段**:
   ```python
   if "dependencies" not in req or not isinstance(req.get("dependencies"), list):
       req["dependencies"] = []  # 确保是列表类型
   ```

3. **优先级验证**:
   - 功能需求的priority必须与关联痛点的priority完全一致
   - 禁止LLM重新计算调整优先级

4. **关联关系验证**:
   - `related_user_story_id`: 关联的用户故事索引（从0开始）
   - `related_pain_point_id`: 关联的痛点ID（格式：pp-1, pp-2等）

### 3.3 数据验证和容错

**位置**: `agent.py` 第 `656-681` 行

**验证逻辑**:
- 每个功能需求单独验证
- 如果单个需求解析失败，记录错误但继续处理其他需求
- 确保functional_requirements始终是列表类型

**容错机制**:
```python
validated_reqs = []
for req in prd_data["functional_requirements"]:
    try:
        # 验证和清理数据
        # ...
        validated_reqs.append(FunctionalRequirement(**req))
    except Exception as e:
        self._add_thinking_step(f"⚠️ 功能需求解析失败: {str(e)}")
        continue  # 跳过失败的需求，继续处理其他需求
prd_data["functional_requirements"] = validated_reqs
```

## 四、功能需求与痛点的关联逻辑

### 4.1 关联链

```
痛点 (pp-1, pp-2, ...)
  ↓ 通过related_pain_point_id关联
用户故事 (id: 0, 1, 2, ...)
  ↓ 通过related_user_story_id关联
功能需求 (REQ-01, REQ-02, ...)
  ↓ 通过related_pain_point_id关联（双重关联）
痛点 (用于验证一致性)
```

### 4.2 关联规则

1. **一个痛点可以对应多个用户故事**
   - 不同用户角色对同一痛点可能有不同的用户故事

2. **一个用户故事可以对应多个功能需求**
   - 一个用户故事可能需要多个功能点来实现

3. **功能需求必须同时关联用户故事和痛点**
   - `related_user_story_id`: 指向用户故事索引
   - `related_pain_point_id`: 指向痛点ID（格式：pp-1）

4. **优先级必须一致**
   - 功能需求的priority = 关联痛点的priority
   - 功能需求的priority = 关联用户故事的priority

### 4.3 依赖关系

**dependencies字段**:
- 功能需求之间的依赖关系
- 格式：`["REQ-01", "REQ-02"]`
- 表示当前需求依赖于REQ-01和REQ-02

**依赖逻辑**:
- LLM根据功能需求之间的逻辑关系判断依赖
- 例如：REQ-02需要REQ-01的基础功能，则REQ-02的dependencies包含"REQ-01"

## 五、JSON输出格式

### 5.1 期望格式

```json
{
  "title": "需求标题",
  "background_structured": {
    "problem": "问题描述",
    "impact": "业务影响（需量化）",
    "data": "数据支撑",
    "data_source": "数据来源标注"
  },
  "user_stories_structured": [
    {
      "id": 0,
      "story": "作为[用户角色]，我希望[功能/行为]，以便[价值/目标]",
      "priority": "P0",
      "related_pain_point_id": "pp-1"
    }
  ],
  "functional_requirements": [
    {
      "id": "REQ-01",
      "name": "功能名称",
      "description": "功能描述",
      "acceptance_criteria": ["条件1（含指标）", "条件2（含指标）"],
      "priority": "P0",
      "related_user_story_id": 0,
      "related_pain_point_id": "pp-1",
      "dependencies": []
    }
  ],
  "acceptance_criteria_structured": [
    {
      "criterion": "标准内容（含可测量指标）",
      "priority": "P0",
      "is_global": true
    }
  ],
  "data_metrics": ["指标1", "指标2"]
}
```

### 5.2 字段说明

**functional_requirements字段**:
- `id`: 需求编号，格式为"REQ-01"、"REQ-02"等
- `name`: 功能名称，简洁明确
- `description`: 详细描述，说明功能的具体实现
- `acceptance_criteria`: 验收标准列表，每个条件必须包含可测量指标
- `priority`: 优先级（P0/P1/P2），必须与关联痛点一致
- `related_user_story_id`: 关联的用户故事索引（从0开始）
- `related_pain_point_id`: 关联的痛点ID（格式：pp-1, pp-2等）
- `dependencies`: 依赖的需求ID列表

## 六、生成数量和质量控制

### 6.1 数量要求

**Prompt要求**: "3-5个具体的功能点"

**实际处理**:
- LLM根据痛点数量生成相应数量的功能需求
- 通常每个痛点对应1-2个功能需求
- 总数量控制在3-5个

### 6.2 质量要求

1. **验收标准必须可测量**
   - 必须包含具体指标（如"响应时间<2s"、"成功率>95%"）
   - 禁止使用模糊的描述（如"用户体验好"）

2. **描述必须详细**
   - 说明功能的具体实现方式
   - 包含技术要点（如"异步预渲染"、"缓存机制"）

3. **关联关系必须准确**
   - `related_pain_point_id`必须对应实际存在的痛点
   - `related_user_story_id`必须对应实际存在的用户故事

## 七、数据流图

```
用户反馈
  ↓
痛点分析 (clean_and_analyze_feedback)
  ↓ 输出: List[PainPointAnalysis]
  ├─ pain_point: "痛点描述"
  ├─ root_cause: "根本原因"
  ├─ scenario: "场景描述"
  ├─ priority: "P0/P1/P2"
  └─ ice_score/rice_score: 评分详情
  ↓
PRD生成 (generate_prd)
  ↓ 输入: 痛点分析列表
  ↓ LLM处理
  ↓ 输出: PRDDocument
  ├─ user_stories_structured: 用户故事列表
  │   └─ related_pain_point_id: "pp-1"
  └─ functional_requirements: 功能需求列表
      ├─ related_user_story_id: 0
      ├─ related_pain_point_id: "pp-1"
      └─ priority: "P0" (与痛点一致)
```

## 八、关键约束

### 8.1 优先级继承（不可违背）

- 功能需求的priority必须完全等于其关联痛点的priority
- 禁止根据重新计算调整优先级
- 禁止根据业务感觉自行调整优先级

### 8.2 关联关系要求

- 每个功能需求必须关联至少一个用户故事
- 每个功能需求必须关联至少一个痛点
- 关联的痛点和用户故事的priority必须一致

### 8.3 验收标准要求

- 必须是多条件列表
- 每个条件必须包含可测量指标
- 指标必须具体（如"响应时间<2s"、"成功率>95%"）

## 九、常见问题

### 9.1 功能需求数量不足

**原因**: LLM可能没有生成足够的功能需求

**处理**: 后端验证时会确保functional_requirements是列表，如果为空则使用空列表

### 9.2 关联关系错误

**原因**: LLM可能输出了不存在的痛点ID或用户故事索引

**处理**: 前端显示时会进行验证，如果关联项不存在则不显示关联信息

### 9.3 优先级不一致

**原因**: LLM可能没有严格遵循优先级继承原则

**处理**: 后端验证时会检查优先级，但不会强制修正（因为功能需求的优先级应该由LLM根据关联关系判断）

## 十、优化建议

1. **增强关联验证**: 在解析时验证related_pain_point_id和related_user_story_id是否存在
2. **优先级自动修正**: 如果功能需求的优先级与关联痛点不一致，自动修正
3. **依赖关系验证**: 验证dependencies中的需求ID是否存在
4. **数量控制**: 如果功能需求数量不足3个，提示LLM补充
