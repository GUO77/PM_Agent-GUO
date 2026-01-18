"""
DeepSeek PM Agent - 数据处理工具
处理多种输入格式：JSON, Excel, Word, PDF
"""

import json
import pandas as pd
from pathlib import Path
from typing import Union, Dict, Any
from docx import Document as DocxDocument
import PyPDF2
from .models import InputData, FeedbackItem, ProductInfo


class DataProcessor:
    """多格式数据处理器"""
    
    @staticmethod
    def load_json(file_path: Union[str, Path]) -> InputData:
        """
        加载JSON文件
        
        Args:
            file_path: JSON文件路径
        
        Returns:
            InputData对象
        """
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        return DataProcessor._parse_dict_to_input_data(data)
    
    @staticmethod
    def load_excel(file_path: Union[str, Path], sheet_name: str = 0) -> InputData:
        """
        加载Excel文件
        
        Args:
            file_path: Excel文件路径
            sheet_name: 工作表名称或索引
        
        Returns:
            InputData对象
        
        Excel格式要求：
        - 第一行为表头
        - 必需列：id, source, content
        - 可选列：user_level, timestamp
        """
        df = pd.read_excel(file_path, sheet_name=sheet_name)
        
        # 数据清洗
        df = df.dropna(subset=['content'])  # 删除内容为空的行
        df = df.fillna('')  # 其他空值填充为空字符串
        
        # 构建反馈数据
        feedback_data = []
        for _, row in df.iterrows():
            feedback_item = FeedbackItem(
                id=str(row.get('id', f'F{len(feedback_data)+1:03d}')),
                source=str(row.get('source', '未知来源')),
                user_level=str(row.get('user_level', '普通用户')),
                content=str(row.get('content', '')),
                timestamp=str(row.get('timestamp', ''))
            )
            feedback_data.append(feedback_item)
        
        # 尝试从Excel中获取产品信息（如果有专门的sheet）
        # 兼容处理：支持 product_name 和 name 两种列名
        product_name = '未命名产品'
        if 'product_name' in df.columns:
            try:
                product_name = str(df['product_name'].iloc[0]) if len(df) > 0 else '未命名产品'
            except (IndexError, KeyError):
                product_name = '未命名产品'
        elif 'name' in df.columns:
            try:
                product_name = str(df['name'].iloc[0]) if len(df) > 0 else '未命名产品'
            except (IndexError, KeyError):
                product_name = '未命名产品'
        
        product_info = ProductInfo(
            name=product_name,
            description='从Excel导入的反馈数据',
            mode='ToC'
        )
        
        return InputData(
            product_info=product_info,
            feedback_data=feedback_data
        )
    
    @staticmethod
    def load_word(file_path: Union[str, Path]) -> InputData:
        """
        加载Word文档
        
        Args:
            file_path: Word文件路径
        
        Returns:
            InputData对象
        
        Word格式要求：
        - 每个段落视为一条反馈
        - 支持表格格式（第一行为表头）
        """
        doc = DocxDocument(file_path)
        feedback_data = []
        
        # 处理表格（如果存在）
        if doc.tables:
            for table in doc.tables:
                headers = [cell.text.strip().lower() for cell in table.rows[0].cells]
                
                for row in table.rows[1:]:  # 跳过表头
                    row_data = {headers[i]: cell.text.strip() for i, cell in enumerate(row.cells)}
                    
                    if 'content' in row_data and row_data['content']:
                        feedback_item = FeedbackItem(
                            id=row_data.get('id', f'F{len(feedback_data)+1:03d}'),
                            source=row_data.get('source', 'Word文档'),
                            user_level=row_data.get('user_level', '普通用户'),
                            content=row_data['content'],
                            timestamp=row_data.get('timestamp', '')
                        )
                        feedback_data.append(feedback_item)
        
        # 如果没有表格，处理段落
        if not feedback_data:
            for i, para in enumerate(doc.paragraphs):
                text = para.text.strip()
                if text and len(text) > 10:  # 过滤太短的段落
                    feedback_item = FeedbackItem(
                        id=f'F{i+1:03d}',
                        source='Word文档',
                        user_level='普通用户',
                        content=text,
                        timestamp=''
                    )
                    feedback_data.append(feedback_item)
        
        product_info = ProductInfo(
            name='从Word导入的产品',
            description='Word文档中的用户反馈',
            mode='ToC'
        )
        
        return InputData(
            product_info=product_info,
            feedback_data=feedback_data
        )
    
    @staticmethod
    def load_pdf(file_path: Union[str, Path]) -> InputData:
        """
        加载PDF文件
        
        Args:
            file_path: PDF文件路径
        
        Returns:
            InputData对象
        """
        feedback_data = []
        
        with open(file_path, 'rb') as file:
            pdf_reader = PyPDF2.PdfReader(file)
            
            full_text = []
            for page in pdf_reader.pages:
                text = page.extract_text()
                if text:
                    full_text.append(text)
            
            # 按段落或换行符分割
            all_text = '\n'.join(full_text)
            paragraphs = [p.strip() for p in all_text.split('\n\n') if p.strip()]
            
            # 过滤和清洗
            for i, para in enumerate(paragraphs):
                if len(para) > 20:  # 过滤太短的段落
                    feedback_item = FeedbackItem(
                        id=f'F{i+1:03d}',
                        source='PDF文档',
                        user_level='普通用户',
                        content=para,
                        timestamp=''
                    )
                    feedback_data.append(feedback_item)
        
        product_info = ProductInfo(
            name='从PDF导入的产品',
            description='PDF文档中的用户反馈',
            mode='ToC'
        )
        
        return InputData(
            product_info=product_info,
            feedback_data=feedback_data
        )
    
    @staticmethod
    def _parse_dict_to_input_data(data: Dict[str, Any]) -> InputData:
        """
        将字典转换为InputData对象
        
        Args:
            data: 原始数据字典
        
        Returns:
            InputData对象
        """
        # 解析产品信息
        product_info_dict = data.get('product_info', {})
        
        # 兼容处理：如果 product_info_dict 是字符串或其他类型
        if not isinstance(product_info_dict, dict):
            product_info_dict = {}
        
        # 兼容处理：支持 product_name 和 name 两种键名
        product_name = product_info_dict.get('name') or product_info_dict.get('product_name') or '未命名产品'
        
        product_info = ProductInfo(
            name=product_name,
            description=product_info_dict.get('description', ''),
            mode=product_info_dict.get('mode', 'ToC')
        )
        
        # 解析反馈数据
        feedback_list = data.get('feedback_data', [])
        feedback_data = [FeedbackItem(**item) for item in feedback_list]
        
        return InputData(
            product_info=product_info,
            feedback_data=feedback_data
        )
    
    @staticmethod
    def auto_load(file_path: Union[str, Path]) -> InputData:
        """
        根据文件扩展名自动选择加载方法
        
        Args:
            file_path: 文件路径
        
        Returns:
            InputData对象
        """
        path = Path(file_path)
        suffix = path.suffix.lower()
        
        loaders = {
            '.json': DataProcessor.load_json,
            '.xlsx': DataProcessor.load_excel,
            '.xls': DataProcessor.load_excel,
            '.docx': DataProcessor.load_word,
            '.doc': DataProcessor.load_word,
            '.pdf': DataProcessor.load_pdf
        }
        
        loader = loaders.get(suffix)
        if not loader:
            raise ValueError(f"不支持的文件格式: {suffix}")
        
        return loader(file_path)
    
    @staticmethod
    def preprocess_feedback(
        feedback_data: list[FeedbackItem],
        min_length: int = 10,
        remove_duplicates: bool = True
    ) -> list[FeedbackItem]:
        """
        预处理反馈数据
        
        Args:
            feedback_data: 原始反馈数据
            min_length: 最小内容长度
            remove_duplicates: 是否去重
        
        Returns:
            清洗后的反馈数据
        """
        processed = []
        seen_contents = set()
        
        for item in feedback_data:
            # 过滤太短的内容
            if len(item.content.strip()) < min_length:
                continue
            
            # 去重
            if remove_duplicates:
                content_normalized = item.content.strip().lower()
                if content_normalized in seen_contents:
                    continue
                seen_contents.add(content_normalized)
            
            processed.append(item)
        
        return processed


# 便捷函数
def load_feedback_data(file_path: Union[str, Path]) -> InputData:
    """
    便捷函数：加载任意格式的反馈数据
    
    Args:
        file_path: 文件路径
    
    Returns:
        InputData对象
    """
    return DataProcessor.auto_load(file_path)
