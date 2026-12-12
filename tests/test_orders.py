import pytest

import store


@pytest.fixture
def isolated_store(tmp_path, monkeypatch):
    monkeypatch.setattr(store, "ORDERS_FILE", tmp_path / "orders.json")


@pytest.mark.parametrize(
    ("line", "label"),
    [
        ({"id": "pork-potstickers", "qty": -3}, "negative"),
        ({"id": "pork-potstickers", "qty": 0}, "zero"),
        ({"id": "pork-potstickers", "qty": 1.5}, "decimal"),
        ({"id": "pork-potstickers", "qty": "three"}, "text"),
        ({"id": "pork-potstickers", "qty": True}, "true"),
        ({"id": "pork-potstickers", "qty": False}, "false"),
        ({"id": "pork-potstickers"}, "missing"),
        ({"id": "pork-potstickers", "qty": 51}, "over the limit"),
    ],
)
def test_place_order_rejects_bad_quantities(isolated_store, line, label):
    with pytest.raises(ValueError, match="Quantity must be a whole number from 1 to 50"):
        store.place_order("Guest", [line])


def test_place_order_accepts_normal_quantity(isolated_store):
    order = store.place_order(
        "Guest", [{"id": "pork-potstickers", "qty": 2}]
    )

    assert order["items"][0]["qty"] == 2
    assert order["total"] == 20.81
