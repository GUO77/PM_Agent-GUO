# 验收标准场景强制生成与前端展示简化 - 重构总结

## 一、重构目标

将验收标准（AC）的逻辑从"前端分类展示"重构为"后端强制生成"，确保后端输出的数据本身就是完整且正确的，前端仅负责渲染。

---

## 二、后端逻辑重构（agent.py）

### 2.1 强化 Prompt 约束（保持不变）

**位置**: `agent.py` 第 `913-925` 行

**核心要求**:
- 每个功能需求的验收标准必须同时包含至少 1 条成功场景和 1 条异常场景
- 使用 Gherkin 语法格式：`Given [前置条件]\nWhen [操作]\nThen [预期结果]`

### 2.2 验证与修复逻辑（重点改动）

**位置**: `agent.py` 第 `1108-1195` 行

**修改前**:
- 验证失败仅记录警告，不进行补全
- 代码：`validated_req, warning_msg = validate_functional_requirement(req)`

**修改后**:
- 验证失败则自动补全缺失的场景类型
- 代码：`validated_req, warning_msg, missing_types = validate_functional_requirement(req)`

**新流程**:

1. **步骤 A：验证**
   - 调用 `validate_functional_requirement(req)` 检查每个功能的 AC
   - 判断 `missing_types` 字段（是否缺少 '成功场景' 或 '异常场景'）

2. **步骤 B：自动补全**
   - 如果 `missing_types` 不为空，立即触发一次额外的 LLM 调用
   - 补全 Prompt 包含：
     - 功能需求信息（ID、名称、描述）
     - 现有验收标准列表
     - 缺失的场景类型说明（成功场景或异常场景）
     - 示例格式
   - 将 LLM 返回的新 AC 追加到该需求的 `acceptance_criteria` 数组中

3. **步骤 C：最终校验**
   - 补全后再次进行验证
   - 如果补全后依然缺失（极低概率），记录到 `self._add_thinking_step` 中并警告用户

**补全 Prompt 示例**:
```
功能需求信息：
- 需求ID: FR-01
- 需求名称: 用户登录功能
- 需求描述: 用户可以通过手机号和验证码登录

现有验收标准：
1. Given 用户输入正确的手机号格式\nWhen 点击"获取验证码"\nThen 按钮60秒倒计时，且手机收到短信

请为该功能需求生成1条具体的异常场景（错误处理，包含'错误'、'失败'、'异常'、'超时'、'无效'等负向词汇）验收标准。

要求：
1. 必须使用Gherkin语法格式：Given [前置条件]\nWhen [操作]\nThen [预期结果]
2. 必须与功能需求相关，不能是通用场景
3. 不要重复已有的验收标准内容
4. 必须包含可测量指标（如响应时间、成功率等）
5. 示例格式：Given 用户输入错误的验证码\nWhen 点击"登录"\nThen 提示"验证码错误"，并允许重试

请仅输出验收标准内容（Gherkin格式），不要输出其他说明文字。
```

### 2.3 验证工具函数修改

**位置**: `utils/acceptance_validator.py` 第 `114-136` 行

**修改前**:
```python
def validate_functional_requirement(req: Dict) -> Tuple[Dict, Optional[str]]:
    # 返回: (修正后的需求字典, 警告信息)
```

**修改后**:
```python
def validate_functional_requirement(req: Dict) -> Tuple[Dict, Optional[str], List[str]]:
    # 返回: (修正后的需求字典, 警告信息, 缺失的场景类型列表)
    # 缺失类型列表：['成功场景'] 或 ['异常场景'] 或 ['成功场景', '异常场景'] 或 []
```

---

## 三、前端逻辑重构（React）

### 3.1 移除分类逻辑

**位置**: `src/components/dashboard/PainPointGroup.tsx` 第 `7` 行

**修改前**:
```typescript
import { validateAcceptanceCriteria, getValidationMessage } from "@/utils/acceptanceCriteriaValidator";
```

**修改后**:
```typescript
// 移除验收标准分类验证（后端已保证数据完整性）
```

### 3.2 移除视觉标签

**位置**: `src/components/dashboard/PainPointGroup.tsx` 第 `223-236` 行

**修改前**:
```typescript
{req.acceptance_criteria.map((criteria, idx) => {
  // 判断场景类型（仅用于显示标签，不用于验证）
  const validation = validateAcceptanceCriteria([criteria]);
  const isSuccess = validation.hasSuccessScenario;
  const isException = validation.hasExceptionScenario;
  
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
      <span>{criteria}</span>
    </div>
  );
})}
```

**修改后**:
```typescript
{req.acceptance_criteria.map((criteria, idx) => (
  <div key={idx} className="flex items-start gap-2 text-xs p-1.5 rounded border border-border bg-muted/30">
    <CheckCircle2 className="w-3 h-3 text-muted-foreground flex-shrink-0 mt-0.5" />
    <span className="whitespace-pre-wrap flex-1" style={{ color: '#0F1729' }}>
      {criteria}
    </span>
  </div>
))}
```

### 3.3 UI 展示调整

**变更**:
- ✅ 移除了所有"成功场景"（绿色标签）和"异常场景"（橙色标签）
- ✅ 验收标准列表以纯文本列表形式展示
- ✅ 保留了圆点列表格式（`CheckCircle2` 图标）
- ✅ 保留了清晰的文本格式（`whitespace-pre-wrap`）

**理由**:
- 数据质量已由后端保证，前端不需要再次计算
- 用户阅读文本就能区分（例如看到"错误"、"失败"等词就知道是异常场景）
- 不需要额外的颜色干扰

---

## 四、数据结构（保留元数据）

### 4.1 前端工具文件保留

**位置**: `src/utils/acceptanceCriteriaValidator.ts`

**状态**: 保留文件，但不再使用

**理由**:
- 保留了数据的元数据，方便未来可能的需求（例如前端想做一个筛选开关，只看异常场景）
- 目前先不展示，但工具函数可以保留以备将来使用

### 4.2 后端数据结构

**建议**: 如果未来需要在 JSON 数据中保留 `scenario_type: "success" | "exception"` 字段，可以在补全时添加标记，但目前暂不实现。

---

## 五、重构效果

### 5.1 后端

- ✅ **数据完整性保证**: 后端自动补全缺失的场景类型，确保传给前端的数据已经包含了两种场景
- ✅ **容错处理**: 如果补全失败，记录警告但不中断流程
- ✅ **最终校验**: 补全后再次验证，确保数据质量

### 5.2 前端

- ✅ **简化逻辑**: 移除了分类验证和标签显示，代码更简洁
- ✅ **性能提升**: 不再需要前端进行关键词匹配和分类计算
- ✅ **用户体验**: 纯文本展示更清晰，不干扰阅读

### 5.3 数据流

**修改前**:
```
后端生成 → 验证（仅警告） → 前端分类 → 显示标签
```

**修改后**:
```
后端生成 → 验证 → 自动补全 → 最终校验 → 前端渲染（纯文本）
```

---

## 六、测试建议

1. **后端测试**:
   - 测试缺少成功场景的情况，验证是否自动补全
   - 测试缺少异常场景的情况，验证是否自动补全
   - 测试同时缺少两种场景的情况，验证是否都能补全
   - 测试补全失败的情况，验证是否记录警告但不中断流程

2. **前端测试**:
   - 验证验收标准列表正常显示（纯文本）
   - 验证不再显示"成功场景"和"异常场景"标签
   - 验证文本格式正确（Gherkin 格式换行显示）

---

## 七、总结

1. **后端**: 从"验证失败仅记录警告"改为"验证失败则自动补全"，确保数据完整性
2. **前端**: 移除了分类验证和标签显示，简化为纯文本列表展示
3. **数据流**: 后端保证数据质量，前端仅负责渲染
4. **工具文件**: 保留但不使用，以备将来需求
