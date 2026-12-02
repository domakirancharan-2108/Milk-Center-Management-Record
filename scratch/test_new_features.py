import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
import json
import sqlite3
import re
from app import app
from database import get_db_connection, hash_password

client = app.test_client()

print("========================================")
print("TESTING NEW ADVANCED FEATURES (ALL 5 USER REQS)")
print("========================================")

# 1. TEST REGISTRATION RULES
print("\n[TEST 1] Testing Registration Validation Rules...")

# Test 1a: Invalid username (contains uppercase or invalid symbols)
res_u1 = client.post('/api/auth/register-vendor', json={
    "username": "Kiran_User!",
    "full_name": "KIRAN KUMAR",
    "dairy_name": "KIRAN DAIRY",
    "email": "kiran_new@dairy.com",
    "phone": "9848011223",
    "password": "Password123",
    "confirm_password": "Password123"
})
assert res_u1.status_code == 400
assert "Username must use lowercase" in res_u1.get_json()['error']
print("✓ Correctly rejected invalid username with uppercase & special symbol (!).")

# Test 1b: Invalid username length (>20 characters)
res_u2 = client.post('/api/auth/register-vendor', json={
    "username": "this_username_is_way_too_long_for_system",
    "full_name": "KIRAN KUMAR",
    "dairy_name": "KIRAN DAIRY",
    "email": "kiran_new@dairy.com",
    "phone": "9848011223",
    "password": "Password123",
    "confirm_password": "Password123"
})
assert res_u2.status_code == 400
print("✓ Correctly rejected username > 20 characters.")

# Test 1c: Invalid password (< 8 chars)
res_p1 = client.post('/api/auth/register-vendor', json={
    "username": "kiran_valid",
    "full_name": "KIRAN KUMAR",
    "dairy_name": "KIRAN DAIRY",
    "email": "kiran_new@dairy.com",
    "phone": "9848011223",
    "password": "Pass1",
    "confirm_password": "Pass1"
})
assert res_p1.status_code == 400
assert "at least 8 characters" in res_p1.get_json()['error']
print("✓ Correctly rejected password < 8 characters.")

# Test 1d: Invalid password (no numbers)
res_p2 = client.post('/api/auth/register-vendor', json={
    "username": "kiran_valid",
    "full_name": "KIRAN KUMAR",
    "dairy_name": "KIRAN DAIRY",
    "email": "kiran_new@dairy.com",
    "phone": "9848011223",
    "password": "PasswordOnlyLetters",
    "confirm_password": "PasswordOnlyLetters"
})
assert res_p2.status_code == 400
assert "contain both letters and numbers" in res_p2.get_json()['error']
print("✓ Correctly rejected password without numbers.")


# 2. TEST CUSTOMER ACTIONS (CLEAR TOTAL, RANGE, PAYMENT DELETION)
print("\n[TEST 2] Testing Customer Actions Endpoints...")

# Create test customer and records under vendor 1
conn = get_db_connection()
# Check if customer A0 exists
cust = conn.execute("SELECT id, name FROM customers WHERE vendor_id = 1 LIMIT 1").fetchone()
if not cust:
    conn.execute("""
        INSERT INTO customers (vendor_id, customer_code, name, phone, email, address, registration_date, default_price)
        VALUES (1, 'A0', 'TEST CUSTOMER', '9876543210', 'test@dairy.com', 'Village', '2026-11-01', 60.0)
    """)
    conn.commit()
    cust = conn.execute("SELECT id, name FROM customers WHERE vendor_id = 1 LIMIT 1").fetchone()

cid = cust['id']

# Insert test collections and payments
now_s = "2026-11-27 12:00:00"
conn.execute("INSERT OR REPLACE INTO daily_collections (vendor_id, customer_id, collection_date, amount, quantity, shift, created_at, updated_at) VALUES (1, ?, '2026-11-10', 120.0, 2.0, 'Morning', ?, ?)", (cid, now_s, now_s))
conn.execute("INSERT OR REPLACE INTO daily_collections (vendor_id, customer_id, collection_date, amount, quantity, shift, created_at, updated_at) VALUES (1, ?, '2026-11-20', 180.0, 3.0, 'Morning', ?, ?)", (cid, now_s, now_s))
conn.execute("INSERT INTO payments (vendor_id, customer_id, payment_date, amount, payment_method, remarks, created_at) VALUES (1, ?, '2026-11-25', 250.0, 'Cash', 'Advance test', ?)", (cid, now_s))
conn.commit()
conn.close()

# 2a: Test get payments
res_pay_list = client.get(f'/api/customers/{cid}/payments')
assert res_pay_list.status_code == 200
pays = res_pay_list.get_json()['payments']
assert len(pays) >= 1
test_payment_id = pays[0]['id']
print(f"✓ Retrieved {len(pays)} payments for customer {cid}.")

# Unlock Customer Actions via Email OTP first
res_send_act = client.post('/api/vendor/send-customer-action-otp', json={"channel": "email"})
assert res_send_act.status_code == 200
conn = get_db_connection()
v_email = conn.execute("SELECT email FROM vendors WHERE id = 1").fetchone()['email'].strip().lower()
act_otp = conn.execute("SELECT otp FROM otp_codes WHERE target = ? AND otp_type = 'customer_action_email'", (v_email,)).fetchone()['otp']
conn.close()
res_ver_act = client.post('/api/vendor/verify-customer-action-otp', json={"channel": "email", "otp": act_otp})
assert res_ver_act.status_code == 200
print("✓ Verified Customer Action OTP before executing actions.")

# 2b: Test delete payments by customized amount
res_del_amt = client.post(f'/api/customers/{cid}/delete-payments-by-amount', json={"amount": 250.0})
assert res_del_amt.status_code == 200
assert "Deleted/deducted payment of ₹250.00" in res_del_amt.get_json()['message']
print("✓ Successfully deleted payment by customized amount (₹250.00).")

# 2c: Test clear date range
res_range = client.post(f'/api/customers/{cid}/clear-data', json={
    "type": "range",
    "from_date": "2026-11-05",
    "to_date": "2026-11-15"
})
assert res_range.status_code == 200
print("✓ Successfully cleared customer data for date range 2026-11-05 to 2026-11-15.")

# 2d: Test clear total data
res_total = client.post(f'/api/customers/{cid}/clear-data', json={"type": "total"})
assert res_total.status_code == 200
print("✓ Successfully cleared total transaction data for customer.")

conn = get_db_connection()
remain_cols = conn.execute("SELECT COUNT(*) FROM daily_collections WHERE customer_id = ?", (cid,)).fetchone()[0]
remain_pays = conn.execute("SELECT COUNT(*) FROM payments WHERE customer_id = ?", (cid,)).fetchone()[0]
assert remain_cols == 0 and remain_pays == 0
conn.close()
print("✓ Verified all collections and payments reset to 0 in database.")


# 3. TEST VENDOR SETTINGS & ACCOUNT DELETION
print("\n[TEST 3] Testing Vendor Settings & Security Endpoints...")

# 3a: Verify password endpoint
res_vp_wrong = client.post('/api/vendor/verify-password', json={"password": "WrongPassword999"})
assert res_vp_wrong.status_code == 400
assert res_vp_wrong.get_json()['success'] is False

res_vp_ok = client.post('/api/vendor/verify-password', json={"password": "admin123"})
assert res_vp_ok.status_code == 200
assert res_vp_ok.get_json()['success'] is True
print("✓ Password verification endpoint verified accurately.")

# 3b: Change password endpoint from settings
res_cp_short = client.post('/api/vendor/change-password', json={
    "current_password": "admin123",
    "new_password": "short",
    "confirm_password": "short"
})
assert res_cp_short.status_code == 400
assert "at least 8 characters" in res_cp_short.get_json()['error']

res_cp_ok = client.post('/api/vendor/change-password', json={
    "current_password": "admin123",
    "new_password": "NewSecret2026",
    "confirm_password": "NewSecret2026"
})
assert res_cp_ok.status_code == 200
print("✓ Settings change-password succeeded with 8-char alphanumeric password.")

# Revert password back to admin123
res_cp_revert = client.post('/api/vendor/change-password', json={
    "current_password": "NewSecret2026",
    "new_password": "admin12345",
    "confirm_password": "admin12345"
})
assert res_cp_revert.status_code == 200
conn = get_db_connection()
conn.execute("UPDATE vendors SET password_hash = ? WHERE id = 1", (hash_password('admin123'),))
conn.commit()
conn.close()
print("✓ Reverted vendor password to admin123.")

# 3c: Test Account Deletion with a temporary test vendor
print("\n[TEST 3c] Testing Permanent Account Erasure Flow...")
conn = get_db_connection()
conn.execute("DELETE FROM vendors WHERE username = 'temp_delete_test'")
conn.execute("""
    INSERT INTO vendors (username, full_name, email, phone, password_hash, dairy_name, created_at)
    VALUES ('temp_delete_test', 'TEMP TEST', 'temp@test.com', '9999911111', ?, 'TEMP DAIRY', '2026-11-27 12:00:00')
""", (hash_password('TestPass123'),))
conn.commit()
temp_v = conn.execute("SELECT id FROM vendors WHERE username = 'temp_delete_test'").fetchone()
temp_id = temp_v['id']

# Add sample data for this temp vendor
conn.execute("INSERT INTO customers (vendor_id, customer_code, name, phone, address, registration_date) VALUES (?, 'T1', 'CUST 1', '9888877777', 'Addr', '2026-11-01')", (temp_id,))
conn.commit()
conn.close()

# Attempt deletion with wrong password
res_del_wrong = client.post('/api/vendor/delete-account', 
                            headers={'X-Vendor-ID': str(temp_id)},
                            json={"password": "WrongPassword", "agreed": True})
assert res_del_wrong.status_code == 400
print("✓ Correctly rejected account deletion with incorrect password.")

# Attempt deletion without agreed terms
res_del_no_agree = client.post('/api/vendor/delete-account',
                               headers={'X-Vendor-ID': str(temp_id)},
                               json={"password": "TestPass123", "agreed": False})
assert res_del_no_agree.status_code == 400
print("✓ Correctly rejected account deletion without agreed Terms checkbox.")

# Successful account deletion
res_del_ok = client.post('/api/vendor/delete-account',
                         headers={'X-Vendor-ID': str(temp_id)},
                         json={"password": "TestPass123", "agreed": True})
assert res_del_ok.status_code == 200
assert res_del_ok.get_json()['success'] is True

conn = get_db_connection()
v_check = conn.execute("SELECT id FROM vendors WHERE id = ?", (temp_id,)).fetchone()
c_check = conn.execute("SELECT id FROM customers WHERE vendor_id = ?", (temp_id,)).fetchall()
conn.close()
assert v_check is None and len(c_check) == 0
print("✓ Permanent account erasure verified cleanly in database.")

print("\n========================================")
print("ALL NEW ADVANCED FEATURE TESTS PASSED (100%)!")
print("========================================")
