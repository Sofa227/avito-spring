from __future__ import annotations

import allure
from qa_api.client import (
    AvitoQAClient,
    default_item_body,
    extract_item_id_from_create_response,
    random_uuid_string,
)


@allure.feature("GET /api/1/item/{id}")
@allure.story("Позитивные сценарии")
@allure.title("TC-P10: Получение объявления по id после создания")
def test_get_item_by_id_success(api: AvitoQAClient) -> None:
    body = default_item_body(name="get-by-id")
    cr = api.create_item(body)
    assert cr.status_code == 200
    item_id = extract_item_id_from_create_response(cr.text)
    r = api.get_item(item_id)
    assert r.status_code == 200
    data = r.json()
    assert isinstance(data, list) and len(data) == 1
    item = data[0]
    assert item["id"] == item_id
    assert item["sellerId"] == body["sellerID"]
    assert item["name"] == body["name"]
    assert item["price"] == body["price"]
    assert item["statistics"] == body["statistics"]
    assert "createdAt" in item


@allure.feature("GET /api/1/item/{id}")
@allure.story("Негативные сценарии")
@allure.title("TC-N20: Невалидный формат id (не UUID)")
def test_get_item_invalid_uuid(api: AvitoQAClient) -> None:
    r = api.get_item("not-a-uuid")
    assert r.status_code == 400


@allure.feature("GET /api/1/item/{id}")
@allure.story("Негативные сценарии")
@allure.title("TC-N21: Несуществующий UUID")
def test_get_item_not_found(api: AvitoQAClient) -> None:
    r = api.get_item("00000000-0000-0000-0000-000000000000")
    assert r.status_code == 404


@allure.feature("GET /api/1/item/{id}")
@allure.story("Негативные сценарии")
@allure.title("TC-N22: Случайный несуществующий UUID")
def test_get_item_random_unknown(api: AvitoQAClient) -> None:
    uid = random_uuid_string()
    r = api.get_item(uid)
    assert r.status_code == 404


@allure.feature("GET /api/1/item")
@allure.story("Негативные сценарии")
@allure.title("TC-N23: GET на эндпоинт создания без id — метод не разрешён")
def test_get_collection_not_allowed(api: AvitoQAClient) -> None:
    r = api.session.get(f"{api.base_url}/api/1/item", timeout=30)
    assert r.status_code == 405
