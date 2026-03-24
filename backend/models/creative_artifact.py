"""
创作产物模型
"""

from sqlalchemy import Column, String, ForeignKey, JSON
from sqlalchemy.orm import relationship

from .base import BaseModel


class CreativeArtifact(BaseModel):
    """创作产物模型"""

    __tablename__ = "creative_artifacts"

    project = relationship("Project", back_populates="creative_artifacts")

    project_id = Column(
        String(36),
        ForeignKey("projects.id", ondelete="CASCADE"),
        nullable=False,
        comment="所属项目ID",
    )
    artifact_type = Column(
        String(64),
        nullable=True,
        comment="产物类型",
    )
    content_json = Column(
        JSON,
        nullable=True,
        comment="产物内容",
    )
    metadata_json = Column(
        JSON,
        nullable=True,
        comment="产物元数据",
    )
