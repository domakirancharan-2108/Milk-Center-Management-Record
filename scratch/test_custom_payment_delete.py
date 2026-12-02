import sys, os, re
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from app import app
from database import get_db_connection

client = app.test_client()

print("========================================")
print("TESTING CUSTOMIZED PAYMENT AMOUNT DELETION")
print("========================================")

conn = get_db_connection()
cust = conn.execute("SELECT id, name FROM customers WHERE vendor_id = 1 LIMIT 1").fetchone()
cid = cust['id']
v_email = conn.execute("SELECT email FROM vendors WHERE id = 1").fetchone()['email'].strip().lower()

# Snapshot and reset test collections/payments cleanly on a temporary test customer
conn.execute("DELETE FROM customers WHERE customer_code = 'ZZ99' AND vendor_id = 1")
now_s = "2026-11-27 12:00:00"
cur = conn.cursor()
cur.execute("""
    INSERT INTO customers (vendor_id, customer_code, name, phone, email, address, registration_date, milk_price)
    VALUES (1, 'ZZ99', 'PAY TEST CUST', '9999988888', 'pay@test.com', 'Addr', '2026-11-01', 60.0)
""")
tcid = cur.lastrowid
cur.execute("INSERT INTO daily_collections (vendor_id, customer_id, collection_date, amount, quantity, shift, created_at, updated_at) VALUES (1, ?, '2026-11-10', 500.0, 8.33, 'Morning', ?, ?)", (tcid, now_s, now_s))
cur.execute("INSERT INTO payments (vendor_id, customer_id, payment_date, amount, payment_method, remarks, created_at) VALUES (1, ?, '2026-11-15', 300.0, 'Cash', 'P1', ?)", (tcid, now_s))
cur.execute("INSERT INTO payments (vendor_id, customer_id, payment_date, amount, payment_method, remarks, created_at) VALUES (1, ?, '2026-11-20', 200.0, 'UPI', 'P2', ?)", (tcid, now_s))
conn.commit()
conn.close()

# Unlock OTP
client.post('/api/vendor/send-customer-action-otp', json={"channel": "email"})
conn = get_db_connection()
otp_code = conn.execute("SELECT otp FROM otp_codes WHERE target = ? AND otp_type = 'customer_action_email'", (v_email,)).fetchone()['otp']
conn.close()
assert client.post('/api/vendor/verify-customer-action-otp', json={"channel": "email", "otp": otp_code}).status_code == 200

# 1. Verify initial Paid = 500, Pending = 0, Status = Paid
hist1 = client.get(f'/api/customers/{tcid}/history').get_json()
assert hist1['total_paid'] == 500.0 and hist1['pending_balance'] == 0.0
bills1 = client.get('/api/billing/monthly?month=2026-11').get_json()['bills']
b1 = [b for b in bills1 if b['customer_id'] == tcid][0]
assert b1['payment_status'] == 'Paid'
print("✓ Initial state verified: Paid=500.0, Pending=0.0, Status=Paid.")

# 2. Delete customized amount ₹150 (no single payment row equals 150 -> must deduct from ₹200!)
res_del_150 = client.post(f'/api/customers/{tcid}/delete-payments-by-amount', json={"amount": 150})
assert res_del_150.status_code == 200, res_del_150.data
j1 = res_del_150.get_json()
assert j1['total_paid'] == 350.0 and j1['pending_balance'] == 150.0

hist2 = client.get(f'/api/customers/{tcid}/history').get_json()
assert hist2['total_paid'] == 350.0 and hist2['pending_balance'] == 150.0
bills2 = client.get('/api/billing/monthly?month=2026-11').get_json()['bills']
b2 = [b for b in bills2 if b['customer_id'] == tcid][0]
assert b2['amount_paid'] == 350.0 and b2['pending_balance'] == 150.0 and b2['payment_status'] == 'Partial'
print("✓ Deducted ₹150: Paid=350.0, Pending=150.0, Status=Partial.")

# 3. Delete remaining ₹350 across the ₹50 remainder + ₹300 payment -> Paid=0, Pending=500, Status=Unpaid
res_del_350 = client.post(f'/api/customers/{tcid}/delete-payments-by-amount', json={"amount": 350})
assert res_del_350.status_code == 200, res_del_350.data
hist3 = client.get(f'/api/customers/{tcid}/history').get_json()
assert hist3['total_paid'] == 0.0 and hist3['pending_balance'] == 500.0
bills3 = client.get('/api/billing/monthly?month=2026-11').get_json()['bills']
b3 = [b for b in bills3 if b['customer_id'] == tcid][0]
assert b3['amount_paid'] == 0.0 and b3['pending_balance'] == 500.0 and b3['payment_status'] == 'Unpaid'
print("✓ Deducted ₹350 across multiple rows: Paid=0.0, Pending=500.0, Status=Unpaid.")

# Clean up test customer & OTPs
conn = get_db_connection()
conn.execute("DELETE FROM daily_collections WHERE customer_id = ?", (tcid,))
conn.execute("DELETE FROM payments WHERE customer_id = ?", (tcid,))
conn.execute("DELETE FROM customers WHERE id = ?", (tcid,))
conn.execute("DELETE FROM otp_codes WHERE otp_type IN ('customer_action_email', 'customer_action_phone')")
conn.commit()
conn.close()

print("\nALL CUSTOMIZED PAYMENT DELETION TESTS PASSED (100%)!")
