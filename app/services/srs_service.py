from datetime import datetime, timezone
from typing import Optional

from fsrs import Card, Rating, Scheduler, State
from sqlalchemy.orm import Session

from app.nobigo_models import Content, Lesson
from app.srs_models import SRSItem, UserFSRSCard

_scheduler = Scheduler()

NEW_CARDS_PER_DAY = 10
REVIEW_SESSION_CAP = 20


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _card_from_row(row: UserFSRSCard) -> Card:
    return Card(
        state=State(row.state),
        step=row.step,
        stability=row.stability,
        difficulty=row.difficulty,
        due=row.due,
        last_review=row.last_review,
    )


def _update_row_from_card(row: UserFSRSCard, card: Card) -> None:
    row.state = card.state.value
    row.step = card.step
    row.stability = card.stability
    row.difficulty = card.difficulty
    row.due = card.due
    row.last_review = card.last_review


def compute_rating(
    score: Optional[float],
    attempts: Optional[int],
    hints_used: Optional[int],
    struggle_score: Optional[float],
) -> Rating:
    """Map performance signals to an FSRS Rating.

    Thresholds are intentionally simple for the demo.
    score: 0–100, attempts: ≥1, hints_used: ≥0, struggle_score: 0–1
    """
    score = score or 0.0
    attempts = attempts or 1
    hints_used = hints_used or 0
    struggle_score = struggle_score or 0.0

    if score < 40 or attempts >= 4 or struggle_score >= 0.7:
        return Rating.Again
    if score < 65 or attempts >= 3 or hints_used >= 2:
        return Rating.Hard
    if score < 85 or hints_used >= 1:
        return Rating.Good
    return Rating.Easy


# ---------------------------------------------------------------------------
# Enrollment
# ---------------------------------------------------------------------------

def enroll_lesson(db: Session, user_id: int, lesson_id: int) -> dict:
    """Create SRSItems + UserFSRSCards for every vocabulary item in a lesson.

    Returns counts of created / already-existing cards.
    """
    lesson = db.get(Lesson, lesson_id)
    if lesson is None:
        raise ValueError(f"Lesson {lesson_id} not found")

    vocab_items = (
        db.query(Content)
        .filter(Content.lesson_id == lesson_id, Content.content_type == "information_vocab")
        .all()
    )

    created = 0
    skipped = 0
    now = datetime.now(timezone.utc)

    for item in vocab_items:
        # 1. Get-or-create SRSItem
        srs_item = (
            db.query(SRSItem)
            .filter_by(entity_type="information_vocab", entity_id=item.id)
            .first()
        )
        if srs_item is None:
            srs_item = SRSItem(entity_type="information_vocab", entity_id=item.id)
            db.add(srs_item)
            db.flush()  # get srs_item.id

        # 2. Create UserFSRSCard if not yet enrolled
        exists = (
            db.query(UserFSRSCard)
            .filter_by(user_id=user_id, srs_item_id=srs_item.id)
            .first()
        )
        if exists:
            skipped += 1
            continue

        new_card = Card()  # fsrs initialises due = now, state = Learning
        fc = UserFSRSCard(
            user_id=user_id,
            srs_item_id=srs_item.id,
            state=new_card.state.value,
            step=new_card.step,
            stability=new_card.stability,
            difficulty=new_card.difficulty,
            due=new_card.due,
            last_review=new_card.last_review,
        )
        db.add(fc)
        created += 1

    db.commit()
    return {"enrolled": created, "already_enrolled": skipped, "total_vocab": len(vocab_items)}


# ---------------------------------------------------------------------------
# Review queue
# ---------------------------------------------------------------------------

def get_due_cards(db: Session, user_id: int, limit: int = REVIEW_SESSION_CAP) -> list[dict]:
    """Return up to `limit` due UserFSRSCards with their content payload."""
    now = datetime.now(timezone.utc)

    rows = (
        db.query(UserFSRSCard, SRSItem, Content)
        .join(SRSItem, UserFSRSCard.srs_item_id == SRSItem.id)
        .join(Content, SRSItem.entity_id == Content.id)
        .filter(UserFSRSCard.user_id == user_id, UserFSRSCard.due <= now)
        .order_by(UserFSRSCard.due)
        .limit(limit)
        .all()
    )

    return [
        {
            "card_id": fc.id,
            "srs_item_id": srs_item.id,
            "content_id": content.id,
            "content_type": content.content_type,
            "data": content.data,
            "state": fc.state,
            "due": fc.due.isoformat(),
            "reps": fc.reps,
        }
        for fc, srs_item, content in rows
    ]


# ---------------------------------------------------------------------------
# Review submission
# ---------------------------------------------------------------------------

def submit_review(
    db: Session,
    card_id: int,
    user_id: int,
    score: Optional[float] = None,
    attempts: Optional[int] = None,
    hints_used: Optional[int] = None,
    struggle_score: Optional[float] = None,
    rating_override: Optional[int] = None,
) -> dict:
    """Apply a review to a UserFSRSCard.

    Accepts either explicit performance signals (auto-rated) or a direct
    rating_override (1=Again 2=Hard 3=Good 4=Easy) for testing.
    """
    fc = db.get(UserFSRSCard, card_id)
    if fc is None or fc.user_id != user_id:
        raise ValueError(f"Card {card_id} not found for user {user_id}")

    if rating_override is not None:
        rating = Rating(rating_override)
    else:
        rating = compute_rating(score, attempts, hints_used, struggle_score)

    card = _card_from_row(fc)
    updated_card, _ = _scheduler.review_card(card, rating)

    _update_row_from_card(fc, updated_card)
    fc.reps += 1
    if rating == Rating.Again:
        fc.lapses += 1

    db.commit()
    db.refresh(fc)

    return {
        "card_id": fc.id,
        "rating": rating.name,
        "state": State(fc.state).name,
        "due": fc.due.isoformat(),
        "stability": fc.stability,
        "difficulty": fc.difficulty,
        "reps": fc.reps,
        "lapses": fc.lapses,
    }
