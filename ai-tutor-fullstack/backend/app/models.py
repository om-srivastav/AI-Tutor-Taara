"""
models.py
---------
SQLAlchemy ORM models for the AI Tutor backend.

Entities:
    User            -> students, teachers, admins
    MentorProfile   -> extended profile for users who apply as doubt-solving mentors
    Doubt           -> a question raised by a student, optionally assigned to a mentor
    Resource        -> teacher-uploaded YouTube links / PDF notes tagged by class+subject
"""

import enum
from datetime import datetime

from sqlalchemy import (
    Column,
    Integer,
    String,
    Text,
    Boolean,
    DateTime,
    ForeignKey,
    Enum as SAEnum,
)
from sqlalchemy.orm import relationship

from app.database import Base


# ---------------------------------------------------------------------------
# Enums (shared across models + schemas for consistent validation)
# ---------------------------------------------------------------------------

class UserRole(str, enum.Enum):
    student = "student"
    teacher = "teacher"
    admin = "admin"


class SubjectEnum(str, enum.Enum):
    math = "Mathematics"
    science = "Science"
    english = "English"
    hindi = "Hindi"


class MentorStatus(str, enum.Enum):
    pending = "pending"
    approved = "approved"
    rejected = "rejected"


class DoubtStatus(str, enum.Enum):
    open = "open"          # created, not yet assigned to a mentor
    assigned = "assigned"  # assigned to a mentor, awaiting resolution
    resolved = "resolved"  # mentor has answered / closed it


class ResourceType(str, enum.Enum):
    youtube = "youtube"
    pdf = "pdf"


# ---------------------------------------------------------------------------
# User
# ---------------------------------------------------------------------------

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(120), nullable=False)
    email = Column(String(150), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    role = Column(SAEnum(UserRole), nullable=False, default=UserRole.student)

    # Only meaningful for students (Class 1-5). Null for teacher/admin.
    student_class = Column(Integer, nullable=True)

    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    mentor_profile = relationship(
        "MentorProfile", back_populates="user", uselist=False, cascade="all, delete-orphan"
    )
    doubts_raised = relationship(
        "Doubt", back_populates="student", foreign_keys="Doubt.student_id"
    )
    resources_uploaded = relationship("Resource", back_populates="teacher")


# ---------------------------------------------------------------------------
# Mentor Profile (self-registration as doubt solver)
# ---------------------------------------------------------------------------

class MentorProfile(Base):
    __tablename__ = "mentor_profiles"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), unique=True, nullable=False)

    qualifications = Column(Text, nullable=False)
    bio = Column(Text, nullable=True)

    # Stored as a comma-separated string of SubjectEnum values, e.g. "Mathematics,Science"
    subjects = Column(String(255), nullable=False)

    status = Column(SAEnum(MentorStatus), default=MentorStatus.pending, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    reviewed_at = Column(DateTime, nullable=True)

    user = relationship("User", back_populates="mentor_profile")
    doubts_handled = relationship("Doubt", back_populates="mentor", foreign_keys="Doubt.mentor_id")

    def subjects_list(self) -> list[str]:
        return [s.strip() for s in self.subjects.split(",") if s.strip()]


# ---------------------------------------------------------------------------
# Doubt (student question -> mentor ticket)
# ---------------------------------------------------------------------------

class Doubt(Base):
    __tablename__ = "doubts"

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    mentor_id = Column(Integer, ForeignKey("mentor_profiles.id"), nullable=True)

    class_level = Column(Integer, nullable=False)  # 1-5
    subject = Column(SAEnum(SubjectEnum), nullable=False)
    question_text = Column(Text, nullable=False)

    status = Column(SAEnum(DoubtStatus), default=DoubtStatus.open, nullable=False)
    answer_text = Column(Text, nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow)
    assigned_at = Column(DateTime, nullable=True)
    resolved_at = Column(DateTime, nullable=True)

    student = relationship("User", back_populates="doubts_raised", foreign_keys=[student_id])
    mentor = relationship("MentorProfile", back_populates="doubts_handled", foreign_keys=[mentor_id])


# ---------------------------------------------------------------------------
# Resource (teacher-uploaded notes / video links)
# ---------------------------------------------------------------------------

class Resource(Base):
    __tablename__ = "resources"

    id = Column(Integer, primary_key=True, index=True)
    teacher_id = Column(Integer, ForeignKey("users.id"), nullable=False)

    title = Column(String(255), nullable=False)
    class_level = Column(Integer, nullable=False)  # 1-5
    subject = Column(SAEnum(SubjectEnum), nullable=False)
    chapter = Column(String(255), nullable=False)

    resource_type = Column(SAEnum(ResourceType), nullable=False)
    # Either a YouTube URL or a PDF file path/URL, depending on resource_type
    url_or_path = Column(String(500), nullable=False)

    created_at = Column(DateTime, default=datetime.utcnow)

    teacher = relationship("User", back_populates="resources_uploaded")
