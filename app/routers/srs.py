from typing import Optional
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.auth import get_current_user
from app.database import get_db
from app.services.srs_service import enroll_lesson, get_due_cards, submit_review
from app.user_models import User

router = APIRouter(prefix="/srs", tags=["srs"])


class EnrollRequest(BaseModel):
    lesson_id: int


class ReviewRequest(BaseModel):
    card_id: int
    score: Optional[float] = None
    attempts: Optional[int] = None
    hints_used: Optional[int] = None
    struggle_score: Optional[float] = None
    rating_override: Optional[int] = None  # 1=Again 2=Hard 3=Good 4=Easy


@router.post("/enroll", status_code=201)
def enroll(
    payload: EnrollRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    try:
        result = enroll_lesson(db, current_user.id, payload.lesson_id)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    return result


@router.get("/queue")
def review_queue(
    limit: int = 20,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    cards = get_due_cards(db, current_user.id, limit=limit)
    return {"user_id": current_user.id, "due_count": len(cards), "cards": cards}


@router.post("/review")
def review(
    payload: ReviewRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    try:
        result = submit_review(
            db,
            card_id=payload.card_id,
            user_id=current_user.id,
            score=payload.score,
            attempts=payload.attempts,
            hints_used=payload.hints_used,
            struggle_score=payload.struggle_score,
            rating_override=payload.rating_override,
        )
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    return result
