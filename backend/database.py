"""
Nagarjuna Dairy - Milk Center Management System
Database Architecture with Multi-Vendor Support, 50 Pre-registered Customers,
Daily Collection Entries, and Payments Ledger.
"""

import sqlite3
import datetime
import os
import hashlib

DB_FILE = os.path.join(os.path.dirname(__file__), "milk_center.db")

def get_db_connection():
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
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
        dairy_name TEXT DEFAULT 'Nagarjuna Dairy',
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

    conn.commit()
    seed_master_data(conn)
    conn.close()
    print("Database initialized successfully with Nagarjuna Dairy Master Data!")

def seed_master_data(conn):
    cursor = conn.cursor()

    # Seed Default Vendors
    cursor.execute("SELECT COUNT(*) FROM vendors")
    if cursor.fetchone()[0] == 0:
        now_str = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        cursor.execute("""
        INSERT INTO vendors (username, full_name, email, phone, password_hash, dairy_name, tagline, address, is_verified, created_at)
        VALUES 
        ('nagarjuna_admin', 'K. Nagarjuna Rao', 'admin@nagarjunadairy.com', '9848012345', ?, 'Nagarjuna Dairy', 'Good for your health', 'Opp. RTC Bus Station, Dairy Cluster Road, Guntur', 1, ?),
        ('krishna_vendor', 'G. Krishna Murthy', 'krishna@dairyhub.com', '9848099887', ?, 'Krishna Valley Milk Center', 'Purity in every drop', 'Plot 45, Industrial Milk Zone', 1, ?)
        """, (hash_password('admin123'), now_str, hash_password('krishna123'), now_str))
        conn.commit()

    # Get Primary Vendor ID
    cursor.execute("SELECT id FROM vendors WHERE username = 'nagarjuna_admin'")
    vendor_row = cursor.fetchone()
    if not vendor_row:
        return
    vendor_id = vendor_row[0]

    # Check if 50 customers exist for vendor_id
    cursor.execute("SELECT COUNT(*) FROM customers WHERE vendor_id = ?", (vendor_id,))
    customer_count = cursor.fetchone()[0]

    if customer_count < 50:
        # Pre-seed 50 realistic customer records for Nagarjuna Dairy
        sample_customers = [
            ("Ravi Kumar", "9848100101", "Door 4-12, Gandhi Nagar", 60.0),
            ("Ramesh Varma", "9848100102", "Plot 12, Sri Ram Hills", 65.0),
            ("Suresh Reddy", "9848100103", "Flat 201, Balaji Towers", 60.0),
            ("Kiran Babu", "9848100104", "House 18/A, Ashok Nagar", 65.0),
            ("Mahesh Prasad", "9848100105", "D.No 5-34, Nehru Road", 60.0),
            ("Venkat Rao", "9848100106", "Plot 44, Surya Enclave", 60.0),
            ("Srinivas Murthy", "9848100107", "D.No 2-88, Temple Street", 65.0),
            ("Anand Kumar", "9848100108", "Flat 104, Green Meadows", 60.0),
            ("Bala Krishna", "9848100109", "House 9/B, Collector Office Lane", 65.0),
            ("Chandra Sekhar", "9848100110", "Door 11-2, Market Yard", 60.0),
            ("Dharma Teja", "9848100111", "Flat 302, Sai Residency", 60.0),
            ("Eswar Prasad", "9848100112", "D.No 7-19, SVN Colony", 65.0),
            ("Gopi Krishna", "9848100113", "House 22, Ring Road", 60.0),
            ("Hanumantha Rao", "9848100114", "Door 3-45, Amaravathi Road", 60.0),
            ("Jagadeesh Babu", "9848100115", "Flat 501, Lakeview Apts", 65.0),
            ("Kalyan Chakravarthy", "9848100116", "House 15, Brodipet 4th Line", 60.0),
            ("Lakshmi Narayana", "9848100117", "Door 8-10, Arundelpet", 65.0),
            ("Madhusudhan Rao", "9848100118", "Flat 102, Royal Palms", 60.0),
            ("Narasimha Swamy", "9848100119", "House 4, Pattabhipuram", 60.0),
            ("Omkar Sharma", "9848100120", "D.No 12-4, Vidya Nagar", 65.0),
            ("Pavan Kalyan", "9848100121", "Flat 204, Fortune Residency", 60.0),
            ("Prasad Raju", "9848100122", "Door 6-77, Kothapet", 65.0),
            ("Raghavendra Rao", "9848100123", "House 31, Syamala Nagar", 60.0),
            ("Rajendra Prasad", "9848100124", "Flat 403, Sree Nilayam", 60.0),
            ("Ramana Murthy", "9848100125", "D.No 14-8, Brindavan Gardens", 65.0),
            ("Sai Krishna", "9848100126", "House 52, Vikas Nagar", 60.0),
            ("Satyanarayana", "9848100127", "Door 10-3, Gujjanagundla", 65.0),
            ("Siva Prasad", "9848100128", "Flat 105, Rainbow Heights", 60.0),
            ("Subba Rao", "9848100129", "House 19, Nallapadu Road", 60.0),
            ("Sundara Murthy", "9848100130", "D.No 9-55, Old Club Road", 65.0),
            ("Thirupathi Rao", "9848100131", "Flat 301, Seshadri Apts", 60.0),
            ("Udaya Bhaskar", "9848100132", "House 28, Collector Bungalow Rd", 60.0),
            ("Vamsi Krishna", "9848100133", "Door 1-89, Naaz Centre", 65.0),
            ("Venkateswara Rao", "9848100134", "Flat 402, Platinum Towers", 60.0),
            ("Vijay Kumar", "9848100135", "House 36, Koritepadu", 65.0),
            ("Visweswara Rao", "9848100136", "Door 5-11, Chandramouli Nagar", 60.0),
            ("Appa Rao", "9848100137", "Flat 202, Annapurna Enclave", 60.0),
            ("Brahmaiah", "9848100138", "House 14, Lakshmipuram", 65.0),
            ("Chinna Rao", "9848100139", "Door 18-3, Kannavari Thota", 60.0),
            ("Devaiah Naidu", "9848100140", "Flat 305, Sri Sai Heights", 60.0),
            ("Gangadhar", "9848100141", "House 41, Auto Nagar", 65.0),
            ("Hari Prasad", "9848100142", "Door 2-44, Gorantla", 60.0),
            ("Indrasena Reddy", "9848100143", "Flat 101, Tirumala Enclave", 65.0),
            ("Janardhan Rao", "9848100144", "House 7, Pedakakani Road", 60.0),
            ("Koteswara Rao", "9848100145", "Door 15-2, NGO Colony", 60.0),
            ("Mohan Krishna", "9848100146", "Flat 502, Green Fields", 65.0),
            ("Nageswara Rao", "9848100147", "House 63, Lalapet", 60.0),
            ("Prabhakar Rao", "9848100148", "Door 4-98, Sangadigunta", 65.0),
            ("Ramakrishna", "9848100149", "Flat 203, Sri Krishna Nilayam", 60.0),
            ("Somaiah Choudhary", "9848100150", "House 11, Inner Ring Road", 65.0)
        ]

        cust_insert_data = []
        reg_date = "2026-10-01"
        for i, (name, phone, addr, price) in enumerate(sample_customers, start=1):
            code = get_customer_code(i - 1)
            email = f"customer{i}@nagarjunadairy.com" if i % 3 == 0 else ""
            cust_insert_data.append((vendor_id, code, name, phone, email, addr, reg_date, price, 'Active'))

        cursor.executemany("""
        INSERT OR IGNORE INTO customers (vendor_id, customer_code, name, phone, email, address, registration_date, milk_price, status)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, cust_insert_data)
        conn.commit()

    # Pre-seed daily collection entries for today (2026-11-07) and previous dates
    cursor.execute("SELECT COUNT(*) FROM daily_collections WHERE vendor_id = ?", (vendor_id,))
    if cursor.fetchone()[0] == 0:
        cursor.execute("SELECT id, name FROM customers WHERE vendor_id = ? ORDER BY id ASC", (vendor_id,))
        cust_list = cursor.fetchall()

        now_timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        # Realistic amounts for customers (e.g. ₹15, ₹20, ₹30, ₹10, ₹25, ₹45, ₹60)
        default_amounts = [15, 10, 15, 20, 10, 30, 25, 15, 20, 35, 15, 10, 20, 30, 15, 25, 40, 15, 20, 10,
                           30, 15, 20, 25, 10, 35, 15, 20, 10, 30, 15, 25, 20, 45, 15, 10, 20, 30, 15, 25,
                           10, 20, 35, 15, 30, 20, 25, 15, 10, 30]

        collection_entries = []
        # Populate for past 7 days: Nov 1 to Nov 7, 2026
        for day in range(1, 8):
            date_str = f"2026-11-{day:02d}"
            for idx, c in enumerate(cust_list):
                # 85% of customers take milk on any given day
                if (idx + day) % 7 != 0:
                    base_amt = default_amounts[idx % len(default_amounts)]
                    qty = round(base_amt / 30.0, 2) # approx liters if price is ~60/L or 30 for half-liter
                    collection_entries.append((
                        vendor_id, c['id'], date_str, float(base_amt), qty, 'Daily',
                        f"Delivered {date_str}", now_timestamp, now_timestamp
                    ))

        cursor.executemany("""
        INSERT OR IGNORE INTO daily_collections (vendor_id, customer_id, collection_date, amount, quantity, shift, notes, created_at, updated_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, collection_entries)

        # Pre-seed sample payment entries
        payments = []
        for idx in range(0, 30, 3):
            cid = cust_list[idx]['id']
            payments.append((
                vendor_id, cid, '2026-11-05', 100.0, 'UPI', 'Advance Payment received via PhonePe', now_timestamp
            ))
            if idx % 2 == 0:
                payments.append((
                    vendor_id, cid, '2026-11-02', 50.0, 'Cash', 'Weekly payment settled in cash', now_timestamp
                ))

        cursor.executemany("""
        INSERT INTO payments (vendor_id, customer_id, payment_date, amount, payment_method, remarks, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """, payments)

        conn.commit()

if __name__ == "__main__":
    init_db()

