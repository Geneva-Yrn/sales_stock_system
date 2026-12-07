# Test Report

<!--
This report separates automated tests from manual demonstration tests.
The final presentation should show at least one successful and one rejected workflow.
-->

## Test Strategy

- Unit tests validate individual behavior.
- Integration tests validate routes, sessions, database writes, and authorization.
- System tests should confirm complete browser workflows before submission.

## Automated Cases

| ID | Test | Expected Result |
|---|---|---|
| TC-01 | Login with valid Administrator credentials | Redirect to dashboard |
| TC-02 | Cashier attempts to add a product | Product is not created |
| TC-03 | Record a valid sale | Stock decreases and one sale is stored |

## Security Checks

- Passwords are hashed.
- SQL statements use parameters.
- POST routes validate a CSRF session token.
- Administrative routes verify the session role.

## Execution

Run:

```bash
python3 -m pytest -q
```

## Manual System Test Cases

| ID | Steps | Expected Result |
|---|---|---|
| ST-01 | Sign in with invalid credentials | Access is denied and an error appears |
| ST-02 | Add a product as Admin | Product appears in the product table |
| ST-03 | Attempt to create a duplicate SKU | The system rejects the duplicate |
| ST-04 | Sell more units than are available | The sale is rejected |
| ST-05 | Complete a valid sale | Invoice is created and stock decreases |
| ST-06 | Sign in as Cashier and open Products | Product management controls are unavailable |
| ST-07 | Resize the browser to mobile width | Tables and forms remain usable |

## Test Evidence to Record

For final submission, save screenshots or screen recordings showing:

- Successful Administrator login
- Product creation
- Low-stock or insufficient-stock validation
- Successful sale
- Updated stock quantity
- Sales-history entry
- Cashier role restriction
