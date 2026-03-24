"""
标签模型
"""

from sqlalchemy import Column, String, JSON

from .base import BaseModel


class Tag(BaseModel):
    """标签模型"""

    __tablename__ = "tags"

    name = Column(
        String(128),
        nullable=False,
        index=True,
        comment="标签名",
    )
    metadata_json = Column(
        JSON,
        nullable=True,
        comment="标签元数据",
    )
