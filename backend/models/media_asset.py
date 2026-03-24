"""
媒体资产模型
"""

from sqlalchemy import Column, String, ForeignKey, JSON
from sqlalchemy.orm import relationship

from .base import BaseModel


class MediaAsset(BaseModel):
    """媒体资产模型"""

    __tablename__ = "media_assets"

    project = relationship("Project", back_populates="media_assets")
    source_asset = relationship("SourceAsset", back_populates="media_assets")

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
    metadata_json = Column(
        JSON,
        nullable=True,
        comment="媒体元数据",
    )
