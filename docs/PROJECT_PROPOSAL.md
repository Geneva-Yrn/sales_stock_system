# Project Proposal

## Problem

Small businesses often record stock and sales manually, causing errors, stockouts, and weak sales records.

## Objectives

- Provide secure sign-in for system users.
- Maintain product, category, and inventory records.
- Record sales and reduce stock automatically.
- Show low-stock warnings and basic sales totals.
- Provide separate Admin and Cashier responsibilities.

## Intended Users

- Business owners and managers (Administrators).
- Sales staff (Cashiers).

## Proposed Solution

StockFlow is a responsive Python/Flask web system backed by SQLite. It implements role-based access control and one complete sale workflow.

## Scope

Included: authentication, product/category management, stock quantities, sales entry, sales history, dashboard metrics, and basic reporting.

Excluded: supplier purchasing, taxation, payment gateways, accounting exports, and multi-store operations.

## Limitations

The system is suitable for small businesses and a single local deployment. SQLite is not intended for very high concurrent traffic.
