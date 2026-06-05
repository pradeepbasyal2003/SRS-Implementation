from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional


class CardBase(BaseModel):
    front: str
    back: str
    notes: Optional[str] = None


class CardCreate(CardBase):
    pass


class CardUpdate(BaseModel):
    front: Optional[str] = None
    back: Optional[str] = None
    notes: Optional[str] = None


class ReviewInput(BaseModel):
    quality: int = Field(..., ge=0, le=5, description="Review quality 0-5 (SM-2 scale)")


class CardResponse(CardBase):
    id: int
    ease_factor: float
    interval: int
    repetitions: int
    due_date: datetime
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
