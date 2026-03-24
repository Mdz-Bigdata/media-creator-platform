"""
作业模型
"""

import enum
from sqlalchemy import Column, String, ForeignKey, Enum, JSON, Float
from sqlalchemy.orm import relationship

from .base import BaseModel


class JobStatus(str, enum.Enum):
    """作业状态枚举"""

    PENDING = "pending"
    QUEUED = "queued"
    RUNNING = "running"
    SUCCESS = "success"
    FAILED = "failed"
    CANCELLED = "cancelled"


class Job(BaseModel):
    """作业模型"""

    __tablename__ = "jobs"

    project = relationship("Project", back_populates="jobs")

    project_id = Column(
        String(36),
        ForeignKey("projects.id", ondelete="CASCADE"),
        nullable=False,
        comment="所属项目ID",
    )
    status = Column(
        Enum(JobStatus),
        default=JobStatus.PENDING,
        nullable=False,
        comment="作业状态",
    )
    progress = Column(
        Float,
        default=0.0,
        nullable=False,
        comment="作业进度",
    )
    input_json = Column(
        JSON,
        nullable=True,
        comment="输入数据",
    )
    output_json = Column(
        JSON,
        nullable=True,
        comment="输出数据",
    )
    error_code = Column(
        String(64),
        nullable=True,
        comment="错误代码",
    )
    error_message = Column(
        String(1024),
        nullable=True,
        comment="错误消息",
    )
    error_details_json = Column(
        JSON,
        nullable=True,
        comment="错误详情",
    )
