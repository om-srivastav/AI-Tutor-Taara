"""
routers/resources.py
---------------------
POST /api/resources/upload -> teacher tags a YouTube link or PDF note by class/subject/chapter
GET  /api/resources         -> fetch resources filtered by class & subject
"""

from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Resource, User, UserRole, SubjectEnum
from app.schemas import ResourceCreateRequest, ResourceResponse
from app.security import require_roles

router = APIRouter(prefix="/api/resources", tags=["Content & Notes"])


@router.post("/upload", response_model=ResourceResponse, status_code=status.HTTP_201_CREATED)
def upload_resource(
    payload: ResourceCreateRequest,
    db: Session = Depends(get_db),
    teacher: User = Depends(require_roles(UserRole.teacher, UserRole.admin)),
):
    """
    Teachers (or admins) upload/tag a resource: either a YouTube lecture link
    or a PDF notes path, associated with a Class (1-5), Subject, and Chapter.
    """
    try:
        resource = Resource(
            teacher_id=teacher.id,
            title=payload.title,
            class_level=payload.class_level,
            subject=payload.subject,
            chapter=payload.chapter,
            resource_type=payload.resource_type,
            url_or_path=payload.url_or_path,
        )
        db.add(resource)
        db.commit()
        db.refresh(resource)
        return resource
    except Exception as exc:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Could not save resource: {exc}",
        )


@router.get("", response_model=List[ResourceResponse])
def list_resources(
    class_level: Optional[int] = Query(default=None, ge=1, le=5),
    subject: Optional[SubjectEnum] = Query(default=None),
    db: Session = Depends(get_db),
):
    """
    Fetch resources, optionally filtered by class level and/or subject.
    Publicly readable so students can browse notes/videos for their class.
    """
    query = db.query(Resource)

    if class_level is not None:
        query = query.filter(Resource.class_level == class_level)
    if subject is not None:
        query = query.filter(Resource.subject == subject)

    return query.order_by(Resource.created_at.desc()).all()
