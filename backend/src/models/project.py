from sqlalchemy import Column, BigInteger, String, DateTime, Text, ForeignKey, Integer, Enum as SQLEnum
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from src.core.database import Base
import enum

class ProjectStatus(str, enum.Enum):
    """项目状态"""
    DRAFT = "draft"
    ACTIVE = "active"
    COMPLETED = "completed"
    ARCHIVED = "archived"

class Project(Base):
    """项目模型"""
    __tablename__ = "projects"

    id = Column(BigInteger, primary_key=True, index=True)
    user_id = Column(BigInteger, ForeignKey("users.id"), nullable=False, index=True)
    title = Column(String(200), nullable=False)
    description = Column(Text)
    cover_image_url = Column(String(500))

    status = Column(SQLEnum(ProjectStatus), default=ProjectStatus.DRAFT)
    genre = Column(String(50))  # 漫剧类型

    # 小说内容
    novel_content = Column(Text)  # 小说原文
    novel_file_url = Column(String(500))  # 小说文件

    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # 关系
    user = relationship("User", backref="projects")

    def to_dict(self):
        """转换为字典"""
        return {
            "id": self.id,
            "user_id": self.user_id,
            "title": self.title,
            "description": self.description,
            "cover_image_url": self.cover_image_url,
            "status": self.status.value if self.status else None,
            "genre": self.genre,
            "novel_content": self.novel_content,
            "novel_file_url": self.novel_file_url,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None
        }

class Task(Base):
    """任务模型"""
    __tablename__ = "tasks"

    id = Column(BigInteger, primary_key=True, index=True)
    project_id = Column(BigInteger, ForeignKey("projects.id"), nullable=False, index=True)

    title = Column(String(200), nullable=False)
    description = Column(Text)
    task_type = Column(String(50), default="storyboard")  # storyboard, character, scene, dialogue

    status = Column(String(50), default="pending")  # pending, in_progress, completed

    # 任务数据
    input_data = Column(Text)  # JSON字符串
    output_data = Column(Text)  # JSON字符串
    error_message = Column(Text)

    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # 关系
    project = relationship("Project", backref="tasks")

    def to_dict(self):
        """转换为字典"""
        return {
            "id": self.id,
            "project_id": self.project_id,
            "title": self.title,
            "description": self.description,
            "task_type": self.task_type,
            "status": self.status,
            "input_data": self.input_data,
            "output_data": self.output_data,
            "error_message": self.error_message,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None
        }

class ChatMessage(Base):
    """聊天消息模型"""
    __tablename__ = "chat_messages"

    id = Column(BigInteger, primary_key=True, index=True)
    project_id = Column(BigInteger, ForeignKey("projects.id"), nullable=False, index=True)

    role = Column(String(20), nullable=False)  # user, assistant, system
    content = Column(Text, nullable=False)

    # 元数据
    metadata = Column(Text)  # JSON字符串，存储额外的AI响应信息

    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # 关系
    project = relationship("Project", backref="chat_messages")

    def to_dict(self):
        """转换为字典"""
        return {
            "id": self.id,
            "project_id": self.project_id,
            "role": self.role,
            "content": self.content,
            "metadata": self.metadata,
            "created_at": self.created_at.isoformat() if self.created_at else None
        }