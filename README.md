# StockFlow - Small Business Sales and Stock Management@

StockFlow is a Flask and SQLite mini project that provides authentication, role-based access control, product and category management, stock tracking, sales recording, and dashboard reporting.

<!--
StockFlow is a standalone academic project. The comments below explain how to run,
demonstrate, and understand the system for the group project presentation.
-->

## Project Purpose

The system replaces manual sales and stock records with a single application. An
Administrator manages products and users, while a Cashier creates sales. Every
completed sale automatically reduces the selected product's available quantity.

## Features

- Secure login using hashed passwords
- Admin and Cashier roles
- Product and category management
- Product search
- Stock and reorder-level tracking
- Low-stock indicators
- Sales entry and sales history
- Dashboard totals
- CSRF protection and parameterized database queries

## Requirements

- Python 3.10 or newer
- Flask
- pytest

## Setup

```bash
cd /home/geneva/sales_stock_system
python3 -m pip install -r requirements.txt
python3 app.py
```

Open `http://127.0.0.1:5000`.

Initial account:

- Username: `admin`
- Password: `Admin123!`

Change the secret and initial password before using the system outside a development environment.

## First-Time Demonstration

1. Sign in as `admin`.
2. Open **Products** and add a category.
3. Add a product with a unique SKU, cost price, selling price, quantity, and reorder level.
4. Open **New Sale** and record a sale.
5. Open **Sales** to confirm the invoice and **Products** to confirm stock has decreased.
6. Open **Users** and create a Cashier account for role-testing.

## Key Directories

- `app.py` — application routes, database initialization, authentication, and business logic
- `templates/` — HTML pages rendered by Flask
- `static/style.css` — responsive interface styling
- `tests/` — automated authentication, authorization, and stock tests
- `docs/` — proposal, requirements, design, testing, and presentation material

## Test

```bash
python3 -m pytest -q
```

## Roles

- **Admin:** manages categories, products, and users; can record and view sales.
- **Cashier:** records and views sales; cannot manage products or users.

## Troubleshooting

- If the server cannot start, verify that Flask is installed with `python3 -m pip install -r requirements.txt`.
- If a page reports an invalid CSRF token, reload the page and submit the form again.
- To reset development data, stop the server and delete `sales_stock.db`. Restarting `app.py` recreates the database and default account.
