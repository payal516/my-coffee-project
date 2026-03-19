from flask import Flask, render_template, request, redirect, session, url_for
import sqlite3 as payal

app = Flask(__name__)
app.secret_key = "coffee_secret_key"

# ---------------- DATABASE ----------------
def get_db():
    conn = payal.connect("database.db")
    conn.row_factory = payal.Row
    return conn


def create_user_table():
    conn = get_db()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            email TEXT UNIQUE,
            password TEXT
        )
    """)
    conn.commit()
    conn.close()


def create_order_table():
    conn = get_db()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            item TEXT,
            price INTEGER
        )
    """)
    conn.commit()
    conn.close()


create_user_table()
create_order_table()

# ---------------- ROUTES ----------------

@app.route("/")
def home():
    return render_template("index.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form["name"]
        email = request.form["email"]
        password = request.form["password"]

        conn = get_db()
        conn.execute(
            "INSERT INTO users (name, email, password) VALUES (?, ?, ?)",
            (name, email, password)
        )
        conn.commit()
        conn.close()

        return redirect("/login")

    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form["email"]
        password = request.form["password"]

        conn = get_db()
        user = conn.execute(
            "SELECT * FROM users WHERE email=? AND password=?",
            (email, password)
        ).fetchone()
        conn.close()

        if user:
            session["user_id"] = user["id"]
            session["user_name"] = user["name"]
            return redirect("/")
        else:
            return "Invalid Email or Password"

    return render_template("login.html")


@app.route("/order/<item>/<int:price>")
def order(item, price):
    if "user_id" not in session:
        return redirect("/login")

    qty = int(request.args.get("qty", 1))
    total_price = price * qty

    conn = get_db()
    conn.execute(
        "INSERT INTO orders (user_id, item, price) VALUES (?, ?, ?)",
        (session["user_id"], item, total_price)
    )
    conn.commit()
    conn.close()

    return redirect("/order-success")


@app.route("/order-success")
def order_success():
    return render_template("order_success.html")


@app.route("/my-orders")
def my_orders():
    if "user_id" not in session:
        return redirect("/login")

    conn = get_db()
    orders = conn.execute(
        "SELECT id, item, price FROM orders WHERE user_id = ?",
        (session["user_id"],)
    ).fetchall()
    conn.close()

    return render_template("my_orders.html", orders=orders)

@app.route("/delete-order/<int:order_id>")
def delete_order(order_id):
    if "user_id" not in session:
        return redirect("/login")

    conn = get_db()
    conn.execute(
        "DELETE FROM orders WHERE id = ? AND user_id = ?",
        (order_id, session["user_id"])
    )
    conn.commit()
    conn.close()

    return redirect("/my-orders")



@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('index'))



if __name__ == "__main__":
    app.run(debug=True)
