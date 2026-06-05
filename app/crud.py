from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from . import models, schemas


def get_card(db: Session, card_id: int):
    return db.query(models.Card).filter(models.Card.id == card_id).first()


def get_cards(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.Card).offset(skip).limit(limit).all()


def get_due_cards(db: Session):
    return db.query(models.Card).filter(models.Card.due_date <= datetime.utcnow()).all()


def create_card(db: Session, card: schemas.CardCreate):
    db_card = models.Card(**card.model_dump())
    db.add(db_card)
    db.commit()
    db.refresh(db_card)
    return db_card


def update_card(db: Session, card_id: int, card: schemas.CardUpdate):
    db_card = get_card(db, card_id)
    if not db_card:
        return None
    for field, value in card.model_dump(exclude_unset=True).items():
        setattr(db_card, field, value)
    db.commit()
    db.refresh(db_card)
    return db_card


def delete_card(db: Session, card_id: int):
    db_card = get_card(db, card_id)
    if not db_card:
        return None
    db.delete(db_card)
    db.commit()
    return db_card


def review_card(db: Session, card_id: int, quality: int):
    """Apply SM-2 algorithm and schedule next review."""
    card = get_card(db, card_id)
    if not card:
        return None

    if quality >= 3:
        if card.repetitions == 0:
            card.interval = 1
        elif card.repetitions == 1:
            card.interval = 6
        else:
            card.interval = round(card.interval * card.ease_factor)
        card.repetitions += 1
    else:
        card.repetitions = 0
        card.interval = 1

    card.ease_factor = max(1.3, card.ease_factor + 0.1 - (5 - quality) * (0.08 + (5 - quality) * 0.02))
    card.due_date = datetime.utcnow() + timedelta(days=card.interval)

    db.commit()
    db.refresh(card)
    return card
