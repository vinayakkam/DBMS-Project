<<<<<<< HEAD
# ⚡ ShopEasy — Online Shopping System

> A full-stack online shopping system built with **Python Flask** and **MySQL** as a DBMS college project. Features user authentication, product browsing, cart management, order placement, wishlist, and an admin panel.

---

## 🌐 Live Demo

> Run locally at `http://127.0.0.1:5000`

---

## ✨ Features

### 🛍️ Customer Features
- **User Registration & Login** — secure auth with hashed passwords (`werkzeug`)
- **Product Browsing** — search, filter by category, sort by price/rating
- **Product Detail Page** — full description, ratings, related products
- **Add to Cart** — quantity control, update & remove items
- **Wishlist** — save products with AJAX toggle (no page reload)
- **Checkout & Payment** — Credit/Debit Card, UPI, Net Banking, Cash on Delivery
- **Order History** — view past orders with status tracking
- **Profile Page** — edit name, phone, address; view order history & stats

### ⚙️ Admin Features
- **Product Management** — add, delete, update stock
- **Order Management** — update order status (Confirmed → Shipped → Delivered)
- **User Management** — view and delete users
- **Cart Management** — view and remove any cart item
- **Dashboard Stats** — total products, users, orders, revenue

---

## 🗄️ Database Schema

### ER Diagram

## 🗄️ ER Diagram

```mermaid
erDiagram
    USERS ||--o{ CART : "has"
    USERS ||--o{ ORDERS : "places"
    USERS ||--o{ WISHLIST : "saves"
    PRODUCTS ||--o{ CART : "in"
    PRODUCTS ||--o{ ORDER_ITEMS : "in"
    PRODUCTS ||--o{ WISHLIST : "in"
    ORDERS ||--|{ ORDER_ITEMS : "contains"

    USERS {
        int user_id PK
        varchar name
        varchar email
        varchar password
        varchar phone
        text address
    }
    PRODUCTS {
        int product_id PK
        varchar name
        decimal price
        int stock
        varchar category
        decimal rating
    }
    CART {
        int cart_id PK
        int user_id FK
        int product_id FK
        int quantity
    }
    ORDERS {
        int order_id PK
        int user_id FK
        date order_date
        decimal total_amount
        varchar status
    }
    ORDER_ITEMS {
        int order_id FK
        int product_id FK
        int quantity
    }
    WISHLIST {
        int wishlist_id PK
        int user_id FK
        int product_id FK
    }
```

### Tables Overview

| Table | Description |
|-------|-------------|
| `users` | Registered customers with hashed passwords |
| `products` | Product catalog with category, rating, stock |
| `cart` | Active cart items per user |
| `orders` | Placed orders with payment method and status |
| `order_items` | Individual items within each order |
| `wishlist` | Products saved by users for later |

---

## 🛠️ Tech Stack

| Layer | Technology |
|-------|------------|
| Backend | Python 3, Flask |
| Database | MySQL 8.0 |
| ORM/Driver | PyMySQL |
| Auth | Werkzeug (password hashing) |
| Server | Waitress (production WSGI) |
| Frontend | HTML, CSS, Vanilla JS |

---

## 🚀 Setup & Installation

### Prerequisites
- Python 3.10+
- MySQL 8.0+
- pip

### 1. Clone the repository
```bash
git clone https://github.com/vinayakkam/DBMS-Project.git
cd DBMS-Project
```

### 2. Create virtual environment
```bash
python -m venv .venv
.venv\Scripts\activate        # Windows
source .venv/bin/activate     # macOS/Linux
```

### 3. Install dependencies
```bash
pip install flask pymysql waitress werkzeug python-dotenv
```

### 4. Configure the database
Create a `.env` file in the root directory:
```env
DB_HOST=127.0.0.1
DB_PORT=3306
DB_USER=root
DB_PASSWORD=your_password
DB_NAME=online_shop
```

### 5. Set up the database
Run the SQL schema in MySQL Workbench or CLI:
```bash
mysql -u root -p < schema.sql
```

### 6. Run the application
```bash
python app.py
```

Visit `http://127.0.0.1:5000` in your browser.

---

## 📁 Project Structure

```
DBMS-Project/
├── app.py              # Main Flask application (all routes)
├── db.py               # Database connection helper
├── schema.sql          # Full database schema + sample data
├── upgrade.sql         # Migration script for new columns
├── .env                # Environment variables (not committed)
├── .gitignore
└── templates/
    ├── base.html       # Base layout with navbar
    ├── login.html      # Login page
    ├── register.html   # Registration page
    ├── shop.html       # Main shop with products & cart
    ├── product.html    # Product detail page
    ├── wishlist.html   # Wishlist page
    ├── profile.html    # User profile & order history
    ├── checkout.html   # Payment / checkout page
    ├── order_success.html  # Order confirmation page
    ├── admin.html      # Admin panel
    └── admin_login.html    # Admin login
```

---

## 🔐 Default Credentials

| Role | Access |
|------|--------|
| User | Register at `/register` |
| Admin | Visit `/admin/login` — password: `admin@shopeasy` |

> **Note:** Change the admin password in `app.py` before deploying.

---

## 📸 Pages

| Page | Route |
|------|-------|
| Shop | `/` |
| Product Detail | `/product/<id>` |
| Wishlist | `/wishlist` |
| Checkout | `/checkout` |
| Profile | `/profile` |
| Admin Panel | `/admin` |

---

## 🗃️ Key SQL Concepts Used

- `JOIN` — linking orders with users and products
- `FOREIGN KEY` with `ON DELETE CASCADE` — automatic cleanup
- `TRANSACTION` — atomic order placement
- `GROUP BY` — order item summaries
- `SUBQUERY` — dynamic total amount calculation
- `UNIQUE KEY` — preventing duplicate wishlist entries

---

## 👨‍💻 Author

**Vinayak** — DBMS Project, 2025–26

---

## 📄 License

This project is licensed under the [MIT License](LICENSE).
=======
# DBMS-Project
>>>>>>> 9e3ecfff747e6aed86a97aa4d207caede7ff5972
