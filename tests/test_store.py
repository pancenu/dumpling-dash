import json

import pytest

import store


def test_place_order_rejects_unavailable_item(tmp_path, monkeypatch):
    menu_file = tmp_path / "menu.json"
    orders_file = tmp_path / "orders.json"
    menu_file.write_text(
        json.dumps(
            [
                {
                    "id": "truffle-dumplings",
                    "name": "Truffle Mushroom Dumplings",
                    "price": 14.75,
                    "tags": ["vegetarian"],
                    "available": False,
                }
            ]
        ),
        encoding="utf-8",
    )
    monkeypatch.setattr(store, "MENU_FILE", menu_file)
    monkeypatch.setattr(store, "ORDERS_FILE", orders_file)

    with pytest.raises(ValueError, match="Truffle Mushroom Dumplings is sold out"):
        store.place_order("Guest", [{"id": "truffle-dumplings", "qty": 1}])

    assert not orders_file.exists()
