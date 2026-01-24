"""
生成技术报告PDF
"""
import os
import re
from pathlib import Path
from weasyprint import HTML
from io import BytesIO

def generate_technical_report(input_file: str = "TECHNICAL_REPORT_V2.md"):
    """生成技术报告PDF"""
    
    # 读取技术报告Markdown内容
    report_path = Path(__file__).parent / input_file
    if not report_path.exists():
        print(f"❌ 文件不存在: {report_path}")
        return None
    
    with open(report_path, 'r', encoding='utf-8') as f:
        report_content = f.read()
    
    # 将Markdown转换为HTML
    html_content = convert_markdown_to_html(report_content)
    
    # 生成PDF（使用带时间戳的文件名，避免权限问题）
    from datetime import datetime
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_path = Path(__file__).parent / f"技术报告_DeepSeek_PM_Agent_{timestamp}.pdf"
    pdf_file = BytesIO()
    HTML(string=html_content).write_pdf(pdf_file)
    pdf_file.seek(0)
    
    try:
        with open(output_path, 'wb') as f:
            f.write(pdf_file.read())
        print(f"✅ 技术报告已生成: {output_path}")
        return output_path
    except PermissionError:
        # 如果权限不足，尝试在当前工作目录生成
        output_path = Path.cwd() / f"技术报告_DeepSeek_PM_Agent_{timestamp}.pdf"
        with open(output_path, 'wb') as f:
            f.write(pdf_file.read())
        print(f"✅ 技术报告已生成（当前目录）: {output_path}")
        return output_path


def convert_markdown_to_html(markdown_text: str) -> str:
    """将Markdown转换为HTML"""
    
    html_template = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <title>DeepSeek PM Agent 技术报告</title>
    <style>
        @page {
            size: A4;
            margin: 2cm 1.5cm;
        }
        
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        
        body {
            font-family: "SimSun", "SimHei", "Microsoft YaHei", "PingFang SC", sans-serif;
            line-height: 1.8;
            color: #333;
            font-size: 11pt;
        }
        
        h1 {
            font-size: 24pt;
            color: #1a1a1a;
            margin-top: 1cm;
            margin-bottom: 0.5cm;
            font-weight: bold;
            text-align: center;
            border-bottom: 3px solid #007BFF;
            padding-bottom: 0.3cm;
        }
        
        h2 {
            font-size: 18pt;
            color: #2c3e50;
            margin-top: 1cm;
            margin-bottom: 0.5cm;
            font-weight: bold;
            border-bottom: 2px solid #CCCCCC;
            padding-bottom: 0.2cm;
        }
        
        h3 {
            font-size: 14pt;
            color: #34495e;
            margin-top: 0.8cm;
            margin-bottom: 0.4cm;
            font-weight: bold;
        }
        
        h4 {
            font-size: 12pt;
            color: #555;
            margin-top: 0.6cm;
            margin-bottom: 0.3cm;
            font-weight: bold;
        }
        
        p {
            margin-bottom: 0.5cm;
            text-align: justify;
        }
        
        ul, ol {
            margin-left: 1cm;
            margin-bottom: 0.5cm;
        }
        
        li {
            margin-bottom: 0.3cm;
        }
        
        code {
            background-color: #f4f4f4;
            padding: 0.1cm 0.2cm;
            border-radius: 3px;
            font-family: "Courier New", monospace;
            font-size: 10pt;
        }
        
        pre {
            background-color: #f4f4f4;
            padding: 0.5cm;
            border-radius: 5px;
            overflow-x: auto;
            margin-bottom: 0.5cm;
            font-family: "Courier New", monospace;
            font-size: 10pt;
            white-space: pre-wrap;
        }
        
        table {
            width: 100%;
            border-collapse: collapse;
            margin-bottom: 0.5cm;
        }
        
        th, td {
            border: 1px solid #ddd;
            padding: 0.3cm;
            text-align: left;
        }
        
        th {
            background-color: #f8f9fa;
            font-weight: bold;
        }
    </style>
</head>
<body>
"""
    
    # 处理Markdown内容
    lines = markdown_text.split('\n')
    in_code_block = False
    code_block_content = []
    in_list = False
    list_type = None
    body_content = []
    
    for line in lines:
        # 代码块处理
        if line.startswith('```'):
            if in_code_block:
                # 结束代码块
                body_content.append(f'<pre><code>{html_escape("".join(code_block_content))}</code></pre>')
                code_block_content = []
                in_code_block = False
            else:
                # 开始代码块
                in_code_block = True
            continue
        
        if in_code_block:
            code_block_content.append(line + '\n')
            continue
        
        # 标题处理
        if line.startswith('# '):
            if in_list:
                body_content.append(f'</{list_type}>')
                in_list = False
            body_content.append(f'<h1>{html_escape(line[2:].strip())}</h1>')
        elif line.startswith('## '):
            if in_list:
                body_content.append(f'</{list_type}>')
                in_list = False
            body_content.append(f'<h2>{html_escape(line[3:].strip())}</h2>')
        elif line.startswith('### '):
            if in_list:
                body_content.append(f'</{list_type}>')
                in_list = False
            body_content.append(f'<h3>{html_escape(line[4:].strip())}</h3>')
        elif line.startswith('#### '):
            if in_list:
                body_content.append(f'</{list_type}>')
                in_list = False
            body_content.append(f'<h4>{html_escape(line[5:].strip())}</h4>')
        # 无序列表
        elif re.match(r'^[-*] (.+)$', line):
            if not in_list or list_type != 'ul':
                if in_list:
                    body_content.append(f'</{list_type}>')
                body_content.append('<ul>')
                in_list = True
                list_type = 'ul'
            content = re.sub(r'^[-*] (.+)$', r'\1', line)
            body_content.append(f'<li>{process_inline_formatting(content)}</li>')
        # 有序列表
        elif re.match(r'^\d+\. (.+)$', line):
            if not in_list or list_type != 'ol':
                if in_list:
                    body_content.append(f'</{list_type}>')
                body_content.append('<ol>')
                in_list = True
                list_type = 'ol'
            content = re.sub(r'^\d+\. (.+)$', r'\1', line)
            body_content.append(f'<li>{process_inline_formatting(content)}</li>')
        # 空行
        elif line.strip() == '':
            if in_list:
                body_content.append(f'</{list_type}>')
                in_list = False
            body_content.append('<br>')
        # 普通段落
        else:
            if in_list:
                body_content.append(f'</{list_type}>')
                in_list = False
            if line.strip():
                body_content.append(f'<p>{process_inline_formatting(line)}</p>')
    
    if in_list:
        body_content.append(f'</{list_type}>')
    
    html = html_template + '\n'.join(body_content) + '\n</body>\n</html>'
    
    return html


def process_inline_formatting(text: str) -> str:
    """处理行内格式（粗体、代码、链接等）"""
    # 使用占位符保护Markdown格式标记，避免在转义时被破坏
    placeholders = {}
    placeholder_counter = 0
    
    # 保护粗体标记 **text**
    def protect_bold(match):
        nonlocal placeholder_counter
        key = f"__PLACEHOLDER_BOLD_{placeholder_counter}__"
        placeholder_counter += 1
        placeholders[key] = ('bold', match.group(1))  # 保存内容和类型
        return key
    text = re.sub(r'\*\*(.+?)\*\*', protect_bold, text)
    
    # 保护代码标记 `code`
    def protect_code(match):
        nonlocal placeholder_counter
        key = f"__PLACEHOLDER_CODE_{placeholder_counter}__"
        placeholder_counter += 1
        placeholders[key] = ('code', match.group(1))  # 保存内容和类型
        return key
    text = re.sub(r'`([^`]+)`', protect_code, text)
    
    # 转义HTML特殊字符（现在文本中已经没有Markdown标记了）
    text = html_escape(text)
    
    # 恢复占位符并转换为HTML标签
    for placeholder, (format_type, content) in placeholders.items():
        # content已经被转义过了，直接使用
        if format_type == 'bold':
            text = text.replace(placeholder, f'<strong>{content}</strong>')
        elif format_type == 'code':
            text = text.replace(placeholder, f'<code>{content}</code>')
    
    return text


def html_escape(text: str) -> str:
    """转义HTML特殊字符"""
    text = text.replace('&', '&amp;')
    text = text.replace('<', '&lt;')
    text = text.replace('>', '&gt;')
    text = text.replace('"', '&quot;')
    text = text.replace("'", '&#39;')
    return text


if __name__ == "__main__":
    import sys
    input_file = sys.argv[1] if len(sys.argv) > 1 else "TECHNICAL_REPORT_V2.md"
    generate_technical_report(input_file)
