# DeepSeek PM Agent 2.0 技术文档（提交版）

生成时间：2026-01-24  
项目版本：2.0（根目录版本，符合比赛结构要求：`agent/` + `requirements.txt` + `main.py`）

---

## 1. Agent 架构设计

### 1.1 架构选择：LangChain + 单体 Orchestrator Agent（Pipeline + Guardrails）

2.0 版本整体采用“**单体编排 Agent（Orchestrator）**”架构：由 `PMAgent`（`agent/agent.py`）作为核心编排器，基于 LangChain 的 `ChatOpenAI`、`ChatPromptTemplate` 将任务拆分为可控的多阶段 Pipeline，并配套“结构化输出 + 校验/修复（Guardrails）”来提升稳定性。

核心特点（2.0 实战取向）：

- **Pipeline 分阶段**：先“痛点分析”收敛问题空间，再“PRD 生成”在痛点约束下产出方案，最后进行“功能需求评分（ICE/RICE）”。
- **Schema-first 输出**：关键阶段要求返回结构化 JSON（痛点列表、PRD 文档），便于前端渲染与导出。
- **可观测性**：保留 `thinking_process`（前端可展示），并在失败点输出关键片段，支持快速定位。
- **工程化容错**：后端对 LLM 常见坏输出（截断、缺引号、夹 HTML 等）提供修复与兜底，避免“一次异常全盘失败”。

### 1.2 核心组件（2.0）

#### 1.2.1 `PMAgent`（核心编排器）

职责：端到端协调 “输入数据 → 痛点分析 → PRD → 优先级评估 → 最终输出”。  
关键点：统一管理模型参数（API Key / Base URL / Model）、超时重试策略、思考链记录。

典型方法（代码层面）：

- `process()`：主入口，串联全部流程并返回 `FinalOutput`
- `clean_and_analyze_feedback()`：清洗输入并产出痛点分析列表
- `generate_prd()`：基于痛点生成结构化 PRD

#### 1.2.2 `DataProcessor` / `DataExtractor`（输入与抽取）

职责：兼容多格式输入（JSON/Excel/Word/PDF），抽取为统一的 `InputData(product_info + feedback_data)`，并在 `/api/upload` 上传场景下支持从文件中提取业务数据。

#### 1.2.3 `safe_json_parse`（输出修复层 / Guardrails）

职责：面对 LLM 输出的不稳定性，提供“提取 JSON → 修复常见错误 → 补齐括号/引号 → 解析”的多层兜底，让系统更像“产品级服务”而不是“实验脚本”。

#### 1.2.4 API 层（FastAPI）

`app.py` 提供接口：

- `POST /api/upload`：文件上传一站式生成
- `POST /api/process`：直接 JSON body 输入生成
- `POST /api/generate-pdf`：PDF 导出
- `GET /health`：健康检查

#### 1.2.5 前端（React/Vite）

前端负责参数配置、历史会话、结果展示与导出（JSON/PDF/Markdown），并以“所见即所得”的排序/勾选状态作为导出数据源。

### 1.3 处理流程（从输入到输出）

```
用户输入（文件/文本 + 模式/模型/评分模型 + 高级参数）
↓
数据提取/解析（DataProcessor / DataExtractor）
↓
数据清洗与痛点分析（clean_and_analyze_feedback）
├─ 5 Whys 根因分析
├─ ICE/RICE 规则映射与优先级输出
└─ 输出痛点分析列表（analysis_summary）
↓
PRD 生成（generate_prd）
├─ 背景/用户故事/功能需求
├─ 验收标准（强 Prompt 生成）
└─ 输出结构化 PRD（generated_prd）
↓
功能需求优先级评估（ICE/RICE Scoring）
├─ P0/P1 全量评估
├─ P2 限额评估（最多 5 条，平衡性能）
└─ 并发评分（限并发 + 失败降级）
↓
最终输出（FinalOutput：analysis_summary + generated_prd + thinking_process）
```

### 1.4 架构调整与优化（2.0 相比旧版）

#### 1.4.1 模式切换机制（ToC / ToB）

- **ToC**：关注情绪/社交/爽点/留存（DAU、Retention）
- **ToB**：关注效率/数据准确/权限/ROI/SLA

实现方式：`get_system_prompt(product_mode, system_context)` 根据 `product_mode` 动态生成系统提示词。

#### 1.4.2 全局参数校准机制（system_context，新增）

目的：根据项目背景校准 ICE/RICE 评分基准，提高评分客观性与可用性。

- 用户规模 → 校准 RICE Reach 基数
- 开发资源 → 校准 ICE Ease / RICE Effort
- 战略重点 → 微调 Impact 权重判断

实现方式：前端选择 → JSON 结构化 → 后端注入系统提示词。

#### 1.4.3 优先级评估策略（核心功能不牺牲）

原则：ICE/RICE 评分是核心功能，不能为了性能简单“少算/不算”。  
当前策略：优先评估 **全部 P0/P1**，并对 **P2 最多评估 5 条**（平衡速度与完整性）。

#### 1.4.4 错误处理与容错（面向生产的稳定性）

- 多层 JSON 修复：提取/修复/补齐/解析（应对截断、缺引号、夹 HTML 等）
- 失败可诊断：记录关键片段与思考链（`thinking_process`）便于快速定位

#### 1.4.5 性能优化（不改业务逻辑前提下提速）

对功能需求评分采用并发执行（限制并发与失败降级），在需求数量多时显著降低总耗时。

---

## 2. Prompt 策略揭秘（重点）

本项目的 Prompt 设计目标是：**让模型稳定地产生“可解析、可落地、可验收”的产物**。核心策略可总结为：  
**角色设定 + 任务分解 + Schema-first 输出 + 约束/示例 + 上下文校准 + 失败可恢复**。

### 2.1 角色设定（Role Prompt）

在 ToC 与 ToB 场景下，模型关注点完全不同。我们通过系统提示词做“视角强制”：

- **ToC**：情绪/爽点/社交驱动力/留存（DAU、Retention）、旅程峰值时刻。
- **ToB**：流程效率/数据准确性/权限与审计/ROI、SLA/稳定性。

意义：避免同一套 Prompt 在不同产品形态下产生“看似专业但不贴业务”的通用建议。

### 2.1.1 分步骤设计 Prompt（让模型更“听话”）

这一套逻辑来自实战：**复杂任务一定要拆成“可检查的步骤”，每一步都给出清晰的“输入→处理→输出格式”。**

#### A. 痛点分析阶段（Pain Point Analysis）

1. **角色设定**：明确“你是资深 ToC/ToB 产品专家”，并给出该模式下关注点清单（ToC 情绪/社交/留存；ToB 效率/权限/ROI/SLA）。
2. **分析框架**：要求使用 5 Whys 推导 `root_cause`，并强制输出 `scenario`（Who/When/Where/What）以提升可落地性。
3. **评分规则**：要求输出 ICE/RICE 字段，并声明优先级必须按阈值映射（见 2.4.1）。
4. **输出格式**：强制 **只输出 JSON 数组**，不允许解释文字/Markdown 列表（并提供可运行模板，见 2.6.1）。
5. **约束条件**：所有痛点必须来自用户反馈，禁止编造；字符串内禁止出现未转义英文引号 `"`（避免 JSON 解析失败）。

#### B. PRD 生成阶段（PRD Generation）

1. **结构化输出要求**：明确每个字段的结构与格式（例如背景 `problem/impact/data` 必须用 `1、...\\n2、...`）。
2. **优先级继承原则（不可违背）**：用户故事与功能需求的 `priority` 必须与关联痛点一致（禁止模型“重新计算后改优先级”）。
3. **验收标准格式**：必须使用 Gherkin（`Given/When/Then`），并以 `\\n` 写入 JSON 字符串（见 2.6.2）。
4. **数据来源标注**：要求给出 `data_source`（如无则明确“需验证”），减少编造风险。

### 2.4.1 P0 / P1 / P2 的定义规则与排序/评估策略（必须讲清）

2.0 版本对 **P0/P1/P2 的定义**采取“规则优先（可执行）”原则：模型给出的优先级会被后端按规则校正（避免主观漂移）。

#### A. 关键词强制 P0（最高优先级）

若痛点文本命中高风险关键词（如 `bug/crash/崩溃/支付失败/数据丢失/安全漏洞/合规/SLA`），则直接判定为 **P0**。

#### B. ICE 模型阈值映射（痛点优先级）

当使用 ICE 时，按 \(total\_score\) 阈值映射：

- \(total\_score \\ge 700\\) → **P0**
- \(400 \\le total\_score < 700\\) → **P1**
- \(total\_score < 400\\) → **P2**

#### C. RICE 模型阈值映射（痛点优先级）

当使用 RICE 时（内部用 \(total\_score\\) 表示 RICE 分数），按阈值映射：

- \(total\_score \\ge 50\\) → **P0**
- \(10 \\le total\_score < 50\\) → **P1**
- \(total\_score < 10\\) → **P2**

#### D. 功能需求评分与排序策略（与 P0/P1/P2 的关系）

- **痛点层级排序**：默认按 P0 → P1 → P2 排序（并生成 `display_order`，前端可拖拽调整）。
- **需求层级排序**：在每个痛点卡片内，功能需求按 ICE/RICE 分数降序排列。
- **评分覆盖范围（性能与完整性平衡）**：
  - **P0/P1 功能需求：全量评估**
  - **P2 功能需求：最多评估 5 条**

> 备注：P0/P1 全量评估属于“核心功能不可牺牲”；P2 限额用于控制总耗时，避免长输入导致超时。

### 2.2 任务分解（Decomposition）

不把“全部内容一次生成完”，而是拆成两段关键生成：

1. **痛点分析**：先产出痛点列表（并包含优先级字段），确保“问题空间”收敛。
2. **PRD 生成**：基于痛点作为硬约束生成 PRD，避免模型在 PRD 阶段发散到无关需求。

意义：降低上下文噪声，减少模型在 PRD 阶段“忘掉痛点/偏题”。

### 2.3 Schema-first 输出（强制 JSON 结构）

对模型输出约束的重点是三类：

- **字段集合**：明确必须包含的字段（如 `pain_point/root_cause/scenario/priority`）。
- **字段类型**：如 `priority` 必须为 `P0/P1/P2`；评分字段为数值；列表字段必须是数组。
- **禁止项**：禁止 Markdown 列表、禁止额外解释文字、禁止 HTML 标签（但现实中模型仍可能违反，所以要配合后端修复）。

意义：让结果可被程序直接消费，并且便于前端展示与导出。

### 2.4 规则映射“可执行化”（把主观判断变成规则）

优先级不是“凭感觉”。我们在 Prompt 中明确规则（并在后端做二次强制修正）：

- ICE：基于 `total_score` 的阈值映射到 `P0/P1/P2`（严格执行）。
- RICE：同理，但阈值与字段含义不同（Reach/Impact/Confidence/Effort）。

意义：避免模型在不同轮次对同一需求给出不一致优先级。

### 2.5 上下文校准（system_context 注入）

为解决“同一需求在不同团队/阶段评分应不同”的问题，2.0 增加全局参数：

- **目标用户规模**：校准 RICE Reach 基数
- **开发资源情况**：校准 ICE Ease / RICE Effort
- **战略重点**：微调 Impact 权重（增长/稳定/变现/MVP）

实现方式：将用户的选择转换为结构化 JSON（`system_context`），注入系统提示词的“评分基准”段落中。

意义：使评分更贴合项目实际，不再是“固定视角的泛化评分”。

### 2.6 约束 + 示例（Few-shot & Anti-pattern）

对模型“最不听话”的点（格式、字段、枚举值）采用：

- **正例**：给出一个最小 JSON 示例（字段齐全、类型正确）。
- **反例**：明确列出禁止返回的格式（例如“不要返回 Markdown 列表/不要夹杂解释”）。

意义：让模型理解“格式正确”比“语言华丽”更重要。

#### 2.6.1 示例：痛点分析阶段（输出 JSON 数组）

核心做法：在 Prompt 里直接给“可运行的 JSON 模板”，并用 **必须/禁止** 强约束输出。

示例（输出模板）：

```json
[
  {
    "pain_point": "痛点描述（必须来自用户反馈）",
    "root_cause": "根因（用 5 Whys 推导，必须是完整句子）",
    "scenario": "场景（Who/When/Where/What）",
    "priority": "P0",
    "total_score": 810,
    "priority_reason": "规则判定：total_score >= 700，判定为P0",
    "ice_score": { "impact": 9, "confidence": 9, "ease": 10 },
    "rice_score": null
  }
]
```

示例（强约束语句片段）：

- **必须**只输出 JSON（不要解释、不要 Markdown 列表）
- **必须**输出 JSON 数组（即最外层是 `[]`）
- **必须**包含字段：`pain_point/root_cause/scenario/priority`
- **禁止**在字符串里出现未转义的英文双引号 `"`（会破坏 JSON）

#### 2.6.2 示例：PRD 生成阶段（输出 JSON 对象）

核心做法：明确字段结构 + “优先级继承”规则 + 验收标准格式（Gherkin）。

示例（输出模板骨架）：

```json
{
  "title": "PRD 标题",
  "background_structured": {
    "problem": "1、...\\n2、...\\n3、...",
    "impact": "1、...\\n2、...\\n3、...",
    "data": "1、...\\n2、...\\n3、...",
    "data_source": "据用户反馈/埋点数据/竞品调研（如无则写需验证）"
  },
  "user_stories_structured": [
    { "id": 0, "story": "作为...我希望...以便...", "priority": "P0", "related_pain_point_id": "pp-1" }
  ],
  "functional_requirements": [
    {
      "id": "FR-01",
      "name": "功能标题",
      "description": "输入：...；处理：...；输出：...",
      "priority": "P0",
      "type": "功能性",
      "acceptance_criteria": [
        "Given ...\\nWhen ...\\nThen ...",
        "Given ...\\nWhen ...\\nThen ..."
      ],
      "related_user_story_id": 0,
      "related_pain_point_id": "pp-1",
      "dependencies": []
    }
  ]
}
```

示例（强约束语句片段）：

- **不可违背**：功能需求 `priority` 必须与关联痛点优先级一致（禁止“重新计算后改优先级”）
- **必须**：验收标准使用 Gherkin（`Given/When/Then`），并以 `\\n` 写入 JSON 字符串
- **必须**：背景 `problem/impact/data` 用“`1、...\\n2、...`”格式分点输出

### 2.7 输出不可信：后端 Guardrails（修复层）

即便 Prompt 再强，LLM 仍会出现：

- 输出被截断、代码块不闭合
- 字段值缺少引号
- 在 JSON 字符串里夹 `<font color="...">` 导致引号未转义
- 字段名不一致（camelCase、旧字段名）

因此 2.0 通过 `safe_json_parse` 做“提取 → 修复 → 解析 → 兜底补齐”：

- 先从文本中提取 JSON（支持 ```json 代码块、非闭合代码块、从第一个 `{` 起截断等）
- 修复常见错误（转义 HTML 属性引号、补齐缺失引号、清理多余逗号、补齐括号/引号）
- 结构验证与兜底（如痛点字段缺失时补默认值、别名映射）

意义：把“格式波动”从致命错误降级为“可恢复问题”，显著提升可用性。

---

## 3. Bad Cases 分析（踩坑与解决）

### 3.1 LLM 输出非 JSON / JSON 不合法

**现象**：模型输出 Markdown、夹杂 HTML、引号/逗号错误、内容截断。  
**影响**：后端 `json.loads` 报错，接口返回 422。  
**解决**：

- `extract_json_from_text`：从混杂文本中提取 JSON（含不闭合 code block 兜底）。
- `fix_json_common_errors`：修复引号、尾逗号、HTML 属性引号、缺失开头引号等。
- 自动补齐括号/引号：对截断输出尽量恢复为可解析 JSON。

### 3.2 字段名/数据结构不一致（前后端/模型版本差异）

**现象**：模型返回 `painPoint/rootCause/priorityLevel` 等别名，或把数组误输出成对象。  
**解决**：

- 后端校验层做字段别名映射与兜底（`validate_pain_point_item`）。
- 在痛点列表解析处允许单对象自动包裹为数组。

### 3.3 目录重构导致的 import 冲突

**现象**：`agent/utils.py` 与 `agent/utils/` 同名引发 import 冲突。  
**解决**：将工具模块命名为 `utils_module.py`，并统一相对导入。

### 3.4 前端构建失败（npm / CSS）

**现象 1**：执行命令时把 `#` 当成包名（`EINVALIDTAGNAME`）。  
**解决**：规范命令执行，避免携带注释。

**现象 2**：Vite 报 `@import must precede...`。  
**解决**：将字体 `@import` 移到 `@tailwind` 指令之前。

### 3.5 Git 推送冲突（远程历史不一致）

**现象**：比赛仓库已有提交，本地 push 被拒绝；历史不相关导致 rebase/merge 冲突。  
**解决**：使用 `--allow-unrelated-histories` 合并历史，同时保持当前版本代码作为主线。

---

## 4. 模型评价（基于实战）

本项目默认使用 DeepSeek（OpenAI 兼容接口）下的推理模型（如胜算云的 `deepseek/deepseek-v3.2-think`）。

### 4.1 优点

- **推理能力强**：能较好完成“痛点抽象→需求拆解→验收标准”这类长链路任务。
- **对业务语境适配好**：中文语境下的产品表达能力强，ToC/ToB 切换后更贴近实际工作语言。
- **生成速度与成本平衡**：在并发评分策略下，整体吞吐可接受。

### 4.2 缺点

- **结构化输出不稳定**：即便强 Prompt，仍可能输出非 JSON、夹杂 Markdown/HTML、引号不规范。
- **长输出易截断**：PRD 较长时更易出现 code block 不闭合或字段截断。
- **一致性波动**：同一需求多次生成可能在措辞/细节上不一致，需要规则与后处理兜底。

### 4.3 应对策略总结

- Prompt 层：任务分解 + schema-first + 规则映射 + 反例约束  
- 系统层：并发控制 + 超时/重试设置  
- 工程层：安全 JSON 提取/修复 + 结构校验/兜底  

---

## 附录：复现与启动

后端：

```bash
pip install -r requirements.txt
cp .env.example .env
python3 main.py
```

前端：

```bash
cd frontend
cp .env.example .env
npm install
npm run dev
```

