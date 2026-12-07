# Software Requirements Specification

## Functional Requirements

FR-1: The system shall authenticate active users.

FR-2: The system shall restrict Administrative functions to users with the Admin role.

FR-3: Administrators shall add and search products and categories.

FR-4: The system shall maintain stock quantities and reorder levels.

FR-5: Cashiers and Administrators shall record sales.

FR-6: Recording a sale shall decrease the product quantity in one transaction.

FR-7: The system shall prevent sales that exceed available stock.

FR-8: The dashboard shall show product, stock, sales, low-stock, and recent-sale summaries.

FR-9: Administrators shall create user accounts with Admin or Cashier roles.

## Non-Functional Requirements

- The system shall be usable on desktop and mobile screens.
- Passwords shall be stored as password hashes.
- Database operations shall use parameterized queries.
- POST requests shall use session CSRF validation.
- Invalid input shall produce a clear message.
- Sale updates shall use database transactions.

## Roles

| Role | Permissions |
|---|---|
| Admin | Manage users, categories, products, and sales |
| Cashier | Record and view sales |
