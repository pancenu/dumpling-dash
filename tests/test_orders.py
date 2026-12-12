import threading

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


def test_concurrent_orders_get_different_numbers(isolated_store):
    count = 20
    ready = threading.Barrier(count)
    orders = [None] * count

    def place(number):
        ready.wait()
        orders[number] = store.place_order(
            f"Guest {number}", [{"id": "pork-potstickers", "qty": 1}]
        )

    threads = [threading.Thread(target=place, args=(number,)) for number in range(count)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()

    order_numbers = {order["id"] for order in orders}
    assert len(order_numbers) == count
    assert len(store.all_orders()) == count
