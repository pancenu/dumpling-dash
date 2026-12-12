#!/usr/bin/env python3
"""Place ten concurrent orders against a running Dumpling Dash server."""

import json
import threading
import uuid
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


SERVER = "http://localhost:8080"
ORDER_COUNT = 10
TIMEOUT_SECONDS = 10


def request_json(request):
    with urlopen(request, timeout=TIMEOUT_SECONDS) as response:
        return response.status, json.load(response)


def main():
    run_token = uuid.uuid4().hex
    customers = [f"rush-{run_token}-{number}" for number in range(ORDER_COUNT)]
    start = threading.Barrier(ORDER_COUNT)
    results = [None] * ORDER_COUNT

    def place(number):
        customer = customers[number]
        payload = {
            "customer": customer,
            "lines": [{"id": "pork-potstickers", "qty": 1}],
        }
        request = Request(
            f"{SERVER}/api/orders",
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        try:
            start.wait()
            status, body = request_json(request)
            if status == 201 and isinstance(body, dict) and body.get("id"):
                results[number] = ("confirmation", body["id"])
            else:
                results[number] = ("error", None)
        except (HTTPError, URLError, OSError, ValueError, json.JSONDecodeError) as error:
            results[number] = ("error", str(error))
        except threading.BrokenBarrierError as error:
            results[number] = ("error", str(error))

    workers = [threading.Thread(target=place, args=(number,)) for number in range(ORDER_COUNT)]
    for worker in workers:
        worker.start()
    for worker in workers:
        worker.join()

    confirmations = [result for result in results if result and result[0] == "confirmation"]
    errors = ORDER_COUNT - len(confirmations)
    order_numbers = {result[1] for result in confirmations}

    kitchen_request = Request(f"{SERVER}/api/orders")
    try:
        _, kitchen_orders = request_json(kitchen_request)
        expected_customers = set(customers)
        kitchen_count = sum(
            1
            for order in kitchen_orders
            if order.get("customer") in expected_customers
        )
    except (HTTPError, URLError, OSError, ValueError, json.JSONDecodeError) as error:
        print(f"Kitchen request error: {error}")
        kitchen_count = 0

    print(f"Errors: {errors}")
    print(f"Confirmations: {len(confirmations)}")
    print(f"Different order numbers: {len(order_numbers)}")
    print(f"New orders on kitchen screen: {kitchen_count}")

    passed = (
        errors == 0
        and len(confirmations) == ORDER_COUNT
        and len(order_numbers) == ORDER_COUNT
        and kitchen_count == ORDER_COUNT
    )
    print("PASS" if passed else "FAIL")


if __name__ == "__main__":
    main()
