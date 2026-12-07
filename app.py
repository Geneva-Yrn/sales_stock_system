import os
import sqlite3
from datetime import datetime
from functools import wraps
from pathlib import Path

from flask import (
    Flask,
    flash,
    g,
    redirect,
    render_template,
    request,
    session,
    url_for,
)
from werkzeug.security import check_password_hash, generate_password_hash


BASE_DIR = Path(__file__).resolve().parent
DATABASE = BASE_DIR / "sales_stock.db"


def create_app(test_config=None):
    app = Flask(__name__)
    app.config.update(
        SECRET_KEY=os.environ.get("SECRET_KEY", "change-this-secret-key"),
        DATABASE=str(test_config.get("DATABASE", DATABASE)) if test_config else str(DATABASE),
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE="Lax",
    )
    if test_config:
        app.config.update(test_config)

    def get_db():
        if "db" not in g:
            g.db = sqlite3.connect(app.config["DATABASE"])
            g.db.row_factory = sqlite3.Row
        return g.db

    @app.teardown_appcontext
    def close_db(_error=None):
        db = g.pop("db", None)
        if db is not None:
            db.close()

    def init_db():
        db = get_db()
        db.executescript(
            """
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                username TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                role TEXT NOT NULL CHECK(role IN ('Admin', 'Cashier')),
                active INTEGER NOT NULL DEFAULT 1
            );
            CREATE TABLE IF NOT EXISTS categories (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT UNIQUE NOT NULL
            );
            CREATE TABLE IF NOT EXISTS products (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                sku TEXT UNIQUE NOT NULL,
                category_id INTEGER,
                cost_price REAL NOT NULL CHECK(cost_price >= 0),
                selling_price REAL NOT NULL CHECK(selling_price >= 0),
                quantity INTEGER NOT NULL DEFAULT 0 CHECK(quantity >= 0),
                reorder_level INTEGER NOT NULL DEFAULT 5 CHECK(reorder_level >= 0),
                FOREIGN KEY(category_id) REFERENCES categories(id)
            );
            CREATE TABLE IF NOT EXISTS sales (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                invoice_number TEXT UNIQUE NOT NULL,
                customer_name TEXT NOT NULL,
                total REAL NOT NULL CHECK(total >= 0),
                sold_by INTEGER NOT NULL,
                created_at TEXT NOT NULL,
                FOREIGN KEY(sold_by) REFERENCES users(id)
            );
            CREATE TABLE IF NOT EXISTS sale_items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                sale_id INTEGER NOT NULL,
                product_id INTEGER NOT NULL,
                quantity INTEGER NOT NULL CHECK(quantity > 0),
                unit_price REAL NOT NULL CHECK(unit_price >= 0),
                subtotal REAL NOT NULL CHECK(subtotal >= 0),
                FOREIGN KEY(sale_id) REFERENCES sales(id),
                FOREIGN KEY(product_id) REFERENCES products(id)
            );
            """
        )
        existing = db.execute("SELECT id FROM users WHERE username = 'admin'").fetchone()
        if not existing:
            db.execute(
                "INSERT INTO users(name, username, password_hash, role) VALUES (?, ?, ?, ?)",
                ("System Administrator", "admin", generate_password_hash("Admin123!"), "Admin"),
            )
        db.commit()

    def generate_csrf_token():
        token = session.get("csrf_token")
        if not token:
            import secrets

            token = secrets.token_hex(32)
            session["csrf_token"] = token
        return token

    @app.context_processor
    def inject_template_context():
        return {
            "current_user": session.get("user"),
            "csrf_token": generate_csrf_token,
        }

    def login_required(view):
        @wraps(view)
        def wrapped(*args, **kwargs):
            if not session.get("user"):
                return redirect(url_for("login"))
            return view(*args, **kwargs)

        return wrapped

    def role_required(*roles):
        def decorator(view):
            @wraps(view)
            def wrapped(*args, **kwargs):
                if session.get("user", {}).get("role") not in roles:
                    flash("You do not have permission to perform this action.", "danger")
                    return redirect(url_for("dashboard"))
                return view(*args, **kwargs)

            return wrapped

        return decorator

    @app.before_request
    def csrf_protect():
        if request.method == "POST":
            sent = request.form.get("csrf_token")
            if not sent or sent != session.get("csrf_token"):
                return "Invalid or missing CSRF token.", 403

    @app.route("/")
    def index():
        if session.get("user"):
            return redirect(url_for("dashboard"))
        return redirect(url_for("login"))

    @app.route("/login", methods=["GET", "POST"])
    def login():
        if request.method == "POST":
            username = request.form.get("username", "").strip()
            password = request.form.get("password", "")
            db = get_db()
            user = db.execute(
                "SELECT * FROM users WHERE username = ? AND active = 1", (username,)
            ).fetchone()
            if user and check_password_hash(user["password_hash"], password):
                session.clear()
                session["user"] = {"id": user["id"], "name": user["name"], "role": user["role"]}
                session["csrf_token"] = generate_csrf_token()
                flash("Welcome back.", "success")
                return redirect(url_for("dashboard"))
            flash("Invalid username or password.", "danger")
        return render_template("login.html")

    @app.route("/logout", methods=["POST"])
    @login_required
    def logout():
        session.clear()
        flash("You have been logged out.", "success")
        return redirect(url_for("login"))

    @app.route("/dashboard")
    @login_required
    def dashboard():
        db = get_db()
        metrics = {
            "products": db.execute("SELECT COUNT(*) FROM products").fetchone()[0],
            "stock": db.execute("SELECT COALESCE(SUM(quantity), 0) FROM products").fetchone()[0],
            "sales": db.execute("SELECT COALESCE(SUM(total), 0) FROM sales").fetchone()[0],
            "low_stock": db.execute(
                "SELECT COUNT(*) FROM products WHERE quantity <= reorder_level"
            ).fetchone()[0],
        }
        recent_sales = db.execute(
            """
            SELECT s.*, u.name AS cashier_name
            FROM sales s JOIN users u ON u.id = s.sold_by
            ORDER BY s.created_at DESC LIMIT 5
            """
        ).fetchall()
        return render_template("dashboard.html", metrics=metrics, recent_sales=recent_sales)

    @app.route("/products")
    @login_required
    def products():
        db = get_db()
        search = request.args.get("search", "").strip()
        if search:
            rows = db.execute(
                """
                SELECT p.*, c.name AS category_name
                FROM products p LEFT JOIN categories c ON c.id = p.category_id
                WHERE p.name LIKE ? OR p.sku LIKE ?
                ORDER BY p.name
                """,
                (f"%{search}%", f"%{search}%"),
            ).fetchall()
        else:
            rows = db.execute(
                """
                SELECT p.*, c.name AS category_name
                FROM products p LEFT JOIN categories c ON c.id = p.category_id
                ORDER BY p.name
                """
            ).fetchall()
        categories = db.execute("SELECT * FROM categories ORDER BY name").fetchall()
        return render_template("products.html", products=rows, categories=categories)

    @app.route("/products/add", methods=["POST"])
    @login_required
    @role_required("Admin")
    def add_product():
        name = request.form.get("name", "").strip()
        sku = request.form.get("sku", "").strip().upper()
        category_id = request.form.get("category_id") or None
        try:
            cost_price = float(request.form.get("cost_price", ""))
            selling_price = float(request.form.get("selling_price", ""))
            quantity = int(request.form.get("quantity", ""))
            reorder_level = int(request.form.get("reorder_level", ""))
        except (TypeError, ValueError):
            flash("Enter valid numeric values.", "danger")
            return redirect(url_for("products"))
        if not name or not sku or min(cost_price, selling_price) < 0 or quantity < 0 or reorder_level < 0:
            flash("Product details are invalid.", "danger")
            return redirect(url_for("products"))
        try:
            get_db().execute(
                """
                INSERT INTO products
                (name, sku, category_id, cost_price, selling_price, quantity, reorder_level)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (name, sku, category_id, cost_price, selling_price, quantity, reorder_level),
            )
            get_db().commit()
            flash("Product added successfully.", "success")
        except sqlite3.IntegrityError:
            flash("A product with that SKU already exists.", "danger")
        return redirect(url_for("products"))

    @app.route("/categories/add", methods=["POST"])
    @login_required
    @role_required("Admin")
    def add_category():
        name = request.form.get("name", "").strip()
        if not name:
            flash("Category name is required.", "danger")
        else:
            try:
                get_db().execute("INSERT INTO categories(name) VALUES (?)", (name,))
                get_db().commit()
                flash("Category added successfully.", "success")
            except sqlite3.IntegrityError:
                flash("That category already exists.", "danger")
        return redirect(url_for("products"))

    @app.route("/sales/new", methods=["GET", "POST"])
    @login_required
    def new_sale():
        db = get_db()
        if request.method == "POST":
            customer_name = request.form.get("customer_name", "").strip()
            product_id = request.form.get("product_id")
            try:
                quantity = int(request.form.get("quantity", ""))
            except (TypeError, ValueError):
                quantity = 0
            if not customer_name or quantity <= 0:
                flash("Customer name and a positive quantity are required.", "danger")
                return redirect(url_for("new_sale"))
            product = db.execute("SELECT * FROM products WHERE id = ?", (product_id,)).fetchone()
            if not product:
                flash("Please select a valid product.", "danger")
            elif quantity > product["quantity"]:
                flash("Insufficient stock. Available quantity: " + str(product["quantity"]), "danger")
            else:
                invoice_number = "INV-" + datetime.now().strftime("%Y%m%d%H%M%S")
                subtotal = round(product["selling_price"] * quantity, 2)
                try:
                    db.execute("BEGIN")
                    cursor = db.execute(
                        """
                        INSERT INTO sales
                        (invoice_number, customer_name, total, sold_by, created_at)
                        VALUES (?, ?, ?, ?, ?)
                        """,
                        (
                            invoice_number,
                            customer_name,
                            subtotal,
                            session["user"]["id"],
                            datetime.now().isoformat(timespec="seconds"),
                        ),
                    )
                    db.execute(
                        """
                        INSERT INTO sale_items(sale_id, product_id, quantity, unit_price, subtotal)
                        VALUES (?, ?, ?, ?, ?)
                        """,
                        (cursor.lastrowid, product["id"], quantity, product["selling_price"], subtotal),
                    )
                    db.execute(
                        "UPDATE products SET quantity = quantity - ? WHERE id = ?",
                        (quantity, product["id"]),
                    )
                    db.commit()
                    flash(f"Sale recorded successfully. Invoice: {invoice_number}", "success")
                    return redirect(url_for("sales"))
                except sqlite3.Error:
                    db.rollback()
                    flash("The sale could not be recorded.", "danger")
        products_rows = db.execute(
            "SELECT * FROM products WHERE quantity > 0 ORDER BY name"
        ).fetchall()
        return render_template("sale_form.html", products=products_rows)

    @app.route("/sales")
    @login_required
    def sales():
        db = get_db()
        rows = db.execute(
            """
            SELECT s.*, u.name AS cashier_name
            FROM sales s JOIN users u ON u.id = s.sold_by
            ORDER BY s.created_at DESC
            """
        ).fetchall()
        return render_template("sales.html", sales=rows)

    @app.route("/users")
    @login_required
    @role_required("Admin")
    def users():
        rows = get_db().execute(
            "SELECT id, name, username, role, active FROM users ORDER BY name"
        ).fetchall()
        return render_template("users.html", users=rows)

    @app.route("/users/add", methods=["POST"])
    @login_required
    @role_required("Admin")
    def add_user():
        name = request.form.get("name", "").strip()
        username = request.form.get("username", "").strip().lower()
        password = request.form.get("password", "")
        role = request.form.get("role", "")
        if not name or not username or len(password) < 8 or role not in ("Admin", "Cashier"):
            flash("A valid name, username, 8-character password and role are required.", "danger")
            return redirect(url_for("users"))
        try:
            get_db().execute(
                """
                INSERT INTO users(name, username, password_hash, role)
                VALUES (?, ?, ?, ?)
                """,
                (name, username, generate_password_hash(password), role),
            )
            get_db().commit()
            flash("User added successfully.", "success")
        except sqlite3.IntegrityError:
            flash("That username is already in use.", "danger")
        return redirect(url_for("users"))

    with app.app_context():
        init_db()
    return app


app = create_app()


if __name__ == "__main__":
    app.run(debug=os.environ.get("FLASK_DEBUG") == "1", host="127.0.0.1", port=5000)
