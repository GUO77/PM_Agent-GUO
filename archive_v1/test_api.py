#!/usr/bin/env python3
"""
测试API端点
用于排查前后端对接问题
"""

import requests
import json
import os
from pathlib import Path

API_BASE_URL = "http://localhost:8000"

def test_health():
    """测试健康检查"""
    print("=" * 60)
    print("测试1: 健康检查")
    print("=" * 60)
    try:
        response = requests.get(f"{API_BASE_URL}/health", timeout=5)
        print(f"状态码: {response.status_code}")
        print(f"响应: {response.json()}")
        return response.status_code == 200
    except requests.exceptions.ConnectionError:
        print("❌ 无法连接到后端服务器")
        print("   请确保后端服务器正在运行: ./start_server.sh")
        return False
    except Exception as e:
        print(f"❌ 错误: {e}")
        return False

def test_upload():
    """测试文件上传"""
    print("\n" + "=" * 60)
    print("测试2: 文件上传")
    print("=" * 60)
    
    # 检查示例文件
    sample_file = Path("sample_input.json")
    if not sample_file.exists():
        print("❌ 未找到示例文件 sample_input.json")
        return False
    
    # 检查API密钥
    api_key = os.getenv("DEEPSEEK_API_KEY")
    if not api_key or api_key == "your-api-key":
        print("⚠️  未设置 DEEPSEEK_API_KEY 环境变量或使用了占位符")
        print("   设置方式: export DEEPSEEK_API_KEY='sk-your-real-api-key'")
        print("   请访问 https://www.deepseek.com/ 获取真实的API密钥")
        api_key = input("请输入API密钥（或按Enter跳过）: ").strip()
        if not api_key or api_key == "your-api-key":
            print("❌ 跳过测试（需要真实的API密钥）")
            print("   提示: 不要使用 'your-api-key' 占位符，需要使用真实的DeepSeek API密钥")
            return False
    
    # 检查API密钥格式
    if not api_key.startswith("sk-") and len(api_key) < 20:
        print("⚠️  警告: API密钥格式可能不正确（通常以 'sk-' 开头）")
    
    try:
        with open(sample_file, 'rb') as f:
            files = {'file': ('sample_input.json', f, 'application/json')}
            data = {
                'product_name': '测试产品',
                'product_description': '测试描述',
                'product_mode': 'ToC',
                'api_key': api_key
            }
            
            print(f"上传文件: {sample_file}")
            print(f"产品名称: {data['product_name']}")
            print(f"产品模式: {data['product_mode']}")
            print("发送请求...")
            
            response = requests.post(
                f"{API_BASE_URL}/api/upload",
                files=files,
                data=data,
                timeout=60
            )
            
            print(f"状态码: {response.status_code}")
            
            if response.status_code == 200:
                result = response.json()
                print("✅ 上传成功")
                print(f"成功: {result.get('success')}")
                if result.get('data'):
                    data = result['data']
                    print(f"产品模式: {data.get('product_mode')}")
                    print(f"痛点数量: {len(data.get('analysis_summary', []))}")
                    print(f"PRD标题: {data.get('generated_prd', {}).get('title', 'N/A')}")
                return True
            else:
                print(f"❌ 上传失败")
                print(f"错误信息: {response.text}")
                return False
                
    except requests.exceptions.ConnectionError:
        print("❌ 无法连接到后端服务器")
        return False
    except Exception as e:
        print(f"❌ 错误: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_process():
    """测试直接处理"""
    print("\n" + "=" * 60)
    print("测试3: 直接处理数据")
    print("=" * 60)
    
    api_key = os.getenv("DEEPSEEK_API_KEY")
    if not api_key:
        print("⚠️  跳过测试（需要API密钥）")
        return False
    
    test_data = {
        "product_name": "测试产品",
        "product_description": "测试描述",
        "product_mode": "ToC",
        "feedback_data": [
            {
                "id": "F001",
                "source": "AppStore",
                "user_level": "VIP",
                "content": "应用启动速度太慢，每次打开要等5秒"
            }
        ],
        "api_key": api_key
    }
    
    try:
        print("发送请求...")
        response = requests.post(
            f"{API_BASE_URL}/api/process",
            json=test_data,
            timeout=60
        )
        
        print(f"状态码: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print("✅ 处理成功")
            print(f"成功: {result.get('success')}")
            if result.get('data'):
                data = result['data']
                print(f"产品模式: {data.get('product_mode')}")
                print(f"痛点数量: {len(data.get('analysis_summary', []))}")
            return True
        else:
            print(f"❌ 处理失败")
            print(f"错误信息: {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ 错误: {e}")
        return False

if __name__ == "__main__":
    print("🧪 API测试工具")
    print("=" * 60)
    
    # 测试1: 健康检查
    if not test_health():
        print("\n❌ 后端服务器未运行，请先启动后端")
        print("   启动命令: ./start_server.sh")
        exit(1)
    
    # 测试2: 文件上传
    test_upload()
    
    # 测试3: 直接处理
    test_process()
    
    print("\n" + "=" * 60)
    print("测试完成")
    print("=" * 60)
