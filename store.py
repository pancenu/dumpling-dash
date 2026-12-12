"""Menu and order storage. Plain JSON files in data/ -- the truck doesn't need a database."""
import json
import os
import tempfile
import threading
import time
from pathlib import Path

from pricing import quote_order

DATA_DIR = Path(__file__).parent / "data"
MENU_FILE = DATA_DIR / "menu.json"
ORDERS_FILE = DATA_DIR / "orders.json"
_ORDERS_LOCK = threading.Lock()


def load_menu():
    """Return the menu as a dict keyed by item id."""
    with open(MENU_FILE, encoding="utf-8") as f:
        items = json.load(f)
    return {item["id"]: item for item in items}


def _load_orders():
    if not ORDERS_FILE.exists():
        return {}
    with open(ORDERS_FILE, encoding="utf-8") as f:
        return json.load(f)


def _save_orders(orders):
    ORDERS_FILE.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(
        mode="w", encoding="utf-8", dir=ORDERS_FILE.parent,
        prefix=f".{ORDERS_FILE.name}.", suffix=".tmp", delete=False,
    ) as f:
        temporary_file = f.name
        json.dump(orders, f, indent=2)
        f.flush()
        os.fsync(f.fileno())
    try:
        os.replace(temporary_file, ORDERS_FILE)
    except BaseException:
        Path(temporary_file).unlink(missing_ok=True)
        raise


def _next_order_id(orders):
    number = 1001
    used = set(orders)
    while f"DD-{number}" in used:
        number += 1
    return f"DD-{number}"


def validate_quantities(lines):
    """Reject quantities that cannot represent a valid cart amount."""
    for line in lines:
        quantity = line.get("qty") if isinstance(line, dict) else None
        if (
            isinstance(quantity, bool)
            or not isinstance(quantity, int)
            or not 1 <= quantity <= 50
        ):
            raise ValueError("Quantity must be a whole number from 1 to 50")


def place_order(customer, lines):
    """Validate a cart, price it, and save it for the kitchen."""
    menu = load_menu()
    validate_quantities(lines)

    for line in lines:
        item = menu.get(line["id"])
        if item is None:
            raise ValueError(f"We don't have anything called {line['id']}")
        if item.get("available", True) is False:
            raise ValueError(f"Sorry, {item['name']} is sold out")

    quote = quote_order(lines, menu)

    with _ORDERS_LOCK:
        orders = _load_orders()
        order_id = _next_order_id(orders)
        order = {
            "id": order_id,
            "customer": customer,
            "items": [
                {"id": line["id"], "name": menu[line["id"]]["name"], "qty": line["qty"]}
                for line in lines
            ],
            **quote,
            "placed_at": time.strftime("%H:%M:%S"),
            "status": "new",
        }
        orders[order_id] = order
        _save_orders(orders)
    return order


def get_order(order_id):
    return _load_orders().get(order_id)


def all_orders():
    """Newest first, for the kitchen screen."""
    return sorted(_load_orders().values(), key=lambda o: o["id"], reverse=True)
