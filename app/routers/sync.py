import os
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.services.sync import sync_group

router = APIRouter(prefix="/sync", tags=["sync"])


@router.post("/")
def run_sync(db: Session = Depends(get_db)):
    group_id = int(os.getenv("NOBIGO_TARGET_GROUP_ID", 1))
    path_id = int(os.getenv("NOBIGO_TARGET_PATH_ID", 1))
    counts = sync_group(db, group_id, path_id)
    return {"status": "ok", "group_id": group_id, "path_id": path_id, **counts}
