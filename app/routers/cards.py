from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from .. import crud, schemas
from ..database import get_db

router = APIRouter(prefix="/cards", tags=["cards"])


@router.get("/", response_model=List[schemas.CardResponse])
def list_cards(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return crud.get_cards(db, skip=skip, limit=limit)


@router.get(
    "/due",
    response_model=List[schemas.CardResponse],
)
def list_due_cards(db: Session = Depends(get_db)):
    return crud.get_due_cards(db)


@router.get("/{card_id}", response_model=schemas.CardResponse)
def get_card(card_id: int, db: Session = Depends(get_db)):
    card = crud.get_card(db, card_id)
    if not card:
        raise HTTPException(status_code=404, detail="Card not found")
    return card


@router.post("/", response_model=schemas.CardResponse, status_code=201)
def create_card(card: schemas.CardCreate, db: Session = Depends(get_db)):
    return crud.create_card(db, card)


@router.patch("/{card_id}", response_model=schemas.CardResponse)
def update_card(card_id: int, card: schemas.CardUpdate, db: Session = Depends(get_db)):
    updated = crud.update_card(db, card_id, card)
    if not updated:
        raise HTTPException(status_code=404, detail="Card not found")
    return updated


@router.delete("/{card_id}", response_model=schemas.CardResponse)
def delete_card(card_id: int, db: Session = Depends(get_db)):
    deleted = crud.delete_card(db, card_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Card not found")
    return deleted


@router.post("/{card_id}/review", response_model=schemas.CardResponse)
def review_card(
    card_id: int, review: schemas.ReviewInput, db: Session = Depends(get_db)
):
    reviewed = crud.review_card(db, card_id, review.quality)
    if not reviewed:
        raise HTTPException(status_code=404, detail="Card not found")
    return reviewed
