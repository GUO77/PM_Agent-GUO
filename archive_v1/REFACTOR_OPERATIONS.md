# PM Agent 项目重构操作清单

## 📋 操作概述

将2.0版本提升为根目录版本，1.0版本归档到 `archive_v1/` 文件夹。

---

## 📁 第一步：归档1.0版本文件到 archive_v1/

### 核心代码文件（11个）
1. `agent.py` → `archive_v1/agent.py`
2. `app.py` → `archive_v1/app.py`
3. `models.py` → `archive_v1/models.py`
4. `utils.py` → `archive_v1/utils.py`
5. `data_processor.py` → `archive_v1/data_processor.py`
6. `data_extractor.py` → `archive_v1/data_extractor.py`
7. `pdf_generator.py` → `archive_v1/pdf_generator.py`
8. `example_usage.py` → `archive_v1/example_usage.py`
9. `test_api.py` → `archive_v1/test_api.py`
10. `verify_config.py` → `archive_v1/verify_config.py`
11. `generate_technical_report.py` → `archive_v1/generate_technical_report.py`

### 启动和配置文件（3个）
12. `requirements.txt` → `archive_v1/requirements.txt`
13. `start_server.sh` → `archive_v1/start_server.sh`
14. `frontend_config.example.js` → `archive_v1/frontend_config.example.js`

### 工具脚本（4个）
15. `check_connection.sh` → `archive_v1/check_connection.sh`
16. `SETUP_API_KEY.sh` → `archive_v1/SETUP_API_KEY.sh`
17. `push_to_competition.sh` → `archive_v1/push_to_competition.sh`

### 示例文件（2个）
18. `sample_input.json` → `archive_v1/sample_input.json`
19. `sample_feedback.xlsx` → `archive_v1/sample_feedback.xlsx`

### 生成的PDF文件（6个）
20. `prd_report_AI-Powered Product A.pdf` → `archive_v1/prd_report_AI-Powered Product A.pdf`
21. `prd_report_优化核心分享体验与简化新用户核心功能发现.pdf` → `archive_v1/prd_report_优化核心分享体验与简化新用户核心功能发现.pdf`
22. `prd_report_优化核心用户体验以提升分享意愿与新用户转.pdf` → `archive_v1/prd_report_优化核心用户体验以提升分享意愿与新用户转.pdf`
23. `test_pdf.pdf` → `archive_v1/test_pdf.pdf`
24. `技术报告_DeepSeek_PM_Agent.pdf` → `archive_v1/技术报告_DeepSeek_PM_Agent.pdf`
25. `技术报告_DeepSeek_PM_Agent_20260124_012444.pdf` → `archive_v1/技术报告_DeepSeek_PM_Agent_20260124_012444.pdf`

### 技术文档（25个）
26. `API_KEY_SETUP.md` → `archive_v1/API_KEY_SETUP.md`
27. `API_README.md` → `archive_v1/API_README.md`
28. `CODE_REVIEW.md` → `archive_v1/CODE_REVIEW.md`
29. `DEBUG_CONNECTION.md` → `archive_v1/DEBUG_CONNECTION.md`
30. `DEBUG_GUIDE.md` → `archive_v1/DEBUG_GUIDE.md`
31. `FRONTEND_INTEGRATION.md` → `archive_v1/FRONTEND_INTEGRATION.md`
32. `FUNCTIONAL_REQUIREMENT_GENERATION_LOGIC.md` → `archive_v1/FUNCTIONAL_REQUIREMENT_GENERATION_LOGIC.md`
33. `LOGIC_DOCUMENTATION.md` → `archive_v1/LOGIC_DOCUMENTATION.md`
34. `PRD_OUTPUT_LOGIC.md` → `archive_v1/PRD_OUTPUT_LOGIC.md`
35. `PRIORITY_LOGIC.md` → `archive_v1/PRIORITY_LOGIC.md`
36. `PRIORITY_OPTIMIZATION_SUMMARY.md` → `archive_v1/PRIORITY_OPTIMIZATION_SUMMARY.md`
37. `PRIORITY_RULES_AND_SORTING.md` → `archive_v1/PRIORITY_RULES_AND_SORTING.md`
38. `PROJECT_STRUCTURE.md` → `archive_v1/PROJECT_STRUCTURE.md`
39. `QUICK_FIX.md` → `archive_v1/QUICK_FIX.md`
40. `QUICK_START.md` → `archive_v1/QUICK_START.md`
41. `READM.md` → `archive_v1/READM.md`
42. `README.md` → `archive_v1/README.md`
43. `SCENARIO_DESCRIPTION_LOGIC.md` → `archive_v1/SCENARIO_DESCRIPTION_LOGIC.md`
44. `SECURITY_FIX.md` → `archive_v1/SECURITY_FIX.md`
45. `SUMMARY.md` → `archive_v1/SUMMARY.md`
46. `TESTING.md` → `archive_v1/TESTING.md`
47. `TROUBLESHOOTING.md` → `archive_v1/TROUBLESHOOTING.md`
48. `ACCEPTANCE_CRITERIA_REFACTOR.md` → `archive_v1/ACCEPTANCE_CRITERIA_REFACTOR.md`
49. `ACCEPTANCE_CRITERIA_SCENARIO_LOGIC.md` → `archive_v1/ACCEPTANCE_CRITERIA_SCENARIO_LOGIC.md`
50. `TECHNICAL_REPORT.md` → `archive_v1/TECHNICAL_REPORT.md`
51. `TECHNICAL_REPORT_V2.md` → `archive_v1/TECHNICAL_REPORT_V2.md`

### 其他文件（5个）
52. `pm-agent.code-workspace` → `archive_v1/pm-agent.code-workspace`
53. `2.0_PUSH_GUIDE.md` → `archive_v1/2.0_PUSH_GUIDE.md`
54. `2.0_UPLOAD_CHECKLIST.md` → `archive_v1/2.0_UPLOAD_CHECKLIST.md`
55. `2.0_UPLOAD_SUMMARY.md` → `archive_v1/2.0_UPLOAD_SUMMARY.md`
56. `2.0_VERIFICATION_REPORT.md` → `archive_v1/2.0_VERIFICATION_REPORT.md`
57. `MANUAL_PUSH_INSTRUCTIONS.md` → `archive_v1/MANUAL_PUSH_INSTRUCTIONS.md`
58. `REFACTOR_PLAN.md` → `archive_v1/REFACTOR_PLAN.md`（本文件）

### 目录（1个）
59. `utils/` → `archive_v1/utils/`（包含acceptance_validator.py）

**归档总计：59个文件/目录**

---

## 📁 第二步：将2.0版本文件移动到根目录

### 目录（2个）
1. `2.0/agent/` → `agent/`（整个目录，包含所有子文件和子目录）
2. `2.0/frontend/` → `frontend/`（整个目录，包含所有子文件和子目录）

### 文件（7个）
3. `2.0/main.py` → `main.py`
4. `2.0/app.py` → `app.py`（覆盖1.0版本）
5. `2.0/requirements.txt` → `requirements.txt`（覆盖1.0版本）
6. `2.0/.env.example` → `.env.example`（覆盖1.0版本，如果存在）
7. `2.0/README.md` → `README.md`（覆盖1.0版本）
8. `2.0/LICENSE` → `LICENSE`（覆盖1.0版本）
9. `2.0/.gitignore` → `.gitignore`（覆盖1.0版本，内容相同）
10. `2.0/sample_input.json` → `sample_input.json`（覆盖1.0版本）

**移动到根目录总计：2个目录 + 7个文件**

---

## 🔧 第三步：修复导入路径

### 检查结果

✅ **所有导入路径无需修改！**

原因：
- `app.py` 使用 `from agent.xxx import ...`，移动后agent目录在根目录，路径正确
- `agent/` 目录内的文件使用相对导入 `from .xxx import ...`，移动后仍然正确
- 没有硬编码的 `2.0/` 路径

### 需要验证的导入路径

移动后需要验证以下导入是否正常：
- `app.py`: `from agent.agent import PMAgent` ✅
- `app.py`: `from agent.data_processor import DataProcessor` ✅
- `app.py`: `from agent.pdf_generator import PDFGenerator` ✅
- `app.py`: `from agent.models import ...` ✅
- `agent/agent.py`: `from .models import ...` ✅
- `agent/agent.py`: `from .data_extractor import DataExtractor` ✅
- `agent/agent.py`: `from .utils_module import ...` ✅

---

## 🗑️ 第四步：清理空目录

- 删除 `2.0/` 目录（移动完成后应该为空）

---

## 📊 操作统计总结

### 归档操作
- **文件数量**：59个文件/目录
- **目标位置**：`archive_v1/` 目录

### 移动操作
- **目录数量**：2个（agent/, frontend/）
- **文件数量**：7个
- **目标位置**：根目录

### 导入路径修改
- **需要修改的文件**：0个
- **原因**：所有导入路径使用相对路径或 `agent.xxx` 格式

---

## ⚠️ 重要注意事项

1. **.git文件夹**：绝对不动，不移动，不修改
2. **.env文件**：保留在根目录，不移动
3. **文件覆盖**：以下文件会被2.0版本覆盖（这是预期的）：
   - `app.py`
   - `requirements.txt`
   - `README.md`
   - `LICENSE`
   - `sample_input.json`
   - `.env.example`（如果存在）
   - `.gitignore`（内容相同，覆盖无影响）

4. **Git操作**：本次操作只移动文件，不涉及Git提交
   - 操作完成后需要手动执行：
     ```bash
     git add .
     git commit -m "refactor: 重构项目结构，2.0版本提升为根目录版本"
     ```

---

## ✅ 操作后验证清单

操作完成后，需要验证以下内容：

1. ✅ 根目录结构：
   - `agent/` 目录存在
   - `frontend/` 目录存在
   - `main.py` 存在
   - `app.py` 存在
   - `requirements.txt` 存在

2. ✅ 归档目录：
   - `archive_v1/` 目录存在
   - `archive_v1/` 包含所有1.0版本文件

3. ✅ 清理完成：
   - `2.0/` 目录已删除

4. ✅ 功能验证：
   - 根目录可以运行 `python3 main.py` 启动2.0版本
   - 所有导入路径正常工作
   - 前端代码在 `frontend/` 目录可以正常运行

---

## 📝 详细操作命令

```bash
cd /Users/guoyaxian/Desktop/pm-agent

# 1. 创建archive_v1目录
mkdir -p archive_v1

# 2. 归档1.0版本核心代码文件
mv agent.py app.py models.py utils.py data_processor.py data_extractor.py pdf_generator.py archive_v1/
mv example_usage.py test_api.py verify_config.py generate_technical_report.py archive_v1/

# 3. 归档1.0版本配置和脚本
mv requirements.txt start_server.sh frontend_config.example.js archive_v1/
mv check_connection.sh SETUP_API_KEY.sh push_to_competition.sh archive_v1/

# 4. 归档1.0版本示例文件
mv sample_input.json sample_feedback.xlsx archive_v1/

# 5. 归档1.0版本PDF文件
mv *.pdf archive_v1/ 2>/dev/null || true

# 6. 归档1.0版本技术文档
mv API_KEY_SETUP.md API_README.md CODE_REVIEW.md DEBUG_CONNECTION.md DEBUG_GUIDE.md archive_v1/
mv FRONTEND_INTEGRATION.md FUNCTIONAL_REQUIREMENT_GENERATION_LOGIC.md LOGIC_DOCUMENTATION.md archive_v1/
mv PRD_OUTPUT_LOGIC.md PRIORITY_LOGIC.md PRIORITY_OPTIMIZATION_SUMMARY.md archive_v1/
mv PRIORITY_RULES_AND_SORTING.md PROJECT_STRUCTURE.md QUICK_FIX.md QUICK_START.md archive_v1/
mv READM.md README.md SCENARIO_DESCRIPTION_LOGIC.md SECURITY_FIX.md SUMMARY.md archive_v1/
mv TESTING.md TROUBLESHOOTING.md ACCEPTANCE_CRITERIA_REFACTOR.md archive_v1/
mv ACCEPTANCE_CRITERIA_SCENARIO_LOGIC.md TECHNICAL_REPORT.md TECHNICAL_REPORT_V2.md archive_v1/
mv pm-agent.code-workspace 2.0_PUSH_GUIDE.md 2.0_UPLOAD_CHECKLIST.md archive_v1/
mv 2.0_UPLOAD_SUMMARY.md 2.0_VERIFICATION_REPORT.md MANUAL_PUSH_INSTRUCTIONS.md archive_v1/
mv REFACTOR_PLAN.md REFACTOR_OPERATIONS.md archive_v1/

# 7. 归档1.0版本utils目录
mv utils archive_v1/

# 8. 移动2.0版本到根目录
mv 2.0/agent ./
mv 2.0/frontend ./
mv 2.0/main.py ./
mv 2.0/app.py ./
mv 2.0/requirements.txt ./
mv 2.0/.env.example ./
mv 2.0/README.md ./
mv 2.0/LICENSE ./
mv 2.0/.gitignore ./
mv 2.0/sample_input.json ./

# 9. 删除空的2.0目录
rmdir 2.0/
```

---

**请仔细检查以上清单，确认无误后我将执行重构操作。**
