"""Data tier: orders are kept in a SQLite file, outside the functions."""
import json
import os
import sqlite3
import threading
from contextlib import closing
from pathlib import Path

DB_FILE = Path(os.environ.get("DATA_DIR", Path(__file__).parent / "data")) / "orders.db"
write_lock = threading.Lock()     # SQLite allows only one writer at a time


def connect():
    return closing(sqlite3.connect(DB_FILE, timeout=30))


def create_tables():
    DB_FILE.parent.mkdir(parents=True, exist_ok=True)
    with connect() as db, db:
        db.execute("PRAGMA journal_mode = WAL")   # reading while writing
        db.execute("CREATE TABLE IF NOT EXISTS orders (id TEXT PRIMARY KEY, "
                   "customer TEXT, items TEXT, total REAL, status TEXT)")


def save_order(order):
    with write_lock, connect() as db, db:
        db.execute("INSERT INTO orders VALUES (?, ?, ?, ?, 'received')",
                   (order["id"], order["customer"],
                    json.dumps(order["items"]), order["total"]))


def set_status(order_id, status):
    with write_lock, connect() as db, db:
        db.execute("UPDATE orders SET status = ? WHERE id = ?", (status, order_id))


def get_order(order_id):
    with connect() as db:
        row = db.execute("SELECT id, customer, items, total, status "
                         "FROM orders WHERE id = ?", (order_id,)).fetchone()
    if row is None:
        return None
    return {"id": row[0], "customer": row[1], "items": json.loads(row[2]),
            "total": row[3], "status": row[4]}
