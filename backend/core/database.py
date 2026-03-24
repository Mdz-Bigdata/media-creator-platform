"""
数据库配置
包含数据库连接、会话管理和依赖注入
"""

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.pool import StaticPool
from typing import Generator
from models.base import Base
from models import (
    Project,
    Clip,
    Collection,
    Task,
    BilibiliAccount,
    UploadRecord,
    SourceAsset,
    MediaAsset,
    TranscriptAsset,
    Tag,
    Insight,
    CreativeArtifact,
    EditSession,
    Job,
)
from core.config import Settings

# 数据库配置
DATABASE_URL = Settings().database_url

# 确保数据库目录存在
if "sqlite" in DATABASE_URL:
    try:
        from core.path_utils import get_data_directory
        data_dir = get_data_directory()
        data_dir.mkdir(parents=True, exist_ok=True)
        
        # 如果URL是相对路径，确保它在data目录中
        if "sqlite:///./" in DATABASE_URL or "sqlite:///../" in DATABASE_URL:
            # 提取文件名
            db_filename = DATABASE_URL.split("/")[-1]
            DATABASE_URL = f"sqlite:///{data_dir / db_filename}"
    except Exception as e:
        print(f"处理数据库路径时出错: {e}")

# 如果没有设置环境变量，使用配置函数获取数据库URL
if DATABASE_URL == "sqlite:///autoclip.db":
    try:
        from .config import get_database_url
        DATABASE_URL = get_database_url()
    except ImportError:
        # 如果导入失败，保持默认值
        pass

# 创建数据库引擎
if "sqlite" in DATABASE_URL:
    # SQLite配置
    engine = create_engine(
        DATABASE_URL,
        connect_args={
            "check_same_thread": False,
            "timeout": 30
        },
        poolclass=StaticPool,
        pool_pre_ping=True,
        echo=False  # 设置为True可以看到SQL语句
    )
else:
    # PostgreSQL配置
    engine = create_engine(
        DATABASE_URL,
        pool_pre_ping=True,
        pool_recycle=300,
        echo=False
    )

# 创建会话工厂
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

def get_db() -> Generator[Session, None, None]:
    """
    数据库会话依赖注入
    用于FastAPI的依赖注入系统
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def create_tables():
    """创建所有数据库表"""
    Base.metadata.create_all(bind=engine)

def drop_tables():
    """删除所有数据库表"""
    Base.metadata.drop_all(bind=engine)

def reset_database():
    """重置数据库"""
    drop_tables()
    create_tables()

from sqlalchemy import text

def test_connection() -> bool:
    """测试数据库连接"""
    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1")).fetchone()
        return True
    except Exception as e:
        print(f"数据库连接测试失败: {e}")
        return False

# 数据库初始化
def init_database():
    """初始化数据库"""
    import traceback
    print("正在初始化数据库...")
    print(f"数据库URL: {DATABASE_URL}")
    
    try:
        from core.path_utils import get_data_directory
        data_dir = get_data_directory()
        print(f"数据目录: {data_dir}")
        print(f"数据目录存在: {data_dir.exists()}")
    except Exception as e:
        print(f"获取数据目录时出错: {e}")
    
    # 测试连接
    try:
        if not test_connection():
            print("❌ 数据库连接失败")
            return False
    except Exception as e:
        print(f"❌ 数据库连接测试时出错: {e}")
        traceback.print_exc()
        return False
    
    # 创建表
    try:
        create_tables()
        print("✅ 数据库表创建成功")
        return True
    except Exception as e:
        print(f"❌ 数据库表创建失败: {e}")
        traceback.print_exc()
        return False

if __name__ == "__main__":
    # 直接运行此文件时初始化数据库
    init_database()