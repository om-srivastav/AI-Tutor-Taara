"""
schemas.py
----------
Pydantic v2 schemas used for request validation and response serialization.
Kept separate from ORM models (models.py) to cleanly decouple the API
contract from the database schema.
"""

from datetime import datetime
from typing import Optional, List

from pydantic import BaseModel, EmailStr, Field, ConfigDict, field_validator

from app.models import UserRole, SubjectEnum, MentorStatus, DoubtStatus, ResourceType


# ---------------------------------------------------------------------------
# Auth / User
# ---------------------------------------------------------------------------

class UserRegister(BaseModel):
    name: str = Field(..., min_length=2, max_length=120)
    email: EmailStr
    password: str = Field(..., min_length=6, max_length=128)
    role: UserRole = UserRole.student
    # Required only when role == student
    student_class: Optional[int] = Field(default=None, ge=1, le=5)

    @field_validator("student_class")
    @classmethod
    def validate_class_range(cls, v):
        if v is not None and not (1 <= v <= 5):
            raise ValueError("student_class must be between 1 and 5")
        return v


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    email: EmailStr
    role: UserRole
    student_class: Optional[int] = None
    is_active: bool
    created_at: datetime


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse


# ---------------------------------------------------------------------------
# Mentor
# ---------------------------------------------------------------------------

class MentorApplyRequest(BaseModel):
    qualifications: str = Field(..., min_length=5)
    bio: Optional[str] = None
    subjects: List[SubjectEnum] = Field(..., min_length=1)


class MentorApprovalRequest(BaseModel):
    mentor_profile_id: int
    approve: bool  # True = approve, False = reject


class MentorResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    mentor_name: str
    qualifications: str
    bio: Optional[str] = None
    subjects: List[str]
    status: MentorStatus
    created_at: datetime


# ---------------------------------------------------------------------------
# Doubt
# ---------------------------------------------------------------------------

class DoubtCreateRequest(BaseModel):
    class_level: int = Field(..., ge=1, le=5)
    subject: SubjectEnum
    question_text: str = Field(..., min_length=3)
    # If provided, assign directly to this mentor; otherwise auto-assign
    preferred_mentor_id: Optional[int] = None


class DoubtResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    student_id: int
    mentor_id: Optional[int] = None
    class_level: int
    subject: SubjectEnum
    question_text: str
    status: DoubtStatus
    answer_text: Optional[str] = None
    created_at: datetime
    assigned_at: Optional[datetime] = None
    resolved_at: Optional[datetime] = None


class DoubtAnswerRequest(BaseModel):
    answer_text: str = Field(..., min_length=1)


# ---------------------------------------------------------------------------
# YouTube
# ---------------------------------------------------------------------------

class YouTubeVideoResult(BaseModel):
    video_id: str
    title: str
    thumbnail_url: str
    channel_title: str
    embed_url: str
    description: Optional[str] = None


class YouTubeSearchResponse(BaseModel):
    query_used: str
    results: List[YouTubeVideoResult]


# ---------------------------------------------------------------------------
# Resources
# ---------------------------------------------------------------------------

class ResourceCreateRequest(BaseModel):
    title: str = Field(..., min_length=2, max_length=255)
    class_level: int = Field(..., ge=1, le=5)
    subject: SubjectEnum
    chapter: str = Field(..., min_length=1, max_length=255)
    resource_type: ResourceType
    url_or_path: str = Field(..., min_length=3, max_length=500)


class ResourceResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    teacher_id: int
    title: str
    class_level: int
    subject: SubjectEnum
    chapter: str
    resource_type: ResourceType
    url_or_path: str
    created_at: datetime


# ---------------------------------------------------------------------------
# AI Chatbot (Gemini)
# ---------------------------------------------------------------------------

class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=2000)


class ChatResponse(BaseModel):
    response: str
