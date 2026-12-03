"""
MILK CENTER MANAGEMENT RECORD - Database Schema & Initialization
Database Architecture with Multi-Vendor Support, 50 Pre-registered Customers,
Daily Collection Entries, and Payments Ledger.
"""

import sqlite3
import datetime
import os
import hashlib

if os.environ.get("VERCEL") or os.environ.get("VERCEL_ENV"):
    DB_FILE = "/tmp/milk_center.db"
else:
    DB_FILE = os.path.join(os.path.dirname(__file__), "milk_center.db")

def get_db_connection():
    conn = sqlite3.connect(DB_FILE, timeout=10)
    conn.row_factory = sqlite3.Row
    try:
        conn.execute("PRAGMA journal_mode=WAL;")
        conn.execute("PRAGMA synchronous=NORMAL;")
        conn.execute("PRAGMA cache_size=-4000;")
    except Exception:
        pass
    return conn

def hash_password(password):
    return hashlib.sha256(password.encode('utf-8')).hexdigest()

def get_customer_code(idx):
    """Customer ID series: A0 to A10, B0 to B10, ..., Z0 to Z10"""
    letter_idx = idx // 11
    num = idx % 11
    letter = chr(ord('A') + letter_idx)
    return f"{letter}{num}"

def get_next_available_customer_code(conn, vendor_id):
    """Calculates the next available customer code in A0..A10, B0..B10... series"""
    cursor = conn.cursor()
    cursor.execute("SELECT customer_code FROM customers WHERE vendor_id = ?", (vendor_id,))
    existing = set(row[0] for row in cursor.fetchall())
    for idx in range(26 * 11):
        code = get_customer_code(idx)
        if code not in existing:
            return code
    return f"Z{len(existing)}"

def init_db():
    conn = get_db_connection()
    cursor = conn.cursor()

    # 1. Vendors Table (Multi-Vendor Architecture)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS vendors (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        full_name TEXT NOT NULL,
        email TEXT UNIQUE NOT NULL,
        phone TEXT UNIQUE NOT NULL,
        password_hash TEXT NOT NULL,
        dairy_name TEXT DEFAULT 'MILK CENTER MANAGEMENT RECORD',
        tagline TEXT DEFAULT 'Good for your health',
        address TEXT DEFAULT 'Main Road, Dairy Farm Cluster',
        default_milk_rate REAL DEFAULT 60.0,
        is_verified INTEGER DEFAULT 1,
        created_at TEXT NOT NULL
    )
    """)

    # 2. Customers Table (Each customer belongs to a specific vendor)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS customers (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        vendor_id INTEGER NOT NULL,
        customer_code TEXT NOT NULL,
        name TEXT NOT NULL,
        phone TEXT NOT NULL,
        email TEXT,
        address TEXT NOT NULL,
        registration_date TEXT NOT NULL,
        milk_price REAL DEFAULT 60.0,
        status TEXT DEFAULT 'Active', -- Active, Paused, Inactive
        FOREIGN KEY(vendor_id) REFERENCES vendors(id),
        UNIQUE(vendor_id, customer_code)
    )
    """)

    # 3. Daily Milk Collections Table (Twice per day: Morning / Evening)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS daily_collections (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        vendor_id INTEGER NOT NULL,
        customer_id INTEGER NOT NULL,
        collection_date TEXT NOT NULL, -- YYYY-MM-DD
        amount REAL NOT NULL,          -- Money amount in ₹
        quantity REAL DEFAULT 0.0,     -- Milk quantity in Liters
        shift TEXT DEFAULT 'Morning',  -- Morning, Evening (Twice daily)
        notes TEXT,
        created_at TEXT NOT NULL,
        updated_at TEXT NOT NULL,
        FOREIGN KEY(vendor_id) REFERENCES vendors(id),
        FOREIGN KEY(customer_id) REFERENCES customers(id),
        UNIQUE(vendor_id, customer_id, collection_date, shift)
    )
    """)

    # 4. Payments Table (Records cash / UPI payments made by customers)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS payments (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        vendor_id INTEGER NOT NULL,
        customer_id INTEGER NOT NULL,
        payment_date TEXT NOT NULL,
        amount REAL NOT NULL,
        payment_method TEXT DEFAULT 'Cash', -- Cash, UPI, Bank Transfer, Cheque
        remarks TEXT,
        created_at TEXT NOT NULL,
        FOREIGN KEY(vendor_id) REFERENCES vendors(id),
        FOREIGN KEY(customer_id) REFERENCES customers(id)
    )
    """)

    # 5. OTP Verifications Table (For Email & Mobile OTP validation)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS otp_codes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        target TEXT NOT NULL, -- Email or Mobile
        otp TEXT NOT NULL,
        otp_type TEXT NOT NULL, -- 'email', 'mobile', 'reset'
        expires_at TEXT NOT NULL,
        username TEXT DEFAULT '',
        is_verified INTEGER DEFAULT 0,
        verified_at TEXT DEFAULT '',
        attempts INTEGER DEFAULT 0,
        created_at TEXT DEFAULT ''
    )
    """)

    cursor.execute("CREATE INDEX IF NOT EXISTS idx_customers_vendor ON customers(vendor_id)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_daily_vendor_date_shift ON daily_collections(vendor_id, collection_date, shift)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_daily_customer ON daily_collections(customer_id)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_payments_vendor_cust ON payments(vendor_id, customer_id)")

    conn.commit()
    seed_master_data(conn)
    conn.close()
    print("Database initialized successfully for MILK CENTER MANAGEMENT RECORD!")

def seed_master_data(conn):
    """Hydrate SQLite from Cloud Firestore when starting fresh on Vercel serverless."""
    if os.environ.get("VERCEL") or os.environ.get("VERCEL_ENV"):
        try:
            from firestore_sync import hydrate_sqlite_from_firestore
            hydrate_sqlite_from_firestore(conn)
        except Exception as exc:
            print(f"Firestore hydration skipped: {exc}")
    return


if __name__ == "__main__":
    init_db()

