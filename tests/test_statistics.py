from __future__ import annotations

import allure
from qa_api.client import AvitoQAClient, extract_item_id_from_create_response, random_seller_id


@allure.feature("GET /api/1/statistic/{id}")
@allure.story("Позитивные сценарии")
@allure.title("TC-P30: Статистика по item id совпадает с переданной при создании")
def test_statistics_matches_created(api: AvitoQAClient) -> None:
    body = {
        "sellerID": random_seller_id(),
        "name": "stat-check",
        "price": 200,
        "statistics": {"likes": 5, "viewCount": 7, "contacts": 2},
    }
    cr = api.create_item(body)
    assert cr.status_code == 200
    item_id = extract_item_id_from_create_response(cr.text)
    r = api.get_statistics(item_id)
    assert r.status_code == 200
    stats = r.json()
    assert isinstance(stats, list) and len(stats) == 1
    assert stats[0] == body["statistics"]


@allure.feature("GET /api/1/statistic/{id}")
@allure.story("Негативные сценарии")
@allure.title("TC-N40: Статистика для несуществующего id")
def test_statistics_not_found(api: AvitoQAClient) -> None:
    r = api.get_statistics("00000000-0000-0000-0000-000000000000")
    assert r.status_code == 404


@allure.feature("GET /api/1/statistic/{id}")
@allure.story("Негативные сценарии")
@allure.title("TC-N41: Невалидный UUID в пути статистики")
def test_statistics_invalid_uuid(api: AvitoQAClient) -> None:
    r = api.get_statistics("bad")
    assert r.status_code == 400
