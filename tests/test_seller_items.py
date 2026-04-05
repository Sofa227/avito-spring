from __future__ import annotations

import allure
from qa_api.client import (
    AvitoQAClient,
    default_item_body,
    extract_item_id_from_create_response,
    random_seller_id,
)


@allure.feature("GET /api/1/{sellerID}/item")
@allure.story("Позитивные сценарии")
@allure.title("TC-P20: Список объявлений продавца содержит созданные записи")
def test_list_seller_items_contains_created(api: AvitoQAClient) -> None:
    sid = random_seller_id()
    b1 = default_item_body(seller_id=sid, name="seller-a")
    b2 = default_item_body(seller_id=sid, name="seller-b")
    r1 = api.create_item(b1)
    r2 = api.create_item(b2)
    assert r1.status_code == r2.status_code == 200
    id1 = extract_item_id_from_create_response(r1.text)
    id2 = extract_item_id_from_create_response(r2.text)

    r = api.list_seller_items(sid)
    assert r.status_code == 200
    data = r.json()
    assert isinstance(data, list)
    ids = {x["id"] for x in data}
    assert id1 in ids and id2 in ids
    for row in data:
        if row["id"] in (id1, id2):
            assert row["sellerId"] == sid


@allure.feature("GET /api/1/{sellerID}/item")
@allure.story("Позитивные сценарии")
@allure.title("TC-P21: Уникальные id у объявлений одного продавца")
def test_list_seller_items_unique_ids(api: AvitoQAClient) -> None:
    sid = random_seller_id()
    ids: set[str] = set()
    for i in range(3):
        body = default_item_body(seller_id=sid, name=f"multi-{i}")
        cr = api.create_item(body)
        assert cr.status_code == 200
        ids.add(extract_item_id_from_create_response(cr.text))
    assert len(ids) == 3

    listed = api.list_seller_items(sid).json()
    listed_ids = [x["id"] for x in listed if x["id"] in ids]
    assert len(set(listed_ids)) == 3


@allure.feature("GET /api/1/{sellerID}/item")
@allure.story("Негативные сценарии")
@allure.title("TC-N30: Некорректный sellerID в пути")
def test_list_seller_items_invalid_seller_id(api: AvitoQAClient) -> None:
    r = api.session.get(f"{api.base_url}/api/1/abc/item", timeout=30)
    assert r.status_code == 400
