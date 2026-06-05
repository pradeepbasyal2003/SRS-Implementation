"""Run from the project root: python sync_now.py"""
import os
from dotenv import load_dotenv

load_dotenv()

from app.database import SessionLocal
from app.services.sync import sync_group

group_id = int(os.getenv("NOBIGO_TARGET_GROUP_ID", 1))

db = SessionLocal()
try:
    counts = sync_group(db, group_id)
    print(f"Synced group {group_id}: {counts}")
finally:
    db.close()
