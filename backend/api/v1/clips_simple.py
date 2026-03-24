"""
切片API路由 - 简化版本
"""

import logging
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from core.database import get_db
from models.clip import Clip

logger = logging.getLogger(__name__)
router = APIRouter()


@router.get("/")
async def get_clips(
    project_id: Optional[str] = Query(None),
    db: Session = Depends(get_db)
):
    """获取切片列表"""
    try:
        query = db.query(Clip)
        if project_id:
            query = query.filter(Clip.project_id == project_id)
        
        clips = query.order_by(Clip.start_time).all()
        
        items = []
        for clip in clips:
            items.append({
                "id": str(clip.id),
                "project_id": str(clip.project_id),
                "title": clip.title,
                "start_time": clip.start_time,
                "end_time": clip.end_time,
                "duration": clip.duration,
                "score": clip.score,
                "clip_metadata": clip.clip_metadata or {},
                "video_path": clip.video_path,
                "created_at": clip.created_at.isoformat() if clip.created_at else None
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
        logger.error(f"获取切片列表失败: {e}")
        raise HTTPException(status_code=400, detail=str(e))
