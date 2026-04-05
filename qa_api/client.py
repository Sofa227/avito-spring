from __future__ import annotations

import random
import re
import uuid
from typing import Any

import requests

UUID_RE = re.compile(
    r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}",
    re.IGNORECASE,
)


def random_seller_id() -> int:
    return random.randint(111_111, 999_999)


def extract_item_id_from_create_response(text: str) -> str:
    m = UUID_RE.search(text)
    assert m is not None, f"No UUID in create response: {text!r}"
    return m.group(0).lower()


def default_item_body(
    seller_id: int | None = None,
    *,
    name: str = "autotest-item",
    price: int = 100,
    likes: int = 1,
    view_count: int = 1,
    contacts: int = 1,
) -> dict[str, Any]:
    """Build a valid create payload. Counters default to 1 (QA stand rejects zeros; see BUGS.md)."""
    sid = seller_id if seller_id is not None else random_seller_id()
    return {
        "sellerID": sid,
        "name": name,
        "price": price,
        "statistics": {
            "likes": likes,
            "viewCount": view_count,
            "contacts": contacts,
        },
    }


class AvitoQAClient:
    def __init__(self, base_url: str, session: requests.Session | None = None) -> None:
        self.base_url = base_url.rstrip("/")
        self.session = session or requests.Session()
        self.session.headers.setdefault("Accept", "application/json")

    def create_item(self, body: dict[str, Any]) -> requests.Response:
        return self.session.post(
            f"{self.base_url}/api/1/item",
            json=body,
            headers={"Content-Type": "application/json"},
            timeout=30,
        )

    def get_item(self, item_id: str) -> requests.Response:
        return self.session.get(f"{self.base_url}/api/1/item/{item_id}", timeout=30)

    def list_seller_items(self, seller_id: int) -> requests.Response:
        return self.session.get(f"{self.base_url}/api/1/{seller_id}/item", timeout=30)

    def get_statistics(self, item_id: str) -> requests.Response:
        return self.session.get(f"{self.base_url}/api/1/statistic/{item_id}", timeout=30)

    def create_item_and_id(self, body: dict[str, Any] | None = None) -> tuple[str, dict[str, Any]]:
        payload = body or default_item_body()
        r = self.create_item(payload)
        r.raise_for_status()
        item_id = extract_item_id_from_create_response(r.text)
        return item_id, payload


def random_uuid_string() -> str:
    return str(uuid.uuid4())
