"""
DeepSeek PM Agent - FastAPI 后端服务器
提供RESTful API接口供前端调用
"""

import os
import asyncio
import tempfile
from pathlib import Path
from typing import Optional, List
from fastapi import FastAPI, File, UploadFile, HTTPException, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel

# 加载.env文件
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    # 如果没有python-dotenv，手动读取.env文件
    env_file = Path(__file__).parent / '.env'
    if env_file.exists():
        with open(env_file, 'r') as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith('#') and '=' in line:
                    key, value = line.split('=', 1)
                    os.environ[key.strip()] = value.strip()

from agent.agent import PMAgent
from agent.data_processor import DataProcessor
from agent.pdf_generator import PDFGenerator
from agent.models import InputData, ProductInfo, FeedbackItem, FinalOutput


# 创建FastAPI应用
app = FastAPI(
    title="DeepSeek PM Agent API",
    description="智能产品经理Agent后端API",
    version="1.0.0"
)

# 配置CORS - 允许前端跨域访问
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 生产环境应设置为具体的前端域名
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# PDF生成器实例
pdf_generator = PDFGenerator()


# ==================== 请求/响应模型 ====================

class ProcessRequest(BaseModel):
    """处理请求模型"""
    product_name: str
    product_description: str
    product_mode: str = "ToC"  # ToC 或 ToB
    feedback_data: List[dict]  # FeedbackItem的字典列表
    api_key: Optional[str] = None
    base_url: Optional[str] = None
    model: Optional[str] = None
    priority_model: Optional[str] = "ICE"  # 优先级评估模型：ICE 或 RICE，默认值为ICE
    system_context: Optional[dict] = None  # 全局参数校准配置


class SystemContextConfig(BaseModel):
    """全局参数校准配置"""
    userScale: Optional[str] = None  # 目标用户规模
    devResources: Optional[str] = None  # 开发资源情况
    strategicFocus: Optional[str] = None  # 当前战略重点


class HealthResponse(BaseModel):
    """健康检查响应"""
    status: str
    message: str


# ==================== API端点 ====================

@app.get("/")
async def root():
    """根路径"""
    return {
        "message": "DeepSeek PM Agent API",
        "version": "1.0.0",
        "endpoints": {
            "/health": "健康检查",
            "/api/process": "处理反馈数据并生成PRD",
            "/api/upload": "上传文件并处理",
            "/api/generate-pdf": "生成PDF报告",
            "/docs": "API文档"
        }
    }


@app.get("/health", response_model=HealthResponse)
async def health_check():
    """健康检查端点"""
    return HealthResponse(
        status="healthy",
        message="API服务运行正常"
    )


@app.post("/api/process")
async def process_feedback(request: ProcessRequest):
    """
    处理用户反馈并生成PRD
    
    请求体：
    - product_name: 产品名称
    - product_description: 产品描述
    - product_mode: 产品模式 (ToC/ToB)
    - feedback_data: 反馈数据列表
    - api_key: DeepSeek API密钥（可选，也可通过环境变量设置）
    - base_url: API基础URL（可选）
    - model: 模型名称（可选）
    """
    try:
        # 获取API密钥（优先使用请求中的，其次环境变量）
        api_key = request.api_key or os.getenv("DEEPSEEK_API_KEY")
        if not api_key:
            raise HTTPException(
                status_code=400,
                detail="API密钥未提供，请在请求中提供api_key或设置环境变量DEEPSEEK_API_KEY"
            )
        
        # 初始化Agent
        agent = PMAgent(
            api_key=api_key,
            base_url=request.base_url or os.getenv("DEEPSEEK_API_BASE_URL", "https://api.deepseek.com/v1"),
            model=request.model or os.getenv("DEEPSEEK_MODEL", "deepseek-chat")
        )
        
        # 构建输入数据
        product_info = ProductInfo(
            name=request.product_name,
            description=request.product_description,
            mode=request.product_mode
        )
        
        # 转换反馈数据
        feedback_items = [
            FeedbackItem(**item) if isinstance(item, dict) else item
            for item in request.feedback_data
        ]
        
        input_data = InputData(
            product_info=product_info,
            feedback_data=feedback_items
        )
        
        # 处理数据（传入优先级评估模型，默认ICE）
        priority_model = request.priority_model or "ICE"
        
        # 解析system_context（全局参数校准配置）
        system_context = None
        if request.system_context:
            try:
                system_context = SystemContextConfig(**request.system_context) if isinstance(request.system_context, dict) else request.system_context
            except Exception as e:
                print(f"⚠️ 解析system_context失败: {e}")
        
        try:
            # 重要：将耗时的 Agent 处理放到线程中执行
            # - 避免阻塞 FastAPI 事件循环
            # - 兼容 agent 内部使用 asyncio.run() 的并发评分逻辑（否则会触发 "asyncio.run() cannot be called from a running event loop"）
            result = await asyncio.to_thread(
                agent.process,
                input_data,
                priority_model=priority_model,
                system_context=system_context
            )
        except Exception as process_error:
            # 捕获处理过程中的错误，保留agent对象以便获取思考过程
            error_msg = str(process_error)
            # 检查是否是JSON解析错误
            if "JSON解析失败" in error_msg or "解析失败" in error_msg or "json.loads" in error_msg.lower() or "期望" in error_msg or "无法从文本中提取JSON" in error_msg:
                detail_msg = "数据解析异常：LLM输出格式不符合预期。"
                if "期望" in error_msg:
                    detail_msg += "\n" + error_msg.split("\n")[0]
                # 获取思考过程
                thinking_steps = getattr(agent, 'thinking_steps', [])
                if thinking_steps:
                    detail_msg += "\n\n思考过程（可能包含详细错误信息）："
                    for step in thinking_steps[-10:]:  # 显示最后10步
                        detail_msg += f"\n- {step}"
                detail_msg += "\n\n可能的原因："
                detail_msg += "\n1. LLM输出格式不符合JSON规范（如缺少引号、尾随逗号等）"
                detail_msg += "\n2. 缺少必需字段（如pain_point、root_cause等）"
                detail_msg += "\n3. 数据类型不匹配（如评分字段应为数字）"
                detail_msg += "\n\n建议："
                detail_msg += "\n- 检查输入数据格式，确保反馈内容清晰完整"
                detail_msg += "\n- 尝试减少反馈数据量或简化产品描述"
                detail_msg += "\n- 查看思考过程中的详细错误信息（已包含在上方）"
                detail_msg += "\n- 检查后端控制台日志，查看完整的LLM响应内容"
                raise HTTPException(
                    status_code=422,
                    detail=detail_msg
                )
            # 其他错误继续抛出
            raise
        
        # 返回结果
        # 转换 result 为字典（兼容 Pydantic v1 和 v2）
        try:
            if hasattr(result, 'model_dump'):
                result_dict = result.model_dump()
            else:
                result_dict = result.dict()
        except Exception as e:
            # 如果转换失败，使用 JSON 序列化
            import json
            result_dict = json.loads(result.json())
        
        return {
            "success": True,
            "data": result_dict,
            "message": "处理成功"
        }
        
    except HTTPException:
        # 重新抛出HTTP异常
        raise
    except Exception as e:
        error_msg = str(e)
        # 检查是否是API密钥错误
        if "Authentication Fails" in error_msg or "invalid" in error_msg.lower() or "401" in error_msg or "authentication_error" in error_msg:
            raise HTTPException(
                status_code=401,
                detail="API密钥无效或未提供。请检查DEEPSEEK_API_KEY环境变量或请求中的api_key参数。错误详情: " + error_msg
            )
        # 检查是否是JSON解析错误
        if "JSON解析失败" in error_msg or "解析失败" in error_msg or "json.loads" in error_msg.lower() or "期望" in error_msg or "无法从文本中提取JSON" in error_msg:
            detail_msg = "数据解析异常：LLM输出格式不符合预期。"
            if "期望" in error_msg:
                detail_msg += "\n" + error_msg.split("\n")[0]
            # 尝试从agent中获取思考过程（如果可用）
            thinking_steps = getattr(agent, 'thinking_steps', []) if 'agent' in locals() else []
            if thinking_steps:
                detail_msg += "\n\n思考过程（可能包含详细错误信息）："
                for step in thinking_steps[-5:]:  # 只显示最后5步
                    detail_msg += f"\n- {step}"
            detail_msg += "\n\n可能的原因："
            detail_msg += "\n1. LLM输出格式不符合JSON规范（如缺少引号、尾随逗号等）"
            detail_msg += "\n2. 缺少必需字段（如pain_point、root_cause等）"
            detail_msg += "\n3. 数据类型不匹配（如评分字段应为数字）"
            detail_msg += "\n\n建议："
            detail_msg += "\n- 检查输入数据格式，确保反馈内容清晰完整"
            detail_msg += "\n- 尝试减少反馈数据量或简化产品描述"
            detail_msg += "\n- 查看思考过程中的详细错误信息（已包含在上方）"
            detail_msg += "\n- 检查后端控制台日志，查看完整的LLM响应内容"
            raise HTTPException(
                status_code=422,
                detail=detail_msg
            )
        
        raise HTTPException(
            status_code=500,
            detail=f"处理失败: {error_msg}\n\n提示：请查看后端日志获取详细错误信息"
        )


@app.post("/api/upload")
async def upload_and_process(
    file: UploadFile = File(...),
    product_name: str = Form(...),
    product_description: str = Form(...),
    product_mode: str = Form("ToC"),
    api_key: Optional[str] = Form(None),
    base_url: Optional[str] = Form(None),
    model: Optional[str] = Form(None),
    priority_model: str = Form("ICE"),  # 默认值为ICE
    system_context: Optional[str] = Form(None)  # 全局参数校准配置（JSON字符串）
):
    """
    上传文件（JSON/Excel/Word/PDF）并处理
    
    支持的文件格式：
    - JSON (.json)
    - Excel (.xlsx, .xls)
    - Word (.docx, .doc)
    - PDF (.pdf)
    """
    try:
        # 获取API密钥
        api_key = api_key or os.getenv("DEEPSEEK_API_KEY")
        if not api_key:
            raise HTTPException(
                status_code=401,
                detail="API密钥未提供。请在请求中提供api_key参数，或设置环境变量DEEPSEEK_API_KEY，或在前端.env文件中设置VITE_DEEPSEEK_API_KEY"
            )
        
        # 保存上传的文件到临时目录
        with tempfile.NamedTemporaryFile(delete=False, suffix=Path(file.filename).suffix) as tmp_file:
            content = await file.read()
            tmp_file.write(content)
            tmp_file_path = tmp_file.name
        
        try:
            # 加载数据
            input_data = DataProcessor.auto_load(tmp_file_path)
            
            # 更新产品信息
            input_data.product_info.name = product_name
            input_data.product_info.description = product_description
            input_data.product_info.mode = product_mode
            
            # 初始化Agent
            agent = PMAgent(
                api_key=api_key,
                base_url=base_url or os.getenv("DEEPSEEK_API_BASE_URL", "https://api.deepseek.com/v1"),
                model=model or os.getenv("DEEPSEEK_MODEL", "deepseek-chat")
            )
            
            # 处理数据（传入文件路径以提取业务数据，传入优先级评估模型，默认ICE）
            priority_model = priority_model or "ICE"
            
            # 解析system_context（全局参数校准配置）
            system_context_obj = None
            if system_context:
                try:
                    import json
                    system_context_dict = json.loads(system_context)
                    system_context_obj = SystemContextConfig(**system_context_dict)
                except Exception as e:
                    print(f"⚠️ 解析system_context失败: {e}")
            
            try:
                # 同上：放到线程中执行，避免事件循环冲突
                result = await asyncio.to_thread(
                    agent.process,
                    input_data,
                    file_path=tmp_file_path,
                    priority_model=priority_model,
                    system_context=system_context_obj
                )
            except Exception as process_error:
                # 捕获处理过程中的错误，保留agent对象以便获取思考过程
                error_msg = str(process_error)
                # 检查是否是JSON解析错误
                if "JSON解析失败" in error_msg or "解析失败" in error_msg or "json.loads" in error_msg.lower() or "期望" in error_msg or "无法从文本中提取JSON" in error_msg:
                    detail_msg = "数据解析异常：LLM输出格式不符合预期。"
                    if "期望" in error_msg:
                        detail_msg += "\n" + error_msg.split("\n")[0]
                    # 获取思考过程
                    thinking_steps = getattr(agent, 'thinking_steps', [])
                    if thinking_steps:
                        detail_msg += "\n\n思考过程（可能包含详细错误信息）："
                        for step in thinking_steps[-10:]:  # 显示最后10步
                            detail_msg += f"\n- {step}"
                    detail_msg += "\n\n可能的原因："
                    detail_msg += "\n1. LLM输出格式不符合JSON规范（如缺少引号、尾随逗号等）"
                    detail_msg += "\n2. 缺少必需字段（如pain_point、root_cause等）"
                    detail_msg += "\n3. 数据类型不匹配（如评分字段应为数字）"
                    detail_msg += "\n\n建议："
                    detail_msg += "\n- 检查输入数据格式，确保反馈内容清晰完整"
                    detail_msg += "\n- 尝试减少反馈数据量或简化产品描述"
                    detail_msg += "\n- 查看思考过程中的详细错误信息（已包含在上方）"
                    detail_msg += "\n- 检查后端控制台日志，查看完整的LLM响应内容"
                    raise HTTPException(
                        status_code=422,
                        detail=detail_msg
                    )
                # 其他错误继续抛出
                raise
            
            # 转换 result 为字典（兼容 Pydantic v1 和 v2）
            try:
                if hasattr(result, 'model_dump'):
                    result_dict = result.model_dump()
                else:
                    result_dict = result.dict()
            except Exception as e:
                # 如果转换失败，使用 JSON 序列化
                import json
                result_dict = json.loads(result.json())
            
            return {
                "success": True,
                "data": result_dict,
                "message": "文件处理成功"
            }
            
        finally:
            # 清理临时文件
            if os.path.exists(tmp_file_path):
                os.unlink(tmp_file_path)
                
    except HTTPException:
        # 重新抛出HTTP异常
        raise
    except Exception as e:
        import traceback
        error_msg = str(e)
        error_traceback = traceback.format_exc()
        
        # 打印详细错误信息到控制台（用于调试）
        print(f"\n❌ 文件处理错误详情:")
        print(f"错误类型: {type(e).__name__}")
        print(f"错误信息: {error_msg}")
        print(f"错误堆栈:\n{error_traceback}\n")
        
        # 检查是否是API密钥错误
        if "Authentication Fails" in error_msg or "invalid" in error_msg.lower() or "401" in error_msg:
            raise HTTPException(
                status_code=401,
                detail="API密钥无效或未提供。请检查DEEPSEEK_API_KEY环境变量或请求中的api_key参数。"
            )
        
        # 检查是否是JSON解析错误
        if "JSON解析失败" in error_msg or "解析失败" in error_msg or "json.loads" in error_msg.lower():
            # 提取详细的错误信息
            detail_msg = "数据解析异常：LLM输出格式不符合预期。"
            if "期望" in error_msg:
                detail_msg += "\n" + error_msg.split("\n")[0]  # 提取主要错误信息
            detail_msg += "\n\n可能的原因："
            detail_msg += "\n1. LLM输出格式不符合JSON规范（如缺少引号、尾随逗号等）"
            detail_msg += "\n2. 缺少必需字段（如pain_point、root_cause等）"
            detail_msg += "\n3. 数据类型不匹配（如评分字段应为数字）"
            detail_msg += "\n\n建议："
            detail_msg += "\n- 检查输入数据格式，确保反馈内容清晰完整"
            detail_msg += "\n- 尝试减少反馈数据量或简化产品描述"
            detail_msg += "\n- 查看思考过程中的详细错误信息"
            raise HTTPException(
                status_code=422,  # 422 Unprocessable Entity - 更适合数据格式错误
                detail=detail_msg
            )
        
        # 其他错误
        raise HTTPException(
            status_code=500,
            detail=f"文件处理失败: {error_msg}\n\n提示：请查看后端日志获取详细错误信息"
        )


@app.post("/api/generate-pdf")
async def generate_pdf(data: dict, feedback_count: Optional[int] = None):
    """
    根据处理结果生成PDF报告
    
    请求体应包含FinalOutput的字典格式数据
    可选参数feedback_count用于指定反馈数量
    """
    try:
        # 数据清理和验证：确保RICE评分符合模型要求
        if "analysis_summary" in data:
            for pp in data["analysis_summary"]:
                # 清理rice_score_structured
                if "rice_score_structured" in pp and pp["rice_score_structured"]:
                    rs = pp["rice_score_structured"]
                    # 确保impact在1-3范围内
                    if "impact" in rs:
                        rs["impact"] = max(1, min(3, int(rs["impact"])))
                    # 确保所有字段都是整数
                    if "reach" in rs:
                        rs["reach"] = int(rs["reach"])
                    if "confidence" in rs:
                        rs["confidence"] = int(rs["confidence"])
                    if "effort" in rs:
                        rs["effort"] = max(1, int(rs["effort"]))
                    # 移除score字段（它是计算属性，不应该在数据中）
                    rs.pop("score", None)
                
                # 清理rice_score（向后兼容）
                if "rice_score" in pp and pp["rice_score"]:
                    rs = pp["rice_score"]
                    # 确保impact在1-3范围内
                    if "impact" in rs:
                        rs["impact"] = max(1, min(3, int(rs["impact"])))
                    # 确保所有字段都是整数
                    if "reach" in rs:
                        rs["reach"] = int(rs["reach"])
                    if "confidence" in rs:
                        rs["confidence"] = int(rs["confidence"])
                    if "effort" in rs:
                        rs["effort"] = max(1, int(rs["effort"]))
                    # 移除score字段
                    rs.pop("score", None)
        
        # 数据清理和验证：确保功能需求符合模型要求
        if "generated_prd" in data and "functional_requirements" in data["generated_prd"]:
            for req in data["generated_prd"]["functional_requirements"]:
                # 确保type字段存在，默认为"功能性"
                if "type" not in req or req.get("type") not in ["功能性", "非功能性"]:
                    req["type"] = "功能性"
                
                # 确保acceptance_criteria是列表
                if "acceptance_criteria" in req:
                    if isinstance(req["acceptance_criteria"], str):
                        req["acceptance_criteria"] = [req["acceptance_criteria"]]
                    elif not isinstance(req["acceptance_criteria"], list):
                        req["acceptance_criteria"] = []
                else:
                    req["acceptance_criteria"] = []
                
                # 确保dependencies是列表
                if "dependencies" not in req or not isinstance(req.get("dependencies"), list):
                    req["dependencies"] = []
                
                # 确保id格式正确（FR-XX格式）
                if "id" in req and not req["id"].startswith("FR-"):
                    if req["id"].startswith("REQ-"):
                        req["id"] = req["id"].replace("REQ-", "FR-")
                    elif req["id"].isdigit():
                        req["id"] = f"FR-{req['id'].zfill(2)}"
        
        # 转换为FinalOutput对象
        result = FinalOutput(**data)
        
        # 获取反馈数量（优先使用参数，其次从数据中提取）
        if feedback_count is None:
            feedback_count = len(data.get("feedback_data", [])) if "feedback_data" in data else 1
        
        # 生成PDF
        pdf_path = pdf_generator.save_to_file(
            result,
            filename=f"prd_report_{result.generated_prd.title[:20]}.pdf",
            feedback_count=feedback_count
        )
        
        # 返回PDF文件
        return FileResponse(
            pdf_path,
            media_type="application/pdf",
            filename=Path(pdf_path).name
        )
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"PDF生成失败: {str(e)}"
        )


@app.post("/api/process-and-pdf")
async def process_and_generate_pdf(request: ProcessRequest):
    """
    一站式处理：处理反馈数据并直接返回PDF
    
    这个端点结合了process和generate-pdf的功能
    """
    try:
        # 先处理数据
        process_result = await process_feedback(request)
        
        if not process_result.get("success"):
            raise HTTPException(
                status_code=500,
                detail="数据处理失败"
            )
        
        # 生成PDF
        result_data = process_result["data"]
        result = FinalOutput(**result_data)
        
        feedback_count = len(request.feedback_data)
        pdf_path = pdf_generator.save_to_file(
            result,
            filename=f"prd_report_{result.generated_prd.title[:20]}.pdf",
            feedback_count=feedback_count
        )
        
        # 返回PDF文件
        return FileResponse(
            pdf_path,
            media_type="application/pdf",
            filename=Path(pdf_path).name
        )
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"处理失败: {str(e)}"
        )


# ==================== 启动配置 ====================

if __name__ == "__main__":
    import uvicorn
    
    # 从环境变量读取配置
    host = os.getenv("API_HOST", "0.0.0.0")
    port = int(os.getenv("API_PORT", "8000"))
    
    print(f"🚀 启动API服务器...")
    print(f"📡 访问地址: http://{host}:{port}")
    print(f"📚 API文档: http://{host}:{port}/docs")
    
    uvicorn.run(
        "app:app",
        host=host,
        port=port,
        reload=True  # 开发模式，自动重载
    )

