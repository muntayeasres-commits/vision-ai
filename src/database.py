from datetime import datetime, timedelta, timezone
import hashlib
import secrets
import sqlite3
import hmac
from pathlib import Path
DATABASE_PATH = "data/test_vision_ai.db"
def get_connection():
    Path(DATABASE_PATH).parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(DATABASE_PATH)
    connection.execute("PRAGMA foreign_keys=ON")
    return connection
def create_businesses_table():
    connection = get_connection()
    connection.execute("""
        CREATE TABLE IF NOT EXISTS businesses (
            business_id INTEGER PRIMARY KEY,
            business_name TEXT NOT NULL,
            business_type TEXT NOT NULL
        )
    """)
    connection.commit()
    connection.close()
def create_user_tables():
    connection = get_connection()
    try:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY,
                full_name TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE COLLATE NOCASE,
                password_hash TEXT NOT NULL,
                is_active INTEGER NOT NULL DEFAULT 1
                    CHECK(is_active IN (0, 1)),
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
        """)
        connection.execute("""
            CREATE TABLE IF NOT EXISTS business_users (
                membership_id INTEGER PRIMARY KEY,
                user_id INTEGER NOT NULL,
                business_id INTEGER NOT NULL,
                role TEXT NOT NULL
                    CHECK(role IN ('owner', 'manager', 'employee')),
                UNIQUE(user_id, business_id),
                FOREIGN KEY(user_id)
                    REFERENCES users(user_id),
                FOREIGN KEY(business_id)
                    REFERENCES businesses(business_id)
            )
        """)
        connection.execute("""
            CREATE TABLE IF NOT EXISTS user_sessions (
                session_id INTEGER PRIMARY KEY,
                user_id INTEGER NOT NULL,
                token_hash TEXT NOT NULL UNIQUE,
                expires_at TEXT NOT NULL,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY(user_id)
                    REFERENCES users(user_id)
                    ON DELETE CASCADE
            )
        """)
        connection.commit()
    finally:
        connection.close()
def create_login_session(user_id, days=7):
    token = secrets.token_urlsafe(32)
    token_hash = hashlib.sha256(token.encode()).hexdigest()

    expires_at = (
        datetime.now(timezone.utc) + timedelta(days=days)
    ).isoformat()

    connection = get_connection()

    try:
        connection.execute("""
            INSERT INTO user_sessions (
                user_id,
                token_hash,
                expires_at
            )
            VALUES (?, ?, ?)
        """, (user_id, token_hash, expires_at))

        connection.commit()

        return token

    finally:
        connection.close()
def get_user_from_session(token):
    if not token:
        return None

    token_hash = hashlib.sha256(token.encode()).hexdigest()

    connection = get_connection()

    try:
        result = connection.execute("""
            SELECT
                users.user_id,
                users.full_name,
                users.email,
                user_sessions.expires_at
            FROM user_sessions
            JOIN users
                ON user_sessions.user_id = users.user_id
            WHERE user_sessions.token_hash = ?
            AND users.is_active = 1
        """, (token_hash,))

        user = result.fetchone()

        if user is None:
            return None

        expires_at = datetime.fromisoformat(user[3])

        if expires_at <= datetime.now(timezone.utc):
            connection.execute("""
                DELETE FROM user_sessions
                WHERE token_hash = ?
            """, (token_hash,))

            connection.commit()
            return None

        return {
            "user_id": user[0],
            "full_name": user[1],
            "email": user[2],
        }

    finally:
        connection.close()
def delete_login_session(token):
    if not token:
        return

    token_hash = hashlib.sha256(token.encode()).hexdigest()

    connection = get_connection()

    try:
        connection.execute("""
            DELETE FROM user_sessions
            WHERE token_hash = ?
        """, (token_hash,))

        connection.commit()

    finally:
        connection.close()
def hash_password(password):
    salt = secrets.token_bytes(16)

    password_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt,
        600000
    )

    return salt.hex() + ":" + password_hash.hex()


def verify_password(password, stored_hash):
    try:
        salt_hex, password_hash_hex = stored_hash.split(":")
        salt = bytes.fromhex(salt_hex)
        expected_hash = bytes.fromhex(password_hash_hex)

        actual_hash = hashlib.pbkdf2_hmac(
            "sha256",
            password.encode("utf-8"),
            salt,
            600000
        )

        return hmac.compare_digest(
            actual_hash,
            expected_hash
        )

    except (ValueError, TypeError):
        return False


def authenticate_user(email, password):
    connection = get_connection()

    try:
        result = connection.execute("""
            SELECT user_id, full_name, email, password_hash
            FROM users
            WHERE email = ?
            AND is_active = 1
        """, (email.strip().lower(),))

        user = result.fetchone()

        if user is None:
            return None

        if not verify_password(password, user[3]):
            return None

        return {
            "user_id": user[0],
            "full_name": user[1],
            "email": user[2]
        }

    finally:
        connection.close()
def add_user(full_name, email, password):
    password_hash = hash_password(password)
    connection = get_connection()
    try:
        cursor = connection.execute("""
            INSERT INTO users (full_name, email, password_hash)
            VALUES (?, ?, ?)
        """, (full_name, email.strip().lower(), password_hash))
        connection.commit()
        return cursor.lastrowid
    finally:
        connection.close()
def assign_user_to_business(user_id, business_id, role):
    connection = get_connection()
    try:
        connection.execute("""
            INSERT INTO business_users (user_id, business_id, role)
            VALUES (?, ?, ?)
        """, (user_id, business_id, role.lower()))

        connection.commit()
    finally:
        connection.close()
def get_user_businesses(user_id):
    connection = get_connection()
    try:
        result = connection.execute("""
            SELECT businesses.business_id,
                   businesses.business_name,
                   business_users.role
            FROM business_users
            JOIN businesses
                ON business_users.business_id = businesses.business_id
            JOIN users
                ON business_users.user_id = users.user_id
            WHERE users.user_id = ?
            AND users.is_active = 1
        """, (user_id,))

        return result.fetchall()
    finally:
        connection.close()
def user_has_business_access(user_id, business_id):
    connection = get_connection()
    try:
        result = connection.execute("""
            SELECT 1
            FROM business_users
            JOIN users
                ON business_users.user_id = users.user_id
            WHERE business_users.user_id = ?
            AND business_users.business_id = ?
            AND users.is_active = 1
        """, (user_id, business_id))

        return result.fetchone() is not None
    finally:
        connection.close()
def user_has_business_role(user_id, business_id, allowed_roles):
    connection = get_connection()
    try:
        result = connection.execute("""
            SELECT role
            FROM business_users
            JOIN users
                ON business_users.user_id = users.user_id
            WHERE business_users.user_id = ?
            AND business_users.business_id = ?
            AND users.is_active = 1
        """, (user_id, business_id))

        membership = result.fetchone()

        return (
            membership is not None
            and membership[0] in allowed_roles
        )

    finally:
        connection.close()
def get_user_business_role(user_id, business_id):
    for role in ["owner", "manager", "employee"]:
        if user_has_business_role(user_id, business_id, [role]):
            return role

    raise PermissionError(
        "You do not have access to this business."
    )
def add_business(business_name, business_type):
    connection = get_connection()
    connection.execute("""
        INSERT INTO businesses (business_name, business_type)
        VALUES (?, ?)
    """, (business_name, business_type))
    connection.commit()
    connection.close()
def add_business_unique_constraint():
    connection=get_connection()
    connection.execute("""
    CREATE UNIQUE INDEX IF NOT EXISTS
    idx_unique_business_name
    ON businesses(business_name)
    """)
    connection.commit()
    connection.close()
def create_inventory_table():
    connection=get_connection()
    connection.execute("""
    CREATE TABLE IF NOT EXISTS inventory(
    product_id INTEGER PRIMARY KEY,
    product_name TEXT NOT NULL,
    quantity INTEGER NOT NULL CHECK(quantity>=0),
    buying_price REAL NOT NULL CHECK(buying_price>=0),
    selling_price REAL NOT NULL CHECK(selling_price>=0),
    business_id INTEGER NOT NULL,
    FOREIGN KEY(business_id)
        REFERENCES businesses(business_id)
        )
    """)
    connection.commit()
    connection.close()

def add_product(user_id, product_name, quantity, buying_price, selling_price, business_id):
    connection = get_connection()

    try:
        if not user_has_business_role(
            user_id, business_id, ['owner', 'manager']
        ):
            raise PermissionError(
                "Only owners and managers can add products."
            )

        if not product_name or not product_name.strip():
            raise ValueError("Product name cannot be empty.")

        product_name = product_name.strip()

        if type(quantity) is not int or quantity < 0:
            raise ValueError("Quantity must be a non-negative integer.")

        if type(buying_price) not in (int, float) or buying_price < 0:
            raise ValueError("Buying price must be non-negative.")

        if type(selling_price) not in (int, float) or selling_price < 0:
            raise ValueError("Selling price must be non-negative.")

        existing_product = connection.execute("""
            SELECT product_id
            FROM inventory
            WHERE LOWER(TRIM(product_name)) = LOWER(?)
            AND business_id = ?
        """, (product_name, business_id)).fetchone()

        if existing_product:
            raise ValueError(
                "This product already exists. "
                "Please use Restock Existing Product."
            )

        connection.execute("""
            INSERT INTO inventory (
                product_name,
                quantity,
                buying_price,
                selling_price,
                business_id
            )
            VALUES (?, ?, ?, ?, ?)
        """, (
            product_name,
            quantity,
            buying_price,
            selling_price,
            business_id
        ))

        connection.commit()

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()
def get_products(user_id, business_id):
    connection = get_connection()
    try:
        access = connection.execute("""
            SELECT 1
            FROM business_users
            JOIN users
                ON business_users.user_id = users.user_id
            WHERE business_users.user_id = ?
            AND business_users.business_id = ?
            AND users.is_active = 1
        """, (user_id, business_id)).fetchone()
        if access is None:
            raise PermissionError(
                "You are not authorized to view products for this business."
            )
        result = connection.execute("""
            SELECT *
            FROM inventory
            WHERE business_id = ?
        """, (business_id,))
        return result.fetchall()
    finally:
        connection.close()
def search_products(user_id, search_term, business_id):
    connection = get_connection()
    try:
        access = connection.execute("""
            SELECT 1
            FROM business_users
            JOIN users
                ON business_users.user_id = users.user_id
            WHERE business_users.user_id = ?
            AND business_users.business_id = ?
            AND users.is_active = 1
        """, (user_id, business_id)).fetchone()
        if access is None:
            raise PermissionError(
                "You are not authorized to search products for this business."
            )
        result = connection.execute("""
            SELECT *
            FROM inventory
            WHERE product_name LIKE ?
            AND business_id = ?
        """, (f"%{search_term}%", business_id))
        return result.fetchall()
    finally:
        connection.close()
def get_business_products(user_id, business_id):
    connection = get_connection()

    try:
        access = connection.execute("""
            SELECT 1
            FROM business_users
            JOIN users
                ON business_users.user_id = users.user_id
            WHERE business_users.user_id = ?
            AND business_users.business_id = ?
            AND users.is_active = 1
        """, (user_id, business_id)).fetchone()

        if access is None:
            raise PermissionError(
                "You are not authorized to view products for this business."
            )

        result = connection.execute("""
            SELECT *
            FROM inventory
            WHERE business_id = ?
        """, (business_id,))

        return result.fetchall()

    finally:
        connection.close()

def restock_product(user_id, product_id, additional_quantity, business_id):
    connection = get_connection()
    try:
        if not user_has_business_role(
            user_id, business_id, ['owner', 'manager']
        ):
            raise PermissionError(
                "Only owners and managers can restock products."
            )

        if type(additional_quantity) is not int or additional_quantity <= 0:
            raise ValueError(
                "Restock quantity must be a positive integer."
            )

        result = connection.execute("""
            UPDATE inventory
            SET quantity = quantity + ?
            WHERE product_id = ?
            AND business_id = ?
        """, (additional_quantity, product_id, business_id))

        if result.rowcount != 1:
            raise ValueError("Product not found in this business.")

        connection.commit()

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()

def sell_product(user_id, product_id, sold_quantity, business_id):
    connection = get_connection()

    try:
        if not user_has_business_role(
            user_id, business_id, ['owner', 'manager']
        ):
            raise PermissionError(
                "Use the sales system to record sales. "
                "Only owners and managers can directly adjust inventory."
            )

        if type(sold_quantity) is not int or sold_quantity <= 0:
            raise ValueError(
                "Sold quantity must be a positive integer."
            )

        result = connection.execute("""
            UPDATE inventory
            SET quantity = quantity - ?
            WHERE product_id = ?
            AND business_id = ?
            AND quantity >= ?
        """, (sold_quantity, product_id, business_id, sold_quantity))

        if result.rowcount != 1:
            raise ValueError(
                "Insufficient stock or product not found in this business."
            )

        connection.commit()
        return result.rowcount

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()
def create_sales_table():
    connection=get_connection()
    connection.execute("""CREATE TABLE IF NOT EXISTS sales(
        sale_id INTEGER PRIMARY KEY,
        business_id INTEGER NOT NULL,
        sale_date TEXT NOT NULL,
        FOREIGN KEY(business_id)
            REFERENCES businesses(business_id)
        )""")
    connection.commit()
    connection.close()
def create_inventory_composite_index():
    connection = get_connection()
    connection.execute("""
        CREATE UNIQUE INDEX IF NOT EXISTS idx_inventory_business_product
        ON inventory(business_id, product_id)
    """)
    connection.commit()
    connection.close()
def create_sales_composite_index():
    connection = get_connection()
    connection.execute("""
        CREATE UNIQUE INDEX IF NOT EXISTS idx_sales_business_sale
        ON sales(business_id, sale_id)
    """)
    connection.commit()
    connection.close()
def create_sale_items_table():
    connection = get_connection()
    connection.execute("""
        CREATE TABLE IF NOT EXISTS sale_items (
            sale_item_id INTEGER PRIMARY KEY,
            sale_id INTEGER NOT NULL,
            product_id INTEGER NOT NULL,
            business_id INTEGER NOT NULL,
            quantity INTEGER NOT NULL CHECK(quantity > 0),
            unit_selling_price REAL NOT NULL CHECK(unit_selling_price >= 0),
            unit_buying_price REAL NOT NULL CHECK(unit_buying_price >= 0),
            FOREIGN KEY (business_id, sale_id)
                REFERENCES sales(business_id, sale_id),
            FOREIGN KEY (business_id, product_id)
                REFERENCES inventory(business_id, product_id)
        )
    """)
    connection.commit()
    connection.close()
def create_sale_items_unique_index():
    connection = get_connection()
    connection.execute("""
        CREATE UNIQUE INDEX IF NOT EXISTS idx_sale_items_sale_product
        ON sale_items(sale_id, product_id)
    """)
    connection.commit()
    connection.close()



def add_sale(user_id, business_id, sale_date, items):
    connection = get_connection()
    try:
        if not user_has_business_role(
            user_id, business_id, ['owner', 'manager', 'employee']
        ):
            raise PermissionError(
                "You are not authorized to record sales for this business."
            )

        if not items:
            raise ValueError("A sale must contain at least one product.")

        combined_items = {}

        for item in items:
            if not isinstance(item, dict):
                raise ValueError("Each item must be a dictionary.")

            if "product_id" not in item or "quantity" not in item:
                raise ValueError(
                    "Each item must contain product_id and quantity."
                )

            product_id = item["product_id"]

            if type(product_id) is not int or product_id <= 0:
                raise ValueError("Product ID must be a positive integer.")

            quantity = item["quantity"]

            if type(quantity) is not int or quantity <= 0:
                raise ValueError("Quantity must be a positive integer.")

            combined_items[product_id] = (
                combined_items.get(product_id, 0) + quantity
            )

        cursor = connection.execute("""
            INSERT INTO sales (business_id, sale_date)
            VALUES (?, ?)
        """, (business_id, sale_date))

        sale_id = cursor.lastrowid

        for product_id, quantity in combined_items.items():
            result = connection.execute("""
                SELECT quantity, buying_price, selling_price
                FROM inventory
                WHERE product_id = ?
                AND business_id = ?
            """, (product_id, business_id))

            product = result.fetchone()

            if product is None:
                raise ValueError("Product not found in this business.")

            available_quantity = product[0]
            buying_price = product[1]
            selling_price = product[2]

            if quantity > available_quantity:
                raise ValueError("Insufficient stock.")

            connection.execute("""
                INSERT INTO sale_items (
                    sale_id,
                    product_id,
                    business_id,
                    quantity,
                    unit_selling_price,
                    unit_buying_price
                )
                VALUES (?, ?, ?, ?, ?, ?)
            """, (
                sale_id,
                product_id,
                business_id,
                quantity,
                selling_price,
                buying_price
            ))

            update_result = connection.execute("""
                UPDATE inventory
                SET quantity = quantity - ?
                WHERE product_id = ?
                AND business_id = ?
                AND quantity >= ?
            """, (quantity, product_id, business_id, quantity))

            if update_result.rowcount != 1:
                raise ValueError(
                    "Insufficient stock or product not found."
                )

        connection.commit()
        return sale_id

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()

def get_sales_history(user_id, business_id, limit=50):
    connection = get_connection()
    try:
        if not user_has_business_role(user_id, business_id, ["owner", "manager", "employee"]):
            raise PermissionError("You are not authorized to view sales for this business.")
        result = connection.execute("""SELECT sales.sale_id, inventory.product_name, sale_items.quantity, sale_items.unit_selling_price, sale_items.quantity * sale_items.unit_selling_price, sales.sale_date FROM sales JOIN sale_items ON sales.sale_id = sale_items.sale_id AND sales.business_id = sale_items.business_id JOIN inventory ON sale_items.product_id = inventory.product_id AND sale_items.business_id = inventory.business_id WHERE sales.business_id = ? ORDER BY sales.sale_date DESC, sales.sale_id DESC LIMIT ?""", (business_id, limit))
        return result.fetchall()
    finally:
        connection.close()


def get_total_revenue(user_id, business_id):
    if not user_has_business_role(
        user_id, business_id, ['owner', 'manager']
    ):
        raise PermissionError(
            "Only owners and managers can view business revenue."
        )
    connection = get_connection()
    try:
        result = connection.execute("""
            SELECT SUM(quantity * unit_selling_price)
            FROM sale_items
            WHERE business_id = ?
        """, (business_id,))
        total_revenue = result.fetchone()[0]
        if total_revenue is None:
            total_revenue = 0
    finally:
        connection.close()

    return total_revenue

def get_total_profit(user_id, business_id):
    if not user_has_business_role(
        user_id, business_id, ['owner', 'manager']
    ):
        raise PermissionError(
            "Only owners and managers can view business profit."
        )

    connection = get_connection()
    try:
        result = connection.execute("""
            SELECT SUM(
                quantity * (unit_selling_price - unit_buying_price)
            )
            FROM sale_items
            WHERE business_id = ?
        """, (business_id,))

        total_profit = result.fetchone()[0]

        if total_profit is None:
            total_profit = 0

    finally:
        connection.close()

    return total_profit


def get_total_sales(user_id, business_id):
    if not user_has_business_role(
        user_id, business_id, ['owner', 'manager']
    ):
        raise PermissionError(
            "Only owners and managers can view business sales analytics."
        )

    connection = get_connection()
    try:
        result = connection.execute("""
            SELECT COUNT(*)
            FROM sales
            WHERE business_id = ?
        """, (business_id,))

        total_sales = result.fetchone()[0]

    finally:
        connection.close()

    return total_sales


def get_average_transaction_value(user_id, business_id):
    if not user_has_business_role(
        user_id, business_id, ['owner', 'manager']
    ):
        raise PermissionError(
            "Only owners and managers can view business analytics."
        )

    total_revenue = get_total_revenue(user_id, business_id)
    total_sales = get_total_sales(user_id, business_id)

    if total_sales == 0:
        return 0

    return total_revenue / total_sales


def get_best_selling_product(user_id, business_id):
    if not user_has_business_role(
        user_id, business_id, ['owner', 'manager']
    ):
        raise PermissionError(
            "Only owners and managers can view product sales analytics."
        )

    connection = get_connection()
    try:
        result = connection.execute("""
            SELECT inventory.product_name,
                   SUM(sale_items.quantity)
            FROM sale_items
            JOIN inventory
                ON sale_items.product_id = inventory.product_id
                AND sale_items.business_id = inventory.business_id
            WHERE sale_items.business_id = ?
            GROUP BY inventory.product_id, inventory.product_name
            ORDER BY SUM(sale_items.quantity) DESC
            LIMIT 1
        """, (business_id,))

        best_product = result.fetchone()

    finally:
        connection.close()

    return best_product


def get_least_selling_product(user_id, business_id):
    if not user_has_business_role(
        user_id, business_id, ['owner', 'manager']
    ):
        raise PermissionError(
            "Only owners and managers can view product sales analytics."
        )

    connection = get_connection()
    try:
        result = connection.execute("""
            SELECT inventory.product_name,
                   COALESCE(SUM(sale_items.quantity), 0) AS total_sold
            FROM inventory
            LEFT JOIN sale_items
                ON inventory.product_id = sale_items.product_id
                AND inventory.business_id = sale_items.business_id
            WHERE inventory.business_id = ?
            GROUP BY inventory.product_id, inventory.product_name
            ORDER BY total_sold ASC
            LIMIT 1
        """, (business_id,))

        least_product = result.fetchone()

    finally:
        connection.close()

    return least_product


def get_revenue_by_date(user_id, business_id, start_date, end_date):
    if not user_has_business_role(
        user_id, business_id, ['owner', 'manager']
    ):
        raise PermissionError(
            "Only owners and managers can view business revenue."
        )

    connection = get_connection()
    try:
        result = connection.execute("""
            SELECT
                sales.sale_date,
                SUM(
                    sale_items.quantity * sale_items.unit_selling_price
                ) AS daily_revenue
            FROM sales
            JOIN sale_items
                ON sales.sale_id = sale_items.sale_id
                AND sales.business_id = sale_items.business_id
            WHERE sales.business_id = ?
            AND sales.sale_date >= ?
            AND sales.sale_date <= ?
            GROUP BY sales.sale_date
            ORDER BY sales.sale_date ASC
        """, (business_id, start_date, end_date))

        revenue = result.fetchall()

    finally:
        connection.close()

    return revenue


def get_monthly_revenue(user_id, business_id):
    if not user_has_business_role(
        user_id, business_id, ['owner', 'manager']
    ):
        raise PermissionError(
            "Only owners and managers can view business revenue."
        )

    connection = get_connection()
    try:
        result = connection.execute("""
            SELECT
                strftime('%Y-%m', sales.sale_date) AS revenue_month,
                SUM(
                    sale_items.quantity * sale_items.unit_selling_price
                ) AS monthly_revenue
            FROM sales
            JOIN sale_items
                ON sales.sale_id = sale_items.sale_id
                AND sales.business_id = sale_items.business_id
            WHERE sales.business_id = ?
            GROUP BY revenue_month
            ORDER BY revenue_month ASC
        """, (business_id,))
        
        monthly_revenue = result.fetchall()
    finally:
        connection.close()
    return monthly_revenue
def get_business_id(business):
    return business[0]
def get_business_name(business):
    return business[1]
def reset_user_password(email, new_password):
    password_hash = hash_password(new_password)

    connection = get_connection()

    try:
        cursor = connection.execute(
            """
            UPDATE users
            SET password_hash = ?
            WHERE email = ?
            """,
            (password_hash, email.strip().lower())
        )

        connection.commit()
        return cursor.rowcount

    finally:
        connection.close()

# ============================================================
# CHAT HISTORY
# ============================================================

def create_chat_messages_table():
    connection = get_connection()

    try:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS chat_messages (
                message_id INTEGER PRIMARY KEY,
                user_id INTEGER NOT NULL,
                business_id INTEGER NOT NULL,
                role TEXT NOT NULL
                    CHECK(role IN ('user', 'assistant')),
                content TEXT NOT NULL,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY(user_id) REFERENCES users(user_id),
                FOREIGN KEY(business_id)
                    REFERENCES businesses(business_id)
            )
        """)

        connection.execute("""
            CREATE INDEX IF NOT EXISTS idx_chat_messages_user_business
            ON chat_messages(user_id, business_id, message_id)
        """)

        connection.commit()

    finally:
        connection.close()


def save_chat_message(user_id, business_id, role, content):
    if role not in ("user", "assistant"):
        raise ValueError("Invalid chat message role.")

    connection = get_connection()

    try:
        connection.execute("""
            INSERT INTO chat_messages (
                user_id, business_id, role, content
            )
            VALUES (?, ?, ?, ?)
        """, (user_id, business_id, role, str(content)))

        connection.commit()

    finally:
        connection.close()


def get_chat_messages(user_id, business_id, limit=100):
    connection = get_connection()

    try:
        result = connection.execute("""
            SELECT role, content
            FROM chat_messages
            WHERE user_id = ? AND business_id = ?
            ORDER BY message_id DESC
            LIMIT ?
        """, (user_id, business_id, limit))

        messages = result.fetchall()

        return [
            {"role": message[0], "content": message[1]}
            for message in reversed(messages)
        ]

    finally:
        connection.close()


def clear_chat_messages(user_id, business_id):
    connection = get_connection()

    try:
        connection.execute("""
            DELETE FROM chat_messages
            WHERE user_id = ? AND business_id = ?
        """, (user_id, business_id))

        connection.commit()

    finally:
        connection.close()


# ============================================================
# DATABASE INITIALIZATION
# ============================================================

def initialize_all_tables():
    create_businesses_table()
    create_user_tables()

    create_inventory_table()
    create_sales_table()

    create_inventory_composite_index()
    create_sales_composite_index()

    create_sale_items_table()
    create_sale_items_unique_index()

    create_chat_messages_table()


initialize_all_tables()
