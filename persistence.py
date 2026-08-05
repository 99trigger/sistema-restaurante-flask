import json
import os
import sqlite3

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

DB_PATH = os.path.join(BASE_DIR, "restaurante.db")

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
                     