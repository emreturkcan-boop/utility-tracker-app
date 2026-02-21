import sqlite3
import pandas as pd

DB_NAME = "utility_tracker.sqlite"

def init_db():
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()

    cur.execute("""
    CREATE TABLE IF NOT EXISTS invoices (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        utility_type TEXT,
        vendor TEXT,
        account_number TEXT,
        service_address TEXT,
        period_start TEXT,
        period_end TEXT,
        usage REAL,
        usage_unit TEXT,
        total_amount REAL,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP
    )
    """)

    conn.commit()
    conn.close()


def insert_invoice(data: dict):
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()

    cur.execute("""
    INSERT INTO invoices (
        utility_type, vendor, account_number, service_address,
        period_start, period_end, usage, usage_unit, total_amount
    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        data["utility_type"],
        data["vendor"],
        data["account_number"],
        data["service_address"],
        data["period_start"],
        data["period_end"],
        data["usage"],
        data["usage_unit"],
        data["total_amount"]
    ))

    conn.commit()
    conn.close()


def load_invoices():
    conn = sqlite3.connect(DB_NAME)
    df = pd.read_sql("SELECT * FROM invoices ORDER BY period_start", conn)
    conn.close()
    return df