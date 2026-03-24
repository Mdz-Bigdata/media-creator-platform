"""
源素材模型
"""

import enum
from sqlalchemy import Column, String, ForeignKey, Enum, JSON
from sqlalchemy.orm import relationship

from .base import BaseModel


class IngestionStatus(str, enum.Enum):
    """摄取状态枚举"""

    PENDING = "pending"
    RUNNING = "running"
    SUCCESS = "success"
    FAILED = "failed"
    NOT_ENABLED = "not_enabled"


class SourceAsset(BaseModel):
    """源素材模型"""

    __tablename__ = "source_assets"

    project = relationship("Project", back_populates="source_assets")

    project_id = Column(
        String(36),
        ForeignKey("projects.id", ondelete="CASCADE"),
        nullable=False,
        comment="所属项目ID",
    )
    ingestion_status = Column(
        Enum(IngestionStatus),
        default=IngestionStatus.PENDING,
        nullable=False,
        comment="摄取状态",
    )
    metadata_json = Column(
        JSON,
        nullable=True,
        comment="素材元数据",
    )

    media_assets = relationship("MediaAsset", back_populates="source_asset")
    transcript_assets = relationship("TranscriptAsset", back_populates="source_asset")
