from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
import json
import os
from pathlib import Path

router = APIRouter()

class TimelineElement(BaseModel):
    id: str
    type: str
    startTime: float
    duration: float
    properties: Dict[str, Any]

class ExportSettings(BaseModel):
    resolution: str = "1920x1080"
    fps: int = 30
    codec: str = "h264"

@router.get("/{project_id}")
async def get_timeline(project_id: str):
    """获取项目时间轴"""
    snapshot_path = Path(f"./ai_workspace/project-{project_id}.json")
    if snapshot_path.exists():
        with open(snapshot_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    return {"projectId": project_id, "tracks": []}

@router.post("/{project_id}/element")
async def add_element(project_id: str, element: TimelineElement):
    """添加时间轴元素"""
    snapshot_path = Path(f"./ai_workspace/project-{project_id}.json")
    data = {"projectId": project_id, "tracks": []}
    if snapshot_path.exists():
        with open(snapshot_path, 'r', encoding='utf-8') as f:
            data = json.load(f)

    if not data.get("tracks"):
        data["tracks"] = [{"id": "track-1", "type": "video", "elements": []}]
    data["tracks"][0]["elements"].append(element.dict())

    snapshot_path.parent.mkdir(parents=True, exist_ok=True)
    with open(snapshot_path, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    return {"status": "success", "element": element}

@router.delete("/element/{element_id}")
async def delete_element(element_id: str):
    """删除时间轴元素"""
    return {"status": "success", "elementId": element_id}

@router.post("/{project_id}/export")
async def export_timeline(project_id: str, settings: ExportSettings):
    """导出时间轴为视频"""
    return {"status": "processing", "jobId": f"export-{project_id}"}
