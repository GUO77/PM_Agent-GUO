"""
DeepSeek PM Agent - PDF生成器
使用Jinja2模板和WeasyPrint生成精美的PDF报告
"""

from jinja2 import Template
from weasyprint import HTML, CSS
from io import BytesIO
from datetime import datetime
from .models import FinalOutput, PainPointAnalysis, FunctionalRequirement
from typing import Optional
import re


# HTML模板（内嵌CSS）
HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <title>{{ title }}</title>
    <style>
        @page {
            size: A4;
            margin: 2cm 1.5cm;
            @bottom-center {
                content: "第 " counter(page) " 页 / 共 " counter(pages) " 页";
                font-size: 10px;
                color: #666;
            }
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
            min-height: 100vh; /* 强制body高度为视口高度 */
            margin: 0; /* 清除默认边距 */
            padding: 0; /* 清除默认内边距 */
        }
        
        .cover {
            page-break-after: always;
            text-align: center;
            display: flex;
            flex-direction: column;
            justify-content: center; /* 垂直居中（核心） */
            align-items: center; /* 水平居中 */
            min-height: 100vh; /* 确保容器占满页面高度 */
            height: 100vh; /* 兼容不同PDF生成库 */
            padding: 0;
            margin: 0;
            /* 额外修复：防止内容被页边距挤压 */
            padding-top: 1cm; /* 适配A4页边距（2cm上边距） */
            padding-bottom: 1cm;
        }
        
        .cover h1 {
            font-size: 32pt;
            color: #1a1a1a;
            margin-bottom: 1cm;
            font-weight: bold;
            text-align: center;
        }
        
        .cover .subtitle {
            font-size: 14pt;
            color: #666;
            margin-bottom: 0.5cm;
            text-align: center;
        }
        
        .cover .mode-badge {
            display: inline-block;
            padding: 0.2cm 0.6cm;
            background-color: #007BFF;
            color: white;
            border-radius: 4px;
            font-size: 12pt;
            font-weight: bold;
            margin: 0.3cm 0;
        }
        
        .cover .divider {
            display: none;  /* 删除封面蓝色横线 */
        }
        
        .cover .meta {
            font-size: 12pt;
            color: #999;
            margin-top: 1.5cm; /* 调整间距，配合垂直居中 */
            text-align: center;
        }
        
        .cover .meta p {
            text-align: center;
            margin: 0.3cm 0;
        }
        
        .section {
            page-break-before: auto;
            margin-bottom: 1.5cm;
        }
        
        h2 {
            font-size: 18pt;
            color: #2c3e50;
            border-bottom: 2px solid #CCCCCC;  /* 改为灰色 */
            padding-bottom: 0.3cm;
            margin-top: 1cm;
            margin-bottom: 0.8cm;
            font-weight: bold;
        }
        
        h3 {
            font-size: 14pt;
            color: #34495e;
            margin-top: 0.8cm;
            margin-bottom: 0.5cm;
            font-weight: bold;
        }
        
        h4 {
            font-size: 12pt;
            color: #555;
            margin-top: 0.6cm;
            margin-bottom: 0.4cm;
            font-weight: bold;
        }
        
        p {
            margin-bottom: 0.5cm;
            text-align: justify;
        }
        
        .highlight-box {
            background-color: #f8f9fa;
            border-left: 4px solid #3498db;
            padding: 0.5cm;
            margin: 0.5cm 0;
        }
        
        .priority-p0 {
            background-color: #fee;
            border-left-color: #e74c3c;
        }
        
        .priority-p1 {
            background-color: #fff4e6;
            border-left-color: #f39c12;
        }
        
        .priority-p2 {
            background-color: #e8f5e9;
            border-left-color: #27ae60;
        }
        
        .badge {
            display: inline-block;
            padding: 0.1cm 0.3cm;
            border-radius: 3px;
            font-size: 9pt;
            font-weight: bold;
            margin-right: 0.3cm;
        }
        
        .badge-p0 { background-color: #e74c3c; color: white; }
        .badge-p1 { background-color: #f39c12; color: white; }
        .badge-p2 { background-color: #27ae60; color: white; }
        .badge-toc { background-color: #3498db; color: white; }
        .badge-tob { background-color: #9b59b6; color: white; }
        
        table {
            width: 100%;
            border-collapse: collapse;
            margin: 0.8cm 0;
            font-size: 10pt;
        }
        
        table th {
            background-color: #34495e;
            color: white;
            padding: 0.3cm;
            text-align: left;
            font-weight: bold;
        }
        
        table td {
            border: 1px solid #ddd;
            padding: 0.3cm;
            vertical-align: top;
        }
        
        table tr:nth-child(even) {
            background-color: #f9f9f9;
        }
        
        ul, ol {
            margin-left: 1cm;
            margin-bottom: 0.5cm;
        }
        
        li {
            margin-bottom: 0.3cm;
        }
        
        .metric-item {
            display: inline-block;
            background-color: #ecf0f1;
            padding: 0.2cm 0.4cm;
            margin: 0.1cm;
            border-radius: 3px;
            font-size: 10pt;
        }
        
        .footer-note {
            margin-top: 2cm;
            padding-top: 0.5cm;
            border-top: 1px solid #ddd;
            font-size: 9pt;
            color: #999;
            text-align: center;
        }
    </style>
</head>
<body>
    <!-- 封面 -->
    <div class="cover">
        <h1>{{ prd_title }}</h1>
        <div class="subtitle">产品需求文档 (PRD)</div>
        <div class="mode-badge">{{ product_mode }}</div>
        <div class="divider"></div>
        <div class="meta">
            <p>生成时间：{{ generation_time }}</p>
            <p>由 DeepSeek PM Agent 自动生成</p>
        </div>
    </div>
    
    <!-- 目录 -->
    <div class="section">
        <h2>目录</h2>
        <ol>
            <li>执行摘要</li>
            <li>需求背景</li>
            <li>痛点分析</li>
            <li>用户故事</li>
            <li>功能需求清单</li>
            <li>验收标准</li>
            <li>数据指标</li>
        </ol>
    </div>
    
    <!-- 执行摘要 -->
    <div class="section">
        <h2>执行摘要</h2>
        <p>本文档由DeepSeek PM Agent基于{{ feedback_count }}条用户反馈自动生成，采用<strong>{{ product_mode }}</strong>产品思维模式进行分析。</p>
        <p>识别出<strong>{{ pain_point_count }}</strong>个核心痛点，其中P0级别{{ p0_count }}个，P1级别{{ p1_count }}个，P2级别{{ p2_count }}个。</p>
    </div>
    
    <!-- 需求背景 -->
    <div class="section">
        <h2>需求背景</h2>
        {% if prd.background_structured %}
        <div class="highlight-box">
            <h3>问题描述</h3>
            <p style="white-space: pre-line;">{{ prd.background_structured.problem | format_background_text }}</p>
        </div>
        <div class="highlight-box">
            <h3>业务影响</h3>
            <p style="white-space: pre-line;">{{ prd.background_structured.impact | format_background_text }}</p>
        </div>
        <div class="highlight-box">
            <h3>数据支撑</h3>
            <p style="white-space: pre-line;">{{ prd.background_structured.data | format_background_text }}</p>
            <p style="font-size: 9pt; color: #666; margin-top: 0.3cm;">
                <strong>数据来源：</strong>{{ prd.background_structured.data_source }}
            </p>
        </div>
        {% else %}
        <p style="white-space: pre-line;">{{ prd.background | format_background_text }}</p>
        {% endif %}
    </div>
    
    <!-- 用户故事 -->
    <div class="section">
        <h2>用户故事</h2>
        {% if prd.user_stories_structured and prd.user_stories_structured|length > 0 %}
        <ol>
        {% for story in prd.user_stories_structured %}
            <li>
                <strong>[{{ story.priority }}]</strong> {{ story.story }}
                {% if story.related_pain_point_id %}
                <span style="font-size: 9pt; color: #666;">（关联痛点：{{ story.related_pain_point_id }}）</span>
                {% endif %}
            </li>
        {% endfor %}
        </ol>
        {% else %}
        <ul>
        {% for story in prd.user_stories %}
            <li>{{ story }}</li>
        {% endfor %}
        </ul>
        {% endif %}
    </div>
    
    <!-- 功能需求 -->
    <div class="section">
        <h2>功能需求清单</h2>
        <table>
            <thead>
                <tr>
                    <th style="width: 8%;">ID</th>
                    <th style="width: 25%;">需求</th>
                    <th style="width: 10%;">类型</th>
                    <th style="width: 10%;">优先级</th>
                </tr>
            </thead>
            <tbody>
            {% for req in prd.functional_requirements %}
                <tr>
                    <td style="font-family: monospace; font-size: 9pt; color: #007BFF; font-weight: 500;">{{ req.id }}</td>
                    <td>
                        <p style="font-weight: 600; font-size: 10pt; margin-bottom: 0.2cm;">{{ req.name }}</p>
                        <!-- 描述：支持输入/处理/输出格式 -->
                        <div style="font-size: 9pt; color: #666; margin-bottom: 0.3cm;">
                            {% if '输入：' in req.description or '处理：' in req.description or '输出：' in req.description %}
                                {% set desc_parts = req.description.split('输入：') %}
                                {% if desc_parts|length > 1 %}
                                    <p style="margin: 0.1cm 0;"><strong>输入：</strong>{{ desc_parts[1].split('处理：')[0] }}</p>
                                    {% if '处理：' in req.description %}
                                        {% set process_parts = desc_parts[1].split('处理：') %}
                                        {% if process_parts|length > 1 %}
                                            <p style="margin: 0.1cm 0;"><strong>处理：</strong>{{ process_parts[1].split('输出：')[0] }}</p>
                                            {% if '输出：' in req.description %}
                                                {% set output_parts = process_parts[1].split('输出：') %}
                                                {% if output_parts|length > 1 %}
                                                    <p style="margin: 0.1cm 0;"><strong>输出：</strong>{{ output_parts[1] }}</p>
                                                {% endif %}
                                            {% endif %}
                                        {% endif %}
                                    {% endif %}
                                {% else %}
                                    <p>{{ req.description | clean_html }}</p>
                                {% endif %}
                            {% else %}
                                <p>{{ req.description | clean_html }}</p>
                            {% endif %}
                        </div>
                        <!-- 验收标准：支持Gherkin语法 -->
                        {% if req.acceptance_criteria and req.acceptance_criteria|length > 0 %}
                        <div style="margin-top: 0.3cm; padding-top: 0.3cm; border-top: 1px solid #ddd;">
                            <p style="font-size: 9pt; font-weight: 600; margin-bottom: 0.2cm;">验收标准:</p>
                            <div style="font-size: 8pt; color: #666;">
                                {% for criteria in req.acceptance_criteria %}
                                    {% set cleaned = criteria | clean_html %}
                                    {% if 'Given' in cleaned or 'When' in cleaned or 'Then' in cleaned %}
                                        <div style="margin-bottom: 0.2cm; padding-left: 0.3cm; border-left: 2px solid #007BFF;">
                                            {% for line in cleaned.split('\n') %}
                                                {% if line.strip() %}
                                                    {% if 'Given' in line %}
                                                        <p style="margin: 0.05cm 0;"><strong style="color: #007BFF;">Given</strong> {{ line.replace('Given', '').replace('given', '').strip() }}</p>
                                                    {% elif 'When' in line %}
                                                        <p style="margin: 0.05cm 0;"><strong style="color: #007BFF;">When</strong> {{ line.replace('When', '').replace('when', '').strip() }}</p>
                                                    {% elif 'Then' in line %}
                                                        <p style="margin: 0.05cm 0;"><strong style="color: #007BFF;">Then</strong> {{ line.replace('Then', '').replace('then', '').strip() }}</p>
                                                    {% else %}
                                                        <p style="margin: 0.05cm 0;">{{ line.strip() }}</p>
                                                    {% endif %}
                                                {% endif %}
                                            {% endfor %}
                                        </div>
                                    {% else %}
                                        <p style="margin: 0.1cm 0;">{{ loop.index }}、{{ cleaned }}</p>
                                    {% endif %}
                                {% endfor %}
                            </div>
                        </div>
                        {% endif %}
                        <!-- 关联信息 -->
                        {% if req.related_user_story_id is not none or req.related_pain_point_id or (req.dependencies and req.dependencies|length > 0) %}
                        <div style="margin-top: 0.3cm; padding-top: 0.3cm; border-top: 1px solid #ddd; font-size: 8pt; color: #666;">
                            {% if req.related_user_story_id is not none %}<span>用户故事: #{{ req.related_user_story_id + 1 }}</span>{% endif %}
                            {% if req.related_pain_point_id %}<span> 痛点: {{ req.related_pain_point_id }}</span>{% endif %}
                            {% if req.dependencies and req.dependencies|length > 0 %}<span> 依赖: {{ req.dependencies|join(', ') }}</span>{% endif %}
                        </div>
                        {% endif %}
                    </td>
                    <td>
                        <span style="display: inline-block; padding: 0.1cm 0.3cm; border-radius: 3px; font-size: 9pt; font-weight: 500; {% if req.type == '非功能性' %}background-color: #e9d5ff; color: #7c3aed;{% else %}background-color: #dbeafe; color: #1e40af;{% endif %}">{{ req.type or '功能性' }}</span>
                    </td>
                    <td>
                        <span class="badge badge-{{ req.priority.lower() }}">{{ req.priority }}</span>
                    </td>
                </tr>
            {% endfor %}
            </tbody>
        </table>
    </div>
    
    <!-- 验收标准 -->
    <div class="section">
        <h2>验收标准</h2>
        {% if prd.acceptance_criteria_structured and prd.acceptance_criteria_structured|length > 0 %}
        <h3>总体验收标准</h3>
        <ol>
        {% for criterion in prd.acceptance_criteria_structured %}
            {% if criterion.is_global %}
            <li>
                <strong>[{{ criterion.priority }}]</strong> {{ criterion.criterion | clean_html }}
            </li>
            {% endif %}
        {% endfor %}
        </ol>
        <h3>功能级验收标准</h3>
        <p style="font-size: 10pt; color: #666;">功能级验收标准已在功能需求清单中列出，此处不再重复。</p>
        {% else %}
        <h3>总体验收标准</h3>
        <ol>
        {% for criteria in prd.acceptance_criteria %}
            <li>{{ criteria | clean_html }}</li>
        {% endfor %}
        </ol>
        {% endif %}
    </div>
    
    <!-- 数据指标 -->
    {% if prd.data_metrics %}
    <div class="section">
        <h2>数据指标</h2>
        <p>需要跟踪以下关键指标：</p>
        <p style="white-space: pre-line;">{{ prd.data_metrics | format_data_metrics }}</p>
    </div>
    {% endif %}
    
    <!-- 页脚 -->
    <div class="footer-note">
        <p>本文档由 DeepSeek PM Agent 自动生成 | 生成时间：{{ generation_time }}</p>
        <p>建议与实际业务需求结合后使用</p>
    </div>
</body>
</html>
"""


def clean_html(text: str) -> str:
    """去除HTML标签和Markdown格式"""
    if not text:
        return ""
    text = str(text)
    # 去除HTML标签
    text = re.sub(r'<[^>]*>', '', text)
    # 去除Markdown链接格式 [text](url)
    text = re.sub(r'\[([^\]]+)\]\([^\)]+\)', r'\1', text)
    # 去除Markdown图片格式 ![alt](url)
    text = re.sub(r'!\[([^\]]*)\]\([^\)]+\)', r'\1', text)
    return text


def format_background_text(text: str) -> str:
    """格式化背景文本，每个标号前换行"""
    if not text:
        return ""
    # 去除HTML标签
    text = clean_html(text)
    # 匹配数字+标点（如"1、"、"1."、"1、"等）并在前面添加换行
    text = re.sub(r'(\d+[、。\.])', r'\n\1', text)
    # 去除开头的换行
    text = text.lstrip('\n')
    # 将多个连续换行合并为一个
    text = re.sub(r'\n+', '\n', text)
    return text


def format_data_metrics(metrics: list) -> str:
    """格式化数据指标，每条有标号并换行"""
    if not metrics:
        return ""
    result = []
    for idx, metric in enumerate(metrics, 1):
        result.append(f"{idx}、{metric}")
    return "\n".join(result)


class PDFGenerator:
    """PDF生成器类"""
    
    def __init__(self):
        """初始化PDF生成器"""
        # 创建模板环境并注册过滤器
        from jinja2 import Environment, BaseLoader
        env = Environment(loader=BaseLoader())
        env.filters['clean_html'] = clean_html
        env.filters['format_background_text'] = format_background_text
        env.filters['format_data_metrics'] = format_data_metrics
        # 确保过滤器在全局可用
        env.globals['clean_html'] = clean_html
        env.globals['format_background_text'] = format_background_text
        env.globals['format_data_metrics'] = format_data_metrics
        self.template = env.from_string(HTML_TEMPLATE)
        self.env = env  # 保存环境引用
    
    def generate(
        self, 
        output: FinalOutput,
        feedback_count: int = 0
    ) -> bytes:
        """
        生成PDF文件
        
        Args:
            output: 最终输出数据
            feedback_count: 反馈数量
        
        Returns:
            PDF文件的字节流
        """
        # 统计优先级分布
        p0_count = sum(1 for a in output.analysis_summary if a.priority.upper() == "P0")
        p1_count = sum(1 for a in output.analysis_summary if a.priority.upper() == "P1")
        p2_count = sum(1 for a in output.analysis_summary if a.priority.upper() == "P2")
        
        # 确定模式类别（用于样式）
        mode_class = "toc" if output.product_mode == "ToC" else "tob"
        
        # 渲染HTML
        html_content = self.template.render(
            title=output.generated_prd.title,
            prd_title=output.generated_prd.title,
            product_mode=output.product_mode,
            mode_class=mode_class,
            generation_time=datetime.now().strftime("%Y年%m月%d日 %H:%M"),
            feedback_count=feedback_count,
            pain_point_count=len(output.analysis_summary),
            p0_count=p0_count,
            p1_count=p1_count,
            p2_count=p2_count,
            analyses=output.analysis_summary,
            prd=output.generated_prd
        )
        
        # 生成PDF
        pdf_file = BytesIO()
        HTML(string=html_content).write_pdf(pdf_file)
        pdf_file.seek(0)
        
        return pdf_file.read()
    
    def save_to_file(
        self, 
        output: FinalOutput, 
        filename: str = "prd_report.pdf",
        feedback_count: int = 0
    ):
        """
        生成并保存PDF到文件
        
        Args:
            output: 最终输出数据
            filename: 输出文件名
            feedback_count: 反馈数量
        """
        pdf_bytes = self.generate(output, feedback_count)
        
        with open(filename, "wb") as f:
            f.write(pdf_bytes)
        
        return filename


def generate_pdf_bytes(output: FinalOutput, feedback_count: int = 0) -> bytes:
    """
    便捷函数：直接生成PDF字节流
    
    Args:
        output: 最终输出数据
        feedback_count: 反馈数量
    
    Returns:
        PDF字节流
    """
    generator = PDFGenerator()
    return generator.generate(output, feedback_count)
