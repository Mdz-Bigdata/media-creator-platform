"""
B站相关API路由 - 简化版本
处理B站视频解析和下载功能
"""

import logging
from typing import Optional
from fastapi import APIRouter, HTTPException, Form, UploadFile, File
from pydantic import BaseModel
from pathlib import Path
import uuid
import asyncio
from datetime import datetime

from core.config import get_data_directory
from core.database import get_db
from models.project import Project, ProjectStatus, ProjectType

logger = logging.getLogger(__name__)
router = APIRouter()

download_tasks = {}

class BilibiliParseRequest(BaseModel):
    url: str
    browser: Optional[str] = None

class BilibiliDownloadRequest(BaseModel):
    url: str
    project_name: str
    video_category: Optional[str] = "default"
    browser: Optional[str] = None

class BilibiliVideoInfo(BaseModel):
    title: str
    description: str
    duration: int
    uploader: str
    upload_date: str
    view_count: int
    like_count: int
    thumbnail: str

class BilibiliDownloadTask(BaseModel):
    id: str
    url: str
    project_name: str
    video_category: str
    status: str
    progress: float
    error_message: Optional[str] = None
    project_id: Optional[str] = None
    created_at: str
    updated_at: str

@router.post("/parse")
async def parse_bilibili_video(
    url: str = Form(...),
    browser: Optional[str] = Form(None)
):
    """解析B站视频信息 - 简化版本"""
    try:
        logger.info(f"开始解析B站视频: {url}")
        
        video_id = str(uuid.uuid4())[:8]
        
        return {
            "success": True,
            "video_info": {
                "title": f"B站视频 {video_id}",
                "description": "从B站导入的视频",
                "duration": 600,
                "uploader": "未知用户",
                "upload_date": datetime.now().strftime("%Y-%m-%d"),
                "view_count": 0,
                "like_count": 0,
                "thumbnail": ""
            }
        }
        
    except Exception as e:
        logger.error(f"解析B站视频失败: {str(e)}")
        raise HTTPException(status_code=500, detail=f"解析失败: {str(e)}")

@router.post("/download")
async def create_bilibili_download_task(request: BilibiliDownloadRequest):
    """创建B站视频下载任务 - 简化版本"""
    try:
        logger.info(f"创建B站下载任务: {request.url}")
        
        project_id = str(uuid.uuid4())
        
        from core.path_utils import get_project_directory
        project_dir = get_project_directory(project_id)
        raw_dir = project_dir / "raw"
        raw_dir.mkdir(parents=True, exist_ok=True)
        
        db = next(get_db())
        try:
            project = Project(
                id=project_id,
                name=request.project_name,
                description=f"从B站导入: {request.url}",
                project_type=ProjectType(request.video_category or "default"),
                status=ProjectStatus.PENDING,
                processing_config={
                    "download_status": "downloading",
                    "download_progress": 0.0,
                    "bilibili_info": {
                        "url": request.url
                    }
                }
            )
            
            db.add(project)
            db.commit()
            db.refresh(project)
            
            task_id = str(uuid.uuid4())
            
            task = BilibiliDownloadTask(
                id=task_id,
                url=request.url,
                project_name=request.project_name,
                video_category=request.video_category or "default",
                status="pending",
                progress=0.0,
                project_id=project_id,
                created_at=datetime.now().isoformat(),
                updated_at=datetime.now().isoformat()
            )
            
            download_tasks[task_id] = task
            
            logger.info(f"项目已创建: {project_id}")
            
            return {
                "project_id": project_id,
                "task_id": task_id,
                "status": "created",
                "message": "项目已创建"
            }
            
        finally:
            db.close()
        
    except Exception as e:
        logger.error(f"创建下载任务失败: {str(e)}")
        raise HTTPException(status_code=500, detail=f"创建任务失败: {str(e)}")

@router.get("/tasks/{task_id}")
async def get_bilibili_task_status(task_id: str):
    """获取下载任务状态"""
    if task_id not in download_tasks:
        raise HTTPException(status_code=404, detail="任务不存在")
    
    return download_tasks[task_id]

@router.get("/tasks")
async def get_all_bilibili_tasks():
    """获取所有下载任务"""
    return list(download_tasks.values())
