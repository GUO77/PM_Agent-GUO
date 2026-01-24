"""
DeepSeek PM Agent - 工具函数
提供JSON解析、错误处理等通用工具
"""

import json
import re
from typing import Any, Dict, List, Optional, Tuple


def extract_json_from_text(text: str) -> Optional[str]:
    """
    从文本中提取JSON内容，支持多种格式
    
    Args:
        text: 包含JSON的文本
        
    Returns:
        提取的JSON字符串，如果提取失败返回None
    """
    if not text:
        return None
    
    # 尝试提取代码块中的JSON
    patterns = [
        r'```json\s*(.*?)\s*```',  # ```json ... ```
        r'```\s*(.*?)\s*```',       # ``` ... ```
    ]
    
    for pattern in patterns:
        matches = re.findall(pattern, text, re.DOTALL)
        if matches:
            # 返回最长的匹配（通常是完整的JSON）
            return max(matches, key=len).strip()

    # 兜底：代码块没闭合时也尝试提取（LLM 可能输出了 ```json 但没输出结束 ```）
    # 例如：
    # ```json
    # { ... (截断) ...
    # 这种情况下，我们直接从第一个 { / [ 开始截取到文本末尾，交给后续修复逻辑补齐括号/引号。
    if "```json" in text:
        idx = text.find("```json")
        if idx >= 0:
            tail = text[idx + len("```json") :]
            # 跳过可能的换行
            tail = tail.lstrip()
            # 从 tail 中找第一个 JSON 起始符
            for i, ch in enumerate(tail):
                if ch in ["{", "["]:
                    return tail[i:].strip()
    if "```" in text:
        idx = text.find("```")
        if idx >= 0:
            tail = text[idx + len("```") :]
            tail = tail.lstrip()
            for i, ch in enumerate(tail):
                if ch in ["{", "["]:
                    return tail[i:].strip()
    
    # 如果没有代码块，尝试提取JSON数组或对象
    # 查找第一个 [ 或 { 的位置
    start_idx = -1
    for i, char in enumerate(text):
        if char in ['[', '{']:
            start_idx = i
            break
    
    if start_idx == -1:
        return None
    
    # 从开始位置向后查找匹配的结束位置
    stack = []
    end_idx = -1
    in_string = False
    escape_next = False
    
    for i in range(start_idx, len(text)):
        char = text[i]
        
        if escape_next:
            escape_next = False
            continue
        
        if char == '\\':
            escape_next = True
            continue
        
        if char == '"':
            in_string = not in_string
            continue
        
        if in_string:
            continue
        
        if char == '{':
            stack.append('}')
        elif char == '[':
            stack.append(']')
        elif char in ['}', ']']:
            if stack and stack[-1] == char:
                stack.pop()
                if not stack:
                    end_idx = i
                    break
    
    if end_idx > start_idx:
        # 提取JSON部分
        json_str = text[start_idx:end_idx + 1]
        return json_str.strip()
    
    # 如果没有找到完整的结束位置（常见：LLM 输出被截断）
    # 兜底：从起始符截到末尾，交给后续修复逻辑补齐括号/引号。
    if start_idx >= 0:
        return text[start_idx:].strip()

    # 如果没有找到，尝试直接使用整个文本（如果看起来像JSON）
    text = text.strip()
    if text.startswith('{') or text.startswith('['):
        return text
    
    return None


def fix_json_common_errors(json_str: str) -> str:
    """
    修复常见的JSON格式错误，包括引号转义问题
    
    Args:
        json_str: 可能有格式错误的JSON字符串
        
    Returns:
        修复后的JSON字符串
    """
    if not json_str:
        return json_str
    
    # 移除BOM标记
    if json_str.startswith('\ufeff'):
        json_str = json_str.lstrip('\ufeff')

    # 🔴 关键修复：转义 HTML 标签属性中的双引号
    # 典型坏例子（会破坏 JSON 字符串）：
    #   "impact": ".... <font color="blue">xxx</font> ...."
    # 需要将标签属性里的引号转为 \" ，否则 json.loads 会在字符串中间“误判结束”
    #
    # 说明：这里匹配的是 `...="..."` 的结构（HTML 属性），不会误伤 JSON 的 `"key": "value"`（它使用冒号而不是等号）。
    json_str = re.sub(
        r'(<[^>\n]*?\w+)\s*=\s*"([^"\n]*?)"',
        r'\1=\\"\2\\"',
        json_str
    )

    # 🔴 关键修复：补齐“缺少开头引号但有结尾引号”的字段值
    # 典型坏例子（LLM 常见输出）：
    #   "name": 常吃的”快捷入口与智能推荐",
    # 这里 value 以普通文本开头，但在末尾出现了一个结束引号，说明本意是字符串值，只是漏了开头引号。
    # 修复为：
    #   "name": "常吃的”快捷入口与智能推荐",
    #
    # 说明：
    # - 只匹配 `": <非引号开头>... "<逗号或}>` 的模式
    # - group2 不包含英文双引号 "（但可以包含中文引号字符），避免破坏已经合法的 JSON
    json_str = re.sub(
        r'(":\s*)([^"\n\[{][^"\n"]*?)"(\s*[,\}])',
        r'\1"\2"\3',
        json_str
    )
    
    # 🔴 关键修复：先统一替换所有中文引号为英文引号（在JSON结构层面）
    # LLM可能直接在JSON键名或值中使用中文引号，这会导致JSON解析失败
    # 注意：这个替换需要在处理字符串值之前进行，但要小心不要破坏已经转义的引号
    
    # 替换键名中的中文引号（匹配 "key": 或 "key": 格式）
    json_str = re.sub(r'[""]([^:"]+?)[""]\s*:', r'"\1":', json_str)
    # 替换值中的中文引号（但要避免替换已经转义的引号）
    # 使用负向后顾断言，确保前面不是转义符
    json_str = re.sub(r'(?<!\\)[""]', '"', json_str)
    json_str = re.sub(r"(?<!\\)['']", "'", json_str)
    
    # 移除注释（// 和 /* */）- 先移除注释，避免干扰后续处理
    json_str = re.sub(r'//.*?$', '', json_str, flags=re.MULTILINE)
    json_str = re.sub(r'/\*.*?\*/', '', json_str, flags=re.DOTALL)
    
    # 移除JSON字符串中可能出现的Markdown链接格式（如 [text](url) 或 "text"](url)）
    # 这些可能在LLM输出中意外出现
    # 先处理 `"text"](url)` 格式（在字符串值内部）
    json_str = re.sub(r'\"([^\"]+)\"\]\([^\)]+\)', r'"\1"', json_str)
    # 再处理标准的 `[text](url)` 格式
    json_str = re.sub(r'\[([^\]]+)\]\([^\)]+\)', r'\1', json_str)
    
    # 使用更强大的状态机修复字符串值中的引号转义问题
    # 同时处理Markdown链接格式
    # 策略：遍历JSON字符串，在字符串值内部转义所有未转义的引号（包括中文引号）
    result = []
    in_string = False
    escape_next = False
    i = 0
    
    while i < len(json_str):
        char = json_str[i]
        
        if escape_next:
            # 当前字符是转义字符的下一个字符，直接添加
            result.append(char)
            escape_next = False
            i += 1
            continue
        
        if char == '\\':
            # 转义字符
            result.append(char)
            escape_next = True
            i += 1
            continue
        
        if char == '"':
            # 双引号：切换字符串状态
            result.append(char)
            in_string = not in_string
            i += 1
            continue
        
        if in_string:
            # 在字符串值内部
            # 🔴 关键修复：转义所有未转义的引号（包括HTML标签中的引号，如 <font color="ue">）
            # 检查前一个字符是否是转义符（在原始字符串中检查，因为result可能已经添加了转义符）
            if char == '"':
                # 检查原始字符串中前一个字符是否是转义符
                if i > 0 and json_str[i-1] == '\\':
                    # 已经转义，直接添加
                    result.append(char)
                else:
                    # 未转义，需要转义（包括HTML标签属性中的引号）
                    result.append('\\"')
            elif char in ['"', '"', '"', '"', ''', ''']:
                # 中文引号（"、"、"、"、'、'）替换为英文引号 "
                # 注意：在JSON字符串值内部，应该替换为转义的英文引号 \"
                result.append('\\"')
            elif char == '\n':
                # 换行符：检查是否已经转义（检查result中最后一个字符是否是\）
                if len(result) > 0 and result[-1] == '\\':
                    # 已经是转义的换行符，直接添加
                    result.append(char)
                else:
                    # 未转义的换行符，转义为 \\n
                    result.append('\\n')
            elif char == '\r':
                # 回车符：检查是否已经转义
                if len(result) > 0 and result[-1] == '\\':
                    result.append(char)
                else:
                    result.append('\\r')
            elif char == '\t':
                # 制表符：检查是否已经转义
                if len(result) > 0 and result[-1] == '\\':
                    result.append(char)
                else:
                    result.append('\\t')
            else:
                result.append(char)
        else:
            # 在JSON结构外部，直接添加
            result.append(char)
        
        i += 1
    
    json_str = ''.join(result)
    
    # 替换单引号为双引号（仅在非字符串值中）
    # 注意：这个替换需要小心，因为字符串值中的引号已经转义
    # 使用更精确的正则表达式，避免替换字符串值中的单引号
    json_str = re.sub(r"'([^']*)'", r'"\1"', json_str)
    
    # 🔴 关键修复：修复数组元素缺少引号的问题
    # 匹配模式：在数组内部，以逗号或换行开头，后面跟着非引号、非空白、非控制字符的文本，然后是逗号或]
    # 例如：, 用食物"收藏功能使用率 或 \n    用食物"收藏功能使用率
    # 修复为：, "用食物收藏功能使用率" 或 \n    "用食物收藏功能使用率"
    
    # 修复数组元素缺少开头引号的情况（在数组内部，逗号后或换行后的未引号文本）
    # 匹配：, 或 \n 后跟着非引号、非空白字符，直到遇到中文引号、英文引号、逗号或]
    def fix_missing_quotes_in_array(match):
        prefix = match.group(1)  # 逗号或换行+空格
        content = match.group(2)  # 内容
        suffix = match.group(3)  # 逗号、]或其他
        # 清理内容中的中文引号
        content_cleaned = content.replace('"', '').replace('"', '').replace('"', '').replace('"', '').strip()
        if content_cleaned:
            return f'{prefix}"{content_cleaned}"{suffix}'
        return match.group(0)
    
    # 匹配数组中的未引号元素：, 或 \n+空格 后跟着文本，然后是 , 或 ]
    # 使用更精确的模式：确保匹配的是数组元素（不在对象内部）
    json_str = re.sub(
        r'([,\n]\s+)([^",\[\]{}:]+?)([,\]])',
        fix_missing_quotes_in_array,
        json_str,
        flags=re.MULTILINE
    )
    
    # 额外处理：修复以中文引号结尾但缺少开头引号的情况
    # 例如：用食物"收藏功能使用率 应该修复为 "用食物收藏功能使用率"
    json_str = re.sub(
        r'([,\n]\s+)([^"]+?)([""])([,\]])',
        lambda m: f'{m.group(1)}"{m.group(2).strip()}"{m.group(4)}',
        json_str,
        flags=re.MULTILINE
    )
    
    # 🔴 关键修复：修复JSON字段值缺少引号的问题
    # 问题示例："description": 于用户历史记录... 应该修复为 "description": "基于用户历史记录..."
    # 匹配模式：": 后跟着非引号、非空白字符，直到遇到 , 或 }
    def fix_missing_quotes_in_field_value(match):
        key_part = match.group(1)  # "key":
        content = match.group(2)  # 内容（可能包含中文引号）
        suffix = match.group(3)  # , 或 }
        
        # 清理内容：移除中文引号，去除首尾空白
        content_cleaned = content.replace('"', '').replace('"', '').replace('"', '').replace('"', '').strip()
        
        # 如果清理后的内容不为空，且不包含JSON结构字符，则添加引号
        if content_cleaned and not any(c in content_cleaned for c in ['[', ']', '{', '}']):
            # 转义内容中的换行符和特殊字符
            content_escaped = content_cleaned.replace('\\', '\\\\').replace('"', '\\"').replace('\n', '\\n').replace('\r', '\\r').replace('\t', '\\t')
            return f'{key_part} "{content_escaped}"{suffix}'
        return match.group(0)
    
    # 匹配字段值缺少引号的情况：": 后跟着非引号文本，然后是 , 或 }
    # 注意：要避免匹配已经是字符串值的情况（前面有引号）
    json_str = re.sub(
        r'(":\s*)([^",\[\]{}]+?)([,\}])',
        fix_missing_quotes_in_field_value,
        json_str,
        flags=re.MULTILINE
    )
    
    # 移除尾随逗号（在对象和数组的最后一个元素后）
    json_str = re.sub(r',\s*}', '}', json_str)
    json_str = re.sub(r',\s*]', ']', json_str)

    # 🔴 关键兜底：自动补齐未闭合的字符串/括号（处理 LLM 截断输出）
    # - 如果字符串未闭合：补一个 "
    # - 如果 { [ 未闭合：按栈补齐对应的 } ]
    # 目标：让 json.loads 至少能解析出“部分有效结果”，而不是直接失败。
    stack = []
    in_string = False
    escape_next = False
    for ch in json_str:
        if escape_next:
            escape_next = False
            continue
        if ch == "\\":
            escape_next = True
            continue
        if ch == '"':
            in_string = not in_string
            continue
        if in_string:
            continue
        if ch == "{":
            stack.append("}")
        elif ch == "[":
            stack.append("]")
        elif ch in ("}", "]"):
            if stack and stack[-1] == ch:
                stack.pop()

    if in_string:
        json_str += '"'
    while stack:
        json_str += stack.pop()

    # 再做一次尾随逗号清理（补齐括号后可能出现 ,} ,]）
    json_str = re.sub(r',\s*}', '}', json_str)
    json_str = re.sub(r',\s*]', ']', json_str)
    
    return json_str.strip()


def safe_json_parse(
    text: str,
    default: Any = None,
    log_errors: bool = True
) -> Tuple[Any, Optional[str]]:
    """
    安全地解析JSON，提供详细的错误信息
    
    Args:
        text: 要解析的文本
        default: 解析失败时的默认值
        log_errors: 是否记录错误详情
        
    Returns:
        (解析结果, 错误信息)
        如果解析成功，错误信息为None
    """
    if not text:
        return default, "输入文本为空"
    
    # 步骤1: 提取JSON
    json_str = extract_json_from_text(text)
    if not json_str:
        error_msg = "无法从文本中提取JSON内容"
        if log_errors:
            error_msg += f"\n原始文本前500字符: {text[:500]}"
        return default, error_msg
    
    # 步骤2: 修复常见错误（多次尝试，逐步增强修复）
    max_attempts = 3
    last_error = None
    
    for attempt in range(max_attempts):
        try:
            json_str = fix_json_common_errors(json_str)
        except Exception as e:
            if log_errors and attempt == max_attempts - 1:
                return default, f"JSON修复失败: {str(e)}"
            continue
        
        # 步骤3: 尝试解析
        try:
            result = json.loads(json_str)
            return result, None
        except json.JSONDecodeError as e:
            # 特殊处理 "Extra data" 错误：尝试只解析第一个完整的JSON对象/数组
            if "Extra data" in str(e):
                try:
                    # 找到第一个完整的JSON结构
                    if json_str.strip().startswith('['):
                        # 数组：找到第一个完整的数组
                        bracket_count = 0
                        end_pos = -1
                        in_string = False
                        escape_next = False
                        for i, char in enumerate(json_str):
                            if escape_next:
                                escape_next = False
                                continue
                            if char == '\\':
                                escape_next = True
                                continue
                            if char == '"':
                                in_string = not in_string
                                continue
                            if in_string:
                                continue
                            if char == '[':
                                bracket_count += 1
                            elif char == ']':
                                bracket_count -= 1
                                if bracket_count == 0:
                                    end_pos = i
                                    break
                        if end_pos > 0:
                            json_str = json_str[:end_pos + 1]
                            result = json.loads(json_str)
                            return result, None
                    elif json_str.strip().startswith('{'):
                        # 对象：找到第一个完整的对象
                        brace_count = 0
                        end_pos = -1
                        in_string = False
                        escape_next = False
                        for i, char in enumerate(json_str):
                            if escape_next:
                                escape_next = False
                                continue
                            if char == '\\':
                                escape_next = True
                                continue
                            if char == '"':
                                in_string = not in_string
                                continue
                            if in_string:
                                continue
                            if char == '{':
                                brace_count += 1
                            elif char == '}':
                                brace_count -= 1
                                if brace_count == 0:
                                    end_pos = i
                                    break
                        if end_pos > 0:
                            json_str = json_str[:end_pos + 1]
                            result = json.loads(json_str)
                            return result, None
                except Exception as fix_error:
                    # 如果修复失败，继续原有逻辑
                    pass
            
            last_error = e
            if attempt < max_attempts - 1:
                # 如果还有尝试机会，进行更激进的修复
                error_pos = e.pos
                error_msg = str(e)
                
                # 特殊处理：未终止的字符串（Unterminated string）
                if "Unterminated string" in error_msg:
                    # 找到最近的字符串开始位置
                    before = json_str[:error_pos]
                    after = json_str[error_pos:]
                    
                    # 找到最近的未转义的双引号（字符串开始）
                    # 从错误位置向前查找，找到最近的未转义的双引号
                    last_quote_pos = -1
                    i = len(before) - 1
                    while i >= 0:
                        if before[i] == '"':
                            # 检查是否是转义的引号
                            if i == 0 or before[i-1] != '\\':
                                # 未转义的引号，检查是否是字符串开始（前面应该是冒号、逗号或左大括号）
                                if i > 0:
                                    prev_char = before[i-1]
                                    if prev_char in [':', ',', '{', '[', ' ', '\n', '\r', '\t']:
                                        last_quote_pos = i
                                        break
                                else:
                                    last_quote_pos = i
                                    break
                        i -= 1
                    
                    if last_quote_pos >= 0:
                        # 找到了字符串开始位置，现在需要找到字符串应该结束的位置
                        # 策略：在错误位置之后查找下一个可能的字符串结束位置
                        
                        # 查找下一个可能的结束位置
                        # 1. 查找下一个字段分隔符（逗号、右大括号、换行符等）
                        search_end = min(len(json_str), error_pos + 300)
                        next_separator = -1
                        for i in range(error_pos, search_end):
                            char = json_str[i]
                            # 查找字段分隔符：逗号、右大括号、右方括号
                            if char in [',', '}', ']']:
                                # 检查前面是否有换行符或空格（表示字段结束）
                                if i > 0:
                                    prev_char = json_str[i-1]
                                    if prev_char in ['\n', '\r', ' ', '\t'] or (prev_char == '"' and i > 1 and json_str[i-2] != '\\'):
                                        next_separator = i
                                        break
                                else:
                                    next_separator = i
                                    break
                        
                        if next_separator > error_pos:
                            # 在分隔符前插入结束引号
                            json_str = json_str[:next_separator] + '"' + json_str[next_separator:]
                        else:
                            # 如果找不到分隔符，查找下一个未转义的引号（可能是下一个字段的开始）
                            search_end = min(len(json_str), error_pos + 200)
                            next_quote_pos = -1
                            for i in range(error_pos, search_end):
                                if json_str[i] == '"' and (i == 0 or json_str[i-1] != '\\'):
                                    # 检查这个引号前面是否有换行符或空格（表示上一个字段结束）
                                    if i > 0 and json_str[i-1] in ['\n', '\r', ' ', '\t']:
                                        # 在当前位置前插入结束引号
                                        next_quote_pos = i
                                        break
                            
                            if next_quote_pos > error_pos:
                                # 在下一个引号前插入结束引号
                                json_str = json_str[:next_quote_pos] + '"' + json_str[next_quote_pos:]
                            else:
                                # 如果找不到，在错误位置后100个字符处插入结束引号
                                insert_pos = min(len(json_str), error_pos + 100)
                                json_str = json_str[:insert_pos] + '"' + json_str[insert_pos:]
                        
                        continue
                
                if error_pos > 0 and error_pos < len(json_str):
                    # 尝试在错误位置附近修复
                    before = json_str[:error_pos]
                    after = json_str[error_pos:]
                    
                    # 检查是否是Markdown链接格式导致的问题
                    # 匹配模式：`"text"](url)` 或 `"text"]` 
                    markdown_link_pattern = r'\"([^\"]+)\"\]\([^\)]*\)'
                    if re.search(markdown_link_pattern, before[-50:] + after[:50]):
                        # 移除Markdown链接格式，只保留文本
                        json_str = re.sub(markdown_link_pattern, r'"\1"', json_str)
                        continue
                    
                    # 检查是否是未转义的引号或特殊字符导致的问题
                    # 找到最近的字符串开始位置
                    last_quote = before.rfind('"')
                    if last_quote > 0:
                        # 检查是否在字符串内部
                        before_quote = before[:last_quote]
                        # 计算引号数量（奇数表示在字符串内部）
                        quote_count = before_quote.count('"') - before_quote.count('\\"')
                        if quote_count % 2 == 1:
                            # 在字符串内部，尝试转义错误位置的引号或特殊字符
                            if after.startswith('"'):
                                json_str = before + '\\"' + after[1:]
                            elif after.startswith('\n'):
                                json_str = before + '\\n' + after[1:]
                            elif after.startswith(']') or after.startswith(')'):
                                # 可能是Markdown格式的结束符，移除它
                                json_str = before + after[1:]
                            else:
                                # 尝试转义其他可能导致问题的字符
                                if len(after) > 0 and ord(after[0]) < 32:
                                    json_str = before + '\\u' + format(ord(after[0]), '04x') + after[1:]
                                else:
                                    # 如果无法确定，尝试移除问题字符
                                    json_str = before + after[1:] if len(after) > 1 else before
                            continue
            
            # 如果无法修复，返回错误
            if attempt == max_attempts - 1:
                error_msg = f"JSON解析失败: {str(last_error)}"
                if log_errors:
                    error_msg += f"\n错误位置: 行{last_error.lineno}, 列{last_error.colno}"
                    error_msg += f"\n问题JSON片段: {json_str[max(0, last_error.pos-150):last_error.pos+150]}"
                    # 添加更多上下文信息
                    error_msg += f"\n\n提示：请检查JSON字符串中是否包含未转义的特殊字符、Markdown格式或控制字符"
                return default, error_msg
    
    # 如果所有尝试都失败，返回最后一个错误
    if last_error:
        error_msg = f"JSON解析失败: {str(last_error)}"
        if log_errors:
            error_msg += f"\n错误位置: 行{last_error.lineno}, 列{last_error.colno}"
            error_msg += f"\n问题JSON片段: {json_str[max(0, last_error.pos-150):last_error.pos+150]}"
        return default, error_msg
    
    return default, "JSON解析失败：未知错误"


def validate_and_fix_priority(item: Dict[str, Any], priority_model: str) -> str:
    """
    根据分数和关键词强制修正优先级
    
    Args:
        item: 痛点分析项字典
        priority_model: 优先级模型（ICE或RICE）
        
    Returns:
        修正后的优先级（P0/P1/P2）
    """
    # 强制修正关键词检查（最高优先级）
    text = (item.get("pain_point", "") + " " + item.get("description", "")).lower()
    blocking_keywords = ["bug", "crash", "崩溃", "无法访问", "支付失败", "数据丢失", "安全漏洞"]
    mandatory_keywords = ["合规", "法务", "法律", "监管", "ceo指令", "老板要求", "sla"]
    
    if any(kw in text for kw in blocking_keywords + mandatory_keywords):
        return "P0"
    
    # 获取LLM计算的分数
    total_score = item.get("total_score")
    if total_score is None:
        # 如果没有total_score，尝试计算
        if priority_model.upper() == "ICE":
            ice_score = item.get("ice_score", {})
            if isinstance(ice_score, dict):
                impact = ice_score.get("impact", 5)
                confidence = ice_score.get("confidence", 5)
                ease = ice_score.get("ease", 5)
                total_score = impact * confidence * ease
        else:  # RICE
            rice_score = item.get("rice_score", {})
            if isinstance(rice_score, dict):
                reach = rice_score.get("reach", 0)
                impact = rice_score.get("impact", 1)
                confidence = rice_score.get("confidence", 0)
                effort = rice_score.get("effort", 1)
                if effort > 0:
                    # RICE公式: (Reach × Impact × Confidence) / Effort
                    # 注意：Confidence在RICE中是百分比(0-100)，需要转换为0-1
                    confidence_normalized = confidence / 100.0 if confidence > 1 else confidence
                    total_score = (reach * impact * confidence_normalized) / effort
                else:
                    total_score = 0
    
    # 强制修正分数映射
    if total_score is not None:
        if priority_model.upper() == "ICE":
            if total_score >= 700:
                return "P0"
            elif total_score >= 400:
                return "P1"
            else:
                return "P2"
        else:  # RICE
            if total_score >= 50:
                return "P0"
            elif total_score >= 10:
                return "P1"
            else:
                return "P2"
    
    # 如果无法计算，返回默认值
    return "P2"


def validate_pain_point_item(item: Dict[str, Any], priority_model: str) -> Tuple[Dict[str, Any], Optional[str]]:
    """
    验证并修复痛点分析项的数据格式
    
    Args:
        item: 痛点分析项字典
        priority_model: 优先级模型（ICE或RICE）
        
    Returns:
        (修复后的项, 错误信息)
    """
    if not isinstance(item, dict):
        return item, "项目不是字典类型"

    # 兼容字段别名（LLM 可能输出 camelCase / 大小写不一致 / 旧字段名）
    # 目的：降低“字段名不完全一致”导致整批痛点全部失败的概率
    normalized = dict(item)
    alias_map = {
        "painPoint": "pain_point",
        "pain_point_text": "pain_point",
        "rootCause": "root_cause",
        "rootcause": "root_cause",
        "root_reason": "root_cause",
        "scene": "scenario",
        "use_case": "scenario",
        "priorityLevel": "priority",
        "priority_level": "priority",
        "Priority": "priority",
        "totalScore": "total_score",
        "iceScore": "ice_score",
        "riceScore": "rice_score",
    }
    for src_key, dst_key in alias_map.items():
        if dst_key not in normalized and src_key in normalized:
            normalized[dst_key] = normalized.get(src_key)
        # 兼容大小写：如果 src_key 变体存在也映射
        if dst_key not in normalized and src_key.lower() in normalized:
            normalized[dst_key] = normalized.get(src_key.lower())
        if dst_key not in normalized and src_key.upper() in normalized:
            normalized[dst_key] = normalized.get(src_key.upper())
    
    # 必需字段检查（做“可恢复”的兜底）
    # - pain_point：必须存在，否则无法继续
    # - root_cause / scenario / priority：若缺失则补默认值，避免整批失败（后续仍可在前端看到并手动调整）
    pain_point = normalized.get("pain_point")
    if not pain_point or not str(pain_point).strip():
        return item, "缺少必需字段: pain_point"

    if not normalized.get("root_cause") or not str(normalized.get("root_cause")).strip():
        # 尽量从 description / analysis 等字段兜底
        fallback = normalized.get("description") or normalized.get("analysis") or ""
        normalized["root_cause"] = str(fallback).strip() or "待进一步分析（模型未返回root_cause）"

    if not normalized.get("scenario") or not str(normalized.get("scenario")).strip():
        fallback = normalized.get("scenario_desc") or normalized.get("context") or ""
        normalized["scenario"] = str(fallback).strip() or "待补充使用场景（模型未返回scenario）"

    # priority 缺失时，后续会基于规则强制修正；这里先给一个保底值
    if not normalized.get("priority") or not str(normalized.get("priority")).strip():
        normalized["priority"] = "P2"
    
    # 根据模型类型处理评分
    if priority_model.upper() == "ICE":
        # 确保ice_score存在且格式正确
        if "ice_score" not in normalized or not isinstance(normalized.get("ice_score"), dict):
            normalized["ice_score"] = {"impact": 5, "confidence": 5, "ease": 5}
        else:
            isc = normalized["ice_score"]
            for key in ["impact", "confidence", "ease"]:
                try:
                    isc[key] = max(1, min(10, int(isc.get(key, 5))))
                except (ValueError, TypeError):
                    isc[key] = 5
        
        # 计算total_score（如果不存在）
        if "total_score" not in normalized or normalized.get("total_score") is None:
            normalized["total_score"] = float(isc["impact"] * isc["confidence"] * isc["ease"])
        else:
            # 确保total_score是float类型
            try:
                normalized["total_score"] = float(normalized["total_score"])
            except (ValueError, TypeError):
                normalized["total_score"] = float(isc["impact"] * isc["confidence"] * isc["ease"])
        
        normalized["rice_score"] = None
    else:  # RICE
        # 确保rice_score存在且格式正确
        if "rice_score" not in normalized or not isinstance(normalized.get("rice_score"), dict):
            normalized["rice_score"] = {"reach": 50, "impact": 1, "confidence": 50, "effort": 1}
        else:
            rs = normalized["rice_score"]
            try:
                rs["reach"] = max(0, int(rs.get("reach", 50)))
                # RICE的impact应该是[3,2,1,0.5,0.25]之一，但为了兼容性，我们允许1-3的整数
                impact_val = rs.get("impact", 1)
                if isinstance(impact_val, float):
                    # 如果是0.5或0.25，保持原值
                    if impact_val in [0.5, 0.25]:
                        rs["impact"] = impact_val
                    else:
                        rs["impact"] = max(1, min(3, int(impact_val)))
                else:
                    rs["impact"] = max(1, min(3, int(impact_val)))
                rs["confidence"] = max(0, min(100, int(rs.get("confidence", 50))))
                rs["effort"] = max(1, int(rs.get("effort", 1)))
            except (ValueError, TypeError):
                rs["reach"] = 50
                rs["impact"] = 1
                rs["confidence"] = 50
                rs["effort"] = 1
        
        # 计算total_score（如果不存在）
        if "total_score" not in normalized or normalized.get("total_score") is None:
            rs = normalized["rice_score"]
            reach = rs.get("reach", 0)
            impact = rs.get("impact", 1)
            confidence = rs.get("confidence", 0)
            effort = rs.get("effort", 1)
            if effort > 0:
                normalized["total_score"] = float((reach * impact * confidence) / effort)
            else:
                normalized["total_score"] = 0.0
        else:
            # 确保total_score是float类型
            try:
                normalized["total_score"] = float(normalized["total_score"])
            except (ValueError, TypeError):
                rs = normalized["rice_score"]
                reach = rs.get("reach", 0)
                impact = rs.get("impact", 1)
                confidence = rs.get("confidence", 0)
                effort = rs.get("effort", 1)
                if effort > 0:
                    normalized["total_score"] = float((reach * impact * confidence) / effort)
                else:
                    normalized["total_score"] = 0.0
        
        normalized["ice_score"] = None
    
    # 强制修正优先级（基于规则）
    calculated_priority = validate_and_fix_priority(normalized, priority_model)
    original_priority = normalized.get("priority", "P2")
    
    # 如果LLM输出的优先级与规则计算的不一致，进行修正
    if original_priority != calculated_priority:
        normalized["priority"] = calculated_priority
        # 更新priority_reason
        if "priority_reason" not in normalized:
            normalized["priority_reason"] = f"规则修正：原优先级{original_priority}，根据规则修正为{calculated_priority}"
        else:
            normalized["priority_reason"] = normalized["priority_reason"] + f"（已修正为{calculated_priority}）"
    elif "priority_reason" not in item:
        # 如果优先级正确，但没有reason，添加一个
        normalized["priority_reason"] = f"规则判定：total_score={normalized.get('total_score', 0):.2f}，判定为{calculated_priority}"
    
    # 确保priority在有效范围内
    if normalized.get("priority") not in ["P0", "P1", "P2"]:
        normalized["priority"] = calculated_priority
    
    return normalized, None
