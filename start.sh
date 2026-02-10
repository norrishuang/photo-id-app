#!/bin/bash
# 证件照服务启动脚本

cd "$(dirname "$0")"

# 检查虚拟环境
if [ ! -d "venv" ]; then
    echo "创建虚拟环境..."
    python3 -m venv venv
fi

source venv/bin/activate

# 安装依赖
echo "安装依赖..."
pip install -r backend/requirements.txt -q

# 启动服务
echo "启动服务..."
echo "API: http://localhost:8000"
echo "前端: http://localhost:8000 (同端口)"

cd backend
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
