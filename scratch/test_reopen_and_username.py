import sys, os, re
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from app import app
from database import get_db_connection

client = app.test_client()

print("========================================")
print("TESTING PROFILE USERNAME & REOPEN OTP")
print("========================================")

conn = get_db_connection()
v = conn.execute("SELECT id, username, full_name, email, phone, dairy_name FROM vendors WHERE id = 1").fetchone()
orig_username = v['username']
clean_phone = re.sub(r'[^0-9]', '', v['phone'] or '')
phone_target = clean_phone[-10:] if len(clean_phone) >= 10 else clean_phone
conn.close()

# 1. Test updating username in Edit Profile
res_bad_user = client.post('/api/vendor/profile', json={
    "username": "INVALID USER!",
    "dairy_name": v['dairy_name'],
    "full_name": v['full_name'],
    "phone": v['phone'],
    "email": v['email']
})
assert res_bad_user.status_code == 400
print("✓ Rejected invalid username format in profile update.")

res_ok_user = client.post('/api/vendor/profile', json={
    "username": "nagarjuna_test1",
    "dairy_name": v['dairy_name'],
    "full_name": v['full_name'],
    "phone": v['phone'],
    "email": v['email']
})
assert res_ok_user.status_code == 200
assert res_ok_user.get_json()['vendor']['username'] == 'nagarjuna_test1'
print("✓ Updated username in Edit Profile successfully.")

# Revert username
res_revert = client.post('/api/vendor/profile', json={
    "username": orig_username,
    "dairy_name": v['dairy_name'],
    "full_name": v['full_name'],
    "phone": v['phone'],
    "email": v['email']
})
assert res_revert.status_code == 200
assert res_revert.get_json()['vendor']['username'] == orig_username
print("✓ Reverted vendor username cleanly.")

# 2. Test Reopen OTP (sent to phone, strictly NOT in API response)
res_reopen_send = client.post('/api/auth/send-reopen-otp')
assert res_reopen_send.status_code == 200
rj = res_reopen_send.get_json()
assert 'otp_demo' not in rj, "SECURITY FLAW: otp_demo leaked in send-reopen-otp!"
assert 'otp' not in rj, "SECURITY FLAW: otp leaked in send-reopen-otp!"
assert not re.search(r'\b\d{6}\b', rj.get('message', '')), f"SECURITY FLAW: 6-digit OTP leaked in message: {rj.get('message')}"
print("✓ send-reopen-otp sent without leaking OTP in JSON response or message.")

conn = get_db_connection()
row = conn.execute("SELECT otp FROM otp_codes WHERE target = ? AND otp_type = 'reopen' ORDER BY id DESC LIMIT 1", (phone_target,)).fetchone()
assert row is not None, "Reopen OTP not stored in database!"
reopen_otp = row['otp']
conn.close()

# Wrong reopen OTP rejected
res_bad_reopen = client.post('/api/auth/verify-reopen-otp', json={"otp": "000000"})
assert res_bad_reopen.status_code == 400
print("✓ Invalid reopen OTP rejected.")

# Valid reopen OTP accepted
res_ok_reopen = client.post('/api/auth/verify-reopen-otp', json={"otp": reopen_otp})
assert res_ok_reopen.status_code == 200
assert res_ok_reopen.get_json()['success'] is True
print("✓ Valid reopen OTP verified and accepted.")

# Verify HTML & JS don't prefill or expose reopen OTP or keep dark customer actions box
with open('static/index.html', 'r', encoding='utf-8') as f:
    html = f.read()
assert 'id="vpUsername"' in html
assert 'bg-slate-950 text-white rounded-3xl' not in html
assert 'bg-slate-50 rounded-2xl border border-slate-200' in html
print("✓ Verified index.html contains vpUsername and compact light Customer Actions panel.")

with open('static/app.js', 'r', encoding='utf-8') as f:
    js = f.read()
reopen_block = js[js.index('async function sendReopenOtp()'):js.index('function requestPhoneVerification')]
assert 'otp_demo' not in reopen_block, "otp_demo reference still in sendReopenOtp!"
assert 'vpUsername' in js
print("✓ Verified app.js sendReopenOtp has no otp_demo exposure and handles vpUsername.")

print("\nALL REOPEN OTP, USERNAME & COMPACT UI TESTS PASSED (100%)!")
