/**
 * 验收标准验证工具
 * 验证验收标准是否包含成功场景和异常场景
 */

export interface ValidationResult {
  isValid: boolean;
  hasSuccessScenario: boolean;
  hasExceptionScenario: boolean;
  successScenarios: string[];
  exceptionScenarios: string[];
  missingTypes: string[];
}

/**
 * 判断一个验收标准是成功场景还是异常场景
 * 通过关键词判断：
 * - 成功场景：包含"成功"、"正确"、"完成"、"收到"等正向词汇
 * - 异常场景：包含"错误"、"失败"、"异常"、"超时"、"无效"、"不允许"等负向词汇
 */
function classifyScenario(criteria: string): 'success' | 'exception' | 'unknown' {
  const text = criteria.toLowerCase();
  
  // 成功场景关键词
  const successKeywords = [
    '成功', '正确', '完成', '收到', '显示', '允许', '可以', '能够',
    'success', 'correct', 'complete', 'received', 'display', 'allow', 'can', 'able'
  ];
  
  // 异常场景关键词
  const exceptionKeywords = [
    '错误', '失败', '异常', '超时', '无效', '不允许', '禁止', '提示错误', '提示失败',
    'error', 'fail', 'exception', 'timeout', 'invalid', 'not allowed', 'forbidden', 'denied',
    '验证码错误', '密码错误', '格式错误', '网络错误', '服务器错误'
  ];
  
  // 检查异常场景（优先级更高，因为异常场景通常更明确）
  const hasExceptionKeyword = exceptionKeywords.some(keyword => text.includes(keyword));
  if (hasExceptionKeyword) {
    return 'exception';
  }
  
  // 检查成功场景
  const hasSuccessKeyword = successKeywords.some(keyword => text.includes(keyword));
  if (hasSuccessKeyword) {
    return 'success';
  }
  
  return 'unknown';
}

/**
 * 验证验收标准列表是否同时包含成功和异常场景
 */
export function validateAcceptanceCriteria(
  criteria: string[]
): ValidationResult {
  const successScenarios: string[] = [];
  const exceptionScenarios: string[] = [];
  
  criteria.forEach((criterion, index) => {
    const type = classifyScenario(criterion);
    if (type === 'success') {
      successScenarios.push(criterion);
    } else if (type === 'exception') {
      exceptionScenarios.push(criterion);
    }
  });
  
  const hasSuccessScenario = successScenarios.length > 0;
  const hasExceptionScenario = exceptionScenarios.length > 0;
  const isValid = hasSuccessScenario && hasExceptionScenario;
  
  const missingTypes: string[] = [];
  if (!hasSuccessScenario) {
    missingTypes.push('成功场景');
  }
  if (!hasExceptionScenario) {
    missingTypes.push('异常场景');
  }
  
  return {
    isValid,
    hasSuccessScenario,
    hasExceptionScenario,
    successScenarios,
    exceptionScenarios,
    missingTypes,
  };
}

/**
 * 获取验证结果的提示信息
 */
export function getValidationMessage(result: ValidationResult): string | null {
  if (result.isValid) {
    return null; // 验证通过，不需要提示
  }
  
  if (result.missingTypes.length > 0) {
    return `⚠️ 验收标准缺少：${result.missingTypes.join('、')}。每个功能需求应至少包含1条成功场景和1条异常场景。`;
  }
  
  return null;
}
