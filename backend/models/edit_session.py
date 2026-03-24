"""
编辑会话模型
"""

from sqlalchemy import Column, String, ForeignKey, JSON
from sqlalchemy.orm import relationship

from .base import BaseModel


class EditSession(BaseModel):
    """编辑会话模型"""

    __tablename__ = "edit_sessions"

    project = relationship("Project", back_populates="edit_sessions")

    project_id = Column(
        String(36),
        ForeignKey("projects.id", ondelete="CASCADE"),
        nullable=False,
        comment="所属项目ID",
    )
    status = Column(
        String(32),
        nullable=True,
        comment="会话状态",
    )
    timeline_json = Column(
        JSON,
        nullable=True,
        comment="时间线数据",
    )
    metadata_json = Column(
        JSON,
        nullable=True,
        comment="会话元数据",
    )
