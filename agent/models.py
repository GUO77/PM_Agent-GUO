"""
DeepSeek PM Agent - 数据模型定义
定义所有Pydantic数据模型，确保类型安全和数据验证
"""

from pydantic import BaseModel, Field
from typing import List, Dict, Optional, Any
from datetime import datetime


class FeedbackItem(BaseModel):
    """用户反馈条目模型"""
    id: str = Field(..., description="反馈唯一标识符")
    source: str = Field(..., description="反馈来源，如AppStore、客服、社群等")
    user_level: str = Field(default="普通用户", description="用户等级，如VIP、普通用户等")
    content: str = Field(..., description="反馈内容")
    timestamp: str = Field(default_factory=lambda: datetime.now().isoformat(), description="时间戳")
    
    class Config:
        json_schema_extra = {
            "example": {
                "id": "F001",
                "source": "AppStore",
                "user_level": "VIP",
                "content": "每次跑完步想分享到朋友圈，生成的长图都要加载半天",
                "timestamp": "2024-05-20T10:30:00"
            }
        }


class IceScore(BaseModel):
    """ICE评分模型"""
    impact: int = Field(..., ge=1, le=10, description="影响力：1=极低，10=极大")
    confidence: int = Field(..., ge=1, le=10, description="信心指数：1=猜测，10=确凿数据")
    ease: int = Field(..., ge=1, le=10, description="容易程度：1=极难，10=极易")
    
    @property
    def score(self) -> int:
        """计算ICE总分"""
        return self.impact * self.confidence * self.ease


class RiceScore(BaseModel):
    """RICE评分模型"""
    reach: int = Field(..., ge=0, le=100, description="覆盖面（0-100）")
    impact: int = Field(..., ge=1, le=3, description="影响度（1-3）")
    confidence: int = Field(..., ge=0, le=100, description="信心度（0-100%）")
    effort: int = Field(..., ge=1, description="成本（人/月）")
    
    @property
    def score(self) -> float:
        """计算RICE总分"""
        # RICE公式: (Reach × Impact × Confidence) / Effort
        # 注意：Confidence在RICE中是百分比(0-100)，需要转换为0-1
        confidence_normalized = self.confidence / 100.0 if self.confidence > 1 else self.confidence
        return (self.reach * self.impact * confidence_normalized) / self.effort if self.effort > 0 else 0

class RiceScoreVersion(BaseModel):
    """RICE评分版本"""
    version_id: str = Field(..., description="版本ID")
    rice_score: RiceScore = Field(..., description="RICE评分")
    created_at: str = Field(default_factory=lambda: datetime.now().isoformat(), description="创建时间")
    note: Optional[str] = Field(default=None, description="版本备注")

class PainPointAnalysis(BaseModel):
    """痛点分析结果模型"""
    pain_point: str = Field(..., description="痛点描述")
    root_cause: str = Field(..., description="根本原因（5 Whys分析结果）")
    scenario: str = Field(..., description="场景建模（Who, When, Where, What）")
    priority: str = Field(..., description="优先级：P0/P1/P2")
    total_score: Optional[float] = Field(default=None, description="计算出的总分（ICE或RICE）")
    priority_reason: Optional[str] = Field(default=None, description="优先级判定原因")
    ice_score: Optional[Dict[str, int]] = Field(
        default=None,
        description="ICE评分详情：Impact, Confidence, Ease（向后兼容）"
    )
    rice_score: Optional[Dict[str, Any]] = Field(
        default=None,
        description="RICE评分详情：Reach, Impact, Confidence, Effort（向后兼容，Impact可能是float）"
    )
    ice_score_structured: Optional[IceScore] = Field(default=None, description="结构化ICE评分")
    rice_score_structured: Optional[RiceScore] = Field(default=None, description="结构化RICE评分")
    rice_score_versions: List[RiceScoreVersion] = Field(default_factory=list, description="RICE评分版本历史")
    
    class Config:
        json_schema_extra = {
            "example": {
                "pain_point": "分享流程体验差，导致用户传播意愿中断",
                "root_cause": "图片生成性能瓶颈，缺乏即时反馈",
                "scenario": "用户刚完成高强度运动，多巴胺分泌高，渴望即时获得社交认同。",
                "priority": "P0",
                "rice_score": {"reach": 80, "impact": 90, "confidence": 85, "effort": 30}
            }
        }


class FunctionalRequirement(BaseModel):
    """功能需求模型"""
    id: str = Field(..., description="需求编号（格式：FR-01, FR-02）")
    name: str = Field(..., description="功能标题（简短）")
    description: str = Field(..., description="详细功能描述（包含输入、处理、输出）")
    acceptance_criteria: List[str] = Field(default_factory=list, description="验收标准列表（使用Gherkin语法：Given/When/Then）")
    priority: str = Field(default="P2", description="优先级：P0/P1/P2（继承自关联痛点）")
    type: str = Field(default="功能性", description="需求类型：功能性 | 非功能性")
    score: Optional[float] = Field(default=None, description="ICE/RICE评分总分（用于前端排序展示）")
    related_user_story_id: Optional[int] = Field(default=None, description="关联的用户故事ID（索引）")
    related_pain_point_id: Optional[str] = Field(default=None, description="关联的痛点ID")
    dependencies: List[str] = Field(default_factory=list, description="依赖的需求ID列表")
    
    class Config:
        json_schema_extra = {
            "example": {
                "id": "FR-01",
                "name": "支持手机号验证码登录",
                "description": "允许用户使用手机号和6位数字验证码进行快速登录或注册。输入：手机号、验证码；处理：验证手机号格式、发送验证码、校验验证码；输出：登录成功或失败提示。",
                "acceptance_criteria": [
                    "Given 用户输入正确的手机号格式\\nWhen 点击\"获取验证码\"\\nThen 按钮60秒倒计时，且手机收到短信",
                    "Given 用户输入错误的验证码\\nWhen 点击\"登录\"\\nThen 提示\"验证码错误\"，并允许重试"
                ],
                "priority": "P0",
                "type": "功能性",
                "related_user_story_id": 0,
                "related_pain_point_id": "pp-1",
                "dependencies": []
            }
        }


class BackgroundSection(BaseModel):
    """背景结构化模型"""
    problem: str = Field(..., description="问题描述")
    impact: str = Field(..., description="业务影响")
    data: str = Field(..., description="数据支撑（需标注数据来源）")
    data_source: str = Field(default="需验证", description="数据来源标注")
    
class UserStory(BaseModel):
    """用户故事模型"""
    id: int = Field(..., description="用户故事ID（索引）")
    story: str = Field(..., description="用户故事内容（必须遵循'作为...我希望...以便...'格式）")
    priority: str = Field(default="P2", description="优先级：P0/P1/P2")
    related_pain_point_id: Optional[str] = Field(default=None, description="关联的痛点ID")
    
class AcceptanceCriterion(BaseModel):
    """验收标准模型"""
    criterion: str = Field(..., description="验收标准内容（需包含可测量指标）")
    priority: str = Field(default="P2", description="优先级：P0/P1/P2")
    is_global: bool = Field(default=True, description="是否为总体验收标准（False为功能级）")
    
class PRDDocument(BaseModel):
    """PRD文档模型"""
    title: str = Field(..., description="PRD标题")
    background: str = Field(..., description="项目背景（原始文本，用于向后兼容）")
    background_structured: Optional[BackgroundSection] = Field(default=None, description="结构化背景")
    user_stories: List[str] = Field(default_factory=list, description="用户故事列表（原始格式，向后兼容）")
    user_stories_structured: Optional[List[UserStory]] = Field(default=None, description="结构化用户故事")
    functional_requirements: List[FunctionalRequirement] = Field(
        default_factory=list,
        description="功能需求列表"
    )
    acceptance_criteria: List[str] = Field(default_factory=list, description="总体验收标准（原始格式，向后兼容）")
    acceptance_criteria_structured: Optional[List[AcceptanceCriterion]] = Field(default=None, description="结构化验收标准")
    data_metrics: Optional[List[str]] = Field(default=None, description="数据指标")
    
    class Config:
        json_schema_extra = {
            "example": {
                "title": "跑步记录分享流程优化",
                "background": "当前分享长图生成耗时过长（>5s），造成30%用户在分享页流失",
                "user_stories": ["作为一名跑者，我希望跑完立即看到精美战报"],
                "functional_requirements": [],
                "acceptance_criteria": ["分享成功率>95%", "分享页面停留时长>10s"],
                "data_metrics": ["分享成功率", "分享页面停留时长"]
            }
        }


class ProductInfo(BaseModel):
    """产品信息模型"""
    name: str = Field(..., description="产品名称")
    description: str = Field(..., description="产品描述")
    mode: str = Field(default="ToC", description="产品模式：ToC或ToB")


class InputData(BaseModel):
    """完整输入数据模型"""
    product_info: ProductInfo
    feedback_data: List[FeedbackItem]


class FinalOutput(BaseModel):
    """最终输出模型"""
    product_mode: str = Field(..., description="产品模式：ToC或ToB")
    analysis_summary: List[PainPointAnalysis] = Field(..., description="痛点分析汇总")
    generated_prd: PRDDocument = Field(..., description="生成的PRD文档")
    thinking_process: Optional[List[str]] = Field(default=None, description="思考过程记录")
    
    class Config:
        json_schema_extra = {
            "example": {
                "product_mode": "ToC",
                "analysis_summary": [],
                "generated_prd": {
                    "title": "产品优化方案",
                    "background": "背景描述",
                    "user_stories": [],
                    "functional_requirements": [],
                    "acceptance_criteria": []
                },
                "thinking_process": ["步骤1：数据清洗", "步骤2：痛点挖掘"]
            }
        }
