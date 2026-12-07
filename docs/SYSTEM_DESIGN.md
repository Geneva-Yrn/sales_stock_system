# System Analysis and Design

<!--
This design document explains the system architecture and business workflow.
It should be presented together with the interface wireframes and database ERD.
-->

## Architecture

The application uses a three-layer web architecture:

1. Browser interface built with HTML and CSS.
2. Flask application routes and business logic.
3. SQLite relational database.

## Main Workflow

1. User signs in.
2. Cashier enters customer, product, and quantity.
3. System validates the product and available stock.
4. System creates the sale and sale item.
5. System decreases product stock.
6. Dashboard and sales history reflect the result.

## Database Entities

- `users`: account, password hash, and role.
- `categories`: product categories.
- `products`: SKU, prices, quantity, and reorder level.
- `sales`: invoice, customer, total, cashier, and date.
- `sale_items`: product, quantity, unit price, and subtotal for a sale.

## Data Flow

User input -> Flask route validation -> parameterized SQL operation -> SQLite transaction -> rendered response/report.

## Use-Case Summary

| Actor | Use Case |
|---|---|
| Administrator | Sign in, manage categories, manage products, manage users, record sales, view reports |
| Cashier | Sign in, record sales, view sales history |

## Use-Case Diagram

```text
+----------------+       +-----------------------+
| Administrator  |       | Cashier               |
+-------+--------+       +-----------+-----------+
        |                            |
        | Manage users/categories    | Record sale
        | Manage products            | View sales
        | Record/view sale           |
        |                            |
        +------------+---------------+
                     |
              +------v------+
              |  StockFlow  |
              |  System     |
              +-------------+
```

## Data Flow Diagram — Level 0

```text
+--------------+       Login/Sales/Product Data       +--------------+
| Admin or     | ----------------------------------> |              |
| Cashier      |                                     |  StockFlow  |
+--------------+ <-- Confirmation, Reports, Errors --|   System     |
                                                     +------+-------+
                                                            |
                                                            | SQL
                                                     +------v-------+
                                                     | SQLite       |
                                                     | Database     |
                                                     +--------------+
```

## Entity Relationship Diagram

```text
USERS 1 -------- * SALES
                1
                |
                * SALE_ITEMS * -------- 1 PRODUCTS
                                             |
                                             *
                                             |
                                         CATEGORIES 1
```

Text relationship descriptions:

- One user can process many sales.
- One sale can contain many sale items.
- One product can appear in many sale items.
- One category can contain many products.

## Interface Areas

- Login
- Dashboard
- Products
- New Sale
- Sales History
- User Management

## Database Table Design

| Table | Main Fields | Purpose |
|---|---|---|
| users | id, name, username, password_hash, role, active | Store account and role information |
| categories | id, name | Classify products |
| products | id, name, sku, category_id, cost_price, selling_price, quantity, reorder_level | Store product and inventory information |
| sales | id, invoice_number, customer_name, total, sold_by, created_at | Store a completed sale |
| sale_items | id, sale_id, product_id, quantity, unit_price, subtotal | Store products included in a sale |
