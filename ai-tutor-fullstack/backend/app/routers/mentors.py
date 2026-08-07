"""
routers/mentors.py
-------------------
POST /api/mentors/apply           -> any authenticated user applies to become a mentor
POST /api/admin/approve-mentor    -> admin approves/rejects a mentor application
GET  /api/mentors                 -> list approved mentors (optionally filter by subject)
"""

from datetime import datetime
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session, joinedload

from app.database import get_db
from app.models import MentorProfile, MentorStatus, User, UserRole, SubjectEnum
from app.schemas import MentorApplyRequest, MentorApprovalRequest, MentorResponse
from app.security import get_current_user, require_roles

router = APIRouter(tags=["Mentors / Doubt Solvers"])


def _to_mentor_response(mentor: MentorProfile) -> MentorResponse:
    """Helper to enrich MentorProfile ORM object with the user's name for the response."""
    return MentorResponse(
        id=mentor.id,
        user_id=mentor.user_id,
        mentor_name=mentor.user.name,
        qualifications=mentor.qualifications,
        bio=mentor.bio,
        subjects=mentor.subjects_list(),
        status=mentor.status,
        created_at=mentor.created_at,
    )


@router.post("/api/mentors/apply", response_model=MentorResponse, status_code=status.HTTP_201_CREATED)
def apply_as_mentor(
    payload: MentorApplyRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Any authenticated user (student, teacher, or team member) can apply to become
    a mentor / doubt-solver for one or more subjects. Application starts as 'pending'
    until an admin approves it.
    """
    existing = db.query(MentorProfile).filter(MentorProfile.user_id == current_user.id).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="You have already submitted a mentor application.",
        )

    subjects_str = ",".join([s.value for s in payload.subjects])

    try:
        mentor = MentorProfile(
            user_id=current_user.id,
            qualifications=payload.qualifications,
            bio=payload.bio,
            subjects=subjects_str,
            status=MentorStatus.pending,
        )
        db.add(mentor)
        db.commit()
        db.refresh(mentor)
        return _to_mentor_response(mentor)
    except Exception as exc:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Could not submit mentor application: {exc}",
        )


@router.post("/api/admin/approve-mentor", response_model=MentorResponse)
def approve_or_reject_mentor(
    payload: MentorApprovalRequest,
    db: Session = Depends(get_db),
    admin_user: User = Depends(require_roles(UserRole.admin)),
):
    """
    Admin-only. Approves or rejects a pending mentor application.
    """
    mentor = (
        db.query(MentorProfile)
        .options(joinedload(MentorProfile.user))
        .filter(MentorProfile.id == payload.mentor_profile_id)
        .first()
    )
    if not mentor:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Mentor application not found.")

    mentor.status = MentorStatus.approved if payload.approve else MentorStatus.rejected
    mentor.reviewed_at = datetime.utcnow()

    try:
        db.commit()
        db.refresh(mentor)
        return _to_mentor_response(mentor)
    except Exception as exc:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Could not update mentor status: {exc}",
        )


@router.get("/api/mentors", response_model=List[MentorResponse])
def list_mentors(
    subject: Optional[SubjectEnum] = Query(default=None, description="Filter mentors by subject"),
    db: Session = Depends(get_db),
):
    """
    Public endpoint listing all APPROVED mentors, optionally filtered by subject.
    """
    query = (
        db.query(MentorProfile)
        .options(joinedload(MentorProfile.user))
        .filter(MentorProfile.status == MentorStatus.approved)
    )

    mentors = query.all()

    if subject:
        mentors = [m for m in mentors if subject.value in m.subjects_list()]

    return [_to_mentor_response(m) for m in mentors]
