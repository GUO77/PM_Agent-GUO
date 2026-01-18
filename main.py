"""
DeepSeek PM Agent - 主入口文件
符合比赛要求的主启动文件
"""

import os
import sys
from pathlib import Path

# 添加 agent 目录到 Python 路径
sys.path.insert(0, str(Path(__file__).parent / "agent"))

# 导入 app（FastAPI 应用）
from app import app
import uvicorn

if __name__ == "__main__":
    # 从环境变量读取配置
    host = os.getenv("API_HOST", "0.0.0.0")
    port = int(os.getenv("API_PORT", "8000"))
    
    print(f"🚀 启动 DeepSeek PM Agent API 服务器...")
    print(f"📡 API地址: http://{host}:{port}")
    print(f"📚 API文档: http://{host}:{port}/docs")
    print()
    
    uvicorn.run(app, host=host, port=port, reload=False)
