"""
验收标准验证工具
验证验收标准是否包含成功场景和异常场景
"""

from typing import List, Dict, Tuple, Optional


def classify_scenario(criteria: str) -> str:
    """
    判断一个验收标准是成功场景还是异常场景
    
    Args:
        criteria: 验收标准文本
        
    Returns:
        'success': 成功场景
        'exception': 异常场景
        'unknown': 无法判断
    """
    text = criteria.lower()
    
    # 成功场景关键词
    success_keywords = [
        '成功', '正确', '完成', '收到', '显示', '允许', '可以', '能够',
        'success', 'correct', 'complete', 'received', 'display', 'allow', 'can', 'able',
        '正常', '有效', '通过', '满足', '达到'
    ]
    
    # 异常场景关键词
    exception_keywords = [
        '错误', '失败', '异常', '超时', '无效', '不允许', '禁止', '提示错误', '提示失败',
        'error', 'fail', 'exception', 'timeout', 'invalid', 'not allowed', 'forbidden', 'denied',
        '验证码错误', '密码错误', '格式错误', '网络错误', '服务器错误',
        '重试', '拒绝', '无法', '不能', '不应', '不应该'
    ]
    
    # 检查异常场景（优先级更高，因为异常场景通常更明确）
    for keyword in exception_keywords:
        if keyword in text:
            return 'exception'
    
    # 检查成功场景
    for keyword in success_keywords:
        if keyword in text:
            return 'success'
    
    return 'unknown'


def validate_acceptance_criteria(criteria_list: List[str]) -> Dict:
    """
    验证验收标准列表是否同时包含成功和异常场景
    
    Args:
        criteria_list: 验收标准列表
        
    Returns:
        {
            'is_valid': bool,
            'has_success': bool,
            'has_exception': bool,
            'success_count': int,
            'exception_count': int,
            'unknown_count': int,
            'missing_types': List[str]
        }
    """
    if not criteria_list:
        return {
            'is_valid': False,
            'has_success': False,
            'has_exception': False,
            'success_count': 0,
            'exception_count': 0,
            'unknown_count': 0,
            'missing_types': ['成功场景', '异常场景']
        }
    
    success_count = 0
    exception_count = 0
    unknown_count = 0
    
    for criterion in criteria_list:
        scenario_type = classify_scenario(criterion)
        if scenario_type == 'success':
            success_count += 1
        elif scenario_type == 'exception':
            exception_count += 1
        else:
            unknown_count += 1
    
    has_success = success_count > 0
    has_exception = exception_count > 0
    is_valid = has_success and has_exception
    
    missing_types = []
    if not has_success:
        missing_types.append('成功场景')
    if not has_exception:
        missing_types.append('异常场景')
    
    return {
        'is_valid': is_valid,
        'has_success': has_success,
        'has_exception': has_exception,
        'success_count': success_count,
        'exception_count': exception_count,
        'unknown_count': unknown_count,
        'missing_types': missing_types
    }


def validate_functional_requirement(req: Dict) -> Tuple[Dict, Optional[str], List[str]]:
    """
    验证单个功能需求的验收标准
    
    Args:
        req: 功能需求字典
        
    Returns:
        (修正后的需求字典, 警告信息, 缺失的场景类型列表)
        缺失类型列表：['成功场景'] 或 ['异常场景'] 或 ['成功场景', '异常场景'] 或 []
    """
    acceptance_criteria = req.get('acceptance_criteria', [])
    if not acceptance_criteria:
        return req, "⚠️ 功能需求缺少验收标准", ['成功场景', '异常场景']
    
    validation_result = validate_acceptance_criteria(acceptance_criteria)
    
    warning_msg = None
    missing_types = []
    if not validation_result['is_valid']:
        missing = validation_result['missing_types']
        missing_types = missing.copy()  # 返回缺失的场景类型列表
        warning_msg = f"⚠️ 验收标准缺少：{', '.join(missing)}。每个功能需求应至少包含1条成功场景和1条异常场景。"
    
    return req, warning_msg, missing_types
