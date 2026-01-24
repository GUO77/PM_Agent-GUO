# 验收标准成功场景与异常场景显示逻辑文档

## 一、后端逻辑（agent.py）

### 1.1 生成阶段（Prompt约束）

**位置**: `agent.py` 第 `913-925` 行

**核心要求**:
```
强制要求：对于每个功能需求，验收标准必须同时包含以下两种场景（缺一不可）：
- 至少1条成功场景（证明功能可用）：描述正常流程，包含"成功"、"正确"、"完成"、"收到"等正向词汇
- 至少1条异常场景（证明功能健壮）：描述错误处理，包含"错误"、"失败"、"异常"、"超时"、"无效"等负向词汇
```

**Prompt示例**:
- 成功场景：`Given 用户输入正确的手机号格式\nWhen 点击"获取验证码"\nThen 按钮60秒倒计时，且手机收到短信`
- 异常场景：`Given 用户输入错误的验证码\nWhen 点击"登录"\nThen 提示"验证码错误"，并允许重试`

### 1.2 验证阶段（生成后验证）

**位置**: `agent.py` 第 `1108-1113` 行

**验证逻辑**:
```python
# 使用 utils/acceptance_validator.py 中的 validate_functional_requirement 函数
validated_req, warning_msg = validate_functional_requirement(req)
if warning_msg:
    # 记录到思考过程，但不阻止处理（允许继续，但会提示用户）
    self._add_thinking_step(f"⚠️ {req.get('id', '未知需求')}: {warning_msg}")
```

**验证工具**: `utils/acceptance_validator.py`

**核心函数**:
1. `classify_scenario(criteria: str) -> str`:
   - 通过关键词判断验收标准是成功场景还是异常场景
   - 返回: `'success'` | `'exception'` | `'unknown'`
   - 关键词列表:
     - 成功场景: `['成功', '正确', '完成', '收到', '显示', '允许', '可以', '能够', '正常', '有效', '通过', '满足', '达到']`
     - 异常场景: `['错误', '失败', '异常', '超时', '无效', '不允许', '禁止', '提示错误', '提示失败', '验证码错误', '密码错误', '格式错误', '网络错误', '服务器错误', '重试', '拒绝', '无法', '不能', '不应', '不应该']`

2. `validate_acceptance_criteria(criteria_list: List[str]) -> Dict`:
   - 验证验收标准列表是否同时包含成功和异常场景
   - 返回:
     ```python
     {
         'is_valid': bool,  # 是否同时包含成功和异常场景
         'has_success': bool,  # 是否有成功场景
         'has_exception': bool,  # 是否有异常场景
         'success_count': int,  # 成功场景数量
         'exception_count': int,  # 异常场景数量
         'unknown_count': int,  # 无法判断的场景数量
         'missing_types': List[str]  # 缺失的场景类型（如['成功场景']或['异常场景']）
     }
     ```

3. `validate_functional_requirement(req: Dict) -> Tuple[Dict, Optional[str]]`:
   - 验证单个功能需求的验收标准
   - 返回: `(修正后的需求字典, 警告信息)`
   - 如果缺少场景类型，返回警告信息（但不阻止处理）

### 1.3 数据流

```
LLM生成PRD
  ↓
解析JSON数据
  ↓
遍历功能需求
  ↓
调用 validate_functional_requirement(req)
  ↓
如果缺少场景类型 → 记录警告到思考过程
  ↓
继续处理（不中断）
```

---

## 二、前端逻辑（React）

### 2.1 分类工具（acceptanceCriteriaValidator.ts）

**位置**: `src/utils/acceptanceCriteriaValidator.ts`

**核心函数**:

1. `classifyScenario(criteria: string): 'success' | 'exception' | 'unknown'`:
   - 通过关键词判断验收标准是成功场景还是异常场景
   - 关键词列表（与后端基本一致）:
     - 成功场景: `['成功', '正确', '完成', '收到', '显示', '允许', '可以', '能够', 'success', 'correct', 'complete', 'received', 'display', 'allow', 'can', 'able']`
     - 异常场景: `['错误', '失败', '异常', '超时', '无效', '不允许', '禁止', '提示错误', '提示失败', 'error', 'fail', 'exception', 'timeout', 'invalid', 'not allowed', 'forbidden', 'denied', '验证码错误', '密码错误', '格式错误', '网络错误', '服务器错误']`
   - **优先级**: 异常场景关键词优先级更高（先检查异常，再检查成功）

2. `validateAcceptanceCriteria(criteria: string[]): ValidationResult`:
   - 验证验收标准列表是否同时包含成功和异常场景
   - 返回:
     ```typescript
     {
       isValid: boolean;  // 是否同时包含成功和异常场景
       hasSuccessScenario: boolean;  // 是否有成功场景
       hasExceptionScenario: boolean;  // 是否有异常场景
       successScenarios: string[];  // 成功场景列表
       exceptionScenarios: string[];  // 异常场景列表
       missingTypes: string[];  // 缺失的场景类型
     }
     ```

### 2.2 显示逻辑（PainPointGroup.tsx）

**位置**: `src/components/dashboard/PainPointGroup.tsx` 第 `224-256` 行

**显示流程**:
```typescript
{req.acceptance_criteria.map((criteria, idx) => {
  // 1. 对每个验收标准进行分类（仅用于显示标签，不用于验证）
  const validation = validateAcceptanceCriteria([criteria]);
  const isSuccess = validation.hasSuccessScenario;
  const isException = validation.hasExceptionScenario;
  
  // 2. 根据分类结果显示标签
  return (
    <div>
      {isSuccess && (
        <span className="text-xs px-1 py-0.5 rounded bg-green-100 text-green-700 font-medium">
          成功场景
        </span>
      )}
      {isException && (
        <span className="text-xs px-1 py-0.5 rounded bg-orange-100 text-orange-700 font-medium">
          异常场景
        </span>
      )}
      {/* 3. 显示验收标准内容 */}
      <span style={{ color: '#0F1729' }}>{criteria}</span>
    </div>
  );
})}
```

**标签样式**:
- 成功场景: 绿色背景 (`bg-green-100`)，绿色文字 (`text-green-700`)
- 异常场景: 橙色背景 (`bg-orange-100`)，橙色文字 (`text-orange-700`)

### 2.3 数据流

```
后端返回PRD数据（包含acceptance_criteria数组）
  ↓
PainPointGroup组件接收功能需求列表
  ↓
遍历每个功能需求的acceptance_criteria
  ↓
对每个验收标准调用 validateAcceptanceCriteria([criteria])
  ↓
根据 hasSuccessScenario 和 hasExceptionScenario 显示标签
  ↓
渲染验收标准内容和标签
```

---

## 三、前后端逻辑对比

### 3.1 关键词列表差异

| 场景类型 | 后端关键词 | 前端关键词 | 差异 |
|---------|-----------|-----------|------|
| 成功场景 | 包含 `'正常', '有效', '通过', '满足', '达到'` | 不包含这些 | 后端更全面 |
| 异常场景 | 包含 `'重试', '拒绝', '无法', '不能', '不应', '不应该'` | 不包含这些 | 后端更全面 |
| 英文关键词 | 无 | 包含 `'success', 'correct', 'complete', 'received', 'display', 'allow', 'can', 'able', 'error', 'fail', 'exception', 'timeout', 'invalid', 'not allowed', 'forbidden', 'denied'` | 前端支持英文 |

### 3.2 验证时机差异

| 阶段 | 后端 | 前端 |
|------|------|------|
| 验证时机 | 生成后立即验证 | 显示时分类（仅用于标签） |
| 验证目的 | 检查是否符合要求，记录警告 | 仅用于显示标签，不进行验证 |
| 验证结果 | 记录到思考过程 | 显示标签 |

### 3.3 数据流差异

**后端**:
- 生成 → 验证 → 记录警告 → 继续处理

**前端**:
- 接收数据 → 分类显示 → 无验证逻辑

---

## 四、问题与建议

### 4.1 当前问题

1. **关键词不一致**: 前后端关键词列表不完全一致，可能导致分类结果不同
2. **验证逻辑分离**: 后端验证用于警告，前端分类仅用于显示，两者不统一
3. **缺少英文支持**: 后端不支持英文关键词，可能无法正确分类英文验收标准

### 4.2 建议改进

1. **统一关键词列表**: 将前后端关键词列表统一，确保分类结果一致
2. **增强后端验证**: 如果后端验证发现缺少场景类型，可以考虑在数据中添加标记，前端根据标记显示警告
3. **支持英文**: 后端添加英文关键词支持，确保英文验收标准也能正确分类

---

## 五、总结

1. **后端**: 通过Prompt强制要求生成两种场景，生成后使用关键词验证，记录警告但不阻止处理
2. **前端**: 使用关键词分类显示标签，不进行验证，仅用于视觉区分
3. **关键词**: 前后端关键词列表不完全一致，建议统一
4. **显示**: 成功场景显示绿色标签，异常场景显示橙色标签
