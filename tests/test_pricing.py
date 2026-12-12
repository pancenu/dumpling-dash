from datetime import date

import pytest

from pricing import quote_order

MENU = {
    "pork-potstickers": {"id": "pork-potstickers", "price": 9.5, "tags": ["potsticker", "pork"]},
    "scallion-pancake": {"id": "scallion-pancake", "price": 6.75, "tags": ["side"]},
}

EDGE_CASE_MENU = {
    "under-threshold": {"id": "under-threshold", "price": 99.99, "tags": []},
    "at-threshold": {"id": "at-threshold", "price": 100.00, "tags": []},
    "over-threshold": {"id": "over-threshold", "price": 100.01, "tags": []},
}

FRIDAY = date(2026, 10, 2)
TUESDAY = date(2026, 10, 6)


def test_small_order_has_no_discount():
    quote = quote_order([{"id": "scallion-pancake", "qty": 2}], MENU, today=FRIDAY)
    assert quote["discount"] == 0
    assert quote["subtotal"] == 13.5


def test_big_order_gets_discount():
    # 12 x $9.50 = $114, 15% off = $17.10
    quote = quote_order([{"id": "pork-potstickers", "qty": 12}], MENU, today=FRIDAY)
    assert quote["discount"] == 17.1


def test_half_cent_discount_rounds_up():
    # 11 x $9.50 = $104.50, 15% off = $15.675, which rounds half up to $15.68
    quote = quote_order([{"id": "pork-potstickers", "qty": 11}], MENU, today=FRIDAY)
    assert quote["discount"] == 15.68


def test_danas_order_has_expected_tax_and_total():
    quote = quote_order([{"id": "pork-potstickers", "qty": 12}], MENU, today=FRIDAY)
    assert quote["tax"] == 9.21
    assert quote["total"] == 106.11


def test_order_of_99_99_gets_no_discount():
    quote = quote_order([{"id": "under-threshold", "qty": 1}], EDGE_CASE_MENU, today=FRIDAY)
    assert quote["discount"] == 0


def test_order_of_100_00_gets_15_dollar_discount_and_expected_total():
    quote = quote_order([{"id": "at-threshold", "qty": 1}], EDGE_CASE_MENU, today=FRIDAY)
    assert quote["discount"] == 15.00
    assert quote["total"] == 93.08


def test_order_of_100_01_gets_15_dollar_discount():
    quote = quote_order([{"id": "over-threshold", "qty": 1}], EDGE_CASE_MENU, today=FRIDAY)
    assert quote["discount"] == 15.00


def test_potsticker_gets_tuesday_special_on_2026_10_06():
    quote = quote_order([{"id": "pork-potstickers", "qty": 1}], MENU, today=TUESDAY)
    assert quote["subtotal"] == 7.5


def test_potsticker_has_regular_price_on_friday_2026_10_02():
    quote = quote_order([{"id": "pork-potstickers", "qty": 1}], MENU, today=FRIDAY)
    assert quote["subtotal"] == 9.5
