# 优先级（P0/P1/P2）确定与排序逻辑文档

本文档详细说明系统如何确定P0、P1、P2优先级并排序显示的逻辑。

## 一、优先级确定逻辑（后端）

### 1.1 痛点优先级确定

**位置**: `agent.py` 第 `313-357` 行

**流程**:
1. **LLM直接输出优先级**
   - 在痛点分析Prompt中，要求LLM直接输出 `"priority": "P0/P1/P2"`
   - LLM根据ICE或RICE评分，结合业务判断，直接给出优先级
   - **没有明确的分数到优先级的映射规则**，完全依赖LLM的判断

2. **Prompt要求** (第 `326-328` 行):
   ```
   3. 基于{priority_model}模型评估痛点优先级
      - 如果使用ICE模型：评估Impact（影响力1-10）、Confidence（信心指数1-10）、Ease（容易程度1-10），输出ice_score字段
      - 如果使用RICE模型：评估Reach（覆盖面）、Impact（影响程度1-3）、Confidence（信心指数%）、Effort（工作量人月），输出rice_score字段
   ```

3. **JSON格式示例** (第 `336-357` 行):
   - ICE模型示例: `"priority": "P0/P1/P2", "ice_score": {"impact": 8, "confidence": 9, "ease": 7}`
   - RICE模型示例: `"priority": "P0/P1/P2", "rice_score": {"reach": 80, "impact": 2, "confidence": 85, "effort": 30}`

4. **数据验证** (`utils.py` 第 `150-152` 行):
   - 如果LLM输出的priority不在["P0", "P1", "P2"]中，默认设置为"P2"
   ```python
   if item.get("priority") not in ["P0", "P1", "P2"]:
       item["priority"] = "P2"  # 默认优先级
   ```

### 1.2 用户故事优先级确定

**位置**: `agent.py` 第 `512-527` 行

**Prompt要求**:
```
3. 用户故事：必须严格遵循"作为[用户角色]，我希望[功能/行为]，以便[价值/目标]"格式
   - 每个用户故事的优先级（P0/P1/P2）必须基于{model_name}模型评估：
     * {model_desc}
   - 优先级评估规则：
     * P0：{model_name}评分最高，必须优先实现
     * P1：{model_name}评分中等，重要但不紧急
     * P2：{model_name}评分较低，可以延后实现
```

**逻辑**:
- LLM根据关联痛点的ICE/RICE评分，判断用户故事的优先级
- 要求与关联痛点的优先级保持一致

### 1.3 功能需求优先级确定

**位置**: `agent.py` 第 `529-537` 行

**Prompt要求**:
```
4. 功能需求：3-5个具体的功能点，每个包含：
   - priority: 优先级（P0/P1/P2），必须基于{model_name}模型评估，与关联的痛点优先级保持一致
```

**逻辑**:
- LLM根据关联痛点的优先级，确定功能需求的优先级
- 要求与关联痛点的优先级保持一致

### 1.4 验收标准优先级确定

**位置**: `agent.py` 第 `539-542` 行

**Prompt要求**:
```
5. 验收标准：分为两类
   - 每个验收标准的优先级（P0/P1/P2）必须与对应功能需求的优先级保持一致
```

**逻辑**:
- 验收标准的优先级与对应功能需求的优先级保持一致

## 二、优先级排序逻辑（前端）

### 2.1 痛点排序

**位置**: `Index.tsx` 第 `138-141` 行

**排序规则**:
```typescript
const priorityOrder = { P0: 0, P1: 1, P2: 2 };
analysis_summary.sort((a, b) => {
  return (priorityOrder[a.priority as keyof typeof priorityOrder] ?? 2) - 
         (priorityOrder[b.priority as keyof typeof priorityOrder] ?? 2);
});
```

**逻辑**:
- P0优先级最高（排序值为0）
- P1次之（排序值为1）
- P2最低（排序值为2）
- 如果优先级不在["P0", "P1", "P2"]中，默认按P2处理（排序值为2）
- **排序后，P0在最前面，P2在最后面**

### 2.2 用户故事排序

**位置**: `PRDPanel.tsx` 第 `500-544` 行

**显示逻辑**:
- 按照数组顺序显示（后端已排序）
- 每个用户故事显示优先级标签（P0/P1/P2）

### 2.3 功能需求排序

**位置**: `PRDPanel.tsx` 第 `547-650` 行

**显示逻辑**:
- 按照数组顺序显示（后端已排序）
- 表格中显示优先级列，但没有额外的排序逻辑

## 三、优先级显示逻辑（前端）

### 3.1 颜色映射

**位置**: `PRDPanel.tsx` 第 `236-240` 行

**颜色规则**:
```typescript
const priorityColors = {
  P0: { bg: 'bg-red-50', border: 'border-red-200', badge: 'bg-red-500 text-white' },
  P1: { bg: 'bg-orange-50', border: 'border-orange-200', badge: 'bg-orange-500 text-white' },
  P2: { bg: 'bg-green-50', border: 'border-green-200', badge: 'bg-green-500 text-white' },
};
```

**视觉效果**:
- **P0**: 红色背景（bg-red-50）、红色边框（border-red-200）、红色标签（bg-red-500）
- **P1**: 橙色背景（bg-orange-50）、橙色边框（border-orange-200）、橙色标签（bg-orange-500）
- **P2**: 绿色背景（bg-green-50）、绿色边框（border-green-200）、绿色标签（bg-green-500）

### 3.2 功能需求表格中的优先级显示

**位置**: `PRDPanel.tsx` 第 `560-565` 行

**颜色规则**:
```typescript
const priorityColors = {
  P0: { badge: 'bg-red-500 text-white' },
  P1: { badge: 'bg-orange-500 text-white' },
  P2: { badge: 'bg-green-500 text-white' },
};
```

## 四、优先级与ICE/RICE评分的关系

### 4.1 当前实现

**重要发现**: 
- **系统没有明确的分数到优先级的映射规则**
- LLM根据ICE/RICE评分，结合业务判断，直接给出优先级
- 不同痛点的相同ICE/RICE分数可能得到不同的优先级（因为LLM会考虑业务上下文）

### 4.2 ICE评分参考范围

**位置**: `agent.py` 第 `264-275` 行

**建议规则**（仅供参考，实际由LLM判断）:
```python
def _get_ice_recommendation(self, score: int) -> str:
    if score >= 500:
        return "高优先级，建议优先排期"  # 可能对应P0
    elif score >= 200:
        return "中等优先级，建议纳入迭代计划"  # 可能对应P1
    elif score >= 200:
        return "低优先级，可考虑延后处理"  # 可能对应P2
    else:
        return "极低优先级，建议暂缓或取消"  # 可能对应P2
```

**ICE分数计算**: `Score = Impact × Confidence × Ease`
- 范围: 1-1000（1×1×1 到 10×10×10）

### 4.3 RICE评分参考范围

**位置**: `agent.py` 第 `277-286` 行

**建议规则**（仅供参考，实际由LLM判断）:
```python
def _get_rice_recommendation(self, score: float) -> str:
    if score >= 50:
        return "高优先级，建议优先排期"  # 可能对应P0
    elif score >= 10:
        return "中等优先级，建议纳入迭代计划"  # 可能对应P1
    elif score >= 10:
        return "低优先级，可考虑延后处理"  # 可能对应P2
    else:
        return "极低优先级，建议暂缓或取消"  # 可能对应P2
```

**RICE分数计算**: `Score = (Reach × Impact × Confidence) / (Effort × 100)`
- 范围: 理论上无上限，但通常0-100+

## 五、优先级一致性要求

### 5.1 关联关系

**要求** (在PRD生成Prompt中):
```
- 所有优先级评估必须基于{model_name}模型
- 用户故事和功能需求的优先级必须与关联痛点的{model_name}评分保持一致
- 验收标准的优先级必须与对应功能需求的优先级保持一致
```

**关联链**:
```
痛点 (P0/P1/P2)
  ↓
用户故事 (与痛点优先级一致)
  ↓
功能需求 (与痛点优先级一致)
  ↓
验收标准 (与功能需求优先级一致)
```

## 六、当前实现的局限性

### 6.1 没有明确的分数映射规则

**问题**:
- LLM可能对相同分数给出不同优先级
- 无法保证优先级判断的一致性
- 用户无法根据分数预测优先级

### 6.2 建议改进方向

1. **添加明确的分数到优先级映射规则**:
   ```python
   # ICE模型
   if ice_score >= 500:
       priority = "P0"
   elif ice_score >= 200:
       priority = "P1"
   else:
       priority = "P2"
   
   # RICE模型
   if rice_score >= 50:
       priority = "P0"
   elif rice_score >= 10:
       priority = "P1"
   else:
       priority = "P2"
   ```

2. **在Prompt中明确说明映射规则**:
   - 告诉LLM具体的分数范围对应哪个优先级
   - 确保判断的一致性

3. **后端验证和修正**:
   - 在解析LLM输出后，根据实际分数验证优先级
   - 如果优先级与分数不匹配，自动修正

## 七、总结

### 7.1 当前流程

1. **后端**: LLM根据ICE/RICE评分，结合业务判断，直接输出P0/P1/P2
2. **验证**: 如果优先级不在["P0", "P1", "P2"]中，默认设置为"P2"
3. **前端**: 按照P0→P1→P2的顺序排序显示
4. **显示**: 使用不同颜色区分优先级（红色P0、橙色P1、绿色P2）

### 7.2 关键点

- **优先级由LLM判断，没有明确的分数映射规则**
- **前端只负责排序和显示，不参与优先级判断**
- **所有关联项的优先级要求保持一致**
