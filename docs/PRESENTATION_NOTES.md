# Presentation Notes

<!--
Use these points as a speaker script. Members should prepare to explain the
part of the system they implemented or tested.
-->

## 1. Introduction

- Introduce the project name: StockFlow.
- State the real-world problem: manual sales and stock records can be lost or inaccurate.
- Explain the project objectives and intended users.

## 2. Requirements

- Administrative and Cashier users need separate permissions.
- The system must store products, stock, and sales.
- A valid sale must decrease stock automatically.
- Invalid quantities and unauthorized actions must be rejected.

## 3. Live Demonstration

1. Log in as Admin.
2. Create or search for a product.
3. Explain low-stock status.
4. Create a valid sale.
5. Show the invoice and updated stock.
6. Demonstrate insufficient-stock rejection.
7. Log in as Cashier and explain the limited permissions.

## 4. Technical Explanation

- Flask routes receive browser requests.
- HTML templates display the interface.
- SQLite stores users, products, categories, sales, and sale items.
- Passwords are hashed.
- POST routes use CSRF tokens.
- SQL statements use parameters to reduce injection risk.
- Sales and stock updates run in a database transaction.

## 5. Challenges and Solutions

Suggested group discussion points:

- Keeping sale and stock updates consistent
- Preventing users from performing unauthorized actions
- Validating negative quantities and insufficient stock
- Designing a simple interface for desktop and mobile screens
- Testing role-based behavior

## 6. Individual Contribution Questions

Be ready to explain:

- Which requirement you implemented
- Which file contains your implementation
- How a route or database table works
- How you tested your contribution
- What limitation or improvement you would address next
