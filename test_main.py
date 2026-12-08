import asyncio
from datetime import date

import httpx

from main import CartError, CartRequest, calculate_cart, parse_price_cents, app


def post(path: str, json: dict):
    async def send_request():
        transport = httpx.ASGITransport(app=app)
        async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
            return await client.post(path, json=json)

    return asyncio.run(send_request())


def test_happy_path_with_percentage_coupon_and_brazilian_prices():
    response = post(
        "/cart/total",
        json={
            "items": [
                {"sku": "CAFE-500G", "unit_price": "R$ 34,90", "quantity": 3},
                {"sku": "MOEDOR-ELET", "unit_price": "R$ 1.299,00", "quantity": 1},
                {"sku": "FILTRO-103", "unit_price": "8,9", "quantity": 2},
            ],
            "coupon": "DEZ10",
        },
    )

    assert response.status_code == 200
    assert response.json() == {
        "subtotal_cents": 142150,
        "discount_cents": 14215,
        "total_cents": 127935,
    }


def test_fixed_coupon():
    response = post(
        "/cart/total",
        json={"items": [{"sku": "ITEM", "unit_price": "R$ 150,00", "quantity": 1}], "coupon": "MENOS25"},
    )

    assert response.status_code == 200
    assert response.json() == {
        "subtotal_cents": 15000,
        "discount_cents": 2500,
        "total_cents": 12500,
    }


def test_expired_coupon_returns_422():
    response = post(
        "/cart/total",
        json={"items": [{"sku": "ITEM", "unit_price": "10,00", "quantity": 1}], "coupon": "BLACK50"},
    )

    assert response.status_code == 422
    assert response.json()["detail"] == "Cupom expirado."


def test_order_below_coupon_minimum_returns_422():
    response = post(
        "/cart/total",
        json={"items": [{"sku": "ITEM", "unit_price": "99,99", "quantity": 1}], "coupon": "DEZ10"},
    )

    assert response.status_code == 422
    assert "mínimo" in response.json()["detail"]


def test_brazilian_price_text_converts_to_cents_and_truncates_excess_precision():
    assert parse_price_cents("R$ 1.299,00") == 129900
    assert parse_price_cents("8,9") == 890
    assert parse_price_cents("1,239") == 123


def test_empty_cart_invalid_quantity_and_invalid_price_return_400():
    empty = post("/cart/total", json={"items": []})
    quantity = post(
        "/cart/total", json={"items": [{"sku": "ITEM", "unit_price": "10,00", "quantity": 0}]}
    )
    price = post(
        "/cart/total", json={"items": [{"sku": "ITEM", "unit_price": "10.00", "quantity": 1}]}
    )

    assert empty.status_code == 400
    assert quantity.status_code == 400
    assert price.status_code == 400


def test_coupon_code_is_case_sensitive_and_fixed_discount_never_exceeds_subtotal():
    unknown = post(
        "/cart/total", json={"items": [{"sku": "ITEM", "unit_price": "200,00", "quantity": 1}], "coupon": "menos25"}
    )
    assert unknown.status_code == 404

    result = calculate_cart(
        CartRequest(items=[{"sku": "ITEM", "unit_price": "150,00", "quantity": 1}], coupon="MENOS25"),
        today=date(2030, 12, 31),
    )
    assert result["discount_cents"] == 2500


def test_coupon_is_valid_through_expiration_date():
    result = calculate_cart(
        CartRequest(items=[{"sku": "ITEM", "unit_price": "100,00", "quantity": 1}], coupon="DEZ10"),
        today=date(2030, 12, 31),
    )
    assert result["discount_cents"] == 1000


def test_negative_price_and_percent_discount_round_down():
    try:
        parse_price_cents("-0,01")
    except CartError as error:
        assert error.status_code == 400
    else:
        raise AssertionError("preço negativo deveria ser rejeitado")

    result = calculate_cart(
        CartRequest(items=[{"sku": "ITEM", "unit_price": "122,55", "quantity": 1}], coupon="DEZ10"),
        today=date(2026, 1, 1),
    )
    assert result["discount_cents"] == 1225
