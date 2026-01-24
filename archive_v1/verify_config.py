#!/usr/bin/env python3
"""
验证API配置
"""

import os
from pathlib import Path

# 读取.env文件
env_file = Path(__file__).parent / '.env'
if env_file.exists():
    with open(env_file, 'r') as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith('#') and '=' in line:
                key, value = line.split('=', 1)
                os.environ[key.strip()] = value.strip()

print("=" * 60)
print("配置验证")
print("=" * 60)

api_key = os.getenv("DEEPSEEK_API_KEY")
base_url = os.getenv("DEEPSEEK_API_BASE_URL", "https://api.deepseek.com/v1")
model = os.getenv("DEEPSEEK_MODEL", "deepseek-chat")

print(f"\n✅ API密钥: {'已设置' if api_key else '❌ 未设置'}")
if api_key:
    print(f"   长度: {len(api_key)} 字符")
    print(f"   前10位: {api_key[:10]}...")
    print(f"   后10位: ...{api_key[-10:]}")

print(f"\n✅ Base URL: {base_url}")
print(f"✅ Model: {model}")

print("\n" + "=" * 60)
print("配置完成！现在可以启动服务器了")
print("=" * 60)
print("\n启动命令: ./start_server.sh")
