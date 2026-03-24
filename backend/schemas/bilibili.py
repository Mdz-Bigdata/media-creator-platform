
from typing import List, Optional
from pydantic import BaseModel
from uuid import UUID
from datetime import datetime


class BilibiliAccountCreate(BaseModel):
    username: str
    password: Optional[str] = None
    nickname: Optional[str] = None
    cookie_content: str


class BilibiliAccountResponse(BaseModel):
    id: int
    username: str
    nickname: Optional[str]
    status: str
    level: Optional[int]
    is_vip: Optional[bool]
    can_upload: Optional[bool]
    created_at: datetime
    updated_at: datetime

    model_config = {
        "from_attributes": True
    }


class UploadRequest(BaseModel):
    account_id: UUID
    clip_ids: List[str]
    title: str
    description: Optional[str] = None
    tags: Optional[List[str]] = None
    partition_id: Optional[int] = None


class UploadRecordResponse(BaseModel):
    id: int
    task_id: Optional[str]
    project_id: Optional[UUID]
    account_id: int
    clip_id: Optional[str]
    title: str
    description: Optional[str]
    tags: Optional[str]
    partition_id: Optional[int]
    video_path: Optional[str]
    bv_id: Optional[str]
    av_id: Optional[str]
    status: str
    error_message: Optional[str]
    progress: Optional[int]
    file_size: Optional[int]
    upload_duration: Optional[int]
    created_at: datetime
    updated_at: datetime
    account_username: Optional[str]
    account_nickname: Optional[str]
    project_name: Optional[str]

    model_config = {
        "from_attributes": True
    }


class UploadStatusResponse(BaseModel):
    status: str
    progress: Optional[int]
    error_message: Optional[str]


class QRLoginRequest(BaseModel):
    nickname: Optional[str] = None


class QRLoginResponse(BaseModel):
    session_id: str
    status: str
    message: str
    qr_code: Optional[str]
