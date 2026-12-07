import os
import sqlite3
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from app import create_app


def make_app():
    fd, database = tempfile.mkstemp()
    os.close(fd)
    os.unlink(database)
    app = create_app(
        {
            "TESTING": True,
            "DATABASE": database,
            "SECRET_KEY": "test-secret",
        }
    )
    return app, database


def login(client):
    get_response = client.get("/login")
    csrf_token = get_response.text.split('name="csrf_token" value="', 1)[1].split('"', 1)[0]
    return client.post(
        "/login",
        data={"username": "admin", "password": "Admin123!", "csrf_token": csrf_token},
    )


def get_csrf(client, path):
    response = client.get(path)
    return response.text.split('name="csrf_token" value="', 1)[1].split('"', 1)[0]


def test_login_and_dashboard():
    app, database = make_app()
    client = app.test_client()
    response = login(client)
    assert response.status_code == 302
    assert client.get("/dashboard").status_code == 200
    os.unlink(database)


def test_cashier_cannot_add_product():
    app, database = make_app()
    client = app.test_client()
    login(client)
    csrf_token = get_csrf(client, "/products")
    client.post(
        "/users/add",
        data={
            "name": "Cashier",
            "username": "cashier",
            "password": "Cashier123",
            "role": "Cashier",
            "csrf_token": csrf_token,
        },
    )
    client.post("/logout", data={"csrf_token": csrf_token})
    login_page = client.get("/login")
    csrf_token = login_page.text.split('name="csrf_token" value="', 1)[1].split('"', 1)[0]
    response = client.post(
        "/login",
        data={"username": "cashier", "password": "Cashier123", "csrf_token": csrf_token},
    )
    assert response.status_code == 302
    response = client.post(
        "/products/add",
        data={
            "name": "Test",
            "sku": "T-001",
            "category_id": "",
            "cost_price": "5",
            "selling_price": "8",
            "quantity": "10",
            "reorder_level": "2",
            "csrf_token": get_csrf(client, "/products"),
        },
    )
    assert response.status_code == 302
    db = sqlite3.connect(database)
    assert db.execute("SELECT COUNT(*) FROM products").fetchone()[0] == 0
    db.close()
    os.unlink(database)


def test_sale_decrements_stock_in_transaction():
    app, database = make_app()
    client = app.test_client()
    login(client)
    csrf_token = get_csrf(client, "/products")
    client.post(
        "/products/add",
        data={
            "name": "Rice",
            "sku": "RICE-1",
            "category_id": "",
            "cost_price": "10",
            "selling_price": "12",
            "quantity": "20",
            "reorder_level": "5",
            "csrf_token": csrf_token,
        },
    )
    response = client.post(
        "/sales/new",
        data={
            "customer_name": "Walk-in Customer",
            "product_id": "1",
            "quantity": "3",
            "csrf_token": get_csrf(client, "/sales/new"),
        },
    )
    assert response.status_code == 302
    db = sqlite3.connect(database)
    quantity = db.execute("SELECT quantity FROM products WHERE sku = 'RICE-1'").fetchone()[0]
    sale_count = db.execute("SELECT COUNT(*) FROM sales").fetchone()[0]
    db.close()
    assert quantity == 17
    assert sale_count == 1
    os.unlink(database)
