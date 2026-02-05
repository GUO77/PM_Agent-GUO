"""
DeepSeek PM Agent - 核心Agent逻辑
实现ToB/ToC模式切换、痛点分析、PRD生成的完整流程
"""

import json
import asyncio
from typing import List, Dict, Any, Optional
from langchain_openai import ChatOpenAI

# 兼容不同版本的 LangChain：
# - 新版本（>=0.3）：使用 `langchain_core.prompts`
# - 旧版本（<0.3）：仍然提供 `langchain.prompts`
try:
    from langchain_core.prompts import ChatPromptTemplate  # Railway 等新环境
except ModuleNotFoundError:  # 本地老版本兼容
    from langchain.prompts import ChatPromptTemplate

from langchain.output_parsers import PydanticOutputParser
from .models import (
    FeedbackItem, PainPointAnalysis, PRDDocument, 
    FunctionalRequirement, FinalOutput, InputData
)
from .data_extractor import DataExtractor
from .utils_module import safe_json_parse, validate_pain_point_item, extract_json_from_text
# 验收标准验证工具已移除（回滚：避免超时，依赖强 Prompt 生成）
# import sys
# from pathlib import Path
# utils_path = Path(__file__).parent / "utils"
# if str(utils_path) not in sys.path:
#     sys.path.insert(0, str(utils_path))
# from acceptance_validator import validate_functional_requirement


def get_system_prompt(product_mode: str, system_context: Optional[Any] = None) -> str:
    """
    根据产品模式和全局参数校准配置返回不同的System Prompt
    
    Args:
        product_mode: 'ToC' 或 'ToB'
        system_context: 全局参数校准配置（可以是dict或Pydantic模型对象，包含userScale、devResources、strategicFocus）
    
    Returns:
        对应模式的系统提示词（已注入全局参数校准信息）
    """
    prompts = {
        "ToC": """你现在是一位资深的C端产品专家。

在分析用户痛点时，你需要重点关注：
1. 用户情绪与心理预期：用户在使用产品时的情感状态和期待
2. 社交需求：分享、炫耀、归属感等社交驱动力
3. 操作流畅度：交互是否顺滑、是否符合用户直觉
4. 多巴胺与爽点：能否给用户带来即时满足感
5. DAU/留存：功能对日活和留存的影响

你的分析应该：
- 深入用户心理，理解情绪背后的真实诉求
- 关注用户旅程中的峰值体验和痛点时刻
- 优先考虑能带来"Wow"时刻的功能
- 用通俗易懂的语言描述场景，让开发团队感同身受""",

        "ToB": """你现在是一位资深的B端/SaaS产品专家。

在分析企业客户痛点时，你需要重点关注：
1. 业务流程效率：是否能提升工作流效率、减少人工操作
2. 数据准确性：数据的可靠性、一致性、可追溯性
3. 权限管理：角色权限、审批流程、数据安全
4. 降本增效：ROI、成本节约、人力优化
5. 系统稳定性：可用性、容错性、扩展性

你的分析应该：
- 从企业价值角度思考，量化业务影响
- 理解复杂的多角色协作场景
- 关注合规性、审计需求
- 用专业术语描述业务场景，体现对行业的深刻理解"""
    }
    
    base_prompt = prompts.get(product_mode, prompts["ToC"])
    
    # 🔴 全局参数校准注入：将用户选择的项目背景参数注入到System Prompt中
    # 这些参数会影响ICE/RICE评分的基准判断，确保评分更符合项目实际情况
    if system_context:
        context_parts = []
        
        # 辅助函数：安全获取值（兼容dict和Pydantic模型）
        def get_value(key: str, default=None):
            if isinstance(system_context, dict):
                return system_context.get(key, default)
            else:
                # Pydantic模型对象，使用getattr
                return getattr(system_context, key, default)
        
        # 目标用户规模：校准RICE模型中的Reach基数
        user_scale = get_value("userScale")
        if user_scale:
            user_scale_map = {
                "<1k": "种子期（用户数<1k）",
                "1k-10k": "初期（用户数1k-10k）",
                "10k-100k": "成长期（用户数10k-100k）",
                "100k+": "成熟期（用户数100k+）"
            }
            scale_desc = user_scale_map.get(user_scale, user_scale)
            context_parts.append(f"- 目标用户规模：{scale_desc}（在RICE模型评估时，请根据此规模校准Reach的基数判断）")
        
        # 开发资源情况：校准ICE/RICE模型中的Ease/Effort评估标准
        dev_resources = get_value("devResources")
        if dev_resources:
            dev_resources_map = {
                "个人/兼职": "个人开发者或兼职开发（资源非常有限）",
                "小团队": "小团队（2-5人，资源有限）",
                "小团队 (2-5人)": "小团队（2-5人，资源有限）",
                "完备团队": "完备团队（资源充足）"
            }
            resources_desc = dev_resources_map.get(dev_resources, dev_resources)
            context_parts.append(f"- 开发资源情况：{resources_desc}（在ICE/RICE模型评估时，请根据此资源情况校准Ease/Effort的判断标准。资源有限时，复杂功能应给予较低的Ease评分或较高的Effort评分）")
        
        # 当前战略重点：微调Impact的权重判断
        strategic_focus = get_value("strategicFocus")
        if strategic_focus:
            focus_map = {
                "快速验证(MVP)": "快速验证(MVP)（优先快速迭代和验证假设）",
                "快速验证": "快速验证(MVP)（优先快速迭代和验证假设）",
                "用户增长": "用户增长（优先能带来用户增长的功能）",
                "系统稳定": "系统稳定（优先提升系统稳定性和可靠性）",
                "商业变现": "商业变现（优先能带来收入的功能）"
            }
            focus_desc = focus_map.get(strategic_focus, strategic_focus)
            context_parts.append(f"- 当前战略重点：{focus_desc}（在评估Impact时，请根据此战略重点微调权重判断。例如，如果战略重点是用户增长，则能带来用户增长的功能应给予更高的Impact评分）")
        
        if context_parts:
            context_section = "\n\n【项目背景配置（用于校准评分基准）】\n" + "\n".join(context_parts) + "\n\n请根据以上项目背景配置，在ICE/RICE评分时进行相应的基准校准，确保评分更符合项目实际情况。"
            base_prompt += context_section
    
    return base_prompt


class PMAgent:
    """产品经理Agent核心类"""
    
    def __init__(
        self, 
        api_key: str,
        base_url: str = "https://api.deepseek.com/v1",
        model: str = "deepseek-chat",
        temperature: float = 0.7
    ):
        """
        初始化Agent
        
        Args:
            api_key: DeepSeek API密钥
            base_url: API基础URL
            model: 模型名称
            temperature: 生成温度
        """
        self.llm = ChatOpenAI(
            api_key=api_key,
            base_url=base_url,
            model=model,
            temperature=temperature,
            timeout=300,  # 增加到300秒（5分钟），避免复杂任务超时
            max_retries=2,  # 减少到2次重试，避免重试导致总时间过长
            max_tokens=8000  # 设置最大token数，确保完整响应（避免截断）
        )
        self.thinking_process = []
    
    def _add_thinking_step(self, step: str):
        """记录思考步骤"""
        self.thinking_process.append(step)
    
    def _calculate_ice(
        self,
        requirement_text: str,
        impact: Optional[int] = None,
        confidence: Optional[int] = None,
        ease: Optional[int] = None
    ) -> Dict[str, Any]:
        """
        计算ICE评分
        
        Args:
            requirement_text: 需求描述文本
            impact: 影响力 (1-10)，如果为None则通过LLM推断
            confidence: 信心指数 (1-10)，如果为None则通过LLM推断
            ease: 容易程度 (1-10)，如果为None则通过LLM推断
        
        Returns:
            包含评分、计算过程和参数的字典
        """
        # 如果参数未提供，使用LLM智能推断
        if impact is None or confidence is None or ease is None:
            inference_prompt = ChatPromptTemplate.from_messages([
                ("system", "你是一位资深产品经理，擅长评估需求的优先级。"),
                ("human", """请基于以下需求描述，评估ICE模型的三个参数（1-10分制）：

需求描述：{requirement}

请以JSON格式输出：
{{
  "impact": <影响力评分，1=极低，10=极大>,
  "confidence": <信心指数，1=猜测，10=确凿数据>,
  "ease": <容易程度，1=极难，10=极易>,
  "reasoning": "<评估理由>"
}}""")
            ])
            
            chain = inference_prompt | self.llm
            response = chain.invoke({"requirement": requirement_text})
            
            try:
                content = response.content
                if "```json" in content:
                    content = content.split("```json")[1].split("```")[0].strip()
                elif "```" in content:
                    content = content.split("```")[1].split("```")[0].strip()
                
                inferred = json.loads(content)
                impact = impact or inferred.get("impact", 5)
                confidence = confidence or inferred.get("confidence", 5)
                ease = ease or inferred.get("ease", 5)
                reasoning = inferred.get("reasoning", "")
            except Exception as e:
                # 如果推断失败，使用默认值
                impact = impact or 5
                confidence = confidence or 5
                ease = ease or 5
                reasoning = f"推断失败，使用默认值: {str(e)}"
        else:
            reasoning = "使用用户提供的参数"
        
        # 确保值在1-10范围内
        impact = max(1, min(10, int(impact)))
        confidence = max(1, min(10, int(confidence)))
        ease = max(1, min(10, int(ease)))
        
        # 计算ICE分数
        score = impact * confidence * ease
        
        return {
            "model": "ICE",
            "score": score,
            "parameters": {
                "impact": impact,
                "confidence": confidence,
                "ease": ease
            },
            "calculation": f"{impact} × {confidence} × {ease} = {score}",
            "reasoning": reasoning,
            "recommendation": self._get_ice_recommendation(score)
        }
    
    def _calculate_rice(
        self,
        requirement_text: str,
        reach: Optional[float] = None,
        impact: Optional[float] = None,
        confidence: Optional[float] = None,
        effort: Optional[float] = None
    ) -> Dict[str, Any]:
        """
        计算RICE评分
        
        Args:
            requirement_text: 需求描述文本
            reach: 覆盖面（具体数值，如5000 users/month），如果为None则通过LLM推断
            impact: 影响程度 (3, 2, 1, 0.5, 0.25)，如果为None则通过LLM推断
            confidence: 信心指数 (0-100%)，如果为None则通过LLM推断
            effort: 工作量（人月），如果为None则通过LLM推断
        
        Returns:
            包含评分、计算过程和参数的字典
        """
        # 如果参数未提供，使用LLM智能推断
        if reach is None or impact is None or confidence is None or effort is None:
            inference_prompt = ChatPromptTemplate.from_messages([
                ("system", "你是一位资深产品经理，擅长评估需求的优先级。"),
                ("human", """请基于以下需求描述，评估RICE模型的四个参数：

需求描述：{requirement}

请以JSON格式输出：
{{
  "reach": <覆盖面，具体数值，如5000（表示5000 users/month）>,
  "impact": <影响程度，从以下选择：3（极大影响）、2（高影响）、1（中等影响）、0.5（低影响）、0.25（极小影响）>,
  "confidence": <信心指数，0-100的百分比，如80（表示80%）>,
  "effort": <工作量，人月数，如2（表示2 person-months）>,
  "reasoning": "<评估理由>"
}}""")
            ])
            
            chain = inference_prompt | self.llm
            response = chain.invoke({"requirement": requirement_text})
            
            try:
                content = response.content
                if "```json" in content:
                    content = content.split("```json")[1].split("```")[0].strip()
                elif "```" in content:
                    content = content.split("```")[1].split("```")[0].strip()
                
                inferred = json.loads(content)
                reach = reach if reach is not None else inferred.get("reach", 1000)
                impact = impact if impact is not None else inferred.get("impact", 1)
                confidence = confidence if confidence is not None else inferred.get("confidence", 50)
                effort = effort if effort is not None else inferred.get("effort", 1)
                reasoning = inferred.get("reasoning", "")
            except Exception as e:
                # 如果推断失败，使用默认值
                reach = reach if reach is not None else 1000
                impact = impact if impact is not None else 1
                confidence = confidence if confidence is not None else 50
                effort = effort if effort is not None else 1
                reasoning = f"推断失败，使用默认值: {str(e)}"
        else:
            reasoning = "使用用户提供的参数"
        
        # 确保值在合理范围内
        reach = max(0, float(reach))
        impact = max(0.25, min(3, float(impact)))
        confidence = max(0, min(100, float(confidence)))
        effort = max(0.1, float(effort))
        
        # 计算RICE分数
        # RICE公式: (Reach × Impact × Confidence) / Effort
        # 注意：Confidence在RICE中是百分比(0-100)，需要转换为0-1
        confidence_normalized = confidence / 100.0 if confidence > 1 else confidence
        score = (reach * impact * confidence_normalized) / effort if effort > 0 else 0
        
        return {
            "model": "RICE",
            "score": score,
            "parameters": {
                "reach": reach,
                "impact": impact,
                "confidence": confidence,
                "effort": effort
            },
            "calculation": f"({reach} × {impact} × {confidence}) / ({effort} × 100) = {score:.2f}",
            "reasoning": reasoning,
            "recommendation": self._get_rice_recommendation(score)
        }
    
    def _get_ice_recommendation(self, score: int) -> str:
        """根据ICE分数给出建议"""
        if score >= 700:
            return "高分需求，建议优先排期"
        elif score >= 400:
            return "中等优先级，建议纳入迭代计划"
        elif score >= 200:
            return "低优先级，可考虑延后处理"
        else:
            return "极低优先级，建议暂缓或取消"
    
    def _get_rice_recommendation(self, score: float) -> str:
        """根据RICE分数给出建议"""
        if score >= 50:
            return "高分需求，建议优先排期"
        elif score >= 20:
            return "中等优先级，建议纳入迭代计划"
        elif score >= 10:
            return "低优先级，可考虑延后处理"
        else:
            return "极低优先级，建议暂缓或取消"
    
    async def _calculate_ice_async(
        self,
        requirement_text: str,
        semaphore: asyncio.Semaphore,
        impact: Optional[int] = None,
        confidence: Optional[int] = None,
        ease: Optional[int] = None
    ) -> Dict[str, Any]:
        """
        异步计算ICE评分（用于并发执行）
        
        Args:
            requirement_text: 需求描述文本
            semaphore: 并发控制信号量
            impact: 影响力 (1-10)，如果为None则通过LLM推断
            confidence: 信心指数 (1-10)，如果为None则通过LLM推断
            ease: 容易程度 (1-10)，如果为None则通过LLM推断
        
        Returns:
            包含评分、计算过程和参数的字典
        """
        async with semaphore:  # 限制并发数
            # 如果参数未提供，使用LLM智能推断
            if impact is None or confidence is None or ease is None:
                inference_prompt = ChatPromptTemplate.from_messages([
                    ("system", "你是一位资深产品经理，擅长评估需求的优先级。"),
                    ("human", """请基于以下需求描述，评估ICE模型的三个参数（1-10分制）：

需求描述：{requirement}

请以JSON格式输出：
{{
  "impact": <影响力评分，1=极低，10=极大>,
  "confidence": <信心指数，1=猜测，10=确凿数据>,
  "ease": <容易程度，1=极难，10=极易>,
  "reasoning": "<评估理由>"
}}""")
                ])
                
                # 使用同步LLM的异步方法（ChatOpenAI支持ainvoke）
                chain = inference_prompt | self.llm
                try:
                    response = await chain.ainvoke({"requirement": requirement_text})
                    
                    try:
                        content = response.content
                        if "```json" in content:
                            content = content.split("```json")[1].split("```")[0].strip()
                        elif "```" in content:
                            content = content.split("```")[1].split("```")[0].strip()
                        
                        inferred = json.loads(content)
                        impact = impact or inferred.get("impact", 5)
                        confidence = confidence or inferred.get("confidence", 5)
                        ease = ease or inferred.get("ease", 5)
                        reasoning = inferred.get("reasoning", "")
                    except Exception as e:
                        # 如果推断失败，使用默认值
                        impact = impact or 5
                        confidence = confidence or 5
                        ease = ease or 5
                        reasoning = f"推断失败，使用默认值: {str(e)}"
                except Exception as e:
                    # LLM调用失败，使用默认值
                    impact = impact or 5
                    confidence = confidence or 5
                    ease = ease or 5
                    reasoning = f"LLM调用失败，使用默认值: {str(e)}"
            else:
                reasoning = "使用用户提供的参数"
            
            # 确保值在1-10范围内
            impact = max(1, min(10, int(impact)))
            confidence = max(1, min(10, int(confidence)))
            ease = max(1, min(10, int(ease)))
            
            # 计算ICE分数
            score = impact * confidence * ease
            
            return {
                "model": "ICE",
                "score": score,
                "parameters": {
                    "impact": impact,
                    "confidence": confidence,
                    "ease": ease
                },
                "calculation": f"{impact} × {confidence} × {ease} = {score}",
                "reasoning": reasoning,
                "recommendation": self._get_ice_recommendation(score)
            }
    
    async def _calculate_rice_async(
        self,
        requirement_text: str,
        semaphore: asyncio.Semaphore,
        reach: Optional[float] = None,
        impact: Optional[float] = None,
        confidence: Optional[float] = None,
        effort: Optional[float] = None
    ) -> Dict[str, Any]:
        """
        异步计算RICE评分（用于并发执行）
        
        Args:
            requirement_text: 需求描述文本
            semaphore: 并发控制信号量
            reach: 覆盖面（具体数值，如5000 users/month），如果为None则通过LLM推断
            impact: 影响程度 (3, 2, 1, 0.5, 0.25)，如果为None则通过LLM推断
            confidence: 信心指数 (0-100%)，如果为None则通过LLM推断
            effort: 工作量（人月），如果为None则通过LLM推断
        
        Returns:
            包含评分、计算过程和参数的字典
        """
        async with semaphore:  # 限制并发数
            # 如果参数未提供，使用LLM智能推断
            if reach is None or impact is None or confidence is None or effort is None:
                inference_prompt = ChatPromptTemplate.from_messages([
                    ("system", "你是一位资深产品经理，擅长评估需求的优先级。"),
                    ("human", """请基于以下需求描述，评估RICE模型的四个参数：

需求描述：{requirement}

请以JSON格式输出：
{{
  "reach": <覆盖面，具体数值，如5000（表示5000 users/month）>,
  "impact": <影响程度，从以下选择：3（极大影响）、2（高影响）、1（中等影响）、0.5（低影响）、0.25（极小影响）>,
  "confidence": <信心指数，0-100的百分比，如80（表示80%）>,
  "effort": <工作量，人月数，如2（表示2 person-months）>,
  "reasoning": "<评估理由>"
}}""")
                ])
                
                # 使用同步LLM的异步方法（ChatOpenAI支持ainvoke）
                chain = inference_prompt | self.llm
                try:
                    response = await chain.ainvoke({"requirement": requirement_text})
                    
                    try:
                        content = response.content
                        if "```json" in content:
                            content = content.split("```json")[1].split("```")[0].strip()
                        elif "```" in content:
                            content = content.split("```")[1].split("```")[0].strip()
                        
                        inferred = json.loads(content)
                        reach = reach if reach is not None else inferred.get("reach", 1000)
                        impact = impact if impact is not None else inferred.get("impact", 1)
                        confidence = confidence if confidence is not None else inferred.get("confidence", 50)
                        effort = effort if effort is not None else inferred.get("effort", 1)
                        reasoning = inferred.get("reasoning", "")
                    except Exception as e:
                        # 如果推断失败，使用默认值
                        reach = reach if reach is not None else 1000
                        impact = impact if impact is not None else 1
                        confidence = confidence if confidence is not None else 50
                        effort = effort if effort is not None else 1
                        reasoning = f"推断失败，使用默认值: {str(e)}"
                except Exception as e:
                    # LLM调用失败，使用默认值
                    reach = reach if reach is not None else 1000
                    impact = impact if impact is not None else 1
                    confidence = confidence if confidence is not None else 50
                    effort = effort if effort is not None else 1
                    reasoning = f"LLM调用失败，使用默认值: {str(e)}"
            else:
                reasoning = "使用用户提供的参数"
            
            # 确保值在合理范围内
            reach = max(0, float(reach))
            impact = max(0.25, min(3, float(impact)))
            confidence = max(0, min(100, float(confidence)))
            effort = max(0.1, float(effort))
            
            # 计算RICE分数
            # RICE公式: (Reach × Impact × Confidence) / Effort
            # 注意：Confidence在RICE中是百分比(0-100)，需要转换为0-1
            confidence_normalized = confidence / 100.0 if confidence > 1 else confidence
            score = (reach * impact * confidence_normalized) / effort if effort > 0 else 0
            
            return {
                "model": "RICE",
                "score": score,
                "parameters": {
                    "reach": reach,
                    "impact": impact,
                    "confidence": confidence,
                    "effort": effort
                },
                "calculation": f"({reach} × {impact} × {confidence}) / ({effort} × 100) = {score:.2f}",
                "reasoning": reasoning,
                "recommendation": self._get_rice_recommendation(score)
            }
    
    def clean_and_analyze_feedback(
        self, 
        feedback_data: List[FeedbackItem],
        product_mode: str,
        priority_model: str = "ICE",  # 优先级评估模型：ICE 或 RICE
        system_context: Optional[dict] = None  # 全局参数校准配置
    ) -> List[PainPointAnalysis]:
        """
        清洗数据并分析痛点
        
        Args:
            feedback_data: 反馈数据列表
            product_mode: 产品模式
        
        Returns:
            痛点分析结果列表
        """
        self._add_thinking_step("📊 步骤1：开始数据清洗与痛点挖掘...")
        
        # 构建分析提示（注入全局参数校准配置）
        # 🔴 全局参数校准注入：将用户选择的项目背景参数注入到System Prompt中
        # 这些参数会影响ICE/RICE评分的基准判断，确保评分更符合项目实际情况
        system_prompt = get_system_prompt(product_mode, system_context)
        
        feedback_summary = "\n".join([
            f"- [{item.source}] {item.user_level}: {item.content}"
            for item in feedback_data
        ])
        
        analysis_prompt = ChatPromptTemplate.from_messages([
            ("system", system_prompt),
            ("human", """请分析以下用户反馈，识别核心痛点并进行深度分析。

重要：你必须完全基于用户提供的反馈内容进行分析，不要编造内容，不要分析工具本身。

用户反馈内容：
{feedback_summary}

要求：
1. 应用"5 Whys"法则进行根本原因分析（基于用户反馈中的具体问题）
2. 构建场景描述（必须基于用户反馈，明确标注Who、When、Where、What）：
   - Who：谁（用户角色/身份）
   - When：什么时候（时间/时机）
   - Where：在哪里（地点/场景）
   - What：什么问题（具体问题描述）
   - 格式要求：场景描述中必须明确标注这些要素，例如"（Who：VIP用户小A）（When：运动结束后）（Where：App分享界面）（What：图片生成加载慢）"
3. 优先级与评分评估（严格执行以下逻辑，禁止主观判断）：

步骤1（强制检查）：检查痛点描述是否包含以下关键词
   - 阻断性关键词：["bug", "crash", "崩溃", "无法访问", "支付失败", "数据丢失", "安全漏洞"]
   - 强制关键词：["合规", "法务", "法律", "监管", "CEO指令", "老板要求", "SLA"]
   - 如果命中任何关键词，Priority直接设为"P0"，跳过后续计算

步骤2（模型计算）：根据{priority_model}模型计算详细分数
   - 如果使用ICE模型：
     * 评估Impact（影响力1-10）、Confidence（信心指数1-10）、Ease（容易程度1-10）
     * 计算total_score = Impact × Confidence × Ease（范围1-1000）
     * 输出ice_score字段：{{"impact": 8, "confidence": 9, "ease": 7}}
   - 如果使用RICE模型：
     * 评估Reach（覆盖面，具体数值）、Impact（影响程度：3/2/1/0.5/0.25）、Confidence（信心指数0-100%）、Effort（工作量人月）
     * 计算total_score = (Reach × Impact × Confidence) / Effort
     * 注意：Reach为具体数值，Impact为[3,2,1,0.5,0.25]之一，Confidence为百分比(0-100)，Effort为人月
     * 输出rice_score字段：{{"reach": 80, "impact": 2, "confidence": 85, "effort": 30}}

步骤3（规则映射）：依据total_score确定优先级（严格执行，禁止主观判断）
   - 如果使用ICE模型：
     * total_score >= 700 → Priority = "P0"（高优先级）
     * total_score >= 400 → Priority = "P1"（中优先级）
     * total_score < 400 → Priority = "P2"（低优先级）
   - 如果使用RICE模型：
     * total_score >= 50 → Priority = "P0"（高优先级）
     * total_score >= 10 → Priority = "P1"（中优先级）
     * total_score < 10 → Priority = "P2"（低优先级）

4. 输出2-4个最关键的痛点（必须来自用户反馈，不要编造）

重要JSON格式要求：
- 所有字符串值中的双引号必须转义为 \\"
- 所有换行符必须转义为 \\n
- 所有字符串值必须用双引号包裹，且正确闭合
- 禁止在字符串值中使用未转义的引号、换行符或其他控制字符
- 如果文本内容很长，确保字符串正确闭合，不要截断

请以JSON格式输出，格式如下：
{json_format}""")
        ])
        
        # 根据模型类型生成不同的JSON格式示例
        if priority_model.upper() == "ICE":
            json_format = """[
  {{
    "pain_point": "痛点描述",
    "root_cause": "根本原因（通过5 Whys分析得出）",
    "scenario": "场景描述",
    "priority": "P0",
    "total_score": 810,
    "priority_reason": "规则判定：total_score >= 700，判定为高优先级",
    "ice_score": {{"impact": 9, "confidence": 9, "ease": 10}},
    "rice_score": null
  }}
]"""
        else:  # RICE
            json_format = """[
  {{
    "pain_point": "痛点描述",
    "root_cause": "根本原因（通过5 Whys分析得出）",
    "scenario": "场景描述",
    "priority": "P0",
    "total_score": 68.0,
    "priority_reason": "规则判定：total_score >= 50，判定为高优先级",
    "rice_score": {{"reach": 80, "impact": 2, "confidence": 85, "effort": 30}},
    "ice_score": null
  }}
]"""
        
        chain = analysis_prompt | self.llm
        
        # 添加思考步骤
        self._add_thinking_step(f"🔍 步骤2：应用5 Whys法则进行根因分析，使用{priority_model}模型评估痛点优先级...")
        
        # 调用LLM，添加超时和错误处理
        # 优化：减少日志输出，提升性能
        try:
            response = chain.invoke({
                "feedback_summary": feedback_summary,
                "priority_model": priority_model,
                "json_format": json_format
            })
        except Exception as e:
            error_msg = str(e)
            self._add_thinking_step(f"⚠️ LLM调用失败: {error_msg}")
            print(f"\n❌ LLM调用异常详情:")
            print(f"  错误类型: {type(e).__name__}")
            print(f"  错误信息: {error_msg}")
            import traceback
            print(f"  错误堆栈:\n{traceback.format_exc()}")
            # 检查是否是超时错误
            if "timeout" in error_msg.lower() or "timed out" in error_msg.lower():
                raise ValueError(f"LLM调用超时: {error_msg}\n提示：请检查网络连接，或尝试减少输入内容长度")
            # 检查是否是API密钥错误
            elif "api" in error_msg.lower() and ("key" in error_msg.lower() or "auth" in error_msg.lower()):
                raise ValueError(f"API密钥错误: {error_msg}\n提示：请检查API密钥配置是否正确")
            # 检查是否是模型不存在错误
            elif "model" in error_msg.lower() and ("not found" in error_msg.lower() or "invalid" in error_msg.lower()):
                raise ValueError(f"模型不存在或无效: {error_msg}\n提示：请检查模型名称配置是否正确")
            else:
                raise ValueError(f"LLM调用失败: {error_msg}\n提示：请检查LLM配置、API密钥以及网络连接")
        
        # 解析JSON响应 - 使用增强的JSON解析工具
        # 尝试多种方式获取内容（优化：减少日志输出）
        content = None
        content_source = "未知来源"  # 初始化 content_source
        
        # 方法1: 尝试 response.content（最常见）
        if hasattr(response, "content"):
            try:
                content_value = response.content
                # 🔴 关键修复：确保 content 是字符串，而不是方法对象
                if callable(content_value):
                    content = str(content_value())
                else:
                    content = str(content_value) if content_value is not None else None
                if content:
                    content_source = "response.content"
            except Exception:
                pass
        
        # 方法2: 尝试 response.text
        if (not content or not str(content).strip()) and hasattr(response, "text"):
            try:
                text_value = response.text
                if callable(text_value):
                    content = str(text_value())
                else:
                    content = str(text_value) if text_value is not None else None
                if content:
                    content_source = "response.text"
            except Exception:
                pass
        
        # 方法3: 尝试 response.message.content
        if (not content or not str(content).strip()) and hasattr(response, "message"):
            try:
                if hasattr(response.message, "content"):
                    msg_content = response.message.content
                    if callable(msg_content):
                        content = str(msg_content())
                    else:
                        content = str(msg_content) if msg_content is not None else None
                    if content:
                        content_source = "response.message.content"
            except Exception:
                pass
        
        # 方法4: 尝试直接字符串转换
        if (not content or not str(content).strip()) and isinstance(response, str):
            content = response
            content_source = "直接字符串"
        
        # 方法5: 最后尝试转换为字符串
        if not content or not str(content).strip():
            try:
                content = str(response)
                if content:
                    content_source = "str(response)"
            except Exception:
                pass
        
        # 当 content 为空时，尽量打印出底层响应对象，帮助定位问题
        if not content or not str(content).strip():
            error_detail = "LLM返回内容为空"
            # 将完整 response 对象打印到控制台，便于调试底层 HTTP 响应
            try:
                print("\n" + "=" * 80)
                print("❗ LLM 调用返回空内容，详细诊断信息：")
                print("=" * 80)
                print(f"Response 对象类型: {type(response)}")
                print(f"Response 对象字符串表示: {repr(response)}")
                print(f"\nResponse 对象所有属性:")
                for attr in dir(response):
                    if not attr.startswith('_'):
                        try:
                            attr_value = getattr(response, attr)
                            if not callable(attr_value):
                                print(f"  - {attr}: {type(attr_value)} = {repr(attr_value)[:200]}")
                        except Exception as e:
                            print(f"  - {attr}: <无法访问: {e}>")
                
                # 尝试获取更多信息
                if hasattr(response, "response_metadata"):
                    extra = response.response_metadata
                    print(f"\n🔍 response_metadata: {extra}")
                
                # 检查是否有其他属性包含内容
                for attr in ["text", "message", "data", "result", "output", "choices"]:
                    if hasattr(response, attr):
                        try:
                            attr_value = getattr(response, attr)
                            print(f"\n🔍 {attr}: {type(attr_value)} = {repr(attr_value)[:500]}")
                        except Exception as e:
                            print(f"\n🔍 {attr}: <无法访问: {e}>")
                
                print("=" * 80)
            except Exception as log_err:
                print(f"\n⚠️ 打印 LLM 原始响应对象时出错: {log_err}")
                import traceback
                print(traceback.format_exc())
            
            # 记录到思考过程，前端也能看到
            self._add_thinking_step(f"⚠️ {error_detail}（可能是网络问题或模型/密钥配置错误）")
            raise ValueError(f"{error_detail}\n提示：请检查LLM配置、API密钥以及网络连接是否正常。如果问题持续，请检查API服务是否正常。\n\n诊断信息已输出到控制台，请查看详细日志。")
        
        print(f"  ✅ 成功获取内容（来源: {content_source}），长度: {len(str(content))} 字符")
        
        # 优化：减少日志输出，提升性能（仅在出错时打印详细信息）
        # 🔴 关键修复：在调用 safe_json_parse 之前，先清理 Markdown 代码块标记
        # LLM 经常返回 ```json ... ``` 格式，需要先提取 JSON 部分
        cleaned_content = str(content).strip()
        if cleaned_content.startswith("```json"):
            # 提取 ```json 和 ``` 之间的内容
            try:
                start_idx = cleaned_content.find("```json") + 7
                end_idx = cleaned_content.rfind("```")
                if end_idx > start_idx:
                    cleaned_content = cleaned_content[start_idx:end_idx].strip()
            except Exception as e:
                pass  # 静默处理，使用原始内容
        elif cleaned_content.startswith("```"):
            # 处理只有 ``` 的情况
            try:
                start_idx = cleaned_content.find("```") + 3
                end_idx = cleaned_content.rfind("```")
                if end_idx > start_idx:
                    cleaned_content = cleaned_content[start_idx:end_idx].strip()
            except Exception as e:
                pass  # 静默处理，使用原始内容
        
        analyses_data, parse_error = safe_json_parse(cleaned_content, default=None, log_errors=True)
        
        if parse_error:
            error_detail = f"JSON解析失败: {parse_error}"
            # 仅在出错时打印详细信息
            print(f"\n❌ JSON解析失败，完整内容如下（前1000字符）:")
            print("=" * 80)
            print(cleaned_content[:1000])
            if len(cleaned_content) > 1000:
                print(f"... (还有 {len(cleaned_content) - 1000} 字符)")
            print("=" * 80)
            self._add_thinking_step(f"⚠️ {error_detail}")
            # 记录原始响应内容（前1000字符）用于调试
            # 🔴 关键修复：确保 content 是字符串，而不是方法对象
            content_str = str(content) if content is not None else ""
            if content_str:
                self._add_thinking_step(f"📋 LLM原始响应前1000字符: {content_str[:1000]}")
                # 记录响应末尾（可能包含错误信息）
                if len(content_str) > 1000:
                    self._add_thinking_step(f"📋 LLM原始响应末尾500字符: {content_str[-500:]}")
                else:
                    # 如果响应较短，记录完整内容
                    self._add_thinking_step(f"📋 LLM完整响应: {content_str}")
            # 增强错误信息：如果响应太短，提示可能是LLM输出不完整
            if len(content) < 500:
                error_detail += f"\n⚠️ LLM响应较短（{len(content)}字符），可能输出不完整或被截断"
            raise ValueError(f"{error_detail}\n提示：请检查LLM输出格式是否符合JSON规范\n\n完整响应已记录在思考过程中，请查看详细错误信息")
        
        # 确保analyses_data是列表
        if not isinstance(analyses_data, list):
            error_msg = f"期望列表格式，但收到: {type(analyses_data)}"
            if isinstance(analyses_data, dict):
                # 如果返回的是字典，尝试提取列表
                for key in ["analyses", "analysis_summary", "pain_points", "data", "results", "items"]:
                    if key in analyses_data and isinstance(analyses_data[key], list):
                        analyses_data = analyses_data[key]
                        self._add_thinking_step(f"ℹ️ 从字典中提取到列表字段: {key}")
                        break
                else:
                    # 如果字典本身看起来就是一个“单条痛点对象”，则将其包裹成单元素数组兜底
                    # 常见情况：LLM 误把数组外层省略，直接返回一个对象
                    candidate = analyses_data
                    if any(k in candidate for k in ["pain_point", "painPoint"]) and any(k in candidate for k in ["scenario", "scene"]) :
                        analyses_data = [candidate]
                        self._add_thinking_step("ℹ️ LLM返回单个痛点对象，已自动包裹为数组")
                    else:
                        raise ValueError(f"{error_msg}\n提示：LLM应返回JSON数组格式")
            else:
                raise ValueError(f"{error_msg}\n提示：LLM应返回JSON数组格式")
        
        # 优化：减少详细日志输出，仅在出错时打印详细信息
        analyses = []
        failed_items = []
        print(f"\n🔍 开始验证 {len(analyses_data)} 个痛点分析项...")
        for idx, item in enumerate(analyses_data):
            try:
                # 使用验证函数
                validated_item, validation_error = validate_pain_point_item(item, priority_model)
                if validation_error:
                    print(f"  ❌ 痛点{idx+1}验证失败: {validation_error}")
                    failed_items.append(f"痛点{idx+1}: {validation_error}")
                    continue
                
                # 创建PainPointAnalysis对象
                analysis = PainPointAnalysis(**validated_item)
                analyses.append(analysis)
                # 优化：仅在处理多个项目时显示进度
                if len(analyses_data) > 3:
                    print(f"  ✅ 痛点 {idx+1}/{len(analyses_data)} 解析成功")
            except Exception as e:
                # 优化：仅在出错时打印详细信息，且限制详细堆栈的输出数量
                import traceback
                error_detail = f"痛点 {idx+1} 解析失败: {str(e)}"
                print(f"  ❌ {error_detail}")
                # 仅在出错数量较少时打印详细堆栈（避免日志过多）
                if len(failed_items) < 3:
                    if hasattr(e, 'errors'):
                        try:
                            errors = e.errors()
                            print(f"  验证错误详情: {errors}")
                        except Exception:
                            pass
                    print(f"  错误堆栈:\n{traceback.format_exc()}\n")
                self._add_thinking_step(f"⚠️ {error_detail}")
                failed_items.append(f"痛点{idx+1}: {str(e)}")
                continue
        
        # 如果所有项都解析失败，抛出详细异常
        if not analyses:
            error_summary = "所有痛点分析项解析失败"
            if failed_items:
                error_summary += f"\n失败详情:\n" + "\n".join(failed_items)
            error_summary += "\n\n可能的原因："
            error_summary += "\n1. LLM输出格式不符合预期（缺少必需字段）"
            error_summary += "\n2. 数据类型不匹配（如评分字段应为数字）"
            error_summary += "\n3. JSON格式错误（如缺少引号、尾随逗号等）"
            error_summary += f"\n\n建议：检查输入数据格式，确保反馈内容清晰完整"
            raise ValueError(error_summary)
        
        # 如果有部分失败，记录警告
        if failed_items:
            self._add_thinking_step(f"⚠️ {len(failed_items)}个痛点解析失败，已成功解析{len(analyses)}个")
        
        self._add_thinking_step(f"✅ 识别到 {len(analyses)} 个核心痛点")
        return analyses
    
    def generate_prd(
        self, 
        analyses: List[PainPointAnalysis],
        product_info: Dict[str, Any],
        product_mode: str,
        user_metrics: Optional[str] = None,
        priority_model: str = "ICE",  # 优先级评估模型：ICE 或 RICE
        system_context: Optional[dict] = None  # 全局参数校准配置
    ) -> PRDDocument:
        """
        基于痛点分析生成PRD文档
        
        Args:
            analyses: 痛点分析结果
            product_info: 产品信息
            product_mode: 产品模式
        
        Returns:
            PRD文档
        """
        # 根据用户选择的模型显示正确的步骤描述
        if priority_model.upper() == "ICE":
            step_desc = "计算ICE评分"
        elif priority_model.upper() == "RICE":
            step_desc = "计算RICE评分"
        else:
            step_desc = "计算优先级评分"
        self._add_thinking_step(f"📝 步骤3：基于痛点生成PRD文档，{step_desc}...")
        
        # 🔴 注入全局参数校准配置到System Prompt
        # system_context包含用户选择的项目背景参数（userScale、devResources、strategicFocus）
        # 这些参数会影响ICE/RICE评分的基准判断，确保评分更符合项目实际情况
        system_prompt = get_system_prompt(product_mode, system_context)
        
        # 构建痛点摘要
        pain_points_summary = "\n".join([
            f"{i+1}. [{a.priority}] {a.pain_point}\n   根因: {a.root_cause}\n   场景: {a.scenario}"
            for i, a in enumerate(analyses)
        ])
        
        # 格式化用户数据指标
        # user_metrics 已经是格式化后的字符串（从 process 方法传入）
        user_metrics_text = user_metrics if user_metrics else "未提供用户数据指标"
        
        # 构建增强的PRD生成Prompt
        background_instruction = """2. 背景：必须结构化输出，包含三部分：
   - problem: 问题描述（当前存在的具体问题，使用"数字、"格式分点列出，每个点前换行）
   - impact: 业务影响（对业务造成的负面影响，需量化，使用"数字、"格式分点列出，每个点前换行）
   - data: 数据支撑（优先使用用户提供的真实数据，格式：据[数据来源]显示，[具体数据]，使用"数字、"格式分点列出，每个点前换行）
   - data_source: 数据来源标注
   
   数据来源标注规则（严格遵守）：
   - 如果使用了用户上传文件中的数据（如Excel/JSON中的留存率、流失率等），标注为"据2024年Q1内部数据"或"据内部数据"
   - 如果数据来自用户反馈中的描述，标注为"据用户反馈"
   - 如果无法确定数据来源或数据不可靠，必须标注为"需验证"
   - 严禁编造数据，所有数据必须可追溯
   - 关键指标（如留存率、流失率、转化率等）必须用主色蓝色突出显示
   
   格式要求（严格遵守）：
   - problem、impact、data三个字段必须使用"数字、"格式分点列出（如"1、问题一\n2、问题二"）
   - 每个点前必须换行
   - 标号使用"数字、"格式（如"1、"、"2、"），不要使用"数字."或其他格式"""
        
        # 根据模型类型生成用户故事和功能需求指令
        if priority_model.upper() == "ICE":
            model_name = "ICE"
            model_desc = "根据Impact（影响力1-10）、Confidence（信心指数1-10）、Ease（容易程度1-10）综合评估"
        else:
            model_name = "RICE"
            model_desc = "根据Reach（覆盖面）、Impact（影响程度1-3）、Confidence（信心指数%）、Effort（工作量人月）综合评估"
        
        user_story_instruction = f"""3. 用户故事：必须严格遵循"作为[用户角色]，我希望[功能/行为]，以便[价值/目标]"格式
   - 每个用户故事必须关联到对应的痛点（通过索引关联，如pp-1, pp-2）
   - 优先级继承原则（不可违背）：
     * 用户故事的priority字段，必须完全等于其关联痛点的priority（P0/P1/P2）
     * 禁止根据重新计算调整优先级。如果关联痛点是P0，则衍生的用户故事必须是P0
     * 禁止根据业务感觉自行调整优先级，必须严格继承"""
        
        functional_requirement_instruction = f"""4. 功能需求：将用户故事转化为可落地的、精确的功能需求列表

角色设定：你是一位资深的系统架构师、产品经理和用户体验设计师，需要将用户故事转化为可落地的、精确的功能需求。

输出格式要求（强制分点）：
每个功能需求必须包含以下字段：
   - id: 需求编号（格式：FR-01, FR-02, FR-03...）
   - name: 简短的功能标题（不超过20字）
   - description: 详细的功能描述，必须包含三部分：
     * 输入：用户输入什么或系统接收什么
     * 处理：系统如何处理（核心逻辑）
     * 输出：系统输出什么或用户看到什么
   - priority: 优先级（P0/P1/P2），必须完全等于其关联痛点的priority，禁止根据重新计算调整优先级
   - type: 需求类型（"功能性" 或 "非功能性"）
   - acceptance_criteria: 验收标准列表（3-5条），必须使用Gherkin语法格式：
     * 格式：Given [前置条件]\\nWhen [操作]\\nThen [预期结果]
     * 示例：Given 用户输入正确的手机号格式\\nWhen 点击\\"获取验证码\\"\\nThen 按钮60秒倒计时，且手机收到短信
     * 重要：字符串中的所有引号（包括中文引号"、"和英文引号"）必须转义为\\"，例如：\\"你确认要记录\\"1个苹果\\"吗？\\"
     * 禁止在JSON字符串中使用Markdown格式（如[text](url)），禁止使用特殊符号（如×、÷等），必须使用纯文本
     * 如果必须使用比较符号，请使用文字描述（如"大于"、"小于"）或转义的符号（如\\u003e表示>）
   - related_user_story_id: 关联的用户故事索引（从0开始）
   - related_pain_point_id: 关联的痛点ID（格式：pp-1, pp-2等）
   - dependencies: 依赖的需求ID列表（如["FR-01"]）

核心生成规则（严格执行）：
1. 颗粒度控制：
   - 遵循"单一职责原则"，一个需求只包含一个核心功能点
   - 拒绝模糊词汇（如"优化"、"提升体验"），必须描述具体行为（如"减少接口响应时间"）
   - 拒绝UI细节描述（如"按钮为圆角"），聚焦于逻辑和交互
   
2. 验收标准要求（严格执行，不可违背）：
   - 必须量化或具象化结果
   - 必须使用Gherkin语法（Given/When/Then）
   - 每条验收标准必须包含可测量指标（如"响应时间<2s"、"成功率>95%"）
   - **强制要求**：对于每个功能需求，验收标准必须同时包含以下两种场景（缺一不可）：
     * **至少1条成功场景**（证明功能可用）：描述正常流程，包含"成功"、"正确"、"完成"、"收到"等正向词汇
     * **至少1条异常场景**（证明功能健壮）：描述错误处理，包含"错误"、"失败"、"异常"、"超时"、"无效"等负向词汇
   - 如果验收标准只包含一种场景类型，视为不符合要求，必须补充另一种场景
   - 每一条GWT代表该功能的一个独立运行逻辑
   - 示例格式：
     * 成功场景：Given 用户输入正确的手机号格式\\nWhen 点击\\"获取验证码\\"\\nThen 按钮60秒倒计时，且手机收到短信
     * 异常场景：Given 用户输入错误的验证码\\nWhen 点击\\"登录\\"\\nThen 提示\\"验证码错误\\"，并允许重试
   
3. 非功能性需求提取：
   - 检查痛点是否涉及：加载慢、数据泄露、多端适配、高并发
   - 如果是，请在列表末尾单独列出对应的非功能性需求（如：安全加固、性能优化）
   - 非功能性需求的type字段设为"非功能性"
   
4. 数量控制：
   - 每个用户故事对应3-5个核心功能需求即可，避免生成冗余列表
   - 优先生成解决核心痛点的功能需求

优先级继承原则（不可违背）：功能需求的priority必须与关联痛点的priority完全一致，禁止自行调整"""
        
        acceptance_criteria_instruction = """5. 验收标准：分为两类
   - 总体验收标准：整体成功指标，必须包含可测量的具体数值（如"用户满意度>4.5分"、"转化率提升>10%"）
   - 功能级验收标准：每个功能需求的验收标准，已在功能需求中定义
   - 每个验收标准的优先级（P0/P1/P2）必须与对应功能需求的优先级保持一致"""
        
        # 构建 Prompt 模板（使用双大括号转义，让 LangChain 处理变量替换）
        prd_prompt = ChatPromptTemplate.from_messages([
            ("system", system_prompt),
            ("human", """基于以下痛点分析，为产品"{{product_name}}"生成一份专业的PRD文档。

产品描述：{{product_desc}}

用户数据指标（优先使用）：
{{user_metrics}}

痛点分析（已使用{model_name}模型评估优先级）：
{{pain_points}}

重要提示：
- 所有优先级评估必须基于{model_name}模型
- 用户故事和功能需求的优先级必须与关联痛点的{model_name}评分保持一致
- 确保所有字段都有内容，不要留空

请生成包含以下内容的PRD：
1. 标题：简洁明确的需求主题
{background_instruction}
{user_story_instruction}
{functional_requirement_instruction}
{acceptance_criteria_instruction}
6. 数据指标：需要跟踪的关键指标

请以JSON格式输出，格式如下：
{{{{"title": "需求标题",
  "background_structured": {{{{"problem": "问题描述",
    "impact": "业务影响（需量化）",
    "data": "数据支撑（格式：据[数据来源]显示，[具体数据]）",
    "data_source": "数据来源标注（如：据2024年Q1内部数据、据用户反馈、需验证）"}}}},
  "user_stories_structured": [
    {{{{"id": 0,
      "story": "作为[用户角色]，我希望[功能/行为]，以便[价值/目标]",
      "priority": "P0",
      "related_pain_point_id": "pp-1"}}}}
  ],
  "functional_requirements": [
    {{{{"id": "FR-01",
      "name": "支持手机号验证码登录",
      "description": "允许用户使用手机号和6位数字验证码进行快速登录或注册。输入：手机号、验证码；处理：验证手机号格式、发送验证码、校验验证码；输出：登录成功或失败提示。",
      "acceptance_criteria": [
        "Given 用户输入正确的手机号格式\\nWhen 点击\\"获取验证码\\"\\nThen 按钮60秒倒计时，且手机收到短信",
        "Given 用户输入错误的验证码\\nWhen 点击\\"登录\\"\\nThen 提示\\"验证码错误\\"，并允许重试",
        "注意：每个功能需求的acceptance_criteria必须至少包含1条成功场景和1条异常场景，缺一不可"
      ],
      "priority": "P0",
      "type": "功能性",
      "related_user_story_id": 0,
      "related_pain_point_id": "pp-1",
      "dependencies": []}}}}
  ],
  "acceptance_criteria_structured": [
    {{{{"criterion": "标准内容（含可测量指标）",
      "priority": "P0",
      "is_global": true}}}}
  ],
  "data_metrics": ["指标1", "指标2"],
  "background": "背景描述（从background_structured生成）",
  "user_stories": ["用户故事1", "用户故事2"],
  "acceptance_criteria": ["标准1", "标准2"]}}}}""".format(
                background_instruction=background_instruction,
                user_story_instruction=user_story_instruction,
                functional_requirement_instruction=functional_requirement_instruction,
                acceptance_criteria_instruction=acceptance_criteria_instruction,
                model_name=model_name
            ))
        ])
        
        chain = prd_prompt | self.llm
        
        # 确保 product_info 是字典类型
        if not isinstance(product_info, dict):
            product_info = {
                "name": getattr(product_info, 'name', '产品'),
                "description": getattr(product_info, 'description', ''),
                "mode": getattr(product_info, 'mode', product_mode)
            }
        
        # 调用LLM，添加超时和错误处理
        try:
            response = chain.invoke({
                "product_name": product_info.get("name", "产品"),
                "product_desc": product_info.get("description", ""),
                "pain_points": pain_points_summary,
                "user_metrics": user_metrics_text,
                "priority_model": priority_model
            })
        except Exception as e:
            self._add_thinking_step(f"⚠️ PRD生成LLM调用失败: {str(e)}")
            raise
        
        self._add_thinking_step("🎯 步骤4：PRD文档生成完成")
        
        # 解析PRD - 使用增强的JSON解析工具
        content = getattr(response, "content", None)
        
        # 🔴 关键修复：确保 content 是字符串，而不是方法对象
        if content:
            if callable(content):
                content = str(content())
            else:
                content = str(content) if content is not None else None
        
        # 🔴 关键修复：在调用 safe_json_parse 之前，先清理 Markdown 代码块标记
        if content:
            cleaned_content = str(content).strip()
            if cleaned_content.startswith("```json"):
                # 提取 ```json 和 ``` 之间的内容
                try:
                    start_idx = cleaned_content.find("```json") + 7
                    end_idx = cleaned_content.rfind("```")
                    if end_idx > start_idx:
                        cleaned_content = cleaned_content[start_idx:end_idx].strip()
                        print(f"  🔧 PRD生成 - 已清理 Markdown 代码块标记，提取 JSON 内容，长度: {len(cleaned_content)} 字符")
                        content = cleaned_content
                except Exception as e:
                    print(f"  ⚠️ PRD生成 - 清理 Markdown 代码块时出错: {e}，使用原始内容")
            elif cleaned_content.startswith("```"):
                # 处理只有 ``` 的情况
                try:
                    start_idx = cleaned_content.find("```") + 3
                    end_idx = cleaned_content.rfind("```")
                    if end_idx > start_idx:
                        cleaned_content = cleaned_content[start_idx:end_idx].strip()
                        print(f"  🔧 PRD生成 - 已清理 Markdown 代码块标记，提取内容，长度: {len(cleaned_content)} 字符")
                        content = cleaned_content
                except Exception as e:
                    print(f"  ⚠️ PRD生成 - 清理 Markdown 代码块时出错: {e}，使用原始内容")
        
        # 优化：只在调试模式或出错时打印完整响应（减少I/O开销）
        # 仅打印摘要信息，完整内容仅在出错时输出
        try:
            if content:
                print(f"\n📋 PRD生成 - LLM响应摘要: 长度={len(str(content))}字符, 前100字符={str(content)[:100]}...")
            else:
                print(f"\n⚠️ PRD生成 - LLM返回空内容")
        except Exception as log_err:
            print(f"\n⚠️ 打印 PRD LLM 响应摘要时出错: {log_err}")
        
        if not content or not str(content).strip():
            error_detail = "PRD生成 - LLM返回内容为空"
            self._add_thinking_step(f"⚠️ {error_detail}")
            raise ValueError(f"{error_detail}\n提示：请检查LLM配置和网络连接")
        
        # 🔴 关键修复：使用 safe_json_parse 自动提取和修复JSON
        # safe_json_parse 内部会调用 extract_json_from_text 来提取JSON内容
        # 如果内容看起来不是JSON格式，先尝试提取JSON部分
        content_str = str(content).strip()
        
        # 检查内容是否以JSON结构开始（{ 或 [）
        if not (content_str.startswith('{') or content_str.startswith('[')):
            # 如果不是JSON格式，尝试使用 extract_json_from_text 提取
            extracted_json = extract_json_from_text(content_str)
            if extracted_json:
                print(f"  🔧 PRD生成 - 从非JSON格式内容中提取到JSON，长度: {len(extracted_json)} 字符")
                content_str = extracted_json
            else:
                # 如果无法提取JSON，记录详细错误信息
                print(f"  ⚠️ PRD生成 - 无法从内容中提取JSON，内容前200字符: {content_str[:200]}")
                self._add_thinking_step(f"⚠️ PRD生成 - LLM返回内容不是JSON格式，前200字符: {content_str[:200]}")
        
        prd_data, parse_error = safe_json_parse(content_str, default=None, log_errors=True)
        
        if parse_error:
            # 仅在出错时打印完整的清理后内容，便于调试
            print(f"\n❌ PRD生成 - JSON解析失败，完整内容如下（前1500字符）:")
            print("=" * 80)
            print(str(content_str)[:1500])
            if len(str(content_str)) > 1500:
                print(f"... (还有 {len(str(content_str)) - 1500} 字符)")
            print("=" * 80)
        
        if parse_error:
            error_detail = f"PRD JSON解析失败: {parse_error}"
            self._add_thinking_step(f"⚠️ {error_detail}")
            # 记录原始响应内容（前1000字符）用于调试
            # 🔴 关键修复：确保 content 是字符串，而不是方法对象
            content_str = str(content) if content is not None else ""
            if content_str:
                self._add_thinking_step(f"📋 LLM原始响应前1000字符: {content_str[:1000]}")
                if len(content_str) > 1000:
                    self._add_thinking_step(f"📋 LLM原始响应末尾500字符: {content_str[-500:]}")
            raise ValueError(f"{error_detail}\n提示：请检查LLM输出格式是否符合JSON规范\n\n完整响应已记录在思考过程中，请查看详细错误信息")
        
        if not isinstance(prd_data, dict):
            error_msg = f"期望字典格式，但收到: {type(prd_data)}"
            if isinstance(prd_data, list) and len(prd_data) > 0 and isinstance(prd_data[0], dict):
                # 如果返回的是列表，尝试使用第一个元素
                prd_data = prd_data[0]
                self._add_thinking_step(f"ℹ️ 从列表中提取到字典")
            else:
                raise ValueError(f"{error_msg}\n提示：LLM应返回JSON对象格式")
        
        print(f"\n🔍 开始验证和清理PRD数据...")
        print(f"  PRD数据类型: {type(prd_data)}")
        if isinstance(prd_data, dict):
            print(f"  PRD数据键: {list(prd_data.keys())}")
        
        try:
            # 验证和清理数据
            # 确保functional_requirements是列表
            if "functional_requirements" in prd_data:
                if not isinstance(prd_data["functional_requirements"], list):
                    prd_data["functional_requirements"] = []
                else:
                    # 验证每个功能需求
                    validated_reqs = []
                    for req in prd_data["functional_requirements"]:
                        try:
                            # 确保acceptance_criteria是列表
                            if "acceptance_criteria" in req:
                                if isinstance(req["acceptance_criteria"], str):
                                    req["acceptance_criteria"] = [req["acceptance_criteria"]]
                                elif not isinstance(req["acceptance_criteria"], list):
                                    req["acceptance_criteria"] = []
                            else:
                                req["acceptance_criteria"] = []
                            
                            # 确保type字段存在，默认为"功能性"
                            if "type" not in req or req.get("type") not in ["功能性", "非功能性"]:
                                req["type"] = "功能性"  # 默认类型
                            
                            # 确保dependencies是列表
                            if "dependencies" not in req or not isinstance(req.get("dependencies"), list):
                                req["dependencies"] = []
                            
                            # 验收标准：依赖强 Prompt 生成，不再进行验证和补全（避免超时）
                            # 已通过 System Prompt 强制要求包含成功和异常场景，信任 LLM 生成结果
                            
                            # 确保id格式正确（FR-XX格式）
                            if "id" in req and not req["id"].startswith("FR-"):
                                # 如果id是REQ-XX格式，转换为FR-XX
                                if req["id"].startswith("REQ-"):
                                    req["id"] = req["id"].replace("REQ-", "FR-")
                                # 如果id是其他格式，尝试提取数字并转换为FR-XX
                                elif req["id"].isdigit():
                                    req["id"] = f"FR-{req['id'].zfill(2)}"
                            
                            validated_reqs.append(FunctionalRequirement(**req))
                        except Exception as e:
                            import traceback
                            error_detail = f"功能需求解析失败: {str(e)}"
                            if hasattr(e, 'errors'):
                                try:
                                    errors = e.errors()
                                    error_detail += f"\n验证错误: {errors}"
                                    # 打印每个验证错误
                                    for err in errors:
                                        print(f"  - 字段: {err.get('loc', 'unknown')}, 错误: {err.get('msg', 'unknown')}, 值: {err.get('input', 'unknown')}")
                                except:
                                    pass
                            print(f"\n❌ 功能需求解析错误详情:")
                            print(f"错误类型: {type(e).__name__}")
                            print(f"错误信息: {error_detail}")
                            print(f"原始数据: {req}")
                            print(f"错误堆栈:\n{traceback.format_exc()}\n")
                            self._add_thinking_step(f"⚠️ {error_detail}")
                            continue
                    prd_data["functional_requirements"] = validated_reqs
            
            # 确保其他字段也是正确的类型，并提供默认值
            if "user_stories" in prd_data and not isinstance(prd_data["user_stories"], list):
                prd_data["user_stories"] = []
            if "user_stories_structured" not in prd_data or not isinstance(prd_data.get("user_stories_structured"), list):
                # 如果没有结构化用户故事，从普通用户故事生成
                if prd_data.get("user_stories"):
                    prd_data["user_stories_structured"] = [
                        {
                            "id": idx,
                            "story": story,
                            "priority": "P2",
                            "related_pain_point_id": f"pp-{idx + 1}"
                        }
                        for idx, story in enumerate(prd_data["user_stories"])
                    ]
                else:
                    prd_data["user_stories_structured"] = []
            
            if "acceptance_criteria" in prd_data and not isinstance(prd_data["acceptance_criteria"], list):
                prd_data["acceptance_criteria"] = []
            if "acceptance_criteria_structured" not in prd_data or not isinstance(prd_data.get("acceptance_criteria_structured"), list):
                # 如果没有结构化验收标准，从普通验收标准生成
                if prd_data.get("acceptance_criteria"):
                    prd_data["acceptance_criteria_structured"] = [
                        {
                            "criterion": criterion,
                            "priority": "P2",
                            "is_global": True
                        }
                        for criterion in prd_data["acceptance_criteria"]
                    ]
                else:
                    prd_data["acceptance_criteria_structured"] = []
            
            if "background_structured" not in prd_data or not prd_data.get("background_structured"):
                # 如果没有结构化背景，从普通背景生成
                background_text = prd_data.get("background", "未提供背景信息")
                prd_data["background_structured"] = {
                    "problem": background_text,
                    "impact": background_text,
                    "data": "需验证",
                    "data_source": "需验证"
                }
            
            if "data_metrics" in prd_data and not isinstance(prd_data.get("data_metrics"), list):
                prd_data["data_metrics"] = []
            
            # 确保title存在
            if "title" not in prd_data or not prd_data["title"]:
                product_name = product_info.get("name", "产品") if isinstance(product_info, dict) else getattr(product_info, 'name', '产品')
                prd_data["title"] = f"{product_name}优化方案"
            
            return PRDDocument(**prd_data)
        except Exception as e:
            import traceback
            error_detail = f"PRD数据验证失败: {str(e)}"
            error_traceback = traceback.format_exc()
            
            # 打印详细错误信息到控制台（用于调试）
            print(f"\n❌ PRD验证错误详情:")
            print(f"错误类型: {type(e).__name__}")
            print(f"错误信息: {error_detail}")
            print(f"错误堆栈:\n{error_traceback}\n")
            
            if hasattr(e, 'errors'):
                try:
                    errors = e.errors()
                    error_detail += f"\n验证错误详情: {errors}"
                    # 打印每个验证错误
                    for err in errors:
                        print(f"  - 字段: {err.get('loc', 'unknown')}, 错误: {err.get('msg', 'unknown')}, 值: {err.get('input', 'unknown')}")
                except:
                    pass
            
            self._add_thinking_step(f"⚠️ {error_detail}")
            
            # 返回基础PRD（确保流程不中断）
            # 确保 product_info 是字典类型
            if not isinstance(product_info, dict):
                product_info = {
                    "name": getattr(product_info, 'name', '产品'),
                    "description": getattr(product_info, 'description', ''),
                }
            product_name = product_info.get('name', '产品') if isinstance(product_info, dict) else getattr(product_info, 'name', '产品')
            
            self._add_thinking_step(f"ℹ️ 使用备用PRD模板，确保流程继续")
            return PRDDocument(
                title=f"{product_name}优化方案",
                background="基于用户反馈的优化需求",
                user_stories=["作为用户，我希望获得更好的使用体验"],
                functional_requirements=[],
                acceptance_criteria=["用户满意度提升"]
            )
    
    def process(
        self, 
        input_data: InputData, 
        file_path: Optional[str] = None,
        priority_model: str = "ICE",  # 默认值为ICE
        system_context: Optional[dict] = None  # 全局参数校准配置
    ) -> FinalOutput:
        """
        完整处理流程
        
        Args:
            input_data: 输入数据
            file_path: 上传的文件路径（用于提取业务数据）
        
        Returns:
            最终输出结果
        """
        self.thinking_process = []  # 重置思考过程
        
        product_mode = input_data.product_info.mode
        
        # 提取用户真实业务数据（如果提供了文件路径）
        user_metrics_text = None
        if file_path:
            try:
                metrics = DataExtractor.extract_metrics(file_path)
                user_metrics_text = DataExtractor.format_metrics_for_prompt(metrics)
                self._add_thinking_step(f"📊 已提取用户业务数据: {metrics.get('data_source', '未知来源')}")
            except Exception as e:
                self._add_thinking_step(f"⚠️ 数据提取失败: {str(e)}")
        
        # 步骤1-2：清洗数据并分析痛点（使用用户选择的优先级评估模型）
        analyses = self.clean_and_analyze_feedback(
            input_data.feedback_data,
            product_mode,
            priority_model=priority_model,
            system_context=system_context  # 传递全局参数校准配置
        )
        
        # 步骤3-4：生成PRD（传入用户数据指标）
        # 转换 product_info 为字典格式
        try:
            if hasattr(input_data.product_info, 'model_dump'):
                product_info_dict = input_data.product_info.model_dump()
            elif hasattr(input_data.product_info, 'dict'):
                product_info_dict = input_data.product_info.dict()
            elif isinstance(input_data.product_info, dict):
                product_info_dict = input_data.product_info
            else:
                # 如果转换失败，手动构建字典
                product_info_dict = {
                    "name": getattr(input_data.product_info, 'name', '产品'),
                    "description": getattr(input_data.product_info, 'description', ''),
                    "mode": getattr(input_data.product_info, 'mode', product_mode)
                }
        except Exception as e:
            # 如果转换失败，手动构建字典
            self._add_thinking_step(f"⚠️ 产品信息转换警告: {str(e)}")
            product_info_dict = {
                "name": getattr(input_data.product_info, 'name', '产品'),
                "description": getattr(input_data.product_info, 'description', ''),
                "mode": getattr(input_data.product_info, 'mode', product_mode)
            }
        
        # 确保 product_info_dict 是字典类型
        if not isinstance(product_info_dict, dict):
            raise ValueError(f"product_info 必须是字典类型，当前类型: {type(product_info_dict)}")
        
        print(f"\n📝 开始生成PRD文档...")
        print(f"  痛点数量: {len(analyses)}")
        print(f"  产品模式: {product_mode}")
        print(f"  优先级模型: {priority_model}")
        
        try:
            prd = self.generate_prd(
                analyses,
                product_info_dict,
                product_mode,
                user_metrics=user_metrics_text,
                priority_model=priority_model,
                system_context=system_context  # 传递全局参数校准配置
            )
            print(f"✅ PRD文档生成成功")
            print(f"  PRD标题: {prd.title}")
            print(f"  功能需求数量: {len(prd.functional_requirements)}")
        except Exception as e:
            import traceback
            print(f"\n❌ PRD生成失败:")
            print(f"  错误类型: {type(e).__name__}")
            print(f"  错误信息: {str(e)}")
            print(f"  错误堆栈:\n{traceback.format_exc()}\n")
            raise
        
        # 优先级评估：为每个功能需求计算ICE或RICE评分（核心功能，必须执行）
        if prd.functional_requirements:
            try:
                # 根据用户选择的模型显示正确的步骤描述
                if priority_model.upper() == "ICE":
                    step_desc = "使用ICE模型评估功能需求优先级"
                elif priority_model.upper() == "RICE":
                    step_desc = "使用RICE模型评估功能需求优先级"
                else:
                    step_desc = "评估功能需求优先级"
                self._add_thinking_step(f"📊 {step_desc}...")
                
                # 🔴 核心功能恢复：优先评估所有高优先级需求（P0和P1），然后评估P2需求
                # 策略：1. 先评估所有P0需求 2. 再评估所有P1需求 3. 最后评估P2需求（最多5个）
                p0_requirements = [req for req in prd.functional_requirements if req.priority == "P0"]
                p1_requirements = [req for req in prd.functional_requirements if req.priority == "P1"]
                p2_requirements = [req for req in prd.functional_requirements if req.priority == "P2"]
                
                # 构建评估列表：P0全部 + P1全部 + P2最多5个
                requirements_to_evaluate = []
                requirements_to_evaluate.extend(p0_requirements)  # 所有P0需求
                requirements_to_evaluate.extend(p1_requirements)  # 所有P1需求
                requirements_to_evaluate.extend(p2_requirements[:5])  # P2需求最多5个
                
                total_evaluations = len(requirements_to_evaluate)
                total_requirements = len(prd.functional_requirements)
                
                if total_evaluations < total_requirements:
                    skipped_p2 = len(p2_requirements) - min(5, len(p2_requirements))
                    if skipped_p2 > 0:
                        self._add_thinking_step(f"  ℹ️ 将评估所有P0/P1需求（{len(p0_requirements) + len(p1_requirements)}个）和部分P2需求（{min(5, len(p2_requirements))}个），共{total_evaluations}个")
                else:
                    self._add_thinking_step(f"  ℹ️ 将评估所有{total_evaluations}个功能需求的优先级")
                
                # 🔴 性能优化：使用并发执行评分（asyncio）
                async def evaluate_requirements_concurrently():
                    """并发执行功能需求评分"""
                    semaphore = asyncio.Semaphore(3)  # 限制最大并发数为3，降低并发压力，避免超时
                    
                    async def evaluate_single_requirement(req):
                        """评估单个需求（异步任务）"""
                        try:
                            requirement_text = f"{req.name}: {req.description}"
                            if priority_model.upper() == "ICE":
                                priority_score = await self._calculate_ice_async(requirement_text, semaphore)
                            elif priority_model.upper() == "RICE":
                                priority_score = await self._calculate_rice_async(requirement_text, semaphore)
                            else:
                                # 默认使用ICE
                                priority_score = await self._calculate_ice_async(requirement_text, semaphore)
                            
                            return {
                                "req": req,
                                "score": priority_score,
                                "success": True
                            }
                        except Exception as e:
                            # 单个需求评估失败，返回默认低分
                            default_score = {
                                "model": priority_model.upper(),
                                "score": 0.0 if priority_model.upper() == "RICE" else 10,
                                "calculation": "评估失败，使用默认值",
                                "recommendation": "评估失败"
                            }
                            return {
                                "req": req,
                                "score": default_score,
                                "success": False,
                                "error": str(e)
                            }
                    
                    # 创建所有异步任务
                    tasks = [evaluate_single_requirement(req) for req in requirements_to_evaluate]
                    
                    # 并发执行，允许异常返回（return_exceptions=True）
                    results = await asyncio.gather(*tasks, return_exceptions=True)
                    
                    # 处理结果
                    for result in results:
                        if isinstance(result, Exception):
                            # 如果整个任务失败（不应该发生，因为内部已处理异常）
                            self._add_thinking_step(f"  ⚠️ 任务执行异常: {str(result)}")
                            continue
                        
                        req = result["req"]
                        priority_score = result["score"]
                        success = result.get("success", True)
                        
                        if success:
                            # 将评分保存到需求对象（用于前端排序）
                            req.score = priority_score['score']
                            # 将评分信息添加到需求描述中（可选，或可以添加到新字段）
                            # 这里我们记录到思考过程中
                            self._add_thinking_step(
                                f"  {req.id} ({priority_model}): {priority_score['calculation']} "
                                f"→ {priority_score['score']:.2f} ({priority_score['recommendation']})"
                            )
                        else:
                            # 评估失败，记录错误，设置默认低分
                            error_msg = result.get("error", "未知错误")
                            req.score = priority_score['score']  # 使用默认低分
                            self._add_thinking_step(f"  ⚠️ {req.id} 优先级评估失败: {error_msg}")
                
                # 运行并发评分（使用asyncio.run，因为主流程是同步的）
                try:
                    asyncio.run(evaluate_requirements_concurrently())
                except Exception as e:
                    # 如果并发执行失败，回退到串行执行（容错处理）
                    self._add_thinking_step(f"  ⚠️ 并发执行失败，回退到串行执行: {str(e)}")
                    for req in requirements_to_evaluate:
                        try:
                            requirement_text = f"{req.name}: {req.description}"
                            if priority_model.upper() == "ICE":
                                priority_score = self._calculate_ice(requirement_text)
                            elif priority_model.upper() == "RICE":
                                priority_score = self._calculate_rice(requirement_text)
                            else:
                                # 默认使用ICE
                                priority_score = self._calculate_ice(requirement_text)
                            
                            # 将评分保存到需求对象（用于前端排序）
                            req.score = priority_score['score']
                            
                            self._add_thinking_step(
                                f"  {req.id} ({priority_model}): {priority_score['calculation']} "
                                f"→ {priority_score['score']:.2f} ({priority_score['recommendation']})"
                            )
                        except Exception as e2:
                            # 单个需求评估失败不影响其他需求，设置默认低分
                            req.score = 0.0 if priority_model.upper() == "RICE" else 10
                            self._add_thinking_step(f"  ⚠️ {req.id} 优先级评估失败: {str(e2)}")
                            continue
            except Exception as e:
                # 优先级评估失败时记录错误，但不影响主流程（允许降级处理）
                import traceback
                error_detail = f"优先级评估功能异常: {str(e)}"
                self._add_thinking_step(f"⚠️ {error_detail}，继续执行主流程")
                print(f"\n⚠️ 优先级评估失败（不影响PRD生成）:")
                print(f"  错误: {error_detail}")
                print(f"  堆栈: {traceback.format_exc()}")
        
        print(f"\n📦 开始组装最终输出...")
        print(f"  产品模式: {product_mode}")
        print(f"  痛点数量: {len(analyses)}")
        print(f"  思考步骤数量: {len(self.thinking_process)}")
        
        try:
            final_output = FinalOutput(
                product_mode=product_mode,
                analysis_summary=analyses,
                generated_prd=prd,
                thinking_process=self.thinking_process
            )
            print(f"✅ 最终输出组装成功")
            return final_output
        except Exception as e:
            import traceback
            print(f"\n❌ 最终输出组装失败:")
            print(f"  错误类型: {type(e).__name__}")
            print(f"  错误信息: {str(e)}")
            if hasattr(e, 'errors'):
                try:
                    errors = e.errors()
                    print(f"  Pydantic验证错误详情:")
                    for err in errors:
                        print(f"    - 字段: {err.get('loc', 'unknown')}, 错误: {err.get('msg', 'unknown')}, 值类型: {type(err.get('input', 'unknown'))}")
                except:
                    pass
            print(f"  错误堆栈:\n{traceback.format_exc()}\n")
            raise
