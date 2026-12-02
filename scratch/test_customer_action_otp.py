import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
import re
from app import app
from database import get_db_connection

client = app.test_client()

print("========================================")
print("TESTING CUSTOMER ACTION OTP VERIFICATION")
print("========================================")

# Clean any leftover verified customer_action OTPs for vendor 1
conn = get_db_connection()
v = conn.execute("SELECT email, phone FROM vendors WHERE id = 1").fetchone()
cust = conn.execute("SELECT id FROM customers WHERE vendor_id = 1 LIMIT 1").fetchone()
cid = cust['id']
email_target = v['email'].strip().lower()
clean_phone = re.sub(r'[^0-9]', '', v['phone'] or '')
phone_target = clean_phone[-10:] if len(clean_phone) >= 10 else clean_phone

conn.execute("DELETE FROM otp_codes WHERE otp_type IN ('customer_action_email', 'customer_action_phone')")
conn.commit()
conn.close()

# 1. Unverified action must be rejected with 403
res_blocked = client.post(f'/api/customers/{cid}/clear-data', json={"type": "total"})
assert res_blocked.status_code == 403, f"Expected 403, got {res_blocked.status_code}"
print("✓ Unverified customer action correctly blocked with 403.")

# 2. Send Email OTP
res_send_email = client.post('/api/vendor/send-customer-action-otp', json={"channel": "email"})
assert res_send_email.status_code == 200
assert 'otp' not in res_send_email.get_json()
print("✓ Email OTP sent without leaking OTP in response.")

# Fetch OTP from DB
conn = get_db_connection()
otp_row = conn.execute("SELECT otp FROM otp_codes WHERE target = ? AND otp_type = 'customer_action_email'", (email_target,)).fetchone()
assert otp_row is not None
email_otp = otp_row['otp']
conn.close()

# 3. Verify wrong OTP rejected
res_bad_otp = client.post('/api/vendor/verify-customer-action-otp', json={"channel": "email", "otp": "000000"})
assert res_bad_otp.status_code == 400
print("✓ Invalid Email OTP rejected.")

# 4. Verify valid Email OTP
res_ok_email = client.post('/api/vendor/verify-customer-action-otp', json={"channel": "email", "otp": email_otp})
assert res_ok_email.status_code == 200
print("✓ Valid Email OTP verified and unlocked Customer Actions.")

# 5. Now clear-data should succeed
res_allowed = client.post(f'/api/customers/{cid}/clear-data', json={"type": "range", "from_date": "2026-11-01", "to_date": "2026-11-01"})
assert res_allowed.status_code == 200
print("✓ Customer action succeeded after Email OTP verification.")

# 6. Clear OTP and test Phone OTP channel
conn = get_db_connection()
conn.execute("DELETE FROM otp_codes WHERE otp_type IN ('customer_action_email', 'customer_action_phone')")
conn.commit()
conn.close()

res_send_phone = client.post('/api/vendor/send-customer-action-otp', json={"channel": "phone"})
assert res_send_phone.status_code == 200
conn = get_db_connection()
otp_row_p = conn.execute("SELECT otp FROM otp_codes WHERE target = ? AND otp_type = 'customer_action_phone'", (phone_target,)).fetchone()
assert otp_row_p is not None
phone_otp = otp_row_p['otp']
conn.close()

res_ok_phone = client.post('/api/vendor/verify-customer-action-otp', json={"channel": "phone", "otp": phone_otp})
assert res_ok_phone.status_code == 200
print("✓ Valid Phone OTP verified and unlocked Customer Actions.")

# Clean up test OTPs
conn = get_db_connection()
conn.execute("DELETE FROM otp_codes WHERE otp_type IN ('customer_action_email', 'customer_action_phone')")
conn.commit()
conn.close()

print("\nALL CUSTOMER ACTION OTP TESTS PASSED (100%)!")
