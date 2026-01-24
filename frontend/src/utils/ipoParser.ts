/**
 * IPO解析工具
 * 从功能需求的description字段中解析出Input、Process、Output
 */

export interface IPOParts {
  input?: string;
  process?: string;
  output?: string;
  rawDescription?: string; // 如果无法解析，保留原始描述
}

/**
 * 解析description字段为IPO结构
 * 支持多种格式：
 * 1. "输入：...处理：...输出：..."
 * 2. "输入: ...处理: ...输出: ..."
 * 3. "Input: ...Process: ...Output: ..."
 */
export function parseIPO(description: string): IPOParts {
  if (!description) {
    return { rawDescription: description };
  }

  // 尝试匹配中文格式：输入：/处理：/输出：
  const chinesePattern = /输入[：:]\s*([^\n]+(?:\n(?!处理[：:])[^\n]+)*)\s*处理[：:]\s*([^\n]+(?:\n(?!输出[：:])[^\n]+)*)\s*输出[：:]\s*([^\n]+(?:\n.*)*)/s;
  const chineseMatch = description.match(chinesePattern);
  if (chineseMatch) {
    return {
      input: chineseMatch[1].trim(),
      process: chineseMatch[2].trim(),
      output: chineseMatch[3].trim(),
    };
  }

  // 尝试匹配英文格式：Input:/Process:/Output:
  const englishPattern = /Input[：:]\s*([^\n]+(?:\n(?!Process[：:])[^\n]+)*)\s*Process[：:]\s*([^\n]+(?:\n(?!Output[：:])[^\n]+)*)\s*Output[：:]\s*([^\n]+(?:\n.*)*)/s;
  const englishMatch = description.match(englishPattern);
  if (englishMatch) {
    return {
      input: englishMatch[1].trim(),
      process: englishMatch[2].trim(),
      output: englishMatch[3].trim(),
    };
  }

  // 如果无法解析，返回原始描述
  return { rawDescription: description };
}
