# Dumpling Dash

Dumpling Dash is a small Python ordering site with a customer storefront and a kitchen screen. It uses only Python's standard library at runtime; `pytest` is used for the test suite.

## Setup on Windows PowerShell

After cloning the repository, open PowerShell in the repository directory and run:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
py -m pip install -r requirements.txt
```

If PowerShell blocks activation, you can still run the commands below with the virtual-environment interpreter directly, for example `\.venv\Scripts\python.exe -m pytest`.

## Run the tests

```powershell
py -m pytest
```

## Run the site

```powershell
py server.py
```

Then open <http://127.0.0.1:8080>. The customer ordering page is at `/`, and the kitchen screen is at `/kitchen.html`.

## Local order data

Orders are stored locally in `data/orders.json`, which is intentionally ignored by Git. A fresh clone does not include that file; the application treats a missing order file as an empty order list and creates it when the first order is placed.
