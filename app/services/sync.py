from sqlalchemy.orm import Session
from app import nobigo_models
from app.services import nobigo_client


def _upsert(db: Session, model_class, lookup: dict, data: dict):
    instance = db.query(model_class).filter_by(**lookup).first()
    if instance:
        for key, value in data.items():
            setattr(instance, key, value)
    else:
        instance = model_class(**{**lookup, **data})
        db.add(instance)
    return instance


def sync_group(db: Session, group_id: int, path_id: int) -> dict:
    counts = {"paths": 1, "lessons": 0, "contents": 0}

    # 1. Group
    group_data = nobigo_client.get_group(group_id)
    _upsert(db, nobigo_models.Group, {"id": group_data["id"]}, _pick_group(group_data))

    # 2. Single path
    path_data = nobigo_client.get_path(path_id)
    _upsert(db, nobigo_models.Path, {"id": path_data["id"]}, _pick_path(path_data))

    # 3. Lessons in that path
    for lesson_data in nobigo_client.get_lessons(path_id):
        _upsert(db, nobigo_models.Lesson, {"id": lesson_data["id"]}, _pick_lesson(lesson_data))
        counts["lessons"] += 1
        print(f"  Syncing lesson {lesson_data['id']} ({lesson_data['lesson_name']})")

        # 4. Contents in that lesson
        for content_data in nobigo_client.get_contents(lesson_data["id"]):
            _upsert(
                db,
                nobigo_models.Content,
                {"lesson_id": lesson_data["id"], "position": content_data["position"]},
                _pick_content(content_data),
            )
            counts["contents"] += 1

    db.commit()
    return counts


# --- Field mappers ---

def _pick_group(d: dict) -> dict:
    return {
        "title": d["title"],
        "subtitle": d.get("subtitle"),
        "description": d.get("description"),
        "sort_order": d.get("sort_order", 0),
        "is_active": d.get("is_active", True),
        "is_published": d.get("is_published", False),
        "total_paths": d.get("total_paths", 0),
        "total_lessons": d.get("total_lessons", 0),
    }


def _pick_path(d: dict) -> dict:
    return {
        "group_id": d["group_id"],
        "name": d["name"],
        "title": d.get("title"),
        "description": d.get("description"),
        "sort_order": d.get("sort_order", 0),
        "is_active": d.get("is_active", True),
        "is_published": d.get("is_published", False),
        "total_lessons": d.get("total_lessons", 0),
        "estimated_duration_minutes": d.get("estimated_duration_minutes", 0),
    }


def _pick_lesson(d: dict) -> dict:
    return {
        "path_id": d["path_id"],
        "group_id": d["group_id"],
        "name": d["lesson_name"],
        "title": d.get("lesson_title"),
        "description": d.get("lesson_description"),
        "lesson_type": d.get("lesson_name", ""),
        "sort_order": d.get("sort_order", 0),
        "is_active": True,
        "is_published": True,
    }


def _pick_content(d: dict) -> dict:
    content_type = d["content_type"]
    return {
        "content_type": content_type,
        "heading": d.get("heading"),
        "level_id": d.get("level_id"),
        "data": d.get(content_type, {}),
    }
