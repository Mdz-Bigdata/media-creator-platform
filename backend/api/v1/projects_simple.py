"""
项目API路由 - 简化版本
不依赖schemas和repositories模块
"""

import logging
from typing import List, Optional
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, Query, UploadFile, File, Form
from sqlalchemy.orm import Session
from core.database import get_db
from models.project import Project, ProjectStatus, ProjectType
from pathlib import Path
import uuid

logger = logging.getLogger(__name__)
router = APIRouter()


@router.post("/upload")
async def upload_files(
    video_file: UploadFile = File(...),
    srt_file: Optional[UploadFile] = File(None),
    project_name: str = Form(...),
    video_category: Optional[str] = Form(None),
    db: Session = Depends(get_db)
):
    """上传视频文件并创建项目"""
    try:
        if not video_file.filename.lower().endswith(('.mp4', '.avi', '.mov', '.mkv', '.webm')):
            raise HTTPException(status_code=400, detail="无效的视频文件格式")
        
        if srt_file and not srt_file.filename.lower().endswith('.srt'):
            raise HTTPException(status_code=400, detail="无效的字幕文件格式")
        
        project_id = str(uuid.uuid4())
        
        from core.path_utils import get_project_directory
        project_dir = get_project_directory(project_id)
        raw_dir = project_dir / "raw"
        raw_dir.mkdir(parents=True, exist_ok=True)
        
        video_path = raw_dir / "input.mp4"
        with open(video_path, "wb") as f:
            content = await video_file.read()
            f.write(content)
        
        srt_path = None
        if srt_file:
            srt_path = raw_dir / "input.srt"
            with open(srt_path, "wb") as f:
                content = await srt_file.read()
                f.write(content)
        
        project = Project(
            id=project_id,
            name=project_name,
            description=f"视频: {video_file.filename}",
            project_type=ProjectType(video_category or "default"),
            status=ProjectStatus.PENDING,
            video_path=str(video_path),
            processing_config={
                "video_category": video_category or "default",
                "subtitle_path": str(srt_path) if srt_path else None
            }
        )
        
        db.add(project)
        db.commit()
        db.refresh(project)
        
        return {
            "id": str(project.id),
            "name": project.name,
            "description": project.description,
            "project_type": project.project_type.value,
            "status": project.status.value,
            "video_path": str(video_path),
            "created_at": project.created_at.isoformat() if project.created_at else None,
            "updated_at": project.updated_at.isoformat() if project.updated_at else None
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"上传文件失败: {e}")
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/")
async def get_projects(
    status: Optional[str] = Query(None),
    db: Session = Depends(get_db)
):
    """获取所有项目"""
    try:
        query = db.query(Project)
        if status:
            query = query.filter(Project.status == status)
        
        projects = query.order_by(Project.created_at.desc()).all()
        
        items = []
        for project in projects:
            items.append({
                "id": str(project.id),
                "name": project.name,
                "description": project.description,
                "project_type": project.project_type.value,
                "status": project.status.value,
                "video_path": project.video_path,
                "thumbnail": project.thumbnail,
                "settings": project.processing_config or {},
                "created_at": project.created_at.isoformat() if project.created_at else None,
                "updated_at": project.updated_at.isoformat() if project.updated_at else None,
                "completed_at": project.completed_at.isoformat() if project.completed_at else None,
                "total_clips": 0,
                "total_collections": 0,
                "total_tasks": 0
            })
        
        return {
            "items": items,
            "pagination": {
                "page": 1,
                "size": len(items),
                "total": len(items)
            }
        }
    except Exception as e:
        logger.error(f"获取项目列表失败: {e}")
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/{project_id}")
async def get_project(
    project_id: str,
    db: Session = Depends(get_db)
):
    """获取单个项目"""
    try:
        project = db.query(Project).filter(Project.id == project_id).first()
        if not project:
            raise HTTPException(status_code=404, detail="项目不存在")
        
        return {
            "id": str(project.id),
            "name": project.name,
            "description": project.description,
            "project_type": project.project_type.value,
            "status": project.status.value,
            "video_path": project.video_path,
            "thumbnail": project.thumbnail,
            "settings": project.processing_config or {},
            "created_at": project.created_at.isoformat() if project.created_at else None,
            "updated_at": project.updated_at.isoformat() if project.updated_at else None,
            "completed_at": project.completed_at.isoformat() if project.completed_at else None,
            "total_clips": 0,
            "total_collections": 0,
            "total_tasks": 0
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"获取项目失败: {e}")
        raise HTTPException(status_code=400, detail=str(e))


@router.delete("/{project_id}")
async def delete_project(
    project_id: str,
    db: Session = Depends(get_db)
):
    """删除项目"""
    try:
        project = db.query(Project).filter(Project.id == project_id).first()
        if not project:
            raise HTTPException(status_code=404, detail="项目不存在")
        
        from core.path_utils import get_project_directory
        project_dir = get_project_directory(project_id)
        if project_dir.exists():
            import shutil
            shutil.rmtree(project_dir)
        
        db.delete(project)
        db.commit()
        
        return {"message": "项目删除成功"}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"删除项目失败: {e}")
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/{project_id}/process")
async def start_processing(
    project_id: str,
    db: Session = Depends(get_db)
):
    """开始处理项目"""
    try:
        project = db.query(Project).filter(Project.id == project_id).first()
        if not project:
            raise HTTPException(status_code=404, detail="项目不存在")
        
        if project.status.value not in ["pending", "failed"]:
            raise HTTPException(status_code=400, detail="项目不在可处理状态")
        
        project.status = ProjectStatus.PROCESSING
        db.commit()
        
        return {
            "message": "处理已开始",
            "project_id": project_id,
            "status": "processing"
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"开始处理失败: {e}")
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/{project_id}/retry")
async def retry_processing(
    project_id: str,
    db: Session = Depends(get_db)
):
    """重试处理项目"""
    try:
        project = db.query(Project).filter(Project.id == project_id).first()
        if not project:
            raise HTTPException(status_code=404, detail="项目不存在")
        
        project.status = ProjectStatus.PENDING
        db.commit()
        
        return {
            "message": "重试已开始",
            "project_id": project_id,
            "status": "pending"
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"重试处理失败: {e}")
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/{project_id}/status")
async def get_processing_status(
    project_id: str,
    db: Session = Depends(get_db)
):
    """获取处理状态"""
    try:
        project = db.query(Project).filter(Project.id == project_id).first()
        if not project:
            raise HTTPException(status_code=404, detail="项目不存在")
        
        return {
            "status": project.status.value,
            "current_step": 0,
            "total_steps": 6,
            "step_name": "等待开始",
            "progress": 0,
            "error_message": None
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"获取状态失败: {e}")
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/{project_id}/video")
async def get_project_video(
    project_id: str,
    db: Session = Depends(get_db)
):
    """获取项目视频"""
    try:
        project = db.query(Project).filter(Project.id == project_id).first()
        if not project:
            raise HTTPException(status_code=404, detail="项目不存在")
        
        if not project.video_path:
            raise HTTPException(status_code=404, detail="视频文件不存在")
        
        video_path = Path(project.video_path)
        if not video_path.exists():
            raise HTTPException(status_code=404, detail="视频文件不存在")
        
        from fastapi.responses import FileResponse
        return FileResponse(
            path=str(video_path),
            media_type="video/mp4",
            filename="input.mp4"
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"获取视频失败: {e}")
        raise HTTPException(status_code=400, detail=str(e))
