"""
routers/doubts.py
------------------
POST /api/doubts/assign   -> student creates a doubt and assigns it to a mentor
                              (either a chosen mentor or auto-assigned by subject)
GET  /api/doubts/my        -> convenience endpoint: list the current user's doubts
POST /api/doubts/{id}/answer -> mentor answers/resolves a doubt
"""

from datetime import datetime
from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.database import get_db
from app.models import Doubt, DoubtStatus, MentorProfile, MentorStatus, User
from app.schemas import DoubtCreateRequest, DoubtResponse, DoubtAnswerRequest
from app.security import get_current_user

router = APIRouter(prefix="/api/doubts", tags=["Doubts"])


def _auto_assign_mentor(db: Session, subject: str) -> MentorProfile | None:
    """
    Picks the approved mentor for the given subject with the FEWEST currently
    open/assigned (unresolved) doubts -- simple load-balancing strategy.
    Returns None if no approved mentor exists for that subject.
    """
    candidates = (
        db.query(MentorProfile)
        .filter(MentorProfile.status == MentorStatus.approved)
        .all()
    )
    candidates = [m for m in candidates if subject in m.subjects_list()]

    if not candidates:
        return None

    # Count unresolved doubts per candidate and pick the least busy mentor.
    best_mentor = None
    best_load = None
    for mentor in candidates:
        open_count = (
            db.query(func.count(Doubt.id))
            .filter(
                Doubt.mentor_id == mentor.id,
                Doubt.status != DoubtStatus.resolved,
            )
            .scalar()
        )
        if best_load is None or open_count < best_load:
            best_load = open_count
            best_mentor = mentor

    return best_mentor


@router.post("/assign", response_model=DoubtResponse, status_code=status.HTTP_201_CREATED)
def assign_doubt(
    payload: DoubtCreateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Student raises a doubt. If `preferred_mentor_id` is given, it is assigned
    directly to that mentor (must be approved & teach that subject). Otherwise
    the system auto-assigns the least-busy approved mentor for the subject.
    If no mentor is available, the doubt is created with status 'open' and
    queued for later assignment.
    """
    mentor: MentorProfile | None = None

    if payload.preferred_mentor_id is not None:
        mentor = (
            db.query(MentorProfile)
            .filter(
                MentorProfile.id == payload.preferred_mentor_id,
                MentorProfile.status == MentorStatus.approved,
            )
            .first()
        )
        if not mentor:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Requested mentor not found or not approved.",
            )
        if payload.subject.value not in mentor.subjects_list():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Selected mentor does not teach the requested subject.",
            )
    else:
        mentor = _auto_assign_mentor(db, payload.subject.value)

    try:
        doubt = Doubt(
            student_id=current_user.id,
            mentor_id=mentor.id if mentor else None,
            class_level=payload.class_level,
            subject=payload.subject,
            question_text=payload.question_text,
            status=DoubtStatus.assigned if mentor else DoubtStatus.open,
            assigned_at=datetime.utcnow() if mentor else None,
        )
        db.add(doubt)
        db.commit()
        db.refresh(doubt)
        return doubt
    except Exception as exc:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Could not create doubt ticket: {exc}",
        )


@router.get("/my", response_model=List[DoubtResponse])
def get_my_doubts(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Returns all doubts raised by the currently logged-in student."""
    return db.query(Doubt).filter(Doubt.student_id == current_user.id).order_by(Doubt.created_at.desc()).all()


@router.post("/{doubt_id}/answer", response_model=DoubtResponse)
def answer_doubt(
    doubt_id: int,
    payload: DoubtAnswerRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Mentor answers and resolves a doubt ticket assigned to them.
    Only the assigned mentor (matched via their mentor profile) may answer it.
    """
    doubt = db.query(Doubt).filter(Doubt.id == doubt_id).first()
    if not doubt:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Doubt not found.")

    mentor_profile = (
        db.query(MentorProfile).filter(MentorProfile.user_id == current_user.id).first()
    )
    if not mentor_profile or doubt.mentor_id != mentor_profile.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You are not the mentor assigned to this doubt.",
        )

    doubt.answer_text = payload.answer_text
    doubt.status = DoubtStatus.resolved
    doubt.resolved_at = datetime.utcnow()

    try:
        db.commit()
        db.refresh(doubt)
        return doubt
    except Exception as exc:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Could not save answer: {exc}",
        )
