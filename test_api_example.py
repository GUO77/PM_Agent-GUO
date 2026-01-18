"""
测试比赛版本API的示例脚本
评委可以使用此脚本测试API功能
"""
import requests
import json
import os
from pathlib import Path

# API配置
API_BASE_URL = os.getenv("API_BASE_URL", "http://localhost:8000")
API_KEY = os.getenv("DEEPSEEK_API_KEY", "")

def test_health():
    """测试健康检查接口"""
    print("=" * 50)
    print("1. 测试健康检查接口")
    print("=" * 50)
    response = requests.get(f"{API_BASE_URL}/health")
    print(f"状态码: {response.status_code}")
    print(f"响应: {json.dumps(response.json(), ensure_ascii=False, indent=2)}")
    print()

def test_process_feedback():
    """测试处理反馈接口"""
    print("=" * 50)
    print("2. 测试处理反馈接口")
    print("=" * 50)
    
    # 读取示例数据
    sample_file = Path(__file__).parent / "sample_input.json"
    if not sample_file.exists():
        print(f"❌ 示例文件不存在: {sample_file}")
        return
    
    with open(sample_file, 'r', encoding='utf-8') as f:
        input_data = json.load(f)
    
    # 添加API密钥
    input_data['api_key'] = API_KEY
    input_data['priority_model'] = 'ICE'  # 或 'RICE'
    
    print(f"📤 发送请求到: {API_BASE_URL}/api/process")
    print(f"📝 产品名称: {input_data.get('product_name', 'N/A')}")
    print(f"📊 反馈数量: {len(input_data.get('feedback_data', []))}")
    print()
    
    try:
        response = requests.post(
            f"{API_BASE_URL}/api/process",
            json=input_data,
            timeout=600  # 10分钟超时
        )
        
        print(f"状态码: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print("✅ 请求成功！")
            print(f"📊 分析结果:")
            print(f"   - 痛点数量: {len(result.get('analysis_summary', []))}")
            print(f"   - PRD标题: {result.get('generated_prd', {}).get('title', 'N/A')}")
            print(f"   - 思考步骤: {len(result.get('thinking_process', []))}")
        else:
            print(f"❌ 请求失败: {response.text}")
    except Exception as e:
        print(f"❌ 请求异常: {str(e)}")
    
    print()

def test_upload_file():
    """测试文件上传接口"""
    print("=" * 50)
    print("3. 测试文件上传接口")
    print("=" * 50)
    
    sample_file = Path(__file__).parent / "sample_feedback.xlsx"
    if not sample_file.exists():
        print(f"⚠️  示例Excel文件不存在: {sample_file}")
        print("   跳过文件上传测试")
        print()
        return
    
    print(f"📤 上传文件: {sample_file.name}")
    
    try:
        with open(sample_file, 'rb') as f:
            files = {'file': (sample_file.name, f, 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')}
            data = {
                'product_name': '测试产品',
                'product_description': '这是一个测试产品',
                'product_mode': 'ToC',
                'priority_model': 'ICE',
                'api_key': API_KEY
            }
            
            response = requests.post(
                f"{API_BASE_URL}/api/upload",
                files=files,
                data=data,
                timeout=600
            )
            
            print(f"状态码: {response.status_code}")
            
            if response.status_code == 200:
                result = response.json()
                print("✅ 文件上传成功！")
                print(f"📊 分析结果:")
                print(f"   - 痛点数量: {len(result.get('analysis_summary', []))}")
            else:
                print(f"❌ 上传失败: {response.text}")
    except Exception as e:
        print(f"❌ 上传异常: {str(e)}")
    
    print()

def test_api_docs():
    """测试API文档"""
    print("=" * 50)
    print("4. 测试API文档")
    print("=" * 50)
    
    endpoints = [
        "/docs",
        "/openapi.json",
        "/health"
    ]
    
    for endpoint in endpoints:
        try:
            response = requests.get(f"{API_BASE_URL}{endpoint}")
            status = "✅" if response.status_code == 200 else "❌"
            print(f"{status} {endpoint}: {response.status_code}")
        except Exception as e:
            print(f"❌ {endpoint}: {str(e)}")
    
    print()

if __name__ == "__main__":
    print("🚀 DeepSeek PM Agent API 测试脚本")
    print(f"📡 API地址: {API_BASE_URL}")
    print(f"🔑 API密钥: {'已配置' if API_KEY else '未配置（需要设置DEEPSEEK_API_KEY环境变量）'}")
    print()
    
    if not API_KEY:
        print("⚠️  警告: 未配置API密钥，部分测试可能失败")
        print("   设置方法: export DEEPSEEK_API_KEY=your-api-key")
        print()
    
    # 运行测试
    test_health()
    test_api_docs()
    
    if API_KEY:
        test_process_feedback()
        test_upload_file()
    else:
        print("⚠️  跳过需要API密钥的测试")
    
    print("=" * 50)
    print("✅ 测试完成")
    print("=" * 50)
    print()
    print("💡 提示:")
    print("   - 访问 http://localhost:8000/docs 查看完整的API文档")
    print("   - 使用Swagger UI可以直接测试所有接口")
    print("   - 修改此脚本可以测试更多场景")
