# PM Agent 项目重构计划清单

## 📋 操作概述

将2.0版本提升为根目录版本，1.0版本归档到 `archive_v1/` 文件夹。

## 📁 第一步：归档1.0版本文件到 archive_v1/

### 需要移动的文件列表

#### 核心代码文件（1.0版本）
- `agent.py` → `archive_v1/agent.py`
- `app.py` → `archive_v1/app.py`（注意：2.0也有app.py，需要区分）
- `models.py` → `archive_v1/models.py`
- `utils.py` → `archive_v1/utils.py`
- `data_processor.py` → `archive_v1/data_processor.py`
- `data_extractor.py` → `archive_v1/data_extractor.py`
- `pdf_generator.py` → `archive_v1/pdf_generator.py`

#### 启动和配置文件
- `main.py` → `archive_v1/main.py`（如果存在，注意：2.0也有main.py）
- `requirements.txt` → `archive_v1/requirements.txt`（注意：2.0也有requirements.txt）
- `start_server.sh` → `archive_v1/start_server.sh`

#### 工具和测试脚本
- `check_connection.sh` → `archive_v1/check_connection.sh`
- `test_api.py` → `archive_v1/test_api.py`
- `example_usage.py` → `archive_v1/example_usage.py`
- `verify_config.py` → `archive_v1/verify_config.py`
- `SETUP_API_KEY.sh` → `archive_v1/SETUP_API_KEY.sh`

#### 示例文件
- `sample_input.json` → `archive_v1/sample_input.json`（注意：2.0也有sample_input.json）
- `sample_feedback.xlsx` → `archive_v1/sample_feedback.xlsx`
- `frontend_config.example.js` → `archive_v1/frontend_config.example.js`

#### 生成的PDF文件（归档）
- `prd_report_AI-Powered Product A.pdf` → `archive_v1/prd_report_AI-Powered Product A.pdf`
- `prd_report_优化核心分享体验与简化新用户核心功能发现.pdf` → `archive_v1/prd_report_优化核心分享体验与简化新用户核心功能发现.pdf`
- `prd_report_优化核心用户体验以提升分享意愿与新用户转.pdf` → `archive_v1/prd_report_优化核心用户体验以提升分享意愿与新用户转.pdf`
- `test_pdf.pdf` → `archive_v1/test_pdf.pdf`
- `技术报告_DeepSeek_PM_Agent.pdf` → `archive_v1/技术报告_DeepSeek_PM_Agent.pdf`
- `技术报告_DeepSeek_PM_Agent_20260124_012444.pdf` → `archive_v1/技术报告_DeepSeek_PM_Agent_20260124_012444.pdf`

#### 技术文档（1.0版本相关）
- `API_KEY_SETUP.md` → `archive_v1/API_KEY_SETUP.md`
- `API_README.md` → `archive_v1/API_README.md`
- `CODE_REVIEW.md` → `archive_v1/CODE_REVIEW.md`
- `DEBUG_CONNECTION.md` → `archive_v1/DEBUG_CONNECTION.md`
- `DEBUG_GUIDE.md` → `archive_v1/DEBUG_GUIDE.md`
- `FRONTEND_INTEGRATION.md` → `archive_v1/FRONTEND_INTEGRATION.md`
- `FUNCTIONAL_REQUIREMENT_GENERATION_LOGIC.md` → `archive_v1/FUNCTIONAL_REQUIREMENT_GENERATION_LOGIC.md`
- `LOGIC_DOCUMENTATION.md` → `archive_v1/LOGIC_DOCUMENTATION.md`
- `PRD_OUTPUT_LOGIC.md` → `archive_v1/PRD_OUTPUT_LOGIC.md`
- `PRIORITY_LOGIC.md` → `archive_v1/PRIORITY_LOGIC.md`
- `PRIORITY_OPTIMIZATION_SUMMARY.md` → `archive_v1/PRIORITY_OPTIMIZATION_SUMMARY.md`
- `PRIORITY_RULES_AND_SORTING.md` → `archive_v1/PRIORITY_RULES_AND_SORTING.md`
- `PROJECT_STRUCTURE.md` → `archive_v1/PROJECT_STRUCTURE.md`
- `QUICK_FIX.md` → `archive_v1/QUICK_FIX.md`
- `QUICK_START.md` → `archive_v1/QUICK_START.md`
- `READM.md` → `archive_v1/READM.md`
- `README.md` → `archive_v1/README.md`（注意：2.0也有README.md）
- `SCENARIO_DESCRIPTION_LOGIC.md` → `archive_v1/SCENARIO_DESCRIPTION_LOGIC.md`
- `SECURITY_FIX.md` → `archive_v1/SECURITY_FIX.md`
- `SUMMARY.md` → `archive_v1/SUMMARY.md`
- `TESTING.md` → `archive_v1/TESTING.md`
- `TROUBLESHOOTING.md` → `archive_v1/TROUBLESHOOTING.md`
- `ACCEPTANCE_CRITERIA_REFACTOR.md` → `archive_v1/ACCEPTANCE_CRITERIA_REFACTOR.md`
- `ACCEPTANCE_CRITERIA_SCENARIO_LOGIC.md` → `archive_v1/ACCEPTANCE_CRITERIA_SCENARIO_LOGIC.md`

#### 其他文件
- `generate_technical_report.py` → `archive_v1/generate_technical_report.py`
- `TECHNICAL_REPORT.md` → `archive_v1/TECHNICAL_REPORT.md`
- `TECHNICAL_REPORT_V2.md` → `archive_v1/TECHNICAL_REPORT_V2.md`
- `pm-agent.code-workspace` → `archive_v1/pm-agent.code-workspace`
- `push_to_competition.sh` → `archive_v1/push_to_competition.sh`
- `2.0_PUSH_GUIDE.md` → `archive_v1/2.0_PUSH_GUIDE.md`
- `2.0_UPLOAD_CHECKLIST.md` → `archive_v1/2.0_UPLOAD_CHECKLIST.md`
- `2.0_UPLOAD_SUMMARY.md` → `archive_v1/2.0_UPLOAD_SUMMARY.md`
- `2.0_VERIFICATION_REPORT.md` → `archive_v1/2.0_VERIFICATION_REPORT.md`
- `MANUAL_PUSH_INSTRUCTIONS.md` → `archive_v1/MANUAL_PUSH_INSTRUCTIONS.md`

#### 目录（如果存在）
- `utils/` → `archive_v1/utils/`（根目录的utils目录，包含acceptance_validator.py）

### 不移动的文件（保留在根目录）
- `.git/` - Git仓库（绝对不动）
- `.gitignore` - Git忽略文件（保留，可能需要合并2.0的.gitignore）
- `.env` - 环境变量文件（保留，不移动）
- `LICENSE` - 许可证文件（2.0版本会覆盖）

## 📁 第二步：将2.0版本文件移动到根目录

### 需要移动的文件和目录

#### 从 2.0/ 移动到根目录
- `2.0/agent/` → `agent/`（整个目录）
- `2.0/frontend/` → `frontend/`（整个目录）
- `2.0/main.py` → `main.py`
- `2.0/app.py` → `app.py`（覆盖1.0版本的app.py）
- `2.0/requirements.txt` → `requirements.txt`（覆盖1.0版本的requirements.txt）
- `2.0/.env.example` → `.env.example`（覆盖1.0版本的.env.example，如果存在）
- `2.0/README.md` → `README.md`（覆盖1.0版本的README.md）
- `2.0/LICENSE` → `LICENSE`（覆盖1.0版本的LICENSE）
- `2.0/.gitignore` → `.gitignore`（可能需要合并，但2.0版本优先）
- `2.0/sample_input.json` → `sample_input.json`（覆盖1.0版本的sample_input.json）

## 🔧 第三步：修复导入路径

### 需要检查的文件

#### 2.0版本的导入路径（移动后保持不变）
- `app.py` 中的导入：
  - `from agent.agent import PMAgent` ✅ 保持不变（agent目录会移动到根目录）
  - `from agent.data_processor import DataProcessor` ✅ 保持不变
  - `from agent.pdf_generator import PDFGenerator` ✅ 保持不变
  - `from agent.models import ...` ✅ 保持不变

- `agent/agent.py` 中的导入：
  - `from .models import ...` ✅ 保持不变（相对导入）
  - `from .data_extractor import DataExtractor` ✅ 保持不变
  - `from .utils_module import ...` ✅ 保持不变

- `agent/pdf_generator.py` 中的导入：
  - `from .models import ...` ✅ 保持不变（相对导入）

- `agent/data_processor.py` 中的导入：
  - `from .models import ...` ✅ 保持不变（相对导入）

### 不需要修改的导入路径
✅ **所有导入路径都使用相对路径或 `agent.xxx` 格式，移动到根目录后不需要修改！**

## 🗑️ 第四步：清理空目录

- 删除 `2.0/` 目录（移动完成后应该为空）

## 📊 操作统计

### 归档文件数量
- **核心代码文件**：7个
- **启动配置文件**：3个
- **工具脚本**：5个
- **示例文件**：3个
- **技术文档**：约25个
- **其他文件**：5个
- **总计**：约48个文件/目录

### 移动到根目录的文件
- **目录**：2个（agent/, frontend/）
- **Python文件**：2个（main.py, app.py）
- **配置文件**：5个（requirements.txt, .env.example, README.md, LICENSE, .gitignore, sample_input.json）
- **总计**：约9个文件/目录（但包含大量子文件）

## ⚠️ 注意事项

1. **文件覆盖**：以下文件会被2.0版本覆盖：
   - `app.py`
   - `requirements.txt`
   - `README.md`
   - `LICENSE`
   - `sample_input.json`
   - `.env.example`（如果存在）

2. **.gitignore合并**：1.0和2.0的.gitignore内容相同，直接使用2.0版本的.gitignore覆盖即可

3. **导入路径**：所有导入路径使用相对路径或 `agent.xxx` 格式，移动后不需要修改

4. **Git操作**：本次操作只移动文件，不涉及Git提交（操作完成后需要手动提交）

## ✅ 操作后验证

操作完成后需要验证：
1. ✅ 根目录可以运行 `python3 main.py` 启动2.0版本
2. ✅ `archive_v1/` 目录包含所有1.0版本文件
3. ✅ `2.0/` 目录已删除
4. ✅ 所有导入路径正常工作
5. ✅ 前端代码在 `frontend/` 目录可以正常运行

## 📝 操作命令预览

```bash
# 1. 创建archive_v1目录
mkdir -p archive_v1

# 2. 移动1.0版本文件（示例，实际需要移动所有列出的文件）
mv agent.py archive_v1/
mv app.py archive_v1/
# ... 其他文件

# 3. 移动2.0版本文件到根目录
mv 2.0/agent ./
mv 2.0/frontend ./
mv 2.0/main.py ./
mv 2.0/app.py ./
# ... 其他文件

# 4. 删除空的2.0目录
rmdir 2.0/
```

---

**请确认以上清单是否正确，确认后我将执行重构操作。**
