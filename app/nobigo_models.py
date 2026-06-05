from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    JSON,
    SmallInteger,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from .database import Base


class Group(Base):
    __tablename__ = "groups"

    id = Column(Integer, primary_key=True)
    title = Column(String(200), nullable=False)
    subtitle = Column(String(500))
    description = Column(Text)
    sort_order = Column(Integer, default=0)
    is_active = Column(Boolean, default=True, nullable=False)
    is_published = Column(Boolean, default=False, nullable=False)
    total_paths = Column(Integer, default=0)
    total_lessons = Column(Integer, default=0)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    paths = relationship("Path", back_populates="group")


class Path(Base):
    __tablename__ = "paths"

    id = Column(Integer, primary_key=True)
    group_id = Column(Integer, ForeignKey("groups.id", ondelete="CASCADE"), nullable=False)
    name = Column(String(200), nullable=False)
    title = Column(String(200))
    description = Column(Text)
    sort_order = Column(Integer, default=0)
    is_active = Column(Boolean, default=True, nullable=False)
    is_published = Column(Boolean, default=False, nullable=False)
    total_lessons = Column(Integer, default=0)
    estimated_duration_minutes = Column(Integer, default=0)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    group = relationship("Group", back_populates="paths")
    lessons = relationship("Lesson", back_populates="path")

    __table_args__ = (Index("idx_paths_group", "group_id", "sort_order"),)


class Lesson(Base):
    __tablename__ = "lessons"

    id = Column(Integer, primary_key=True)
    path_id = Column(Integer, ForeignKey("paths.id", ondelete="CASCADE"), nullable=False)
    group_id = Column(Integer, nullable=False)
    name = Column(String(300), nullable=False)
    title = Column(String(200))
    description = Column(Text)
    lesson_type = Column(String(200))
    sort_order = Column(Integer, default=0)
    is_active = Column(Boolean, default=True, nullable=False)
    is_published = Column(Boolean, default=False, nullable=False)
    total_content_items = Column(Integer, default=0)
    estimated_duration_minutes = Column(Integer, default=0)
    prerequisite_lesson_ids = Column(JSON, default=[])
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    path = relationship("Path", back_populates="lessons")
    contents = relationship("Content", back_populates="lesson")

    __table_args__ = (
        Index("idx_lessons_path", "path_id", "sort_order"),
        Index("idx_lessons_group", "group_id"),
    )


class Content(Base):
    __tablename__ = "content"

    # Local autoincrement PK — Nobigo API does not expose a content id
    id = Column(Integer, primary_key=True, autoincrement=True)
    lesson_id = Column(Integer, ForeignKey("lessons.id", ondelete="CASCADE"), nullable=False)
    position = Column(Integer, nullable=False)        # sort order from API
    content_type = Column(String(100), nullable=False) # e.g. 'quiz', 'information_kanji'
    heading = Column(String(500))
    level_id = Column(SmallInteger)
    data = Column(JSON, nullable=False)               # full nested content payload
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    lesson = relationship("Lesson", back_populates="contents")

    __table_args__ = (
        UniqueConstraint("lesson_id", "position", name="uq_content_lesson_position"),
        Index("idx_content_lesson", "lesson_id", "position"),
    )
