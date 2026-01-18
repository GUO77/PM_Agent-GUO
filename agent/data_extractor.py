"""
数据提取工具 - 从用户上传的文件中提取真实业务数据
"""
import re
import pandas as pd
from typing import Dict, List, Optional, Any
from pathlib import Path


class DataExtractor:
    """从用户数据中提取业务指标"""
    
    @staticmethod
    def extract_metrics_from_excel(file_path: str) -> Dict[str, Any]:
        """
        从Excel文件中提取业务指标
        
        支持的指标类型：
        - 留存率（retention_rate）
        - 流失率（churn_rate）
        - 用户行为指标（user_behavior）
        - 其他数值型指标
        """
        metrics = {
            "retention_rate": None,
            "churn_rate": None,
            "user_behavior": {},
            "other_metrics": {},
            "data_source": "Excel文件"
        }
        
        try:
            # 尝试读取所有sheet
            excel_file = pd.ExcelFile(file_path)
            
            for sheet_name in excel_file.sheet_names:
                df = pd.read_excel(file_path, sheet_name=sheet_name)
                
                # 查找包含"留存"、"流失"等关键词的列
                for col in df.columns:
                    col_lower = str(col).lower()
                    
                    # 留存率
                    if "留存" in col_lower or "retention" in col_lower:
                        # 尝试提取数值
                        for val in df[col].dropna():
                            if isinstance(val, (int, float)) and 0 <= val <= 1:
                                metrics["retention_rate"] = float(val)
                                break
                    
                    # 流失率
                    elif "流失" in col_lower or "churn" in col_lower:
                        for val in df[col].dropna():
                            if isinstance(val, (int, float)) and 0 <= val <= 1:
                                metrics["churn_rate"] = float(val)
                                break
                    
                    # 其他数值型指标
                    elif df[col].dtype in ['int64', 'float64']:
                        col_name = str(col)
                        if col_name not in metrics["other_metrics"]:
                            # 取平均值或最后一个值
                            values = df[col].dropna()
                            if len(values) > 0:
                                metrics["other_metrics"][col_name] = {
                                    "value": float(values.iloc[-1]) if len(values) > 0 else None,
                                    "avg": float(values.mean()) if len(values) > 0 else None
                                }
        
        except Exception as e:
            print(f"提取Excel指标时出错: {e}")
        
        return metrics
    
    @staticmethod
    def extract_metrics_from_json(file_path: str) -> Dict[str, Any]:
        """从JSON文件中提取业务指标"""
        import json
        
        metrics = {
            "retention_rate": None,
            "churn_rate": None,
            "user_behavior": {},
            "other_metrics": {},
            "data_source": "JSON文件"
        }
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            # 递归查找数值型指标
            def find_metrics(obj, path=""):
                if isinstance(obj, dict):
                    for key, value in obj.items():
                        current_path = f"{path}.{key}" if path else key
                        
                        # 检查是否是留存率/流失率
                        key_lower = str(key).lower()
                        if "留存" in key_lower or "retention" in key_lower:
                            if isinstance(value, (int, float)) and 0 <= value <= 1:
                                metrics["retention_rate"] = float(value)
                        elif "流失" in key_lower or "churn" in key_lower:
                            if isinstance(value, (int, float)) and 0 <= value <= 1:
                                metrics["churn_rate"] = float(value)
                        elif isinstance(value, (int, float)):
                            metrics["other_metrics"][current_path] = float(value)
                        
                        find_metrics(value, current_path)
                elif isinstance(obj, list):
                    for i, item in enumerate(obj):
                        find_metrics(item, f"{path}[{i}]")
            
            find_metrics(data)
        
        except Exception as e:
            print(f"提取JSON指标时出错: {e}")
        
        return metrics
    
    @staticmethod
    def extract_metrics(file_path: str) -> Dict[str, Any]:
        """根据文件类型自动提取指标"""
        path = Path(file_path)
        suffix = path.suffix.lower()
        
        if suffix in ['.xlsx', '.xls']:
            return DataExtractor.extract_metrics_from_excel(file_path)
        elif suffix == '.json':
            return DataExtractor.extract_metrics_from_json(file_path)
        else:
            return {
                "data_source": "无法提取",
                "retention_rate": None,
                "churn_rate": None,
                "other_metrics": {}
            }
    
    @staticmethod
    def format_metrics_for_prompt(metrics: Dict[str, Any]) -> str:
        """将提取的指标格式化为Prompt可用的文本"""
        lines = []
        
        if metrics.get("retention_rate") is not None:
            lines.append(f"留存率: {metrics['retention_rate']:.2%}")
        
        if metrics.get("churn_rate") is not None:
            lines.append(f"流失率: {metrics['churn_rate']:.2%}")
        
        if metrics.get("other_metrics"):
            for key, value_info in metrics["other_metrics"].items():
                if value_info.get("value") is not None:
                    lines.append(f"{key}: {value_info['value']}")
        
        if lines:
            return f"数据来源: {metrics.get('data_source', '用户上传文件')}\n" + "\n".join(lines)
        else:
            return "数据来源: 用户上传文件（未检测到结构化指标数据）"
