from __future__ import annotations

import re

import allure
import pytest
from qa_api.client import (
    AvitoQAClient,
    default_item_body,
    extract_item_id_from_create_response,
    random_seller_id,
)


@allure.feature("POST /api/1/item")
@allure.story("Позитивные сценарии")
@allure.title("TC-P01: Создание объявления с валидным телом")
def test_create_item_success(api: AvitoQAClient) -> None:
    body = default_item_body()
    with allure.step("POST /api/1/item"):
        r = api.create_item(body)
    assert r.status_code == 200, r.text
    with allure.step("Проверка UUID в ответе"):
        item_id = extract_item_id_from_create_response(r.text)
        assert re.match(
            r"^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$",
            item_id,
        )


@allure.feature("POST /api/1/item")
@allure.story("Позитивные сценарии")
@allure.title("TC-P02: Имя с Unicode и пробелами")
def test_create_item_unicode_name(api: AvitoQAClient) -> None:
    body = default_item_body(name="Котёнок «Мурзик» — тест 日本語")
    r = api.create_item(body)
    assert r.status_code == 200, r.text
    item_id = extract_item_id_from_create_response(r.text)
    g = api.get_item(item_id)
    assert g.status_code == 200
    data = g.json()
    assert isinstance(data, list) and len(data) >= 1
    assert data[0]["name"] == body["name"]


@allure.feature("POST /api/1/item")
@allure.story("Граничные значения")
@allure.title("TC-K01: Минимально допустимая цена (1)")
def test_create_item_min_price(api: AvitoQAClient) -> None:
    body = default_item_body(price=1)
    r = api.create_item(body)
    assert r.status_code == 200, r.text


@allure.feature("POST /api/1/item")
@allure.story("Граничные значения")
@allure.title("TC-K02: Крупная цена в допустимом диапазоне")
def test_create_item_large_price(api: AvitoQAClient) -> None:
    body = default_item_body(price=999_999)
    r = api.create_item(body)
    assert r.status_code == 200, r.text


@allure.feature("POST /api/1/item")
@allure.story("Идемпотентность и дубликаты")
@allure.title("TC-K03: Повторный POST с тем же телом создаёт новый id")
def test_create_item_not_idempotent(api: AvitoQAClient) -> None:
    body = default_item_body()
    r1 = api.create_item(body)
    r2 = api.create_item(body)
    assert r1.status_code == r2.status_code == 200
    id1 = extract_item_id_from_create_response(r1.text)
    id2 = extract_item_id_from_create_response(r2.text)
    assert id1 != id2


@allure.feature("POST /api/1/item")
@allure.story("Граничные значения")
@allure.title("TC-K04: Нулевая статистика (ожидаемо допустима по домену)")
@pytest.mark.xfail(
    reason="BUG-002: zero statistics counters rejected (see BUGS.md).",
    strict=False,
)
def test_create_item_zero_statistics_should_be_valid(api: AvitoQAClient) -> None:
    sid = random_seller_id()
    body = {
        "sellerID": sid,
        "name": "zero-stats",
        "price": 100,
        "statistics": {"likes": 0, "viewCount": 0, "contacts": 0},
    }
    r = api.create_item(body)
    assert r.status_code == 200, r.text


@allure.feature("POST /api/1/item")
@allure.story("Негативные сценарии")
@allure.title("TC-N01: Пустое тело запроса")
def test_create_item_empty_body(api: AvitoQAClient) -> None:
    r = api.session.post(
        f"{api.base_url}/api/1/item",
        json={},
        headers={"Content-Type": "application/json"},
        timeout=30,
    )
    assert r.status_code == 400


@allure.feature("POST /api/1/item")
@allure.story("Негативные сценарии")
@allure.title("TC-N02: Отсутствует sellerID")
def test_create_item_missing_seller_id(api: AvitoQAClient) -> None:
    body = default_item_body()
    del body["sellerID"]
    r = api.create_item(body)
    assert r.status_code == 400


@allure.feature("POST /api/1/item")
@allure.story("Негативные сценарии")
@allure.title("TC-N03: Отсутствует name")
def test_create_item_missing_name(api: AvitoQAClient) -> None:
    body = default_item_body()
    del body["name"]
    r = api.create_item(body)
    assert r.status_code == 400


@allure.feature("POST /api/1/item")
@allure.story("Негативные сценарии")
@allure.title("TC-N04: Отсутствует statistics")
def test_create_item_missing_statistics(api: AvitoQAClient) -> None:
    body = default_item_body()
    del body["statistics"]
    r = api.create_item(body)
    assert r.status_code == 400


@allure.feature("POST /api/1/item")
@allure.story("Негативные сценарии")
@allure.title("TC-N05: Неверный тип price (строка)")
def test_create_item_price_string(api: AvitoQAClient) -> None:
    body = default_item_body()
    body["price"] = "100"
    r = api.create_item(body)
    assert r.status_code == 400


@allure.feature("POST /api/1/item")
@allure.story("Негативные сценарии")
@allure.title("TC-N06: Неверный тип price (float)")
def test_create_item_price_float(api: AvitoQAClient) -> None:
    body = default_item_body()
    body["price"] = 10.5
    r = api.create_item(body)
    assert r.status_code == 400


@allure.feature("POST /api/1/item")
@allure.story("Негативные сценарии")
@allure.title("TC-N07: Цена 0 (граница)")
def test_create_item_price_zero(api: AvitoQAClient) -> None:
    body = default_item_body(price=0)
    r = api.create_item(body)
    assert r.status_code == 400


@allure.feature("POST /api/1/item")
@allure.story("Негативные сценарии")
@allure.title("TC-N08: Отрицательная цена")
@pytest.mark.xfail(
    reason="BUG-001: negative price accepted with 200 (see BUGS.md).",
    strict=False,
)
def test_create_item_negative_price(api: AvitoQAClient) -> None:
    body = default_item_body(price=-10)
    r = api.create_item(body)
    assert r.status_code == 400


@allure.feature("POST /api/1/item")
@allure.story("Негативные сценарии")
@allure.title("TC-N09: Некорректный JSON")
def test_create_item_invalid_json(api: AvitoQAClient) -> None:
    r = api.session.post(
        f"{api.base_url}/api/1/item",
        data="{not json",
        headers={"Content-Type": "application/json"},
        timeout=30,
    )
    assert r.status_code == 400


@allure.feature("POST /api/1/item")
@allure.story("Нефункциональные проверки")
@allure.title("NF-01: Время ответа создания в разумных пределах")
def test_create_item_response_time(api: AvitoQAClient) -> None:
    import time

    body = default_item_body()
    t0 = time.perf_counter()
    r = api.create_item(body)
    dt = time.perf_counter() - t0
    assert r.status_code == 200
    assert dt < 15.0, f"too slow: {dt:.2f}s"
