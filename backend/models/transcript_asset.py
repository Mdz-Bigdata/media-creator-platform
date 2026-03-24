"""
转写资产模型
"""

from sqlalchemy import Column, String, ForeignKey, JSON, Text
from sqlalchemy.orm import relationship

from .base import BaseModel


class TranscriptAsset(BaseModel):
    """转写资产模型"""

    __tablename__ = "transcript_assets"

    project = relationship("Project", back_populates="transcript_assets")
    source_asset = relationship("SourceAsset", back_populates="transcript_assets")

    project_id = Column(
        String(36),
        ForeignKey("projects.id", ondelete="CASCADE"),
        nullable=False,
        comment="所属项目ID",
    )
    source_asset_id = Column(
        String(36),
        ForeignKey("source_assets.id", ondelete="SET NULL"),
        nullable=True,
        comment="源素材ID",
    )
    transcript_text = Column(
        Text,
        nullable=True,
        comment="转写文本",
    )
    metadata_json = Column(
        JSON,
        nullable=True,
        comment="转写元数据",
    )
