# 优先级判定逻辑优化总结

## 一、优化目标

将优先级判定从**依赖LLM主观判断**改为**基于分数的强规则映射**，确保相同分数得到相同优先级，提高一致性和可预测性。

## 二、核心修改内容

### 2.1 痛点分析Prompt优化 (`agent.py` 第 `314-357` 行)

**修改前**:
- LLM根据"业务判断"输出优先级
- 没有明确的分数到优先级映射规则

**修改后**:
- **步骤1（强制检查）**: 检查阻断性关键词和强制关键词，命中则直接设为P0
- **步骤2（模型计算）**: 强制要求计算total_score
  - ICE: `total_score = Impact × Confidence × Ease`
  - RICE: `total_score = (Reach × Impact × Confidence) / Effort`
- **步骤3（规则映射）**: 严格执行分数到优先级映射
  - ICE: >=700(P0), >=400(P1), <400(P2)
  - RICE: >=50(P0), >=10(P1), <10(P2)

**关键词列表**:
- 阻断性关键词: ["bug", "crash", "崩溃", "无法访问", "支付失败", "数据丢失", "安全漏洞"]
- 强制关键词: ["合规", "法务", "法律", "监管", "CEO指令", "老板要求", "SLA"]

### 2.2 JSON格式更新 (`agent.py` 第 `336-357` 行)

**新增字段**:
- `total_score`: LLM计算出的总分
- `priority_reason`: 优先级判定原因

**示例**:
```json
{
  "pain_point": "痛点描述",
  "priority": "P0",
  "total_score": 810,
  "priority_reason": "规则判定：total_score >= 700，判定为高优先级",
  "ice_score": {"impact": 9, "confidence": 9, "ease": 10}
}
```

### 2.3 用户故事和功能需求Prompt优化 (`agent.py` 第 `512-555` 行)

**修改前**:
- 要求"基于模型评估"，但允许LLM自行判断

**修改后**:
- **优先级继承原则（不可违背）**:
  - 用户故事和功能需求的priority必须完全等于其关联痛点的priority
  - 禁止根据重新计算调整优先级
  - 禁止根据业务感觉自行调整优先级

### 2.4 数据模型更新 (`models.py` 第 `62-78` 行)

**新增字段**:
- `total_score: Optional[float]`: 计算出的总分
- `priority_reason: Optional[str]`: 优先级判定原因
- `rice_score`: 类型从 `Dict[str, int]` 改为 `Dict[str, Any]`（支持Impact为float）

### 2.5 优先级验证和修正逻辑 (`utils.py` 第 `130-292` 行)

**新增函数**: `validate_and_fix_priority`
- 强制关键词检查（最高优先级）
- 根据total_score强制修正优先级
- 如果LLM输出与规则不一致，自动修正

**修改函数**: `validate_pain_point_item`
- 自动计算total_score（如果LLM未提供）
- 调用`validate_and_fix_priority`进行优先级修正
- 更新priority_reason字段

## 三、优先级映射规则

### 3.1 ICE模型

**计算公式**: `total_score = Impact × Confidence × Ease`
- 范围: 1-1000 (1×1×1 到 10×10×10)

**映射规则**:
- `total_score >= 700` → **P0** (高优先级)
- `total_score >= 400` → **P1** (中优先级)
- `total_score < 400` → **P2** (低优先级)

### 3.2 RICE模型

**计算公式**: `total_score = (Reach × Impact × Confidence) / Effort`
- Reach: 具体数值（如5000 users/month）
- Impact: [3, 2, 1, 0.5, 0.25] 之一
- Confidence: 百分比(0-100)，计算时需除以100转换为0-1
- Effort: 人月（如2 person-months）

**映射规则**:
- `total_score >= 50` → **P0** (高优先级)
- `total_score >= 10` → **P1** (中优先级)
- `total_score < 10` → **P2** (低优先级)

### 3.3 强制P0规则（最高优先级）

如果痛点描述包含以下关键词，直接设为P0，忽略分数规则：

**阻断性关键词**:
- ["bug", "crash", "崩溃", "无法访问", "支付失败", "数据丢失", "安全漏洞"]

**强制关键词**:
- ["合规", "法务", "法律", "监管", "CEO指令", "老板要求", "SLA"]

## 四、优先级继承链

```
痛点 (P0/P1/P2) ← 根据total_score和关键词规则确定
  ↓ 严格继承
用户故事 (与痛点优先级完全一致)
  ↓ 严格继承
功能需求 (与痛点优先级完全一致)
  ↓ 严格继承
验收标准 (与功能需求优先级完全一致)
```

**关键约束**:
- 禁止根据重新计算调整优先级
- 禁止根据业务感觉自行调整优先级
- 必须严格继承关联项的优先级

## 五、后端验证和修正流程

### 5.1 验证流程 (`utils.py`)

1. **关键词检查** (最高优先级)
   - 检查痛点描述是否包含阻断性或强制关键词
   - 如果命中，直接返回P0

2. **分数计算**
   - 如果LLM提供了total_score，使用LLM的值
   - 如果未提供，根据ice_score或rice_score计算

3. **规则映射**
   - 根据total_score和模型类型，应用映射规则
   - 返回计算出的优先级

4. **优先级修正**
   - 比较LLM输出的优先级和规则计算的优先级
   - 如果不一致，使用规则计算的优先级
   - 更新priority_reason字段，说明修正原因

### 5.2 修正示例

**场景1**: LLM输出优先级与规则不一致
```python
# LLM输出
{
  "priority": "P1",
  "total_score": 750,  # ICE模型
  "ice_score": {"impact": 9, "confidence": 9, "ease": 10}
}

# 规则计算
# total_score = 9 × 9 × 10 = 810
# 810 >= 700 → P0

# 修正后
{
  "priority": "P0",  # 已修正
  "total_score": 810,
  "priority_reason": "规则修正：原优先级P1，根据规则修正为P0"
}
```

**场景2**: 关键词强制P0
```python
# LLM输出
{
  "pain_point": "系统崩溃导致数据丢失",
  "priority": "P2",
  "total_score": 100  # 即使分数低
}

# 关键词检查
# "崩溃"和"数据丢失"都在阻断性关键词列表中

# 修正后
{
  "priority": "P0",  # 强制设为P0
  "priority_reason": "关键词强制：命中阻断性关键词"
}
```

## 六、测试验证

### 6.1 单元测试结果

```python
# ICE测试
ice_item = {'total_score': 810, 'ice_score': {'impact': 9, 'confidence': 9, 'ease': 10}}
priority = validate_and_fix_priority(ice_item, 'ICE')
# 结果: P0 ✓

# RICE测试
rice_item = {'total_score': 45.33, 'rice_score': {'reach': 80, 'impact': 2, 'confidence': 85, 'effort': 30}}
priority = validate_and_fix_priority(rice_item, 'RICE')
# 结果: P1 ✓

# 关键词测试
blocking_item = {'pain_point': '系统崩溃导致数据丢失', 'total_score': 100}
priority = validate_and_fix_priority(blocking_item, 'ICE')
# 结果: P0 ✓
```

## 七、关键改进点

### 7.1 从"定性"到"定量"

**之前**: LLM根据"业务判断"输出优先级（主观、不一致）
**现在**: LLM计算分数 → 查表得优先级（客观、一致）

### 7.2 阈值选择

- **ICE**: 700/400（比之前的500更严格，P0门槛更高）
- **RICE**: 50/10（根据实际业务场景调整）

### 7.3 继承链硬化

- 在PRD生成Prompt中明确禁止LLM重新计算优先级
- 确保用户故事、功能需求、验收标准的优先级严格继承痛点优先级

### 7.4 双重保障

- **Prompt层面**: 告诉LLM如何计算和映射
- **代码层面**: 验证和修正LLM输出，确保规则执行

## 八、文件修改清单

1. **agent.py**:
   - 修改痛点分析Prompt（第314-357行）
   - 修改用户故事和功能需求Prompt（第512-555行）
   - 更新JSON格式示例（第336-357行）

2. **models.py**:
   - 添加total_score和priority_reason字段（第68-69行）
   - 修复RICE计算公式（第51-54行）

3. **utils.py**:
   - 新增validate_and_fix_priority函数（第130-190行）
   - 增强validate_pain_point_item函数（第193-292行）
   - 修复RICE计算公式（多处）

## 九、使用说明

### 9.1 后端使用

优先级判定现在完全自动化：
1. LLM根据Prompt计算分数和优先级
2. 后端验证函数自动修正不一致的优先级
3. 确保所有优先级都符合规则

### 9.2 前端显示

前端无需修改，继续使用现有的排序和显示逻辑：
- 按P0→P1→P2排序
- 使用颜色区分优先级（红色P0、橙色P1、绿色P2）

## 十、后续优化建议

1. **可配置阈值**: 将700/400和50/10设为配置项，允许用户调整
2. **关键词扩展**: 允许用户自定义阻断性和强制关键词列表
3. **优先级历史**: 记录优先级变更历史，便于追溯
4. **可视化展示**: 在前端展示total_score和priority_reason，让用户了解判定依据
