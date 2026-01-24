# 优先级（P0/P1/P2）定义规则与排序逻辑文档

## 一、优先级定义规则

### 1.1 痛点（PainPoint）优先级定义

**位置**: `agent.py` 第 `334-360` 行，`utils.py` 第 `461-524` 行

**定义流程**（严格执行，禁止主观判断）：

#### 步骤1：强制关键词检查（最高优先级）
如果痛点描述包含以下关键词，**直接设为P0**，跳过后续计算：

**阻断性关键词**:
- `["bug", "crash", "崩溃", "无法访问", "支付失败", "数据丢失", "安全漏洞"]`

**强制关键词**:
- `["合规", "法务", "法律", "监管", "CEO指令", "老板要求", "SLA"]`

**规则**: 命中任何关键词 → **Priority = "P0"**（最高优先级，不可覆盖）

#### 步骤2：模型计算（ICE或RICE）
根据用户选择的优先级模型计算 `total_score`：

**ICE模型**:
- 计算公式: `total_score = Impact × Confidence × Ease`
- 参数范围:
  - Impact: 1-10（影响力）
  - Confidence: 1-10（信心指数）
  - Ease: 1-10（容易程度）
- 分数范围: 1-1000（1×1×1 到 10×10×10）

**RICE模型**:
- 计算公式: `total_score = (Reach × Impact × Confidence) / Effort`
- 参数范围:
  - Reach: 具体数值（如5000 users/month，覆盖面）
  - Impact: [3, 2, 1, 0.5, 0.25] 之一（影响程度）
  - Confidence: 0-100%（信心指数，计算时需除以100转换为0-1）
  - Effort: 人月数（如2 person-months，工作量）
- 分数范围: 理论上无上限，通常0-100+

#### 步骤3：规则映射（严格执行）
根据 `total_score` 确定优先级，**禁止主观判断**：

**ICE模型映射规则**:
- `total_score >= 700` → **Priority = "P0"**（高优先级）
- `total_score >= 400` → **Priority = "P1"**（中优先级）
- `total_score < 400` → **Priority = "P2"**（低优先级）

**RICE模型映射规则**:
- `total_score >= 50` → **Priority = "P0"**（高优先级）
- `total_score >= 10` → **Priority = "P1"**（中优先级）
- `total_score < 10` → **Priority = "P2"**（低优先级）

**验证与修正**:
- 位置: `utils.py` 第 `461-524` 行（`validate_and_fix_priority`函数）
- 如果LLM输出的优先级与规则不一致，**自动修正**
- 如果无法计算total_score，默认设为 **"P2"**

---

### 1.2 用户故事（UserStory）优先级定义

**位置**: `agent.py` 第 `512-527` 行

**定义规则**（严格继承，不可违背）：

**优先级继承原则**:
- 用户故事的 `priority` **必须完全等于**其关联痛点的 `priority`
- **禁止**根据重新计算调整优先级
- **禁止**根据业务感觉自行调整优先级

**关联关系**:
- 每个用户故事通过 `related_pain_point_id` 关联到一个痛点
- 用户故事的优先级 = 关联痛点的优先级

**示例**:
```json
{
  "id": 0,
  "story": "作为VIP用户，我希望分享图片加载更快，以便提升分享成就感",
  "priority": "P0",  // 必须与关联痛点pp-1的priority一致
  "related_pain_point_id": "pp-1"
}
```

---

### 1.3 功能需求（FunctionalRequirement）优先级定义

**位置**: `agent.py` 第 `618-625` 行

**定义规则**（严格继承，不可违背）：

**优先级继承原则**:
- 功能需求的 `priority` **必须完全等于**其关联痛点的 `priority`
- **禁止**根据重新计算调整优先级
- **禁止**根据业务感觉自行调整优先级

**关联关系**:
- 每个功能需求通过 `related_pain_point_id` 关联到一个痛点
- 功能需求的优先级 = 关联痛点的优先级

**示例**:
```json
{
  "id": "FR-01",
  "name": "优化分享图片生成性能",
  "priority": "P0",  // 必须与关联痛点pp-1的priority一致
  "related_pain_point_id": "pp-1"
}
```

**额外说明**:
- 功能需求生成后，系统会对其进行ICE/RICE评分（第1041-1095行）
- 但评分**仅用于展示和参考**，**不会改变**功能需求的priority
- 功能需求的priority始终继承自关联痛点

---

### 1.4 验收标准（AcceptanceCriteria）优先级定义

**位置**: `agent.py` 第 `659` 行

**定义规则**（严格继承，不可违背）：

**优先级继承原则**:
- 验收标准的 `priority` **必须完全等于**其对应功能需求的 `priority`
- **禁止**根据重新计算调整优先级

**关联关系**:
- 每个验收标准属于一个功能需求
- 验收标准的优先级 = 对应功能需求的优先级 = 关联痛点的优先级

**示例**:
```json
{
  "criterion": "分享图片生成时间 < 2秒",
  "priority": "P0",  // 必须与对应功能需求FR-01的priority一致
  "is_global": false
}
```

---

## 二、优先级继承链

```
用户反馈
  ↓
痛点（PainPoint）
  ├─ 优先级确定：根据关键词规则 + ICE/RICE评分规则
  └─ Priority: "P0" / "P1" / "P2"
      ↓ 严格继承（不可违背）
用户故事（UserStory）
  └─ Priority: 与关联痛点完全一致
      ↓ 严格继承（不可违背）
功能需求（FunctionalRequirement）
  └─ Priority: 与关联痛点完全一致
      ↓ 严格继承（不可违背）
验收标准（AcceptanceCriteria）
  └─ Priority: 与对应功能需求完全一致
```

**关键约束**:
- 继承链中，**禁止**任何环节重新计算或调整优先级
- 所有下游实体的优先级都**必须**与上游痛点保持一致
- 如果痛点优先级被修正，所有关联实体的优先级也应同步修正

---

## 三、优先级排序逻辑

### 3.1 痛点排序（前端）

**位置**: `src/pages/Index.tsx`（前端处理）

**排序规则**:
```typescript
const priorityOrder = { P0: 0, P1: 1, P2: 2 };
analysis_summary.sort((a, b) => {
  return (priorityOrder[a.priority as keyof typeof priorityOrder] ?? 2) - 
         (priorityOrder[b.priority as keyof typeof priorityOrder] ?? 2);
});
```

**排序结果**:
- **P0** 在最前面（排序值 = 0）
- **P1** 在中间（排序值 = 1）
- **P2** 在最后面（排序值 = 2）
- 如果优先级不在 `["P0", "P1", "P2"]` 中，默认按 **P2** 处理（排序值 = 2）

**同优先级内的排序**:
- 当前实现：**按数组原始顺序**（后端返回的顺序）
- 未来可优化：按 `total_score` 降序排序（同优先级内，分数高的在前）

---

### 3.2 用户故事排序（前端）

**位置**: `src/components/dashboard/PRDPanel.tsx`

**排序规则**:
- **当前实现**：按照后端返回的数组顺序显示
- **未实现优先级排序**：用户故事列表未按优先级排序

**建议优化**:
```typescript
// 建议添加优先级排序
user_stories.sort((a, b) => {
  const priorityOrder = { P0: 0, P1: 1, P2: 2 };
  return (priorityOrder[a.priority] ?? 2) - (priorityOrder[b.priority] ?? 2);
});
```

**同优先级内的排序**:
- 当前实现：按数组原始顺序
- 未来可优化：按关联痛点的 `total_score` 降序排序

---

### 3.3 功能需求排序（前端）

**位置**: `src/components/dashboard/PRDPanel.tsx`

**排序规则**:
- **当前实现**：按照后端返回的数组顺序显示
- **未实现优先级排序**：功能需求列表未按优先级排序

**建议优化**:
```typescript
// 建议添加优先级排序
functional_requirements.sort((a, b) => {
  const priorityOrder = { P0: 0, P1: 1, P2: 2 };
  return (priorityOrder[a.priority] ?? 2) - (priorityOrder[b.priority] ?? 2);
});
```

**同优先级内的排序**:
- 当前实现：按数组原始顺序
- 未来可优化：按功能需求的ICE/RICE评分降序排序

---

### 3.4 验收标准排序（前端）

**位置**: `src/components/dashboard/PRDPanel.tsx`

**排序规则**:
- **当前实现**：按照后端返回的数组顺序显示
- **未实现优先级排序**：验收标准列表未按优先级排序

**建议优化**:
```typescript
// 建议添加优先级排序
acceptance_criteria.sort((a, b) => {
  const priorityOrder = { P0: 0, P1: 1, P2: 2 };
  return (priorityOrder[a.priority] ?? 2) - (priorityOrder[b.priority] ?? 2);
});
```

**同优先级内的排序**:
- 当前实现：按数组原始顺序
- 未来可优化：按对应功能需求的优先级和评分排序

---

## 四、优先级显示样式

### 4.1 颜色定义（前端）

**位置**: `src/components/dashboard/PRDPanel.tsx`

**颜色规则**:
```typescript
const priorityStyles = {
  P0: { 
    bg: 'bg-red-50',           // 红色背景
    border: 'border-red-200',   // 红色边框
    badge: 'bg-red-500 text-white'  // 红色标签
  },
  P1: { 
    bg: 'bg-orange-50',         // 橙色背景
    border: 'border-orange-200', // 橙色边框
    badge: 'bg-orange-500 text-white'  // 橙色标签
  },
  P2: { 
    bg: 'bg-green-50',          // 绿色背景
    border: 'border-green-200',  // 绿色边框
    badge: 'bg-green-500 text-white'  // 绿色标签
  }
};
```

**视觉含义**:
- **P0（红色）**: 高优先级，紧急，必须优先处理
- **P1（橙色）**: 中优先级，重要但不紧急
- **P2（绿色）**: 低优先级，可以延后处理

---

## 五、优先级映射规则总结表

| 优先级 | ICE模型阈值 | RICE模型阈值 | 颜色 | 含义 |
|--------|------------|-------------|------|------|
| **P0** | `total_score >= 700` | `total_score >= 50` | 红色 | 高优先级，必须优先实现 |
| **P1** | `total_score >= 400` | `total_score >= 10` | 橙色 | 中优先级，重要但不紧急 |
| **P2** | `total_score < 400` | `total_score < 10` | 绿色 | 低优先级，可以延后处理 |

**特殊规则**:
- 如果痛点描述包含阻断性关键词或强制关键词，**直接设为P0**（忽略分数规则）

---

## 六、当前实现的问题与建议

### 6.1 已实现的功能

✅ **痛点优先级定义**：完整的规则映射和验证逻辑  
✅ **痛点排序**：前端按P0→P1→P2排序  
✅ **优先级继承**：用户故事、功能需求、验收标准继承痛点优先级  
✅ **颜色区分**：前端使用红/橙/绿区分优先级  

### 6.2 待优化的问题

❌ **用户故事排序**：未按优先级排序，仅按数组顺序显示  
❌ **功能需求排序**：未按优先级排序，仅按数组顺序显示  
❌ **验收标准排序**：未按优先级排序，仅按数组顺序显示  
❌ **同优先级内排序**：未实现按评分降序排序  

### 6.3 建议优化方案

1. **统一排序逻辑**：
   - 所有实体（痛点、用户故事、功能需求、验收标准）都按P0→P1→P2排序
   - 同优先级内，按评分降序排序（如果有评分）

2. **排序位置**：
   - **方案A（推荐）**：后端排序，前端直接显示
   - **方案B**：前端排序，在接收到数据后立即排序

3. **评分排序**：
   - 痛点：按 `total_score` 降序
   - 功能需求：按ICE/RICE评分降序（如果有）
   - 用户故事/验收标准：按关联痛点的 `total_score` 降序

---

## 七、代码位置索引

### 7.1 后端代码

- **痛点优先级定义**: `agent.py` 第 `334-360` 行
- **优先级验证与修正**: `utils.py` 第 `461-524` 行
- **用户故事优先级继承**: `agent.py` 第 `512-527` 行
- **功能需求优先级继承**: `agent.py` 第 `618-625` 行
- **验收标准优先级继承**: `agent.py` 第 `659` 行

### 7.2 前端代码

- **痛点排序**: `src/pages/Index.tsx`（需查找具体行号）
- **用户故事显示**: `src/components/dashboard/PRDPanel.tsx`
- **功能需求显示**: `src/components/dashboard/PRDPanel.tsx`
- **验收标准显示**: `src/components/dashboard/PRDPanel.tsx`
- **优先级颜色样式**: `src/components/dashboard/PRDPanel.tsx`

---

## 八、总结

### 8.1 优先级定义规则

1. **痛点**：根据关键词规则 + ICE/RICE评分规则确定
2. **用户故事**：严格继承关联痛点的优先级
3. **功能需求**：严格继承关联痛点的优先级
4. **验收标准**：严格继承对应功能需求的优先级

### 8.2 优先级排序逻辑

1. **痛点**：✅ 已实现按P0→P1→P2排序
2. **用户故事**：❌ 未实现排序
3. **功能需求**：❌ 未实现排序
4. **验收标准**：❌ 未实现排序

### 8.3 优先级显示

1. **颜色区分**：✅ 已实现（红/橙/绿）
2. **标签显示**：✅ 已实现（P0/P1/P2标签）
3. **同优先级内排序**：❌ 未实现按评分排序

---

**文档版本**: v1.0  
**最后更新**: 2026-01-23  
**维护者**: PM Agent开发团队
