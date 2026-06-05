from sqlalchemy import (
    Column, DateTime, Float, ForeignKey, Integer, String, UniqueConstraint
)
from sqlalchemy.sql import func
from .database import Base


class SRSItem(Base):
    """One row per unique reviewable entity (vocabulary item, alphabet char, grammar point…)."""
    __tablename__ = "srs_items"

    id = Column(Integer, primary_key=True, autoincrement=True)
    entity_type = Column(String(50), nullable=False)   # "vocabulary" for Phase 1
    entity_id = Column(Integer, nullable=False)         # → content.id
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    __table_args__ = (
        UniqueConstraint("entity_type", "entity_id", name="uq_srs_item_entity"),
    )


class UserFSRSCard(Base):
    """FSRS state for one user × one SRSItem. Updated after every review."""
    __tablename__ = "user_fsrs_cards"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    srs_item_id = Column(Integer, ForeignKey("srs_items.id", ondelete="CASCADE"), nullable=False)

    # --- FSRS Card fields (mirrors fsrs.Card) ---
    state = Column(Integer, nullable=False, default=1)  # 1=Learning 2=Review 3=Relearning
    step = Column(Integer, nullable=True)
    stability = Column(Float, nullable=True)
    difficulty = Column(Float, nullable=True)
    due = Column(DateTime(timezone=True), nullable=False)
    last_review = Column(DateTime(timezone=True), nullable=True)

    # --- local counters ---
    reps = Column(Integer, nullable=False, default=0)
    lapses = Column(Integer, nullable=False, default=0)

    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    __table_args__ = (
        UniqueConstraint("user_id", "srs_item_id", name="uq_user_fsrs_card"),
    )
