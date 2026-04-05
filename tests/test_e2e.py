from __future__ import annotations

import allure
from qa_api.client import (
    AvitoQAClient,
    default_item_body,
    extract_item_id_from_create_response,
    random_seller_id,
)


@allure.feature("E2E")
@allure.story("Сквозной сценарий")
@allure.title("TC-E2E-01: Создать → GET id → statistic → список продавца")
def test_e2e_create_get_stat_list(api: AvitoQAClient) -> None:
    sid = random_seller_id()
    body = {
        "sellerID": sid,
        "name": "e2e-flow",
        "price": 777,
        "statistics": {"likes": 2, "viewCount": 3, "contacts": 4},
    }
    with allure.step("Создание объявления"):
        cr = api.create_item(body)
        assert cr.status_code == 200
        item_id = extract_item_id_from_create_response(cr.text)

    with allure.step("GET /api/1/item/{id}"):
        gr = api.get_item(item_id)
        assert gr.status_code == 200
        item = gr.json()[0]
        assert item["id"] == item_id
        assert item["sellerId"] == sid

    with allure.step("GET /api/1/statistic/{id}"):
        sr = api.get_statistics(item_id)
        assert sr.status_code == 200
        assert sr.json()[0] == body["statistics"]

    with allure.step("GET /api/1/{sellerID}/item"):
        lr = api.list_seller_items(sid)
        assert lr.status_code == 200
        assert any(x["id"] == item_id for x in lr.json())


@allure.feature("E2E")
@allure.story("Консистентность данных")
@allure.title("TC-E2E-02: Повторные чтения возвращают те же данные")
def test_e2e_repeat_get_stable(api: AvitoQAClient) -> None:
    body = default_item_body(name="stable-read")
    cr = api.create_item(body)
    item_id = extract_item_id_from_create_response(cr.text)
    g1 = api.get_item(item_id).json()
    g2 = api.get_item(item_id).json()
    assert g1 == g2
