import os
import httpx
from typing import Generator

BASE_URL = os.getenv("NOBIGO_API_BASE_URL", "").rstrip("/") + "/api/v1"

_client = httpx.Client(follow_redirects=True, timeout=30)


def _paginate(path: str, data_key: str, params: dict = {}) -> Generator[dict, None, None]:
    """
    Fetch all items from an endpoint.
    Responses are shaped: {"status": "success", "data": {data_key: [...]}}
    The API returns all results in a single response (no pagination needed).
    """
    response = _client.get(f"{BASE_URL}{path}", params=params)
    response.raise_for_status()
    yield from response.json().get("data", {}).get(data_key, [])


def get_group(group_id: int) -> dict:
    response = _client.get(f"{BASE_URL}/groups/{group_id}/")
    response.raise_for_status()
    return response.json()["data"]["group"]


def get_path(path_id: int) -> dict:
    response = _client.get(f"{BASE_URL}/paths/{path_id}/")
    response.raise_for_status()
    return response.json()["data"]["path"]


def get_paths(group_id: int) -> Generator[dict, None, None]:
    return _paginate("/paths/", data_key="items", params={"group_id": group_id})


def get_lessons(path_id: int) -> Generator[dict, None, None]:
    return _paginate("/lessons/", data_key="lessons", params={"path_id": path_id})


def get_contents(lesson_id: int) -> Generator[dict, None, None]:
    return _paginate("/content/", data_key="content", params={"lesson_id": lesson_id})
