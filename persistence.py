import json
import os
import sqlite3
import shutil
from datetime import datetime

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

DB_PATH = os.path.join(BASE_DIR, "restaurante.db")

BACKUP_DIR = os.path.join(
    BASE_DIR,
    "backups"
)

def get_connection():
    connection = sqlite3.connect(DB_PATH)

    connection.row_factory = (sqlite3.Row)
    return connection

def init_db():
    with get_connection() as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS app_state (
                id INTEGER PRIMARY KEY,
                orders_json TEXT NOT NULL,
                accounts_json TEXT NOT NULL,
                next_id INTEGER NOT NULL,
                next_item_id INTEGER NOT NULL,
                kitchen_seq INTEGER NOT NULL,
                updated_at TEXT NOT NULL
                    DEFAULT CURRENT_TIMESTAMP

            )
            """
        )

        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS payments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            account_id TEXT NOT NULL,
            payment_batch INTEGER NOT NULL,
            total REAL NOT NULL,
            items_json TEXT NOT NULL,
            status TEXT NOT NULL 
                DEFAULT 'pago',
            paid_at TEXT NOT NULL
                DEFAULT CURRENT_TIMESTAMP

            )
            """
        )        

def backup_database():
    init_db()

    os.makedirs(
        BACKUP_DIR,
        exist_ok=True,
    )

    timestamp = (
        datetime.now()
        .astimezone()
        .strftime(
            "%Y-%m-%d_%H-%M-%S"
        )
    )

    backup_path = os.path.join(
        BACKUP_DIR,
        f"restaurante_{timestamp}.db",
    )

    with get_connection() as source:
        with sqlite3.connect(
            backup_path
        ) as destination:
            source.backup(
                destination
            )

    return backup_path       

def backup_database_once_per_day():
    os.makedirs(
        BACKUP_DIR,
        exist_ok=True,
    )

    today = (
        datetime.now()
        .astimezone()
        .strftime("%Y-%m-%d")
    )

    backup_prefix = (
        f"restaurante_{today}_"
    )

    existing_backups = [
        filename
        for filename in os.listdir(
            BACKUP_DIR
        )
        if filename.startswith(
            backup_prefix
        )
        and filename.endswith(".db")
    ]

    if existing_backups:
        return None

    return backup_database()





def save_state(orders, accounts, next_id, next_item_id, kitchen_seq):

    init_db()  # garantia dos dados persistidoss no banco de dados

    orders_json = json.dumps(orders, ensure_ascii=False)
    accounts_json = json.dumps(accounts, ensure_ascii=False)

    with get_connection() as connection:
        connection.execute(
            """
            INSERT INTO app_state (id, orders_json, accounts_json, next_id, next_item_id, kitchen_seq, updated_at)

            VALUES (1, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)

            ON CONFLICT(id) DO UPDATE SET
                orders_json = excluded.orders_json,
                accounts_json = excluded.accounts_json,
                next_id = excluded.next_id,
                next_item_id = excluded.next_item_id,
                kitchen_seq = excluded.kitchen_seq,
                updated_at = CURRENT_TIMESTAMP

            """,
            (orders_json, accounts_json, next_id, next_item_id, kitchen_seq),
        )  

def record_payment(
    account_id,
    payment_batch,
    items,
):
    init_db()

    total = sum(
        float(item.get("subtotal", 0))
        for item in items
    )

    items_json = json.dumps(
        items,
        ensure_ascii=False,
    )

    paid_at = (
        datetime.now()
        .astimezone()
        .isoformat(timespec="seconds")
    )

    with get_connection() as connection:
        cursor = connection.execute(
            """
            INSERT INTO payments (
                account_id,
                payment_batch,
                total,
                items_json,
                status,
                paid_at
            )
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                account_id,
                payment_batch,
                total,
                items_json,
                "Pago",
                paid_at,
            ),
        )

        return cursor.lastrowid

def mark_payment_reopened(
    account_id,
    payment_batch,
):
    init_db()

    with get_connection() as connection:
        cursor = connection.execute(
            """
            UPDATE payments
            SET status = 'Reaberto'
            WHERE id = (
                SELECT id
                FROM payments
                WHERE account_id = ?
                  AND payment_batch = ?
                  AND status = 'Pago'
                ORDER BY id DESC
                LIMIT 1
            )
            """,
            (
                account_id,
                payment_batch,
            ),
        )

        return cursor.rowcount

def get_max_payment_batch(
    account_id,
):
    init_db()

    with get_connection() as connection:
        row = connection.execute(
            """
            SELECT MAX(payment_batch) AS max_batch
            FROM payments
            WHERE account_id = ?
            """,
            (account_id,),
        ).fetchone()

    if (
        row is None
        or row["max_batch"] is None
    ):
        return 0

    return int(
        row["max_batch"]
    )

def get_payments_by_date(
    date_str,
):
    init_db()

    with get_connection() as connection:
        rows = connection.execute(
            """
            SELECT
                id,
                account_id,
                payment_batch,
                total,
                status,
                paid_at
            FROM payments
            WHERE substr(paid_at, 1, 10) = ?
            ORDER BY
                paid_at ASC,
                id ASC
            """,
            (date_str,),
        ).fetchall()

    return [
        dict(row)
        for row in rows
    ]

def get_daily_revenue(
    date_str,
):
    payments = get_payments_by_date(
        date_str
    )

    total = sum(
        float(payment["total"])
        for payment in payments
        if payment["status"] == "Pago"
    )

    return total

def get_monthly_revenue(
    year,
    month,
):
    init_db()

    month_prefix = (
        f"{year}-{month:02d}"
    )

    with get_connection() as connection:
        row = connection.execute(
            """
            SELECT
                COALESCE(
                    SUM(total),
                    0
                ) AS revenue
            FROM payments
            WHERE substr(paid_at, 1, 7) = ?
              AND status = 'Pago'
            """,
            (month_prefix,),
        ).fetchone()

    return float(
        row["revenue"]
    )

def get_monthly_paid_count(
    year,
    month,
):
    init_db()

    month_prefix = (
        f"{year}-{month:02d}"
    )

    with get_connection() as connection:
        row = connection.execute(
            """
            SELECT COUNT(*) AS paid_count
            FROM payments
            WHERE substr(paid_at, 1, 7) = ?
              AND status = 'Pago'
            """,
            (month_prefix,),
        ).fetchone()

    return int(
        row["paid_count"]
    )

def get_monthly_reopened_count(
    year,
    month,
):
    init_db()

    month_prefix = (
        f"{year}-{month:02d}"
    )

    with get_connection() as connection:
        row = connection.execute(
            """
            SELECT COUNT(*) AS reopened_count
            FROM payments
            WHERE substr(paid_at, 1, 7) = ?
              AND status = 'Reaberto'
            """,
            (month_prefix,),
        ).fetchone()

    return int(
        row["reopened_count"]
    )

def get_payment_dates_by_month(
    year,
    month,
):
    init_db()

    month_prefix = (
        f"{year}-{month:02d}"
    )

    with get_connection() as connection:
        rows = connection.execute(
            """
            SELECT DISTINCT
                substr(paid_at, 1, 10) AS payment_date
            FROM payments
            WHERE substr(paid_at, 1, 7) = ?
            ORDER BY payment_date
            """,
            (month_prefix,),
        ).fetchall()

    return [
        row["payment_date"]
        for row in rows
    ]

def get_daily_revenue_by_month(
    year,
    month,
):
    init_db()

    month_prefix = (
        f"{year}-{month:02d}"
    )

    with get_connection() as connection:
        rows = connection.execute(
            """
            SELECT
                substr(paid_at, 1, 10) AS payment_date,
                SUM(total) AS revenue
            FROM payments
            WHERE substr(paid_at, 1, 7) = ?
              AND status = 'Pago'
            GROUP BY payment_date
            ORDER BY payment_date ASC
            """,
            (month_prefix,),
        ).fetchall()

    return [
        {
            "date": row["payment_date"],
            "revenue": float(row["revenue"]),
        }
        for row in rows
    ]

def get_daily_paid_order_count(
    date_str,
):
    init_db()

    with get_connection() as connection:
        rows = connection.execute(
            """
            SELECT items_json
            FROM payments
            WHERE substr(paid_at, 1, 10) = ?
              AND status = 'Pago'
            """,
            (date_str,),
        ).fetchall()

    order_ids = set()

    for row in rows:
        items = json.loads(
            row["items_json"]
        )

        for item in items:
            order_id = item.get(
                "order_id"
            )

            if order_id is not None:
                order_ids.add(
                    int(order_id)
                )

    return len(order_ids)
def get_monthly_paid_order_count(
    year,
    month,
):
    init_db()

    month_prefix = (
        f"{year}-{month:02d}"
    )

    with get_connection() as connection:
        rows = connection.execute(
            """
            SELECT items_json
            FROM payments
            WHERE substr(paid_at, 1, 7) = ?
              AND status = 'Pago'
            """,
            (month_prefix,),
        ).fetchall()

    order_ids = set()

    for row in rows:
        items = json.loads(
            row["items_json"]
        )

        for item in items:
            order_id = item.get(
                "order_id"
            )

            if order_id is not None:
                order_ids.add(
                    int(order_id)
                )

    return len(order_ids)

def load_state():
    init_db()  

    with get_connection() as connection:
        row = connection.execute(
            """
            SELECT orders_json, 
            accounts_json, 
            next_id, 
            next_item_id, 
            kitchen_seq
        FROM app_state
        WHERE id = 1
            """
        ).fetchone()
        

    if row is None:
        return None

    return {  
            "orders": json.loads(row["orders_json"]),
            "accounts": json.loads(row["accounts_json"]),
            "next_id": row["next_id"],
            "next_item_id": row["next_item_id"],
            "kitchen_seq": row["kitchen_seq"]
        }

