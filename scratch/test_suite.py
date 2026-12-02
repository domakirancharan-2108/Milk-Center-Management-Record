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
print("RUNNING AUTOMATED VERIFICATION SUITE")
print("========================================")

# 1. Test Profile Phone Change OTP Flow
print("\n[TEST 1] Testing Phone Change OTP Flow...")
# Ensure a test vendor exists or use vendor 1
conn = get_db_connection()
v = conn.execute("SELECT id, username, full_name, email, phone, password_hash FROM vendors WHERE id = 1").fetchone()
if not v:
    conn.execute("""
        INSERT INTO vendors (id, username, full_name, email, phone, password_hash, dairy_name)
        VALUES (1, 'nagarjuna_admin', 'K. Nagarjuna', 'kiran@dairy.com', '9848012345', ?, 'Nagarjuna Dairy')
    """, (hash_password('Admin@123'),))
    conn.commit()
    v = conn.execute("SELECT id, username, full_name, email, phone, password_hash FROM vendors WHERE id = 1").fetchone()

orig_phone = v['phone']
orig_email = v['email']
orig_name = v['full_name']
orig_dairy = v['dairy_name'] if 'dairy_name' in v.keys() else 'Nagarjuna Dairy'
conn.close()

# Request phone change OTP
res = client.post('/api/vendor/send-profile-otp', json={"type": "phone"})
assert res.status_code == 200, f"Expected 200, got {res.status_code}: {res.data}"
resp_data = res.get_json()
assert resp_data.get('success') is True
assert 'otp' not in resp_data, "SECURITY FLAW: OTP should not be returned in API response!"
print("✓ OTP generation API succeeded without leaking OTP.")

# Check database for OTP
conn = get_db_connection()
clean_phone = re.sub(r'[^0-9]', '', orig_phone)
db_target = clean_phone[-10:] if len(clean_phone) >= 10 else clean_phone
otp_row = conn.execute("""
    SELECT otp, otp_type, expires_at FROM otp_codes 
    WHERE target = ? AND otp_type = 'profile_phone' 
    ORDER BY id DESC LIMIT 1
""", (db_target,)).fetchone()
assert otp_row is not None, "OTP row not found in database!"
phone_otp = otp_row['otp']
print(f"✓ Found phone change OTP in DB: {phone_otp}")
conn.close()

# Attempt phone change with wrong OTP
res_wrong = client.post('/api/vendor/profile', json={
    "dairy_name": "Nagarjuna Dairy",
    "full_name": orig_name,
    "phone": "9988776655", # Changed phone
    "email": orig_email,
    "phone_otp": "000000"
})
assert res_wrong.status_code == 400, f"Expected 400 for wrong OTP, got {res_wrong.status_code}"
print("✓ Correctly rejected wrong OTP.")

# Attempt phone change without OTP
res_no_otp = client.post('/api/vendor/profile', json={
    "dairy_name": "Nagarjuna Dairy",
    "full_name": orig_name,
    "phone": "9988776655",
    "email": orig_email
})
assert res_no_otp.status_code == 400, f"Expected 400 for missing OTP, got {res_no_otp.status_code}"
print("✓ Correctly rejected missing OTP.")

# Attempt phone change with valid OTP
res_valid = client.post('/api/vendor/profile', json={
    "dairy_name": "Nagarjuna Dairy",
    "full_name": orig_name,
    "phone": "9988776655",
    "email": orig_email,
    "phone_otp": phone_otp
})
assert res_valid.status_code == 200, f"Expected 200, got {res_valid.status_code}: {res_valid.data}"
print("✓ Successfully updated phone number with verified OTP!")

# 2. Test Email Change OTP Flow
print("\n[TEST 2] Testing Email Change OTP Flow...")
res = client.post('/api/vendor/send-profile-otp', json={"type": "email"})
assert res.status_code == 200
conn = get_db_connection()
otp_row = conn.execute("""
    SELECT otp, otp_type FROM otp_codes 
    WHERE target = ? AND otp_type = 'profile_email' 
    ORDER BY id DESC LIMIT 1
""", (orig_email.lower(),)).fetchone()
assert otp_row is not None, "Email OTP row not found in DB!"
email_otp = otp_row['otp']
print(f"✓ Found email change OTP in DB: {email_otp}")
conn.close()

# Attempt email change with correct OTP (and revert phone back to orig)
res_email_change = client.post('/api/vendor/profile', json={
    "dairy_name": "Nagarjuna Dairy",
    "full_name": orig_name,
    "phone": "9988776655",
    "email": "new_email@dairy.com",
    "email_otp": email_otp
})
assert res_email_change.status_code == 200, f"Expected 200, got {res_email_change.status_code}: {res_email_change.data}"
print("✓ Successfully updated email address with verified OTP!")

# Revert email and phone back to original for clean state
conn = get_db_connection()
conn.execute("UPDATE vendors SET phone = ?, email = ? WHERE id = 1", (orig_phone, orig_email))
conn.commit()
conn.close()
print("✓ Reverted vendor 1 phone & email to original state.")

# 3. Test Password Change
print("\n[TEST 3] Testing Change Password Flow...")
# Wrong current password
res_pwd_wrong = client.post('/api/vendor/profile', json={
    "dairy_name": "Nagarjuna Dairy",
    "full_name": orig_name,
    "phone": orig_phone,
    "email": orig_email,
    "current_password": "WrongPassword!99",
    "new_password": "NewSecretPass123",
    "confirm_password": "NewSecretPass123"
})
assert res_pwd_wrong.status_code == 400
assert "Current password is incorrect" in res_pwd_wrong.get_json()['error']
print("✓ Correctly rejected incorrect current password.")

# Mismatched confirm password
res_pwd_mismatch = client.post('/api/vendor/profile', json={
    "dairy_name": "Nagarjuna Dairy",
    "full_name": orig_name,
    "phone": orig_phone,
    "email": orig_email,
    "current_password": "admin123",
    "new_password": "NewSecretPass123",
    "confirm_password": "DifferentPass456"
})
assert res_pwd_mismatch.status_code == 400
print("✓ Correctly rejected mismatched new password.")

# Valid password change
res_pwd_success = client.post('/api/vendor/profile', json={
    "dairy_name": "Nagarjuna Dairy",
    "full_name": orig_name,
    "phone": orig_phone,
    "email": orig_email,
    "current_password": "admin123",
    "new_password": "Admin@12345",
    "confirm_password": "Admin@12345"
})
assert res_pwd_success.status_code == 200, f"Expected 200, got {res_pwd_success.status_code}: {res_pwd_success.data}"
print("✓ Successfully changed password!")

# Revert password back
conn = get_db_connection()
conn.execute("UPDATE vendors SET password_hash = ? WHERE id = 1", (hash_password('admin123'),))
conn.commit()
conn.close()

# 4. Verify HTML & CSS Changes
print("\n[TEST 4] Verifying HTML, JS, CSS Modifications...")
with open('static/index.html', 'r', encoding='utf-8') as f:
    html = f.read()

assert 'id="sessionLockedBanner"' not in html, "sessionLockedBanner still present in HTML!"
assert 'Empty fields are treated as no delivery' not in html, "Bottom action bar still in HTML!"
assert 'Customers List (Tap to View)' not in html, "(Tap to View) still present in HTML!"
assert '>MAIN<' not in html, "MAIN badge still in sidebar!"
assert 'vpPhoneOtpSection' in html, "vpPhoneOtpSection missing from HTML!"
assert 'vpEmailOtpSection' in html, "vpEmailOtpSection missing from HTML!"
assert 'vendorSettingsModal' in html, "vendorSettingsModal missing from HTML!"
assert 'PRINT BILL (A4)' not in html, "PRINT BILL (A4) still present in HTML!"
print("✓ All HTML elements verified.")

with open('static/app.js', 'r', encoding='utf-8') as f:
    js = f.read()

assert 'milk_center_vendor_session' in js, "Session persistence key missing in JS!"
assert 'checkProfilePhoneChanged' in js, "checkProfilePhoneChanged missing in JS!"
assert 'sendProfileChangeOtp' in js, "sendProfileChangeOtp missing in JS!"
assert 'Print Bill (A4)' not in js, "Print Bill (A4) still present in JS!"
assert 'bg-emerald-600' in js, "Green styling missing in subtabs switch!"
print("✓ All JavaScript functions verified.")

with open('static/styles.css', 'r', encoding='utf-8') as f:
    css = f.read()

assert '#printableMasterReportArea tfoot tr' in css, "Master report tfoot tr CSS fix missing!"
assert '#printableMasterReportArea tfoot td' in css, "Master report tfoot td CSS fix missing!"
assert '#printableMasterReportArea tfoot *' not in css, "Old wildcard stacking bug CSS still present!"
print("✓ Master sheet table-cell print CSS verified.")

print("\n========================================")
print("ALL TESTS PASSED WITH 100% SUCCESS!")
print("========================================")
