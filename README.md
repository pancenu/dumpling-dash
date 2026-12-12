# Dumpling Dash

Lab development of Codex Foundations Course from Oracle University
[Codex Foundations](https://codex.ouworkshop.com/courses/codex-foundations/)

Dumpling Dash is a small Python ordering site with a customer storefront and a kitchen screen. It uses only Python's standard library at runtime; `pytest` is used for the test suite.

## Setup on Linux Bash

After cloning the repository, open a Bash shell in the repository directory and run:

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
```

If activation is unavailable, you can run commands directly with the virtual-environment interpreter, for example `.venv/bin/python -m pytest`.

## Run the tests

```bash
python3 -m pytest
```

## Run the site

```bash
python3 server.py
```

Then open <http://127.0.0.1:8080>. The customer ordering page is at `/`, and the kitchen screen is at `/kitchen.html`.

## Local order data

Orders are stored locally in `data/orders.json`, which is intentionally ignored by Git. A fresh clone does not include that file; the application treats a missing order file as an empty order list and creates it when the first order is placed.
