"""
洞察模型
"""

from sqlalchemy import Column, String, ForeignKey, JSON, Text
from sqlalchemy.orm import relationship

from .base import BaseModel


class Insight(BaseModel):
    """洞察模型"""

    __tablename__ = "insights"

    project = relationship("Project", back_populates="insights")

    project_id = Column(
        String(36),
        ForeignKey("projects.id", ondelete="CASCADE"),
        nullable=False,
        comment="所属项目ID",
    )
    summary = Column(
        Text,
        nullable=True,
        comment="洞察摘要",
    )
    metadata_json = Column(
        JSON,
        nullable=True,
        comment="洞察元数据",
    )
