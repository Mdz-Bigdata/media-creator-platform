#!/bin/bash

echo "========================================="
echo "  媒体创作平台 - 一键启动脚本"
echo "========================================="
echo ""

# 创建必要的目录
echo "创建必要的目录..."
mkdir -p data/{projects,clips,exports} ai_workspace
echo "目录创建完成！"
echo ""

# 停止并清理旧容器
echo "停止并清理旧的容器..."
docker-compose down -v
echo ""

# 构建并启动服务
echo "开始构建并启动服务..."
docker-compose up -d --build
echo ""

# 等待服务启动
echo "等待服务启动..."
sleep 5

# 检查服务状态
echo ""
echo "========================================="
echo "  服务状态检查"
echo "========================================="
docker-compose ps

echo ""
echo "========================================="
echo "  启动完成！"
echo "========================================="
echo ""
echo "服务访问地址："
echo "  - 前端界面: http://localhost:3000"
echo "  - 后端API:  http://localhost:8000"
echo "  - API文档:  http://localhost:8000/docs"
echo ""
echo "查看日志命令："
echo "  - 查看所有日志: docker-compose logs -f"
echo "  - 查看后端日志: docker-compose logs -f backend"
echo "  - 查看前端日志: docker-compose logs -f frontend"
echo ""
echo "停止服务命令："
echo "  - docker-compose down"
echo ""
