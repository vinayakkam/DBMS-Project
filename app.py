from flask import Flask, render_template, request, redirect, session, url_for, flash, jsonify
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps
from db import get_connection
from waitress import serve

app = Flask(__name__)
app.secret_key = "shopeasy_super_secret_2024"
ADMIN_SECRET = "admin@shopeasy"

# ── DECORATORS ──────────────────────────────────────────
def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if "user_id" not in session:
            flash("Please log in to continue.", "error")
            return redirect(url_for("login"))
        return f(*args, **kwargs)
    return decorated

def admin_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if not session.get("is_admin"):
            return redirect(url_for("admin_login"))
        return f(*args, **kwargs)
    return decorated

# ── HELPERS ──────────────────────────────────────────────
PRODUCT_EMOJIS = {
    'laptop':'💻','phone':'📱','headphone':'🎧','watch':'⌚','camera':'📷',
    'tablet':'📱','keyboard':'⌨️','mouse':'🖱️','monitor':'🖥️','speaker':'🔊',
    'tv':'📺','gaming':'🎮','book':'📚','shirt':'👕','shoes':'👟','bag':'👜',
    'chair':'🪑','fan':'🌀','fridge':'🧊','earphone':'🎧','charger':'🔌'
}
def auto_emoji(name):
    for key, emoji in PRODUCT_EMOJIS.items():
        if key in name.lower(): return emoji
    return '📦'

def get_cart_count(uid):
    conn = get_connection(); cur = conn.cursor()
    cur.execute("SELECT COALESCE(SUM(quantity),0) FROM cart WHERE user_id=%s", (uid,))
    n = int(cur.fetchone()[0]); conn.close(); return n

def get_wishlist_ids(uid):
    conn = get_connection(); cur = conn.cursor()
    cur.execute("SELECT product_id FROM wishlist WHERE user_id=%s", (uid,))
    ids = {r[0] for r in cur.fetchall()}; conn.close(); return ids

# ── AUTH ─────────────────────────────────────────────────
@app.route("/register", methods=["GET","POST"])
def register():
    if "user_id" in session: return redirect(url_for("index"))
    if request.method == "POST":
        name = request.form["name"].strip()
        email = request.form["email"].strip().lower()
        pw = request.form["password"]
        confirm = request.form["confirm"]
        if not name or not email or not pw:
            flash("All fields are required.", "error"); return render_template("register.html")
        if pw != confirm:
            flash("Passwords do not match.", "error"); return render_template("register.html")
        if len(pw) < 6:
            flash("Password must be at least 6 characters.", "error"); return render_template("register.html")
        try:
            conn = get_connection(); cur = conn.cursor()
            cur.execute("INSERT INTO users (name, email, password) VALUES (%s,%s,%s)",
                        (name, email, generate_password_hash(pw)))
            conn.commit()
            uid = cur.lastrowid; conn.close()
            session.update({"user_id": uid, "user_name": name, "is_admin": False})
            flash(f"Welcome aboard, {name}! 🎉", "success")
            return redirect(url_for("index"))
        except Exception as e:
            flash("Email already registered." if "Duplicate" in str(e) else f"Error: {e}", "error")
    return render_template("register.html")

@app.route("/login", methods=["GET","POST"])
def login():
    if "user_id" in session: return redirect(url_for("index"))
    if request.method == "POST":
        email = request.form["email"].strip().lower()
        pw = request.form["password"]
        if not email or not pw:
            flash("Please fill in all fields.", "error"); return render_template("login.html")
        try:
            conn = get_connection(); cur = conn.cursor()
            cur.execute("SELECT user_id, name, password FROM users WHERE email=%s", (email,))
            user = cur.fetchone(); conn.close()
            if user and check_password_hash(user[2], pw):
                session.update({"user_id": user[0], "user_name": user[1], "is_admin": False})
                flash(f"Welcome back, {user[1]}! 👋", "success")
                return redirect(url_for("index"))
            flash("Invalid email or password.", "error")
        except Exception as e:
            flash(f"Error: {e}", "error")
    return render_template("login.html")

@app.route("/logout")
def logout():
    session.clear()
    flash("Logged out successfully.", "success")
    return redirect(url_for("login"))

# ── SHOP ─────────────────────────────────────────────────
@app.route("/")
@login_required
def index():
    uid = session["user_id"]
    search = request.args.get("q", "").strip()
    category = request.args.get("cat", "")
    sort = request.args.get("sort", "default")

    conn = get_connection(); cur = conn.cursor()

    # Build query
    base = "SELECT product_id, name, price, stock, emoji, category, description, rating, review_count FROM products WHERE 1=1"
    params = []
    if search:
        base += " AND name LIKE %s"; params.append(f"%{search}%")
    if category:
        base += " AND category = %s"; params.append(category)
    if sort == "price_asc":   base += " ORDER BY price ASC"
    elif sort == "price_desc": base += " ORDER BY price DESC"
    elif sort == "rating":     base += " ORDER BY rating DESC"
    elif sort == "name":       base += " ORDER BY name ASC"
    else:                      base += " ORDER BY product_id ASC"

    cur.execute(base, params)
    products = cur.fetchall()

    # Categories
    cur.execute("SELECT DISTINCT category FROM products WHERE category IS NOT NULL ORDER BY category")
    categories = [r[0] for r in cur.fetchall()]

    # Cart
    cur.execute("""SELECT p.name, c.quantity, p.price, p.emoji, c.cart_id
                   FROM cart c JOIN products p ON c.product_id=p.product_id
                   WHERE c.user_id=%s""", (uid,))
    cart = cur.fetchall()
    cart_total = sum(float(i[2]) * i[1] for i in cart)

    # Orders
    cur.execute("SELECT order_id, order_date, total_amount, status FROM orders WHERE user_id=%s ORDER BY order_id DESC LIMIT 5", (uid,))
    orders = cur.fetchall()
    cur.execute("SELECT COUNT(*) FROM orders WHERE user_id=%s", (uid,))
    order_count = cur.fetchone()[0]

    # Total spend
    cur.execute("SELECT COALESCE(SUM(total_amount),0) FROM orders WHERE user_id=%s", (uid,))
    total_spend = float(cur.fetchone()[0])

    conn.close()
    wishlist_ids = get_wishlist_ids(uid)

    return render_template("shop.html",
        products=products, cart=cart, cart_total=cart_total,
        orders=orders, order_count=order_count, total_spend=total_spend,
        cart_count=get_cart_count(uid), wishlist_ids=wishlist_ids,
        categories=categories, search=search, category=category, sort=sort
    )

@app.route("/product/<int:pid>")
@login_required
def product_detail(pid):
    uid = session["user_id"]
    conn = get_connection(); cur = conn.cursor()
    cur.execute("SELECT product_id, name, price, stock, emoji, category, description, rating, review_count FROM products WHERE product_id=%s", (pid,))
    p = cur.fetchone()
    if not p: conn.close(); return redirect(url_for("index"))

    cur.execute("SELECT product_id, name, price, stock, emoji, category FROM products WHERE category=%s AND product_id!=%s LIMIT 4",
                (p[5], pid))
    related = cur.fetchall()
    conn.close()
    wishlist_ids = get_wishlist_ids(uid)
    return render_template("product.html", p=p, related=related,
        cart_count=get_cart_count(uid), wishlist_ids=wishlist_ids)

@app.route("/add_cart", methods=["POST"])
@login_required
def add_cart():
    uid = session["user_id"]
    pid = int(request.form["product_id"])
    qty = int(request.form.get("quantity", 1))
    try:
        conn = get_connection(); cur = conn.cursor()
        cur.execute("SELECT cart_id, quantity FROM cart WHERE user_id=%s AND product_id=%s", (uid, pid))
        ex = cur.fetchone()
        if ex: cur.execute("UPDATE cart SET quantity=%s WHERE cart_id=%s", (ex[1]+qty, ex[0]))
        else:  cur.execute("INSERT INTO cart (user_id,product_id,quantity) VALUES(%s,%s,%s)", (uid,pid,qty))
        conn.commit(); conn.close()
        flash("Added to cart! 🛒", "success")
    except Exception as e:
        flash(f"Error: {e}", "error")
    return redirect(request.referrer or url_for("index"))

@app.route("/remove_cart", methods=["POST"])
@login_required
def remove_cart():
    uid = session["user_id"]
    try:
        conn = get_connection(); cur = conn.cursor()
        cur.execute("DELETE FROM cart WHERE cart_id=%s AND user_id=%s", (request.form["cart_id"], uid))
        conn.commit(); conn.close()
        flash("Removed from cart.", "success")
    except Exception as e:
        flash(f"Error: {e}", "error")
    return redirect(request.referrer or url_for("index"))

@app.route("/update_cart", methods=["POST"])
@login_required
def update_cart():
    uid = session["user_id"]
    try:
        conn = get_connection(); cur = conn.cursor()
        qty = int(request.form["quantity"])
        if qty <= 0:
            cur.execute("DELETE FROM cart WHERE cart_id=%s AND user_id=%s", (request.form["cart_id"], uid))
        else:
            cur.execute("UPDATE cart SET quantity=%s WHERE cart_id=%s AND user_id=%s",
                        (qty, request.form["cart_id"], uid))
        conn.commit(); conn.close()
    except Exception as e:
        flash(f"Error: {e}", "error")
    return redirect(url_for("index"))

# ── WISHLIST ──────────────────────────────────────────────
@app.route("/wishlist/toggle", methods=["POST"])
@login_required
def toggle_wishlist():
    uid = session["user_id"]
    pid = int(request.form["product_id"])
    try:
        conn = get_connection(); cur = conn.cursor()
        cur.execute("SELECT wishlist_id FROM wishlist WHERE user_id=%s AND product_id=%s", (uid, pid))
        if cur.fetchone():
            cur.execute("DELETE FROM wishlist WHERE user_id=%s AND product_id=%s", (uid, pid))
            msg = "removed"
        else:
            cur.execute("INSERT INTO wishlist (user_id, product_id) VALUES (%s,%s)", (uid, pid))
            msg = "added"
        conn.commit(); conn.close()
        return jsonify({"status": msg})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/wishlist")
@login_required
def wishlist():
    uid = session["user_id"]
    conn = get_connection(); cur = conn.cursor()
    cur.execute("""SELECT p.product_id, p.name, p.price, p.stock, p.emoji, p.category, p.rating
                   FROM wishlist w JOIN products p ON w.product_id=p.product_id
                   WHERE w.user_id=%s ORDER BY w.added_at DESC""", (uid,))
    items = cur.fetchall(); conn.close()
    return render_template("wishlist.html", items=items,
        cart_count=get_cart_count(uid), wishlist_ids={i[0] for i in items})

# ── PROFILE ───────────────────────────────────────────────
@app.route("/profile")
@login_required
def profile():
    uid = session["user_id"]
    conn = get_connection(); cur = conn.cursor()
    cur.execute("SELECT user_id, name, email, phone, address, created_at FROM users WHERE user_id=%s", (uid,))
    user = cur.fetchone()
    cur.execute("SELECT o.order_id, o.order_date, o.total_amount, o.status, COUNT(oi.product_id) as items FROM orders o LEFT JOIN order_items oi ON o.order_id=oi.order_id WHERE o.user_id=%s GROUP BY o.order_id ORDER BY o.order_id DESC", (uid,))
    orders = cur.fetchall()
    cur.execute("SELECT COUNT(*) FROM wishlist WHERE user_id=%s", (uid,))
    wish_count = cur.fetchone()[0]
    cur.execute("SELECT COALESCE(SUM(total_amount),0) FROM orders WHERE user_id=%s", (uid,))
    total_spend = float(cur.fetchone()[0])
    conn.close()
    return render_template("profile.html", user=user, orders=orders,
        wish_count=wish_count, total_spend=total_spend, cart_count=get_cart_count(uid))

@app.route("/profile/update", methods=["POST"])
@login_required
def update_profile():
    uid = session["user_id"]
    try:
        conn = get_connection(); cur = conn.cursor()
        name = request.form["name"].strip()
        cur.execute("UPDATE users SET name=%s, phone=%s, address=%s WHERE user_id=%s",
                    (name, request.form.get("phone",""), request.form.get("address",""), uid))
        conn.commit(); conn.close()
        session["user_name"] = name
        flash("Profile updated! ✅", "success")
    except Exception as e:
        flash(f"Error: {e}", "error")
    return redirect(url_for("profile"))

# ── CHECKOUT & ORDERS ────────────────────────────────────
@app.route("/checkout")
@login_required
def checkout():
    uid = session["user_id"]
    conn = get_connection(); cur = conn.cursor()
    cur.execute("""SELECT p.name, c.quantity, p.price, p.emoji, c.cart_id
                   FROM cart c JOIN products p ON c.product_id=p.product_id
                   WHERE c.user_id=%s""", (uid,))
    cart = cur.fetchall(); conn.close()
    if not cart:
        flash("Your cart is empty!", "error"); return redirect(url_for("index"))
    cart_total = sum(float(i[2]) * i[1] for i in cart)
    return render_template("checkout.html", cart=cart, cart_total=cart_total,
        cart_count=get_cart_count(uid))

@app.route("/place_order", methods=["POST"])
@login_required
def place_order():
    uid = session["user_id"]
    pm  = request.form.get("payment_method", "card")
    if pm == "card":
        cn = request.form.get("card_number","").replace(" ","")
        if not request.form.get("card_name") or len(cn) < 16:
            flash("Please enter valid card details.", "error")
            return redirect(url_for("checkout"))
    elif pm == "upi":
        if "@" not in request.form.get("upi_id",""):
            flash("Please enter a valid UPI ID.", "error")
            return redirect(url_for("checkout"))
    try:
        conn = get_connection(); cur = conn.cursor()
        cur.execute("SELECT COUNT(*) FROM cart WHERE user_id=%s", (uid,))
        if cur.fetchone()[0] == 0:
            flash("Cart is empty!", "error"); conn.close(); return redirect(url_for("index"))

        cur.execute("INSERT INTO orders (user_id,order_date,total_amount,payment_method,status) VALUES(%s,CURDATE(),0,%s,'confirmed')", (uid, pm))
        oid = cur.lastrowid
        cur.execute("INSERT INTO order_items (order_id,product_id,quantity) SELECT %s,product_id,quantity FROM cart WHERE user_id=%s", (oid, uid))
        cur.execute("""UPDATE products SET stock=stock-(SELECT quantity FROM cart WHERE cart.product_id=products.product_id AND user_id=%s)
                       WHERE product_id IN (SELECT product_id FROM cart WHERE user_id=%s)""", (uid, uid))
        cur.execute("""UPDATE orders SET total_amount=(SELECT SUM(p.price*c.quantity) FROM cart c JOIN products p ON c.product_id=p.product_id WHERE c.user_id=%s)
                       WHERE order_id=%s""", (uid, oid))
        cur.execute("SELECT total_amount FROM orders WHERE order_id=%s", (oid,))
        total = float(cur.fetchone()[0])
        cur.execute("DELETE FROM cart WHERE user_id=%s", (uid,))
        conn.commit(); conn.close()

        session.update({"last_order_id": oid, "last_order_total": total, "last_payment": pm})
        return redirect(url_for("order_success"))
    except Exception as e:
        flash(f"Order failed: {e}", "error"); return redirect(url_for("checkout"))

@app.route("/order_success")
@login_required
def order_success():
    oid = session.pop("last_order_id", None)
    if not oid: return redirect(url_for("index"))
    return render_template("order_success.html",
        order_id=oid, total=session.pop("last_order_total", 0),
        payment=session.pop("last_payment","card"), cart_count=0)

# ── ADMIN ────────────────────────────────────────────────
@app.route("/admin/login", methods=["GET","POST"])
def admin_login():
    if request.method == "POST":
        if request.form.get("password") == ADMIN_SECRET:
            session["is_admin"] = True
            flash("Welcome, Admin! 👋", "success")
            return redirect(url_for("admin_panel"))
        flash("Wrong password.", "error")
    return render_template("admin_login.html")

@app.route("/admin/logout", methods=["POST"])
def admin_logout():
    session.pop("is_admin", None)
    return redirect(url_for("index"))

@app.route("/admin")
@admin_required
def admin_panel():
    conn = get_connection(); cur = conn.cursor()
    cur.execute("SELECT product_id,name,price,stock,emoji,category,rating FROM products ORDER BY product_id")
    products = cur.fetchall()
    cur.execute("""SELECT c.cart_id,c.user_id,u.name,p.name,p.emoji,c.quantity
                   FROM cart c JOIN users u ON c.user_id=u.user_id JOIN products p ON c.product_id=p.product_id""")
    all_cart = cur.fetchall()
    cur.execute("SELECT user_id,name,email,created_at FROM users ORDER BY user_id")
    all_users = cur.fetchall()
    cur.execute("SELECT COUNT(*) FROM orders"); total_orders = cur.fetchone()[0]
    cur.execute("SELECT COALESCE(SUM(total_amount),0) FROM orders"); total_revenue = float(cur.fetchone()[0])
    cur.execute("SELECT COUNT(*) FROM users"); total_users = cur.fetchone()[0]
    cur.execute("SELECT o.order_id,u.name,o.order_date,o.total_amount,o.status,o.payment_method FROM orders o JOIN users u ON o.user_id=u.user_id ORDER BY o.order_id DESC LIMIT 10")
    recent_orders = cur.fetchall()
    conn.close()
    return render_template("admin.html", products=products, all_cart=all_cart,
        all_users=all_users, total_orders=total_orders, total_revenue=total_revenue,
        total_users=total_users, recent_orders=recent_orders, cart_count=0)

@app.route("/admin/add_product", methods=["POST"])
@admin_required
def admin_add_product():
    name = request.form["name"]
    try:
        conn = get_connection(); cur = conn.cursor()
        cur.execute("INSERT INTO products (name,price,stock,emoji,category,description) VALUES(%s,%s,%s,%s,%s,%s)",
            (name, request.form["price"], request.form["stock"],
             request.form.get("emoji","") or auto_emoji(name),
             request.form.get("category","Electronics"),
             request.form.get("description","")))
        conn.commit(); conn.close()
        flash("Product added! ✅", "success")
    except Exception as e: flash(f"Error: {e}", "error")
    return redirect(url_for("admin_panel"))

@app.route("/admin/update_stock", methods=["POST"])
@admin_required
def admin_update_stock():
    try:
        conn = get_connection(); cur = conn.cursor()
        cur.execute("UPDATE products SET stock=%s WHERE product_id=%s",
                    (request.form["stock"], request.form["product_id"]))
        conn.commit(); conn.close()
        flash("Stock updated! 📊", "success")
    except Exception as e: flash(f"Error: {e}", "error")
    return redirect(url_for("admin_panel"))

@app.route("/admin/delete_product", methods=["POST"])
@admin_required
def admin_delete_product():
    pid = request.form["product_id"]
    try:
        conn = get_connection(); cur = conn.cursor()
        cur.execute("DELETE FROM cart WHERE product_id=%s", (pid,))
        cur.execute("DELETE FROM wishlist WHERE product_id=%s", (pid,))
        cur.execute("DELETE FROM products WHERE product_id=%s", (pid,))
        conn.commit(); conn.close()
        flash("Product deleted.", "success")
    except Exception as e: flash(f"Error: {e}", "error")
    return redirect(url_for("admin_panel"))

@app.route("/admin/remove_cart_item", methods=["POST"])
@admin_required
def admin_remove_cart_item():
    try:
        conn = get_connection(); cur = conn.cursor()
        cur.execute("DELETE FROM cart WHERE cart_id=%s", (request.form["cart_id"],))
        conn.commit(); conn.close()
        flash("Removed.", "success")
    except Exception as e: flash(f"Error: {e}", "error")
    return redirect(url_for("admin_panel"))

@app.route("/admin/delete_user", methods=["POST"])
@admin_required
def admin_delete_user():
    try:
        conn = get_connection(); cur = conn.cursor()
        cur.execute("DELETE FROM users WHERE user_id=%s", (request.form["user_id"],))
        conn.commit(); conn.close()
        flash("User deleted.", "success")
    except Exception as e: flash(f"Error: {e}", "error")
    return redirect(url_for("admin_panel"))

@app.route("/admin/update_order_status", methods=["POST"])
@admin_required
def admin_update_order_status():
    try:
        conn = get_connection(); cur = conn.cursor()
        cur.execute("UPDATE orders SET status=%s WHERE order_id=%s",
                    (request.form["status"], request.form["order_id"]))
        conn.commit(); conn.close()
        flash("Order status updated.", "success")
    except Exception as e: flash(f"Error: {e}", "error")
    return redirect(url_for("admin_panel"))
print("http://127.0.0.1:5000")
if __name__ == "__main__":
    serve(app, host="127.0.0.1", port=5000)
    print("http://127.0.0.1:5000")
