"""FastAPI应用入口点 - 完整版本"""

import logging
from datetime import datetime
from typing import List, Optional
from fastapi import FastAPI, UploadFile, File, Form, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from core.api_contract import success_response
from core.correlation import (
    apply_correlation_id,
    bind_correlation_id,
    resolve_correlation_id,
)

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[logging.StreamHandler()]
)

logger = logging.getLogger(__name__)

# Create FastAPI app
app = FastAPI(
    title="Media Creator API",
    description="媒体创作平台API",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def correlation_id_middleware(request: Request, call_next):
    """Bind correlation IDs for each request and response."""
    correlation_id = resolve_correlation_id(request)
    bind_correlation_id(request, correlation_id)
    response = await call_next(request)
    return apply_correlation_id(response, correlation_id)


# 导入并注册API路由（保持与api.v1切换兼容）
try:
    from api.v1 import api_router
    app.include_router(api_router, prefix="/api/v1", tags=["api-v1"])
    logger.info("API v1路由已加载")
except Exception as e:
    logger.error(f"加载API路由失败: {e}")

# 视频分类端点
@app.get("/api/v1/video-categories")
async def get_video_categories(request: Request):
    """获取视频分类配置"""
    return success_response(
        {
            "categories": [
                {
                    "value": "default",
                    "name": "默认",
                    "description": "通用视频内容处理",
                    "icon": "🎬",
                    "color": "#4facfe"
                },
                {
                    "value": "knowledge",
                    "name": "知识科普",
                    "description": "科学、技术、历史、文化等知识类内容",
                    "icon": "📚",
                    "color": "#52c41a"
                },
                {
                    "value": "entertainment",
                    "name": "娱乐",
                    "description": "游戏、音乐、电影等娱乐内容",
                    "icon": "🎮",
                    "color": "#722ed1"
                },
                {
                    "value": "business",
                    "name": "商业",
                    "description": "商业、创业、投资等商业内容",
                    "icon": "💼",
                    "color": "#fa8c16"
                },
                {
                    "value": "experience",
                    "name": "经验分享",
                    "description": "个人经历、生活感悟等经验内容",
                    "icon": "🌟",
                    "color": "#eb2f96"
                },
                {
                    "value": "opinion",
                    "name": "观点评论",
                    "description": "时事评论、观点分析等评论内容",
                    "icon": "💭",
                    "color": "#13c2c2"
                },
                {
                    "value": "speech",
                    "name": "演讲",
                    "description": "公开演讲、讲座等演讲内容",
                    "icon": "🎤",
                    "color": "#f5222d"
                }
            ],
            "default_category": "default"
        },
        correlation_id=getattr(request.state, "correlation_id", None),
    )

# 启动事件
@app.on_event("startup")
async def startup_event():
    logger.info("媒体创作平台后端服务启动中...")
    
    try:
        from core.database import init_database
        if init_database():
            logger.info("✅ 数据库初始化成功")
        else:
            logger.error("❌ 数据库初始化失败")
    except Exception as e:
        logger.error(f"初始化数据库时出错: {e}")
    
    logger.info("媒体创作平台后端服务启动成功!")

# 健康检查端点
@app.get("/health")
async def health_check(request: Request):
    """健康检查端点"""
    return success_response(
        {"status": "healthy", "service": "media-creator-backend"},
        correlation_id=getattr(request.state, "correlation_id", None),
    )

if __name__ == "__main__":
    import uvicorn
    import sys
    
    port = 8000
    if len(sys.argv) > 1:
        for i, arg in enumerate(sys.argv):
            if arg == "--port" and i + 1 < len(sys.argv):
                try:
                    port = int(sys.argv[i + 1])
                except ValueError:
                    port = 8000
    
    logger.info(f"启动服务器，端口: {port}")
    uvicorn.run(app, host="0.0.0.0", port=port)
