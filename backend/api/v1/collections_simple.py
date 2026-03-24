"""
合集API路由 - 简化版本
"""

import logging
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from core.database import get_db
from models.collection import Collection

logger = logging.getLogger(__name__)
router = APIRouter()


@router.get("/")
async def get_collections(
    project_id: Optional[str] = Query(None),
    db: Session = Depends(get_db)
):
    """获取合集列表"""
    try:
        query = db.query(Collection)
        if project_id:
            query = query.filter(Collection.project_id == project_id)
        
        collections = query.order_by(Collection.created_at.desc()).all()
        
        items = []
        for collection in collections:
            items.append({
                "id": str(collection.id),
                "project_id": str(collection.project_id),
                "name": collection.name,
                "description": collection.description,
                "collection_metadata": collection.collection_metadata or {},
                "thumbnail_path": collection.thumbnail_path,
                "export_path": collection.export_path,
                "created_at": collection.created_at.isoformat() if collection.created_at else None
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
        logger.error(f"获取合集列表失败: {e}")
        raise HTTPException(status_code=400, detail=str(e))
