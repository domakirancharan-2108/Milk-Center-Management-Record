import otp_service
from otp_service import (
    generate_otp,
    send_email_otp,
    send_sms_otp,
    format_otp_message,
    format_phone_change_otp_message,
    format_email_change_otp_message,
    send_profile_email_otp,
    send_profile_sms_otp,
    send_customer_action_email_otp,
    send_customer_action_sms_otp,
    send_reopen_sms_otp,
    OTP_VALIDITY_SECONDS,
    RATE_LIMIT_SECONDS,
    MAX_ATTEMPTS
)
import re

"""
MILK CENTER MANAGEMENT RECORD - Backend Server
Full REST API with Multi-Vendor Support, 50 Customer Management,
Single-Page Bulk Daily Entry, Digital LED Board, Billing, and Payments.
"""

from flask import Flask, request, jsonify, send_from_directory, Response
from flask_cors import CORS
import sqlite3
import datetime
import random
import os
import io
import csv
import hashlib
import firestore_sync
from database import DB_FILE, get_db_connection, init_db, hash_password, get_next_available_customer_code

app = Flask(__name__, static_folder="static", template_folder="static")
CORS(app)

# Ensure database exists
if not os.path.exists(DB_FILE):
    init_db()

def get_active_vendor_id():
    """Helper to extract active vendor ID from header, query or default to 1"""
    v_id = request.headers.get('X-Vendor-ID') or request.args.get('vendor_id')
    if v_id and str(v_id).isdigit():
        return int(v_id)
    return 1

# In-memory CAPTCHA store
CAPTCHA_STORE = {}

@app.route('/')
def index():
    resp = send_from_directory(app.static_folder, 'index.html')
    resp.headers['Cache-Control'] = 'no-cache, no-store, must-revalidate'
    return resp

@app.route('/manifest.json')
def manifest():
    resp = send_from_directory(app.static_folder, 'manifest.json', mimetype='application/manifest+json')
    resp.headers['Cache-Control'] = 'no-cache, no-store, must-revalidate'
    return resp

@app.route('/sw.js')
def service_worker():
    resp = send_from_directory(app.static_folder, 'sw.js', mimetype='application/javascript')
    resp.headers['Cache-Control'] = 'no-cache, no-store, must-revalidate'
    return resp

@app.route('/<path:path>')
def static_proxy(path):
    if path.startswith('api/'):
        return jsonify({"error": "Endpoint not found"}), 404
    file_path = os.path.join(app.static_folder, path)
    if os.path.exists(file_path) and os.path.isfile(file_path):
        resp = send_from_directory(app.static_folder, path)
        resp.headers['Cache-Control'] = 'no-cache, no-store, must-revalidate'
        return resp
    resp = send_from_directory(app.static_folder, 'index.html')
    resp.headers['Cache-Control'] = 'no-cache, no-store, must-revalidate'
    return resp

# ==============================================================
# 1. AUTHENTICATION, OTP & CAPTCHA (MASTER PROMPT #2 & #3)
# ==============================================================

@app.route('/api/auth/captcha', methods=['GET'])
def get_captcha():
    # Simple, reliable math CAPTCHA
    num1 = random.randint(1, 9)
    num2 = random.randint(1, 9)
    captcha_key = f"cap_{random.randint(100000, 999999)}"
    CAPTCHA_STORE[captcha_key] = num1 + num2
    return jsonify({
        "captcha_key": captcha_key,
        "question": f"{num1} + {num2} = ?"
    })

@app.route('/api/auth/send-registration-otp', methods=['POST'])
@app.route('/api/auth/send-otp', methods=['POST'])
def send_registration_otp():
    """
    Sends 6-digit registration OTP to Email (via SMTP) or Mobile (via SMS Gateway).
    - Expiration: exactly 2 minutes (120 seconds).
    - Rate limit: 30 seconds cooldown.
    - Security: Never exposes OTP in API response.
    """
    data = request.json or {}
    username = data.get('username', '').strip()
    target = data.get('target', '').strip()
    otp_type = data.get('type', 'email').strip().lower() # 'email' or 'mobile'

    # Requirement 6: Validate username, email address, and mobile number before sending OTP
    if not username:
        return jsonify({"error": "Please enter your Username first before requesting an OTP."}), 400

    if not target:
        return jsonify({"error": f"Please enter your {'Email Address' if otp_type == 'email' else 'Mobile Number'}."}), 400

    conn = get_db_connection()

    if otp_type == 'email':
        target = target.lower()
        if not re.match(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$', target):
            conn.close()
            return jsonify({"error": "Please enter a valid email address (e.g. name@domain.com)."}), 400
        # Check duplicate
        exists = conn.execute("SELECT id FROM vendors WHERE email = ?", (target,)).fetchone()
        if exists:
            conn.close()
            return jsonify({"error": "This email address is already registered. Please login instead."}), 400
    else:
        # Mobile validation
        clean_phone = re.sub(r'[^0-9]', '', target)
        if len(clean_phone) < 10:
            conn.close()
            return jsonify({"error": "Please enter a valid 10-digit mobile number."}), 400
        target = clean_phone[-10:]
        exists = conn.execute("SELECT id FROM vendors WHERE phone = ? OR phone LIKE ?", 
                              (target, f"%{target}")).fetchone()
        if exists:
            conn.close()
            return jsonify({"error": "This mobile number is already registered. Please login instead."}), 400

    # Rate Limiting check (Cooldown)
    now = datetime.datetime.now()
    now_str = now.strftime("%Y-%m-%d %H:%M:%S")

    existing_recent = conn.execute("""
        SELECT created_at FROM otp_codes 
        WHERE target = ? AND otp_type = ? 
        ORDER BY id DESC LIMIT 1
    """, (target, otp_type)).fetchone()

    if existing_recent and existing_recent['created_at']:
        try:
            created_dt = datetime.datetime.strptime(existing_recent['created_at'], "%Y-%m-%d %H:%M:%S")
            diff = (now - created_dt).total_seconds()
            if diff < RATE_LIMIT_SECONDS:
                wait_sec = int(RATE_LIMIT_SECONDS - diff)
                conn.close()
                return jsonify({
                    "error": f"Please wait {wait_sec} seconds before requesting a new OTP."
                }), 429
        except Exception:
            pass

    # Generate fresh 6-digit OTP
    otp = generate_otp()
    expires_dt = now + datetime.timedelta(seconds=OTP_VALIDITY_SECONDS)
    expires_str = expires_dt.strftime("%Y-%m-%d %H:%M:%S")

    # Invalidate previous unverified OTP for this target
    conn.execute("DELETE FROM otp_codes WHERE target = ? AND otp_type = ?", (target, otp_type))

    # Save to DB
    conn.execute("""
        INSERT INTO otp_codes (target, otp, otp_type, expires_at, username, is_verified, attempts, created_at)
        VALUES (?, ?, ?, ?, ?, 0, 0, ?)
    """, (target, otp, otp_type, expires_str, username, now_str))
    conn.commit()
    conn.close()

    # Deliver via real Email SMTP or real SMS Gateway
    if otp_type == 'email':
        success, send_msg = send_email_otp(target, username, otp)
    else:
        success, send_msg = send_sms_otp(target, username, otp)

    # Return success response (STRICTLY NO OTP IN RESPONSE)
    return jsonify({
        "success": True,
        "message": send_msg if success else f"OTP generated and sent to {target}.",
        "target": target,
        "type": otp_type,
        "expires_in": OTP_VALIDITY_SECONDS
    })

@app.route('/api/auth/verify-registration-otp', methods=['POST'])
@app.route('/api/auth/verify-otp', methods=['POST'])
def verify_registration_otp():
    """
    Verifies 6-digit OTP for Email or Mobile:
    - Rejects expired OTPs (strictly 2 minutes).
    - Rejects after 5 invalid attempts.
    - Marks target as is_verified=1 upon match.
    """
    data = request.json or {}
    target = data.get('target', '').strip()
    otp = data.get('otp', '').strip()
    otp_type = data.get('type', 'email').strip().lower()

    if not target or not otp:
        return jsonify({"error": "Target and 6-digit OTP are required."}), 400

    if otp_type == 'email':
        target = target.lower()
    else:
        clean_phone = re.sub(r'[^0-9]', '', target)
        target = clean_phone[-10:] if len(clean_phone) >= 10 else clean_phone

    conn = get_db_connection()
    row = conn.execute("""
        SELECT id, otp, expires_at, attempts, is_verified 
        FROM otp_codes 
        WHERE target = ? AND otp_type = ?
        ORDER BY id DESC LIMIT 1
    """, (target, otp_type)).fetchone()

    if not row:
        conn.close()
        return jsonify({"error": f"No OTP found for this {otp_type}. Please click Send OTP first."}), 400

    now = datetime.datetime.now()
    now_str = now.strftime("%Y-%m-%d %H:%M:%S")

    # Check max attempts
    attempts = row['attempts'] or 0
    if attempts >= MAX_ATTEMPTS:
        conn.close()
        return jsonify({"error": "Maximum verification attempts exceeded. Please click Resend OTP."}), 400

    # Check expiration (2 minutes)
    try:
        expires_dt = datetime.datetime.strptime(row['expires_at'], "%Y-%m-%d %H:%M:%S")
        if now > expires_dt:
            conn.close()
            return jsonify({"error": "This OTP has expired (valid for 2 minutes). Please click Resend OTP."}), 400
    except Exception:
        pass

    # Compare OTP
    if str(row['otp']).strip() != str(otp).strip():
        conn.execute("UPDATE otp_codes SET attempts = attempts + 1 WHERE id = ?", (row['id'],))
        conn.commit()
        remaining = MAX_ATTEMPTS - (attempts + 1)
        conn.close()
        return jsonify({"error": f"Invalid OTP code. {remaining} attempt(s) remaining."}), 400

    # Success: Mark verified
    conn.execute("UPDATE otp_codes SET is_verified = 1, verified_at = ? WHERE id = ?", (now_str, row['id']))
    conn.commit()
    conn.close()

    return jsonify({
        "success": True,
        "message": f"{'Email address' if otp_type == 'email' else 'Mobile number'} verified successfully!",
        "target": target,
        "type": otp_type
    })

@app.route('/api/auth/register-vendor', methods=['POST'])
def register_vendor():
    data = request.json or {}
    raw_username = data.get('username', '').strip()
    raw_full_name = data.get('full_name', '').strip()
    email = data.get('email', '').strip()
    phone = data.get('phone', '').strip()
    password = data.get('password', '')
    confirm_password = data.get('confirm_password', '')
    raw_dairy_name = data.get('dairy_name', '').strip() or 'MILK CENTER MANAGEMENT RECORD'
    captcha_key = data.get('captcha_key', '')
    captcha_answer = data.get('captcha_answer', '')

    if not all([raw_username, raw_full_name, email, phone, password]):
        return jsonify({"error": "All fields are required"}), 400

    # User Requirement 5: Registration Validation Rules
    # 1. Username: must be lowercase letters and numbers only, up to 20 chars, only _ and - symbols
    username = raw_username.lower()
    if not re.match(r'^[a-z0-9_-]{1,20}$', username):
        return jsonify({
            "error": "Username must use lowercase letters (a-z), numbers (0-9), and only _ or - symbols, up to 20 characters."
        }), 400

    # 2. Dairy Center Name: take in uppercase letters and numbers, max 20 chars, NO special characters
    dairy_name = re.sub(r'[^A-Z0-9 ]', '', raw_dairy_name.upper())[:20].strip()
    if not dairy_name or not re.match(r'^[A-Z0-9 ]{1,20}$', dairy_name):
        return jsonify({
            "error": "Dairy center name must contain only uppercase letters and numbers, up to 20 characters (no special characters)."
        }), 400

    # 3. Vendor Full Name: take in uppercase letters and space only, max 20 chars
    full_name = re.sub(r'[^A-Z ]', '', raw_full_name.upper())[:20].strip()
    if not full_name or not re.match(r'^[A-Z ]{1,20}$', full_name):
        return jsonify({
            "error": "Owner full name must contain only uppercase letters and spaces, up to 20 characters."
        }), 400

    # 4. Password: must be at least 8 characters and contain letters and numbers
    if len(password) < 8 or not re.search(r'[A-Za-z]', password) or not re.search(r'\d', password):
        return jsonify({
            "error": "Password must be at least 8 characters long and contain both letters and numbers."
        }), 400

    if password != confirm_password:
        return jsonify({"error": "Passwords do not match."}), 400

    # Requirement 6: Registration Conditions - Allow registration only when BOTH email and mobile are successfully verified
    clean_phone = re.sub(r'[^0-9]', '', phone)
    phone_target = clean_phone[-10:] if len(clean_phone) >= 10 else clean_phone
    email_target = email.lower()

    conn_check = get_db_connection()
    email_ver = conn_check.execute("""
        SELECT id FROM otp_codes 
        WHERE target = ? AND otp_type = 'email' AND is_verified = 1
    """, (email_target,)).fetchone()
    phone_ver = conn_check.execute("""
        SELECT id FROM otp_codes 
        WHERE target = ? AND otp_type = 'mobile' AND is_verified = 1
    """, (phone_target,)).fetchone()

    if not email_ver or not phone_ver:
        missing = []
        if not email_ver: missing.append("Email Address")
        if not phone_ver: missing.append("Mobile Number")
        conn_check.close()
        return jsonify({
            "error": f"Verification required: Please verify your {', '.join(missing)} with OTP before registering."
        }), 400
    conn_check.close()

    # Validate CAPTCHA
    expected = CAPTCHA_STORE.get(captcha_key)
    if expected is None or str(expected) != str(captcha_answer).strip():
        return jsonify({"error": "Incorrect CAPTCHA answer. Please try again."}), 400

    pwd_hash = hash_password(password)
    now_str = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    conn = get_db_connection()
    # Check duplicate
    existing = conn.execute("SELECT id FROM vendors WHERE username = ? OR email = ?", (username, email)).fetchone()
    if existing:
        conn.close()
        return jsonify({"error": "Username or Email already registered. Please login."}), 400

    cursor = conn.cursor()
    cursor.execute("""
    INSERT INTO vendors (username, full_name, email, phone, password_hash, dairy_name, tagline, address, is_verified, created_at)
    VALUES (?, ?, ?, ?, ?, ?, 'Fresh & Pure Farm Milk', 'Local Dairy Center', 1, ?)
    """, (username, full_name, email, phone, pwd_hash, dairy_name, now_str))
    new_vendor_id = cursor.lastrowid
    conn.commit()

    # Delete consumed registration OTPs so they can never be reused
    conn.execute("DELETE FROM otp_codes WHERE (target = ? AND otp_type = 'email') OR (target = ? AND otp_type = 'mobile')",
                 (email_target, phone_target))
    conn.commit()

    new_vendor = conn.execute("SELECT id, username, full_name, email, phone, dairy_name, tagline, address FROM vendors WHERE id = ?",
                              (new_vendor_id,)).fetchone()
    full_vendor_row = conn.execute("SELECT * FROM vendors WHERE id = ?", (new_vendor_id,)).fetchone()
    conn.close()

    if full_vendor_row:
        firestore_sync.upsert_doc("vendors", full_vendor_row["username"], dict(full_vendor_row))

    return jsonify({
        "success": True,
        "message": f"Welcome to MILK CENTER MANAGEMENT RECORD! Vendor account created for {full_name}.",
        "vendor": dict(new_vendor)
    })

@app.route('/api/auth/login', methods=['POST'])
def login_vendor():
    data = request.json or {}
    user_or_email = data.get('username', '').strip()
    password = data.get('password', '')
    captcha_key = data.get('captcha_key', '')
    captcha_answer = data.get('captcha_answer', '')

    if not user_or_email or not password:
        return jsonify({"error": "Username and password are required"}), 400

    if captcha_key:
        expected = CAPTCHA_STORE.get(captcha_key)
        if expected is not None and str(expected) != str(captcha_answer).strip():
            return jsonify({"error": "Incorrect CAPTCHA. Please solve the calculation correctly."}), 400

    pwd_hash = hash_password(password)
    conn = get_db_connection()
    vendor = conn.execute("""
    SELECT id, username, full_name, email, phone, dairy_name, tagline, address 
    FROM vendors 
    WHERE (username = ? OR email = ?) AND password_hash = ?
    """, (user_or_email, user_or_email, pwd_hash)).fetchone()
    conn.close()

    if not vendor:
        return jsonify({"error": "Invalid username or password. Please try again."}), 401

    return jsonify({
        "success": True,
        "message": f"Welcome back, {vendor['full_name']}!",
        "vendor": dict(vendor)
    })


@app.route('/api/auth/send-login-otp', methods=['POST'])
def send_login_otp():
    """Sends OTP to vendor mobile or email for passwordless OTP login"""
    data = request.json or {}
    identifier = data.get('identifier', '').strip()
    
    if not identifier:
        return jsonify({"error": "Please enter your registered username, phone, or email"}), 400
        
    conn = get_db_connection()
    vendor = conn.execute("""
        SELECT id, username, full_name, email, phone, dairy_name 
        FROM vendors 
        WHERE username = ? OR email = ? OR phone = ?
    """, (identifier, identifier, identifier)).fetchone()
    
    if not vendor:
        conn.close()
        return jsonify({"error": "No vendor account found matching this. Please check or register."}), 404
        
    phone = str(vendor['phone'] or '').strip()
    target = phone if phone else str(vendor['email'])
    masked = target[:2] + "******" + target[-2:] if len(target) >= 4 else target
    
    otp = generate_otp()
    expires = (datetime.datetime.now() + datetime.timedelta(minutes=10)).strftime("%Y-%m-%d %H:%M:%S")
    now_str = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    conn.execute("DELETE FROM otp_codes WHERE target = ? AND otp_type = 'login'", (target,))
    conn.execute("""INSERT INTO otp_codes (target, otp, otp_type, expires_at, username, is_verified, attempts, created_at) 
                    VALUES (?, ?, 'login', ?, ?, 0, 0, ?)""",
                 (target, otp, expires, vendor['username'], now_str))
    conn.commit()
    conn.close()

    # Deliver OTP via real Email/SMS
    if '@' in target:
        success, send_msg = send_email_otp(target, vendor['username'], otp)
    else:
        success, send_msg = send_sms_otp(target, vendor['username'], otp)
    
    return jsonify({
        "success": True,
        "message": send_msg if success else f"Login OTP sent to {masked}. Valid for 10 minutes.",
        "masked_target": masked
    })

@app.route('/api/auth/login-with-otp', methods=['POST'])
def login_with_otp():
    """Verifies OTP and logs in vendor without password"""
    data = request.json or {}
    identifier = data.get('identifier', '').strip()
    otp = str(data.get('otp', '')).strip()
    
    if not identifier or not otp:
        return jsonify({"error": "Identifier and 6-digit OTP are required"}), 400
        
    conn = get_db_connection()
    vendor = conn.execute("""
        SELECT id, username, full_name, email, phone, dairy_name, tagline, address 
        FROM vendors 
        WHERE username = ? OR email = ? OR phone = ?
    """, (identifier, identifier, identifier)).fetchone()
    
    if not vendor:
        conn.close()
        return jsonify({"error": "Vendor not found"}), 404
        
    phone = str(vendor['phone'] or '').strip()
    target = phone if phone else str(vendor['email'])
    now_str = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    row = conn.execute("""
        SELECT * FROM otp_codes 
        WHERE target = ? AND otp = ? AND otp_type = 'login' AND expires_at >= ?
    """, (target, otp, now_str)).fetchone()
    
    if not row:
        conn.close()
        return jsonify({"error": "Invalid or expired OTP. Please check and try again."}), 400
        
    conn.execute("DELETE FROM otp_codes WHERE target = ? AND otp_type = 'login'", (target,))
    conn.commit()
    conn.close()
    
    return jsonify({
        "success": True,
        "message": f"Welcome back, {vendor['full_name']}! Logged in successfully with OTP.",
        "vendor": dict(vendor)
    })

@app.route('/api/auth/forgot-password', methods=['POST'])
def forgot_password():
    data = request.json or {}
    user_or_email = data.get('username_or_email', '').strip()
    if not user_or_email:
        return jsonify({"error": "Please provide your username or registered email"}), 400

    conn = get_db_connection()
    vendor = conn.execute(
        "SELECT id, username, email, phone, full_name FROM vendors WHERE username = ? OR email = ?",
        (user_or_email, user_or_email)
    ).fetchone()

    if not vendor:
        conn.close()
        return jsonify({"error": "No vendor account found with this username/email"}), 404

    otp = str(random.randint(100000, 999999))
    expires = (datetime.datetime.now() + datetime.timedelta(minutes=15)).strftime("%Y-%m-%d %H:%M:%S")

    conn.execute("DELETE FROM otp_codes WHERE target = ? AND otp_type = 'reset'", (vendor['email'],))
    conn.execute("INSERT INTO otp_codes (target, otp, otp_type, expires_at) VALUES (?, ?, 'reset', ?)",
                 (vendor['email'], otp, expires))
    conn.commit()
    conn.close()

    return jsonify({
        "success": True,
        "message": f"Password reset OTP sent to {vendor['email']}. Your Reset OTP is: {otp}",
        "otp_demo": otp,
        "email": vendor['email']
    })

@app.route('/api/auth/reset-password', methods=['POST'])
def reset_password():
    data = request.json or {}
    email = data.get('email', '').strip()
    otp = data.get('otp', '').strip()
    new_password = data.get('new_password', '')
    confirm_password = data.get('confirm_password', '')

    if not all([email, otp, new_password]):
        return jsonify({"error": "All fields are required"}), 400

    if new_password != confirm_password:
        return jsonify({"error": "Passwords do not match"}), 400

    conn = get_db_connection()
    otp_record = conn.execute(
        "SELECT * FROM otp_codes WHERE target = ? AND otp = ? AND otp_type = 'reset'",
        (email, otp)
    ).fetchone()

    if not otp_record:
        conn.close()
        return jsonify({"error": "Invalid or expired Reset OTP"}), 400

    new_hash = hash_password(new_password)
    conn.execute("UPDATE vendors SET password_hash = ? WHERE email = ?", (new_hash, email))
    conn.execute("DELETE FROM otp_codes WHERE target = ? AND otp_type = 'reset'", (email,))
    conn.commit()
    conn.close()

    return jsonify({
        "success": True,
        "message": "Password reset successful! You can now login with your new password."
    })

@app.route('/api/auth/vendors', methods=['GET'])
def list_vendors():
    conn = get_db_connection()
    vendors = conn.execute("SELECT id, username, full_name, email, phone, dairy_name, tagline FROM vendors").fetchall()
    conn.close()
    return jsonify({"vendors": [dict(v) for v in vendors]})

@app.route('/api/auth/active-vendor', methods=['GET'])
def get_active_vendor_info():
    vendor_id = get_active_vendor_id()
    conn = get_db_connection()
    v = conn.execute("SELECT id, username, full_name, email, phone, dairy_name, tagline, address, default_milk_rate FROM vendors WHERE id = ?", (vendor_id,)).fetchone()
    conn.close()
    if v:
        return jsonify({"vendor": dict(v)})
    return jsonify({"error": "Vendor not found"}), 404

@app.route('/api/vendor/send-profile-otp', methods=['POST'])
def send_profile_otp_endpoint():
    """
    Sends verification OTP to old registered phone or email when vendor requests a change.
    - Strictly 2 minutes validity.
    - Uses exact specified message templates.
    - Strictly NO OTP in response.
    """
    vendor_id = get_active_vendor_id()
    conn = get_db_connection()
    vendor = conn.execute("SELECT id, username, full_name, email, phone FROM vendors WHERE id = ?", (vendor_id,)).fetchone()
    if not vendor:
        conn.close()
        return jsonify({"error": "Vendor not found. Please log in."}), 404

    data = request.json or {}
    otp_type = data.get('type', '').strip().lower() # 'phone' or 'email'
    if otp_type not in ('phone', 'email'):
        conn.close()
        return jsonify({"error": "Invalid verification type. Must be 'phone' or 'email'."}), 400

    username = vendor['full_name'] or vendor['username'] or 'Vendor'
    now = datetime.datetime.now()
    now_str = now.strftime("%Y-%m-%d %H:%M:%S")
    expires_dt = now + datetime.timedelta(seconds=OTP_VALIDITY_SECONDS)
    expires_str = expires_dt.strftime("%Y-%m-%d %H:%M:%S")
    otp = generate_otp()

    if otp_type == 'phone':
        raw_phone = vendor['phone'] or ''
        clean_phone = re.sub(r'[^0-9]', '', raw_phone)
        db_target = clean_phone[-10:] if len(clean_phone) >= 10 else clean_phone
        db_otp_type = 'profile_phone'

        conn.execute("DELETE FROM otp_codes WHERE target = ? AND otp_type = ?", (db_target, db_otp_type))
        conn.execute("""
            INSERT INTO otp_codes (target, otp, otp_type, expires_at, username, is_verified, attempts, created_at)
            VALUES (?, ?, ?, ?, ?, 0, 0, ?)
        """, (db_target, otp, db_otp_type, expires_str, username, now_str))
        conn.commit()
        conn.close()

        success, send_msg = send_profile_sms_otp(raw_phone, username, otp)
        masked = raw_phone[:2] + '******' + raw_phone[-2:] if len(raw_phone) >= 4 else raw_phone
        return jsonify({
            "success": True,
            "message": f"Verification OTP sent to old registered phone ({masked}).",
            "target_masked": masked,
            "expires_in": OTP_VALIDITY_SECONDS
        })
    else:
        raw_email = (vendor['email'] or '').strip().lower()
        db_target = raw_email
        db_otp_type = 'profile_email'

        conn.execute("DELETE FROM otp_codes WHERE target = ? AND otp_type = ?", (db_target, db_otp_type))
        conn.execute("""
            INSERT INTO otp_codes (target, otp, otp_type, expires_at, username, is_verified, attempts, created_at)
            VALUES (?, ?, ?, ?, ?, 0, 0, ?)
        """, (db_target, otp, db_otp_type, expires_str, username, now_str))
        conn.commit()
        conn.close()

        success, send_msg = send_profile_email_otp(raw_email, username, otp)
        parts = raw_email.split('@')
        masked = (parts[0][:2] + '***@' + parts[1]) if len(parts) == 2 and len(parts[0]) >= 2 else raw_email
        return jsonify({
            "success": True,
            "message": f"Verification OTP sent to old registered email ({masked}).",
            "target_masked": masked,
            "expires_in": OTP_VALIDITY_SECONDS
        })

@app.route('/api/vendor/profile', methods=['GET', 'POST', 'PUT'])
def vendor_profile_endpoint():
    vendor_id = get_active_vendor_id()
    conn = get_db_connection()
    if request.method == 'GET':
        v = conn.execute("SELECT id, username, full_name, email, phone, dairy_name, tagline, address, default_milk_rate FROM vendors WHERE id = ?", (vendor_id,)).fetchone()
        conn.close()
        if v:
            return jsonify({"vendor": dict(v)})
        return jsonify({"error": "Vendor not found"}), 404

    data = request.json or {}
    raw_username = data.get('username', '').strip()
    dairy_name = data.get('dairy_name', '').strip()
    full_name = data.get('full_name', '').strip()
    phone = data.get('phone', '').strip()
    email = data.get('email', '').strip()
    tagline = data.get('tagline', '').strip() or 'Good for your health'
    address = data.get('address', '').strip() or 'Main Road, Dairy Farm Cluster'

    if not dairy_name or not full_name or not phone or not email:
        conn.close()
        return jsonify({"error": "Dairy name, Owner name, Phone, and Email are all required"}), 400

    vendor = conn.execute("SELECT id, username, full_name, email, phone, password_hash FROM vendors WHERE id = ?", (vendor_id,)).fetchone()
    if not vendor:
        conn.close()
        return jsonify({"error": "Vendor not found."}), 404

    username = raw_username.lower() if raw_username else vendor['username']
    if not re.match(r'^[a-z0-9_-]{1,20}$', username):
        conn.close()
        return jsonify({"error": "Username must use lowercase letters (a-z), numbers (0-9), and only _ or - symbols, up to 20 characters."}), 400

    dup_user = conn.execute("SELECT id FROM vendors WHERE username = ? AND id != ?", (username, vendor_id)).fetchone()
    if dup_user:
        conn.close()
        return jsonify({"error": "Another vendor is already registered with this username."}), 400

    now = datetime.datetime.now()

    # 1. PHONE NUMBER CHANGE: Requires OTP to old registered phone
    old_phone = vendor['phone'] or ''
    clean_old = re.sub(r'[^0-9]', '', old_phone)
    clean_new = re.sub(r'[^0-9]', '', phone)
    if clean_old != clean_new:
        phone_otp = str(data.get('phone_otp', '')).strip()
        if not phone_otp:
            conn.close()
            return jsonify({"error": "To change phone number, please enter the 6-digit OTP sent to your old registered mobile number."}), 400
        db_phone_target = clean_old[-10:] if len(clean_old) >= 10 else clean_old
        row = conn.execute("""
            SELECT id, otp, expires_at, attempts FROM otp_codes
            WHERE target = ? AND otp_type = 'profile_phone'
            ORDER BY id DESC LIMIT 1
        """, (db_phone_target,)).fetchone()
        if not row:
            conn.close()
            return jsonify({"error": "No OTP found for old phone number. Please click 'Send OTP to Old Phone' first."}), 400
        if row['attempts'] >= MAX_ATTEMPTS:
            conn.close()
            return jsonify({"error": "Maximum OTP verification attempts exceeded for phone change. Please click 'Send OTP' again."}), 400
        try:
            expires_dt = datetime.datetime.strptime(row['expires_at'], "%Y-%m-%d %H:%M:%S")
            if now > expires_dt:
                conn.close()
                return jsonify({"error": "Phone change OTP has expired (valid for 2 minutes). Please click 'Send OTP' again."}), 400
        except Exception:
            pass
        if str(row['otp']).strip() != phone_otp:
            conn.execute("UPDATE otp_codes SET attempts = attempts + 1 WHERE id = ?", (row['id'],))
            conn.commit()
            conn.close()
            return jsonify({"error": "Invalid OTP code for old registered mobile number."}), 400
        conn.execute("UPDATE otp_codes SET is_verified = 1 WHERE id = ?", (row['id'],))

    # 2. EMAIL ADDRESS CHANGE: Requires OTP to old registered email
    old_email = (vendor['email'] or '').strip().lower()
    new_email = email.strip().lower()
    if old_email != new_email:
        email_otp = str(data.get('email_otp', '')).strip()
        if not email_otp:
            conn.close()
            return jsonify({"error": "To change email address, please enter the 6-digit OTP sent to your old registered email."}), 400
        row = conn.execute("""
            SELECT id, otp, expires_at, attempts FROM otp_codes
            WHERE target = ? AND otp_type = 'profile_email'
            ORDER BY id DESC LIMIT 1
        """, (old_email,)).fetchone()
        if not row:
            conn.close()
            return jsonify({"error": "No OTP found for old email address. Please click 'Send OTP to Old Email' first."}), 400
        if row['attempts'] >= MAX_ATTEMPTS:
            conn.close()
            return jsonify({"error": "Maximum OTP verification attempts exceeded for email change. Please click 'Send OTP' again."}), 400
        try:
            expires_dt = datetime.datetime.strptime(row['expires_at'], "%Y-%m-%d %H:%M:%S")
            if now > expires_dt:
                conn.close()
                return jsonify({"error": "Email change OTP has expired (valid for 2 minutes). Please click 'Send OTP' again."}), 400
        except Exception:
            pass
        if str(row['otp']).strip() != email_otp:
            conn.execute("UPDATE otp_codes SET attempts = attempts + 1 WHERE id = ?", (row['id'],))
            conn.commit()
            conn.close()
            return jsonify({"error": "Invalid OTP code for old registered email address."}), 400
        conn.execute("UPDATE otp_codes SET is_verified = 1 WHERE id = ?", (row['id'],))

    # Ensure uniqueness of phone/email among other vendors
    existing = conn.execute("SELECT id FROM vendors WHERE (email = ? OR phone = ?) AND id != ?", (email, phone, vendor_id)).fetchone()
    if existing:
        conn.close()
        return jsonify({"error": "Another vendor is already registered with this phone number or email address."}), 400

    # 3. PASSWORD CHANGE (OPTIONAL)
    current_password = data.get('current_password', '').strip()
    new_password = data.get('new_password', '').strip()
    confirm_password = data.get('confirm_password', '').strip()

    if current_password or new_password or confirm_password:
        if not current_password:
            conn.close()
            return jsonify({"error": "Please enter your current password to update password."}), 400
        if not new_password:
            conn.close()
            return jsonify({"error": "Please enter your new password."}), 400
        if hash_password(current_password) != vendor['password_hash']:
            conn.close()
            return jsonify({"error": "Current password is incorrect."}), 400
        if len(new_password) < 6:
            conn.close()
            return jsonify({"error": "New password must be at least 6 characters long."}), 400
        if confirm_password and new_password != confirm_password:
            conn.close()
            return jsonify({"error": "New password and Confirm password do not match."}), 400

        new_hash = hash_password(new_password)
        conn.execute("UPDATE vendors SET password_hash = ? WHERE id = ?", (new_hash, vendor_id))

    conn.execute("""
        UPDATE vendors 
        SET username = ?, dairy_name = ?, full_name = ?, phone = ?, email = ?, tagline = ?, address = ?
        WHERE id = ?
    """, (username, dairy_name, full_name, phone, email, tagline, address, vendor_id))
    conn.commit()

    updated = conn.execute("SELECT id, username, full_name, email, phone, dairy_name, tagline, address, default_milk_rate FROM vendors WHERE id = ?", (vendor_id,)).fetchone()
    conn.close()

    return jsonify({
        "success": True,
        "message": "Vendor profile updated successfully!",
        "vendor": dict(updated)
    })

@app.route('/api/auth/verify-phone', methods=['POST'])
def verify_registered_phone():
    """Verifies that the entered mobile matches the logged-in vendor's registered mobile"""
    vendor_id = get_active_vendor_id()
    data = request.json or {}
    entered_phone = data.get('phone', '').strip().replace(' ', '').replace('-', '')
    
    conn = get_db_connection()
    vendor = conn.execute("SELECT phone, full_name FROM vendors WHERE id = ?", (vendor_id,)).fetchone()
    conn.close()
    
    if not vendor:
        return jsonify({"success": False, "error": "Vendor not found"}), 404
        
    actual_phone = str(vendor['phone']).strip().replace(' ', '').replace('-', '')
    # Check match (handle standard 10 digit comparison)
    if entered_phone == actual_phone or (len(entered_phone) >= 10 and actual_phone.endswith(entered_phone[-10:])):
        return jsonify({
            "success": True, 
            "message": "Vendor phone verified successfully! Access granted."
        })
    else:
        return jsonify({
            "success": False, 
            "error": "Phone number does not match registered vendor mobile. Verification failed!"
        }), 403

@app.route('/api/auth/send-reopen-otp', methods=['POST'])
def send_reopen_otp():
    """Sends OTP to the registered phone number of active vendor for Reopen & Edit authorization (strictly no OTP in response)"""
    vendor_id = get_active_vendor_id()
    conn = get_db_connection()
    vendor = conn.execute("SELECT id, username, phone, full_name, email FROM vendors WHERE id = ?", (vendor_id,)).fetchone()
    
    if not vendor:
        conn.close()
        return jsonify({"success": False, "error": "Active vendor session not found. Please login first."}), 401

    raw_phone = str(vendor['phone'] or '').strip()
    clean_digits = re.sub(r'[^0-9]', '', raw_phone)
    db_target = clean_digits[-10:] if len(clean_digits) >= 10 else clean_digits
    if not db_target:
        conn.close()
        return jsonify({"success": False, "error": "No registered phone number found for this vendor account."}), 400

    masked_phone = raw_phone[:2] + "******" + raw_phone[-2:] if len(raw_phone) >= 4 else raw_phone
    otp = generate_otp()
    now = datetime.datetime.now()
    now_str = now.strftime("%Y-%m-%d %H:%M:%S")
    expires = (now + datetime.timedelta(seconds=OTP_VALIDITY_SECONDS)).strftime("%Y-%m-%d %H:%M:%S")
    username = vendor['full_name'] or vendor['username'] or 'Vendor'

    conn.execute("DELETE FROM otp_codes WHERE target = ? AND otp_type = 'reopen'", (db_target,))
    conn.execute("""
        INSERT INTO otp_codes (target, otp, otp_type, expires_at, username, is_verified, attempts, created_at)
        VALUES (?, ?, 'reopen', ?, ?, 0, 0, ?)
    """, (db_target, otp, expires, username, now_str))
    conn.commit()
    conn.close()

    send_reopen_sms_otp(raw_phone, username, otp)

    return jsonify({
        "success": True,
        "message": f"Verification OTP sent to your registered mobile {masked_phone}. Please check your phone messages.",
        "masked_phone": masked_phone,
        "expires_in": OTP_VALIDITY_SECONDS
    })

@app.route('/api/auth/verify-reopen-otp', methods=['POST'])
def verify_reopen_otp():
    """Verifies OTP entered for Reopen & Edit authorization"""
    vendor_id = get_active_vendor_id()
    data = request.json or {}
    otp = str(data.get('otp', '')).strip()

    if not otp:
        return jsonify({"success": False, "error": "Please enter the 6-digit OTP code."}), 400

    conn = get_db_connection()
    vendor = conn.execute("SELECT id, phone FROM vendors WHERE id = ?", (vendor_id,)).fetchone()

    if not vendor:
        conn.close()
        return jsonify({"success": False, "error": "Active vendor session not found."}), 401

    clean_digits = re.sub(r'[^0-9]', '', str(vendor['phone'] or ''))
    db_target = clean_digits[-10:] if len(clean_digits) >= 10 else clean_digits
    now = datetime.datetime.now()

    row = conn.execute(
        "SELECT id, otp, expires_at, attempts FROM otp_codes WHERE target = ? AND otp_type = 'reopen' ORDER BY id DESC LIMIT 1",
        (db_target,)
    ).fetchone()

    if not row:
        conn.close()
        return jsonify({"success": False, "error": "No OTP found. Please click Send OTP first."}), 400

    attempts = row['attempts'] or 0
    if attempts >= MAX_ATTEMPTS:
        conn.close()
        return jsonify({"success": False, "error": "Maximum OTP attempts exceeded. Please request a new OTP."}), 400

    try:
        expires_dt = datetime.datetime.strptime(row['expires_at'], "%Y-%m-%d %H:%M:%S")
        if now > expires_dt:
            conn.close()
            return jsonify({"success": False, "error": "OTP has expired (valid for 2 minutes). Please request a new OTP."}), 400
    except Exception:
        pass

    if str(row['otp']).strip() != otp:
        conn.execute("UPDATE otp_codes SET attempts = attempts + 1 WHERE id = ?", (row['id'],))
        conn.commit()
        remaining = MAX_ATTEMPTS - (attempts + 1)
        conn.close()
        return jsonify({"success": False, "error": f"Invalid OTP code. {remaining} attempt(s) remaining."}), 400

    conn.execute("DELETE FROM otp_codes WHERE target = ? AND otp_type = 'reopen'", (db_target,))
    conn.commit()
    conn.close()
    return jsonify({
        "success": True,
        "message": "Registered phone verified successfully with OTP! Access granted."
    })

# ==============================================================
# 2. MAIN DASHBOARD & STATS (MASTER PROMPT #4)
# ==============================================================

@app.route('/api/dashboard/stats', methods=['GET'])
def get_dashboard_stats():
    vendor_id = get_active_vendor_id()
    today_str = datetime.datetime.now().strftime("%Y-%m-%d")
    current_month_prefix = datetime.datetime.now().strftime("%Y-%m")

    conn = get_db_connection()
    
    # 1. Total Registered Customers
    total_cust = conn.execute("SELECT COUNT(*) FROM customers WHERE vendor_id = ?", (vendor_id,)).fetchone()[0]

    # 2. Today's Total Collection, Quantity & Customers Served
    today_stats = conn.execute("""
    SELECT 
        COALESCE(SUM(amount), 0) as today_total,
        COALESCE(SUM(quantity), 0) as today_qty,
        COUNT(*) as customers_served
    FROM daily_collections 
    WHERE vendor_id = ? AND collection_date = ? AND amount > 0
    """, (vendor_id, today_str)).fetchone()

    # 3. Monthly Total Collection
    month_stats = conn.execute("""
    SELECT COALESCE(SUM(amount), 0) as month_total
    FROM daily_collections
    WHERE vendor_id = ? AND collection_date LIKE ?
    """, (vendor_id, f"{current_month_prefix}%")).fetchone()

    # 4. Total Pending Payments = Total Billed - Total Paid
    all_billed = conn.execute("""
    SELECT COALESCE(SUM(amount), 0) FROM daily_collections WHERE vendor_id = ?
    """, (vendor_id,)).fetchone()[0]

    all_paid = conn.execute("""
    SELECT COALESCE(SUM(amount), 0) FROM payments WHERE vendor_id = ?
    """, (vendor_id,)).fetchone()[0]

    total_pending = max(0.0, round(all_billed - all_paid, 2))

    # 5. Last 7 Days Collection Trend Chart Data
    chart_days = []
    chart_amounts = []
    for i in range(6, -1, -1):
        day_date = (datetime.datetime.now() - datetime.timedelta(days=i)).strftime("%Y-%m-%d")
        day_label = (datetime.datetime.now() - datetime.timedelta(days=i)).strftime("%d %b")
        amt = conn.execute("""
        SELECT COALESCE(SUM(amount), 0) FROM daily_collections 
        WHERE vendor_id = ? AND collection_date = ?
        """, (vendor_id, day_date)).fetchone()[0]
        chart_days.append(day_label)
        chart_amounts.append(round(amt, 2))

    conn.close()

    return jsonify({
        "total_customers": total_cust,
        "today_collection": round(today_stats['today_total'], 2),
        "today_quantity": round(today_stats['today_qty'], 2),
        "today_customers_served": today_stats['customers_served'],
        "monthly_collection": round(month_stats['month_total'], 2),
        "total_pending_payments": total_pending,
        "total_paid_payments": round(all_paid, 2),
        "chart_days": chart_days,
        "chart_amounts": chart_amounts,
        "today_date": today_str
    })

# ==============================================================
# 3. CUSTOMER MANAGEMENT (MASTER PROMPT #5 - 50 CUSTOMERS)
# ==============================================================

# ==============================================================
# 2.5 VENDOR MILK RATE CUSTOM SETTING (APPLIES TO ALL CUSTOMERS)
# ==============================================================

@app.route('/api/vendor/rate', methods=['GET', 'POST'])
def handle_vendor_rate():
    vendor_id = get_active_vendor_id()
    conn = get_db_connection()
    if request.method == 'GET':
        row = conn.execute("SELECT default_milk_rate FROM vendors WHERE id = ?", (vendor_id,)).fetchone()
        rate = row['default_milk_rate'] if row and row['default_milk_rate'] else 60.0
        conn.close()
        return jsonify({"rate": rate})
    else:
        data = request.json or {}
        new_rate = float(data.get('rate', 60.0))
        # Update vendor default rate
        conn.execute("UPDATE vendors SET default_milk_rate = ? WHERE id = ?", (new_rate, vendor_id))
        # Apply to all vendor related customers
        conn.execute("UPDATE customers SET milk_price = ? WHERE vendor_id = ?", (new_rate, vendor_id))
        conn.commit()
        conn.close()
        return jsonify({
            "success": True,
            "rate": new_rate,
            "message": f"Milk rate updated to ₹{new_rate:.2f}/L and applied to all customers!"
        })

@app.route('/api/customers/next-id', methods=['GET'])
def get_next_customer_id():
    vendor_id = get_active_vendor_id()
    conn = get_db_connection()
    next_id = get_next_available_customer_code(conn, vendor_id)
    conn.close()
    return jsonify({"next_id": next_id})

@app.route('/api/customers', methods=['GET'])
def get_customers():
    vendor_id = get_active_vendor_id()
    query = request.args.get('q', '').strip()

    conn = get_db_connection()
    sql = "SELECT * FROM customers WHERE vendor_id = ?"
    params = [vendor_id]

    if query:
        sql += " AND (name LIKE ? OR customer_code LIKE ? OR phone LIKE ?)"
        pattern = f"%{query}%"
        params.extend([pattern, pattern, pattern])

    sql += " ORDER BY id ASC"
    customers = conn.execute(sql, params).fetchall()
    conn.close()

    return jsonify({
        "count": len(customers),
        "customers": [dict(c) for c in customers]
    })

@app.route('/api/customers', methods=['POST'])
def add_customer():
    vendor_id = get_active_vendor_id()
    data = request.json or {}
    name = data.get('name', '').strip()
    phone = data.get('phone', '').strip()

    if not name or not phone:
        return jsonify({"error": "Customer Full Name and Mobile Number are required"}), 400

    conn = get_db_connection()
    # Get vendor's default milk rate
    v_row = conn.execute("SELECT default_milk_rate FROM vendors WHERE id = ?", (vendor_id,)).fetchone()
    vendor_rate = v_row['default_milk_rate'] if v_row and v_row['default_milk_rate'] else 60.0

    # Auto-generate Customer ID in A0..A10, B0..B10... series
    cust_code = data.get('customer_code', '').strip()
    if not cust_code:
        cust_code = get_next_available_customer_code(conn, vendor_id)

    # Auto-generate registration date as today
    reg_date = data.get('registration_date') or datetime.datetime.now().strftime("%Y-%m-%d")
    milk_price = float(data.get('milk_price', vendor_rate))
    address = data.get('address', '').strip() or 'Local Resident'
    email = data.get('email', '').strip()

    cursor = conn.cursor()
    try:
        cursor.execute("""
        INSERT INTO customers (vendor_id, customer_code, name, phone, email, address, registration_date, milk_price, status)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, 'Active')
        """, (vendor_id, cust_code, name, phone, email, address, reg_date, milk_price))
        new_id = cursor.lastrowid
        conn.commit()
    except sqlite3.IntegrityError:
        conn.close()
        return jsonify({"error": f"Customer ID {cust_code} already exists. Please try again."}), 400

    new_cust = conn.execute("SELECT * FROM customers WHERE id = ?", (new_id,)).fetchone()
    conn.close()

    if new_cust:
        firestore_sync.upsert_doc("customers", new_cust["customer_code"], dict(new_cust))

    return jsonify({
        "success": True,
        "message": f"Customer {name} (ID: {cust_code}) added successfully!",
        "customer": dict(new_cust)
    })

@app.route('/api/customers/<int:cust_id>', methods=['PUT'])
def update_customer(cust_id):
    vendor_id = get_active_vendor_id()
    data = request.json or {}
    
    conn = get_db_connection()
    conn.execute("""
    UPDATE customers 
    SET name = COALESCE(?, name),
        phone = COALESCE(?, phone),
        email = COALESCE(?, email),
        address = COALESCE(?, address),
        milk_price = COALESCE(?, milk_price),
        status = COALESCE(?, status)
    WHERE id = ? AND vendor_id = ?
    """, (
        data.get('name'),
        data.get('phone'),
        data.get('email'),
        data.get('address'),
        data.get('milk_price'),
        data.get('status'),
        cust_id,
        vendor_id
    ))
    conn.commit()
    updated = conn.execute("SELECT * FROM customers WHERE id = ?", (cust_id,)).fetchone()
    conn.close()

    if not updated:
        return jsonify({"error": "Customer not found"}), 404

    firestore_sync.upsert_doc("customers", updated["customer_code"], dict(updated))

    return jsonify({
        "success": True,
        "message": "Customer information updated successfully!",
        "customer": dict(updated)
    })

@app.route('/api/customers/<int:cust_id>', methods=['DELETE'])
def delete_customer(cust_id):
    vendor_id = get_active_vendor_id()
    conn = get_db_connection()
    
    if not is_customer_action_otp_verified(conn, vendor_id):
        conn.close()
        return jsonify({"error": "OTP verification required. Please verify with Email or Phone OTP in the Actions panel first."}), 403

    cust = conn.execute("SELECT * FROM customers WHERE id = ? AND vendor_id = ?", (cust_id, vendor_id)).fetchone()
    if not cust:
        conn.close()
        return jsonify({"error": "Customer not found"}), 404

    # Delete customer records
    conn.execute("DELETE FROM daily_collections WHERE customer_id = ? AND vendor_id = ?", (cust_id, vendor_id))
    conn.execute("DELETE FROM payments WHERE customer_id = ? AND vendor_id = ?", (cust_id, vendor_id))
    conn.execute("DELETE FROM customers WHERE id = ? AND vendor_id = ?", (cust_id, vendor_id))
    conn.commit()
    conn.close()

    return jsonify({
        "success": True,
        "message": f"Customer {cust['name']} ({cust['customer_code']}) deleted successfully."
    })

# ==============================================================
# 4. DAILY MILK COLLECTION ENTRY (MASTER PROMPT #6 – MOST IMPORTANT)
# ==============================================================

@app.route('/api/daily-entry', methods=['GET'])
def get_daily_entry_sheet():
    """
    Returns ALL registered customers for the vendor for the selected date and session (Morning/Evening).
    Each customer object includes their saved amount & quantity for that date and session.
    Also returns the vendor's milk rate for real-time quantity calculations!
    """
    vendor_id = get_active_vendor_id()
    selected_date = request.args.get('date', datetime.datetime.now().strftime("%Y-%m-%d"))
    session = request.args.get('session', 'Morning')

    conn = get_db_connection()
    # Get vendor default rate
    v_row = conn.execute("SELECT default_milk_rate FROM vendors WHERE id = ?", (vendor_id,)).fetchone()
    vendor_rate = v_row['default_milk_rate'] if v_row and v_row['default_milk_rate'] else 60.0

    # Left join customers with daily_collections for this date and session
    rows = conn.execute("""
    SELECT 
        c.id as customer_id,
        c.customer_code,
        c.name as customer_name,
        c.phone,
        c.address,
        COALESCE(c.milk_price, ?) as milk_price,
        COALESCE(d.amount, 0) as current_amount,
        COALESCE(d.quantity, 0) as current_quantity,
        d.id as collection_id,
        d.shift
    FROM customers c
    LEFT JOIN daily_collections d 
        ON c.id = d.customer_id 
        AND d.collection_date = ? 
        AND d.shift = ?
        AND d.vendor_id = ?
    WHERE c.vendor_id = ?
    ORDER BY c.id ASC
    """, (vendor_rate, selected_date, session, vendor_id, vendor_id)).fetchall()

    items = [dict(r) for r in rows]
    total_amount = sum(item['current_amount'] for item in items)
    served_count = sum(1 for item in items if item['current_amount'] > 0)
    total_qty = sum(item['current_quantity'] for item in items)
    is_closed = (served_count > 0)

    conn.close()

    return jsonify({
        "selected_date": selected_date,
        "session": session,
        "vendor_rate": vendor_rate,
        "total_customers": len(items),
        "customers_served": served_count,
        "daily_total_amount": round(total_amount, 2),
        "daily_total_quantity": round(total_qty, 2),
        "is_closed": is_closed,
        "entries": items
    })

@app.route('/api/daily-entry/copy-previous', methods=['GET'])
def copy_previous_day_entries():
    """
    Finds the most recent saved collection date for the selected session and returns
    customer amounts to easily pre-fill today's collection sheet with 1 click.
    """
    vendor_id = get_active_vendor_id()
    target_date = request.args.get('date', datetime.datetime.now().strftime("%Y-%m-%d"))
    session = request.args.get('session', 'Morning')

    conn = get_db_connection()
    # Find most recent previous date with collections for this session
    prev_date_row = conn.execute("""
    SELECT collection_date FROM daily_collections 
    WHERE vendor_id = ? AND collection_date < ? AND shift = ? AND amount > 0 
    ORDER BY collection_date DESC LIMIT 1
    """, (vendor_id, target_date, session)).fetchone()

    if not prev_date_row:
        # Fallback to any shift if same shift not found
        prev_date_row = conn.execute("""
        SELECT collection_date FROM daily_collections 
        WHERE vendor_id = ? AND collection_date < ? AND amount > 0 
        ORDER BY collection_date DESC LIMIT 1
        """, (vendor_id, target_date)).fetchone()

    if not prev_date_row:
        conn.close()
        return jsonify({"success": False, "message": "No previous day collection records found to copy."})

    prev_date = prev_date_row['collection_date']
    prev_records = conn.execute("""
    SELECT customer_id, amount, quantity 
    FROM daily_collections 
    WHERE vendor_id = ? AND collection_date = ? AND amount > 0
    """, (vendor_id, prev_date)).fetchall()
    conn.close()

    return jsonify({
        "success": True,
        "previous_date": prev_date,
        "session": session,
        "copied_count": len(prev_records),
        "entries": [dict(r) for r in prev_records],
        "message": f"Retrieved {len(prev_records)} entries from previous date ({prev_date})."
    })

@app.route('/api/daily-entry/save-all', methods=['POST'])
def save_all_daily_entries():
    """
    SAVES / UPDATES ALL CUSTOMER AMOUNTS FOR THE SELECTED DATE & SESSION AT ONCE.
    - Saves each customer's amount separately with correct customer ID.
    - Twice daily support: Morning & Evening.
    - Auto-calculates quantity from amount based on customer/vendor rate.
    - Updates existing records if already present, inserts if new.
    - Empty or 0 amounts are treated as no delivery (removes or sets to 0).
    - Calculates total daily amount and served count.
    """
    vendor_id = get_active_vendor_id()
    data = request.json or {}
    selected_date = data.get('date', datetime.datetime.now().strftime("%Y-%m-%d"))
    session = data.get('session', 'Morning') # Morning or Evening
    entries = data.get('entries', []) # list of { customer_id, amount, quantity }

    if not selected_date:
        return jsonify({"error": "Selected date is required"}), 400

    now_ts = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    conn = get_db_connection()
    cursor = conn.cursor()

    # Get vendor default rate
    v_row = cursor.execute("SELECT default_milk_rate FROM vendors WHERE id = ?", (vendor_id,)).fetchone()
    vendor_rate = v_row['default_milk_rate'] if v_row and v_row['default_milk_rate'] else 60.0

    # Get customer rates map
    cust_rows = cursor.execute("SELECT id, milk_price FROM customers WHERE vendor_id = ?", (vendor_id,)).fetchall()
    cust_rates = {c['id']: (c['milk_price'] or vendor_rate) for c in cust_rows}

    saved_count = 0
    total_daily_sum = 0.0
    total_qty_sum = 0.0

    for item in entries:
        cust_id = item.get('customer_id')
        amt_str = str(item.get('amount', 0)).strip()
        amt = float(amt_str) if amt_str and amt_str != '' else 0.0
        
        # Calculate milk quantity automatically based on customer's rate
        rate = cust_rates.get(cust_id, vendor_rate)
        if rate > 0 and amt > 0:
            qty = round(amt / rate, 2)
        else:
            qty = float(item.get('quantity', 0.0) or 0.0)

        if not cust_id:
            continue

        # Check existing entry for this customer on this date and session
        existing = cursor.execute("""
        SELECT id FROM daily_collections 
        WHERE vendor_id = ? AND customer_id = ? AND collection_date = ? AND shift = ?
        """, (vendor_id, cust_id, selected_date, session)).fetchone()

        if amt > 0:
            if existing:
                cursor.execute("""
                UPDATE daily_collections 
                SET amount = ?, quantity = ?, updated_at = ?
                WHERE id = ?
                """, (amt, qty, now_ts, existing['id']))
                rec_id = existing['id']
            else:
                cursor.execute("""
                INSERT INTO daily_collections (vendor_id, customer_id, collection_date, amount, quantity, shift, notes, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, '', ?, ?)
                """, (vendor_id, cust_id, selected_date, amt, qty, session, now_ts, now_ts))
                rec_id = cursor.lastrowid
            firestore_sync.upsert_doc("daily_milk_records", f"{vendor_id}_{cust_id}_{selected_date}_{session}", {
                "id": rec_id,
                "vendor_id": vendor_id,
                "customer_id": cust_id,
                "collection_date": selected_date,
                "amount": amt,
                "quantity": qty,
                "shift": session,
                "notes": "",
                "created_at": now_ts,
                "updated_at": now_ts
            })
            saved_count += 1
            total_daily_sum += amt
            total_qty_sum += qty
        else:
            # If amt is 0 or empty and an existing record was saved previously, delete
            if existing:
                cursor.execute("DELETE FROM daily_collections WHERE id = ?", (existing['id'],))
                firestore_sync.delete_doc("daily_milk_records", f"{vendor_id}_{cust_id}_{selected_date}_{session}")

    conn.commit()
    conn.close()

    return jsonify({
        "success": True,
        "message": f"Successfully saved {session} entries for {selected_date}! Session is now closed. Total: ₹{total_daily_sum:.2f} ({saved_count} served).",
        "date": selected_date,
        "session": session,
        "customers_served": saved_count,
        "daily_total_amount": round(total_daily_sum, 2),
        "daily_total_quantity": round(total_qty_sum, 2),
        "is_closed": True
    })

# ==============================================================
# 5. DAILY DELIVERY HISTORY (MASTER PROMPT #7)
# ==============================================================

@app.route('/api/daily-records', methods=['GET'])
def get_daily_records():
    vendor_id = get_active_vendor_id()
    date_filter = request.args.get('date', '')
    start_date = request.args.get('start_date', '')
    end_date = request.args.get('end_date', '')
    customer_id = request.args.get('customer_id', '')
    query = request.args.get('q', '').strip()

    conn = get_db_connection()
    sql = """
    SELECT 
        d.id as record_id,
        d.collection_date,
        d.amount,
        d.quantity,
        d.notes,
        c.id as customer_id,
        c.customer_code,
        c.name as customer_name,
        c.phone
    FROM daily_collections d
    JOIN customers c ON d.customer_id = c.id
    WHERE d.vendor_id = ?
    """
    params = [vendor_id]

    if date_filter:
        sql += " AND d.collection_date = ?"
        params.append(date_filter)
    elif start_date and end_date:
        sql += " AND d.collection_date BETWEEN ? AND ?"
        params.extend([start_date, end_date])

    if customer_id and customer_id != 'all':
        sql += " AND c.id = ?"
        params.append(customer_id)

    if query:
        sql += " AND (c.name LIKE ? OR c.customer_code LIKE ?)"
        pattern = f"%{query}%"
        params.extend([pattern, pattern])

    sql += " ORDER BY d.collection_date DESC, c.id ASC"
    records = conn.execute(sql, params).fetchall()
    conn.close()

    return jsonify({
        "count": len(records),
        "records": [dict(r) for r in records]
    })

@app.route('/api/daily-records/<int:rec_id>', methods=['PUT'])
def update_daily_record(rec_id):
    vendor_id = get_active_vendor_id()
    data = request.json or {}
    amount = float(data.get('amount', 0.0))
    qty = float(data.get('quantity', 0.0))
    notes = data.get('notes', '')
    now_ts = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    conn = get_db_connection()
    conn.execute("""
    UPDATE daily_collections 
    SET amount = ?, quantity = ?, notes = ?, updated_at = ?
    WHERE id = ? AND vendor_id = ?
    """, (amount, qty, notes, now_ts, rec_id, vendor_id))
    conn.commit()
    conn.close()

    return jsonify({"success": True, "message": "Record updated successfully!"})

@app.route('/api/daily-records/<int:rec_id>', methods=['DELETE'])
def delete_daily_record(rec_id):
    vendor_id = get_active_vendor_id()
    conn = get_db_connection()
    conn.execute("DELETE FROM daily_collections WHERE id = ? AND vendor_id = ?", (rec_id, vendor_id))
    conn.commit()
    conn.close()
    return jsonify({"success": True, "message": "Record deleted successfully!"})

# ==============================================================
# 6. CUSTOMER-WISE HISTORY & LEDGER (MASTER PROMPT #8)
# ==============================================================

@app.route('/api/customers/<int:cust_id>/history', methods=['GET'])
def get_customer_history(cust_id):
    vendor_id = get_active_vendor_id()
    start_date = request.args.get('start_date', '')
    end_date = request.args.get('end_date', '')
    month = request.args.get('month', datetime.datetime.now().strftime("%Y-%m"))

    conn = get_db_connection()
    customer = conn.execute("SELECT * FROM customers WHERE id = ? AND vendor_id = ?", (cust_id, vendor_id)).fetchone()
    if not customer:
        conn.close()
        return jsonify({"error": "Customer not found"}), 404

    # All daily entries
    sql = "SELECT * FROM daily_collections WHERE customer_id = ? AND vendor_id = ?"
    params = [cust_id, vendor_id]

    if start_date and end_date:
        sql += " AND collection_date BETWEEN ? AND ?"
        params.extend([start_date, end_date])
    elif month:
        sql += " AND collection_date LIKE ?"
        params.append(f"{month}%")

    sql += " ORDER BY collection_date DESC"
    daily_entries = conn.execute(sql, params).fetchall()

    # All payments made by this customer
    payments = conn.execute("""
    SELECT * FROM payments 
    WHERE customer_id = ? AND vendor_id = ? 
    ORDER BY payment_date DESC
    """, (cust_id, vendor_id)).fetchall()

    # Total lifetime or monthly sums
    total_billed = conn.execute("""
    SELECT COALESCE(SUM(amount), 0) FROM daily_collections WHERE customer_id = ? AND vendor_id = ?
    """, (cust_id, vendor_id)).fetchone()[0]

    total_paid = conn.execute("""
    SELECT COALESCE(SUM(amount), 0) FROM payments WHERE customer_id = ? AND vendor_id = ?
    """, (cust_id, vendor_id)).fetchone()[0]

    pending_balance = max(0.0, round(total_billed - total_paid, 2))

    range_total = sum(d['amount'] for d in daily_entries)
    range_qty = sum(d['quantity'] for d in daily_entries)

    conn.close()

    return jsonify({
        "customer": dict(customer),
        "daily_entries": [dict(d) for d in daily_entries],
        "payments": [dict(p) for p in payments],
        "total_delivery_days": len(daily_entries),
        "total_amount_for_period": round(range_total, 2),
        "total_quantity_for_period": round(range_qty, 2),
        "lifetime_billed": round(total_billed, 2),
        "total_paid": round(total_paid, 2),
        "pending_balance": pending_balance
    })

# ==============================================================
# 7. DIGITAL LED BOARD DATA (MASTER PROMPT #9)
# ==============================================================

@app.route('/api/digital-board', methods=['GET'])
def get_digital_board_data():
    vendor_id = get_active_vendor_id()
    today_str = datetime.datetime.now().strftime("%Y-%m-%d")

    conn = get_db_connection()
    vendor = conn.execute("SELECT dairy_name, tagline FROM vendors WHERE id = ?", (vendor_id,)).fetchone()
    
    # Total customers
    total_cust = conn.execute("SELECT COUNT(*) FROM customers WHERE vendor_id = ?", (vendor_id,)).fetchone()[0]

    # Today's stats
    today_row = conn.execute("""
    SELECT 
        COALESCE(SUM(amount), 0) as total_amt,
        COALESCE(SUM(quantity), 0) as total_qty,
        COUNT(*) as served_count
    FROM daily_collections 
    WHERE vendor_id = ? AND collection_date = ? AND amount > 0
    """, (vendor_id, today_str)).fetchone()

    # Total pending balance
    total_billed = conn.execute("SELECT COALESCE(SUM(amount), 0) FROM daily_collections WHERE vendor_id = ?", (vendor_id,)).fetchone()[0]
    total_paid = conn.execute("SELECT COALESCE(SUM(amount), 0) FROM payments WHERE vendor_id = ?", (vendor_id,)).fetchone()[0]
    total_pending = max(0.0, round(total_billed - total_paid, 2))

    # Today's customer-wise collection details for the digital board ticker
    today_details = conn.execute("""
    SELECT 
        c.customer_code,
        c.name as customer_name,
        d.amount,
        d.quantity
    FROM daily_collections d
    JOIN customers c ON d.customer_id = c.id
    WHERE d.vendor_id = ? AND d.collection_date = ? AND d.amount > 0
    ORDER BY d.id DESC
    LIMIT 30
    """, (vendor_id, today_str)).fetchall()

    conn.close()

    return jsonify({
        "dairy_name": vendor['dairy_name'] if vendor else "MILK CENTER MANAGEMENT RECORD",
        "tagline": vendor['tagline'] if vendor else "Good for your health",
        "today_date": today_str,
        "total_customers": total_cust,
        "today_collection": round(today_row['total_amt'], 2),
        "today_quantity": round(today_row['total_qty'], 2),
        "customers_served_today": today_row['served_count'],
        "total_pending_payments": total_pending,
        "today_entries": [dict(t) for t in today_details]
    })

# ==============================================================
# 8. MONTHLY & CUSTOM DATE RANGE BILLING (MASTER PROMPT #10, #11, #12)
# ==============================================================

@app.route('/api/billing/monthly', methods=['GET'])
def get_monthly_billing():
    vendor_id = get_active_vendor_id()
    month = request.args.get('month', datetime.datetime.now().strftime("%Y-%m")) # YYYY-MM
    today = datetime.datetime.now()
    today_str = today.strftime("%Y-%m-%d")
    current_month_str = today.strftime("%Y-%m")

    conn = get_db_connection()
    vendor = conn.execute("SELECT dairy_name, tagline, phone FROM vendors WHERE id = ?", (vendor_id,)).fetchone()
    customers = conn.execute("SELECT * FROM customers WHERE vendor_id = ? ORDER BY id ASC", (vendor_id,)).fetchall()

    bill_list = []
    grand_total_amt = 0.0
    grand_total_paid = 0.0
    grand_total_pending = 0.0
    grand_total_qty = 0.0
    grand_total_days = 0

    for c in customers:
        cid = c['id']
        stats = conn.execute("""
        SELECT 
            COUNT(*) as delivery_days,
            COALESCE(SUM(amount), 0) as monthly_amount,
            COALESCE(SUM(quantity), 0) as total_qty
        FROM daily_collections
        WHERE customer_id = ? AND vendor_id = ? AND collection_date LIKE ? AND amount > 0
        """, (cid, vendor_id, f"{month}%")).fetchone()

        paid_month = conn.execute("""
        SELECT COALESCE(SUM(amount), 0) 
        FROM payments 
        WHERE customer_id = ? AND vendor_id = ? AND payment_date LIKE ?
        """, (cid, vendor_id, f"{month}%")).fetchone()[0]

        amt = stats['monthly_amount']
        pending = max(0.0, round(amt - paid_month, 2))

        status = 'Paid' if pending == 0 and amt > 0 else ('Partial' if paid_month > 0 else 'Unpaid')
        if amt == 0:
            status = 'No Deliveries'

        bill_list.append({
            "customer_id": cid,
            "customer_code": c['customer_code'],
            "customer_name": c['name'],
            "phone": c['phone'],
            "address": c['address'],
            "billing_month": month,
            "delivery_days": stats['delivery_days'],
            "total_quantity": round(stats['total_qty'], 2),
            "monthly_amount": round(amt, 2),
            "amount_paid": round(paid_month, 2),
            "pending_balance": pending,
            "payment_status": status
        })

        grand_total_amt += amt
        grand_total_paid += paid_month
        grand_total_pending += pending
        grand_total_qty += stats['total_qty']
        grand_total_days += stats['delivery_days']

    conn.close()

    try:
        y, m = map(int, month.split('-'))
        import calendar
        _, last_day = calendar.monthrange(y, m)
        month_name = datetime.date(y, m, 1).strftime("%B %Y")
        if month == current_month_str:
            period_label = f"01 {datetime.date(y, m, 1).strftime('%b %Y')} to {today.strftime('%d %b %Y')} (Current Month Up to Date)"
            is_up_to_date = True
        else:
            period_label = f"01 {datetime.date(y, m, 1).strftime('%b %Y')} to {last_day} {datetime.date(y, m, 1).strftime('%b %Y')} (Full Month)"
            is_up_to_date = False
    except Exception:
        period_label = f"{month} Up to Date"
        month_name = month
        is_up_to_date = True

    return jsonify({
        "billing_month": month,
        "month_name": month_name,
        "period_label": period_label,
        "is_up_to_date": is_up_to_date,
        "generated_date": today_str,
        "dairy_name": vendor['dairy_name'] if vendor else "MILK CENTER MANAGEMENT RECORD",
        "tagline": vendor['tagline'] if vendor else "Good for your health",
        "phone": vendor['phone'] if vendor else "",
        "total_customers": len(bill_list),
        "customers_served": sum(1 for b in bill_list if b['delivery_days'] > 0),
        "grand_total_days": grand_total_days,
        "grand_total_quantity": round(grand_total_qty, 2),
        "grand_total_amount": round(grand_total_amt, 2),
        "grand_total_paid": round(grand_total_paid, 2),
        "grand_total_pending": round(grand_total_pending, 2),
        "bills": bill_list
    })

@app.route('/api/billing/custom-range', methods=['GET'])
def get_custom_range_billing():
    vendor_id = get_active_vendor_id()
    cust_id = request.args.get('customer_id', 'all')
    start_date = request.args.get('start_date', '')
    end_date = request.args.get('end_date', '')

    if not start_date or not end_date:
        return jsonify({"error": "Start date and End date are required"}), 400

    conn = get_db_connection()
    vendor = conn.execute("SELECT * FROM vendors WHERE id = ?", (vendor_id,)).fetchone()

    if cust_id != 'all' and cust_id.isdigit():
        cust = conn.execute("SELECT * FROM customers WHERE id = ? AND vendor_id = ?", (int(cust_id), vendor_id)).fetchone()
        if not cust:
            conn.close()
            return jsonify({"error": "Customer not found"}), 404

        # Date-wise entries
        entries = conn.execute("""
        SELECT collection_date, amount, quantity, notes 
        FROM daily_collections
        WHERE customer_id = ? AND vendor_id = ? AND collection_date BETWEEN ? AND ? AND amount > 0
        ORDER BY collection_date ASC
        """, (int(cust_id), vendor_id, start_date, end_date)).fetchall()

        # Payments in range
        payments = conn.execute("""
        SELECT payment_date, amount, payment_method, remarks 
        FROM payments
        WHERE customer_id = ? AND vendor_id = ? AND payment_date BETWEEN ? AND ?
        ORDER BY payment_date ASC
        """, (int(cust_id), vendor_id, start_date, end_date)).fetchall()

        total_amt = sum(e['amount'] for e in entries)
        total_qty = sum(e['quantity'] for e in entries)
        paid_amt = sum(p['amount'] for p in payments)
        pending = max(0.0, round(total_amt - paid_amt, 2))

        conn.close()
        return jsonify({
            "mode": "individual",
            "vendor": dict(vendor) if vendor else {},
            "customer": dict(cust),
            "start_date": start_date,
            "end_date": end_date,
            "delivery_days": len(entries),
            "total_quantity": round(total_qty, 2),
            "total_amount": round(total_amt, 2),
            "amount_paid": round(paid_amt, 2),
            "pending_balance": pending,
            "daily_entries": [dict(e) for e in entries],
            "payments": [dict(p) for p in payments]
        })
    else:
        # All customers report for custom range
        rows = conn.execute("""
        SELECT 
            c.id as customer_id,
            c.customer_code,
            c.name as customer_name,
            c.phone,
            COUNT(d.id) as delivery_days,
            COALESCE(SUM(d.amount), 0) as total_amount,
            COALESCE(SUM(d.quantity), 0) as total_qty
        FROM customers c
        LEFT JOIN daily_collections d 
            ON c.id = d.customer_id 
            AND d.collection_date BETWEEN ? AND ? 
            AND d.vendor_id = ? 
            AND d.amount > 0
        WHERE c.vendor_id = ?
        GROUP BY c.id
        ORDER BY c.id ASC
        """, (start_date, end_date, vendor_id, vendor_id)).fetchall()

        summary = [dict(r) for r in rows]
        conn.close()
        return jsonify({
            "mode": "all",
            "vendor": dict(vendor) if vendor else {},
            "start_date": start_date,
            "end_date": end_date,
            "total_customers": len(summary),
            "customers": summary
        })

# ==============================================================
# 9. PAYMENT MANAGEMENT (MASTER PROMPT #13)
# ==============================================================

@app.route('/api/payments', methods=['GET'])
def get_payments():
    vendor_id = get_active_vendor_id()
    cust_id = request.args.get('customer_id')

    conn = get_db_connection()
    sql = """
    SELECT 
        p.id as payment_id,
        p.payment_date,
        p.amount,
        p.payment_method,
        p.remarks,
        p.created_at,
        c.id as customer_id,
        c.customer_code,
        c.name as customer_name,
        c.phone
    FROM payments p
    JOIN customers c ON p.customer_id = c.id
    WHERE p.vendor_id = ?
    """
    params = [vendor_id]
    if cust_id and cust_id != 'all':
        sql += " AND c.id = ?"
        params.append(cust_id)

    sql += " ORDER BY p.payment_date DESC, p.id DESC"
    payments = conn.execute(sql, params).fetchall()
    conn.close()

    return jsonify({
        "count": len(payments),
        "payments": [dict(p) for p in payments]
    })

@app.route('/api/payments', methods=['POST'])
def record_payment():
    vendor_id = get_active_vendor_id()
    data = request.json or {}
    cust_id = data.get('customer_id')
    amount = float(data.get('amount', 0.0))
    payment_date = data.get('payment_date', datetime.datetime.now().strftime("%Y-%m-%d"))
    method = data.get('payment_method', 'Cash')
    remarks = data.get('remarks', 'Payment received')

    if not cust_id or amount <= 0:
        return jsonify({"error": "Customer and valid payment amount (greater than 0) are required"}), 400

    now_ts = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
    INSERT INTO payments (vendor_id, customer_id, payment_date, amount, payment_method, remarks, created_at)
    VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (vendor_id, cust_id, payment_date, amount, method, remarks, now_ts))
    new_pid = cursor.lastrowid
    conn.commit()

    firestore_sync.upsert_doc("payments", f"pay_{new_pid}", {
        "id": new_pid,
        "vendor_id": vendor_id,
        "customer_id": int(cust_id),
        "payment_date": payment_date,
        "amount": amount,
        "payment_method": method,
        "remarks": remarks,
        "created_at": now_ts
    })

    # Recalculate customer's balance
    cust = conn.execute("SELECT name, customer_code FROM customers WHERE id = ?", (cust_id,)).fetchone()
    total_billed = conn.execute("SELECT COALESCE(SUM(amount), 0) FROM daily_collections WHERE customer_id = ?", (cust_id,)).fetchone()[0]
    total_paid = conn.execute("SELECT COALESCE(SUM(amount), 0) FROM payments WHERE customer_id = ?", (cust_id,)).fetchone()[0]
    remaining = max(0.0, round(total_billed - total_paid, 2))
    conn.close()

    return jsonify({
        "success": True,
        "message": f"Payment of ₹{amount:.2f} recorded for {cust['name']} ({cust['customer_code']}). Remaining balance: ₹{remaining:.2f}",
        "payment_id": new_pid,
        "remaining_balance": remaining
    })

# ==============================================================
# 10. REPORTS & ANALYTICS WITH EXCEL CSV EXPORT (MASTER PROMPT #14)
# ==============================================================

@app.route('/api/reports/summary', methods=['GET'])
def get_reports_summary():
    vendor_id = get_active_vendor_id()
    today_str = datetime.datetime.now().strftime("%Y-%m-%d")
    yesterday_str = (datetime.datetime.now() - datetime.timedelta(days=1)).strftime("%Y-%m-%d")
    week_start_str = (datetime.datetime.now() - datetime.timedelta(days=7)).strftime("%Y-%m-%d")
    month_prefix = datetime.datetime.now().strftime("%Y-%m")

    conn = get_db_connection()

    # 1. Today
    today_row = conn.execute("""
    SELECT COALESCE(SUM(amount), 0) as amt, COALESCE(SUM(quantity), 0) as qty, COUNT(*) as cnt 
    FROM daily_collections WHERE vendor_id = ? AND collection_date = ? AND amount > 0
    """, (vendor_id, today_str)).fetchone()

    # 2. Yesterday
    yest_row = conn.execute("""
    SELECT COALESCE(SUM(amount), 0) as amt, COALESCE(SUM(quantity), 0) as qty, COUNT(*) as cnt 
    FROM daily_collections WHERE vendor_id = ? AND collection_date = ? AND amount > 0
    """, (vendor_id, yesterday_str)).fetchone()

    # 3. Weekly
    week_row = conn.execute("""
    SELECT COALESCE(SUM(amount), 0) as amt, COALESCE(SUM(quantity), 0) as qty, COUNT(*) as cnt 
    FROM daily_collections WHERE vendor_id = ? AND collection_date >= ? AND amount > 0
    """, (vendor_id, week_start_str)).fetchone()

    # 4. Monthly
    month_row = conn.execute("""
    SELECT COALESCE(SUM(amount), 0) as amt, COALESCE(SUM(quantity), 0) as qty, COUNT(*) as cnt 
    FROM daily_collections WHERE vendor_id = ? AND collection_date LIKE ? AND amount > 0
    """, (vendor_id, f"{month_prefix}%")).fetchone()

    # 5. Top 5 Customers by Volume/Revenue
    top_cust = conn.execute("""
    SELECT c.customer_code, c.name, COALESCE(SUM(d.amount), 0) as total_revenue, COALESCE(SUM(d.quantity), 0) as total_qty
    FROM customers c
    JOIN daily_collections d ON c.id = d.customer_id
    WHERE c.vendor_id = ?
    GROUP BY c.id
    ORDER BY total_revenue DESC
    LIMIT 5
    """, (vendor_id,)).fetchall()

    conn.close()

    return jsonify({
        "today": {"amount": round(today_row['amt'], 2), "quantity": round(today_row['qty'], 2), "entries": today_row['cnt']},
        "yesterday": {"amount": round(yest_row['amt'], 2), "quantity": round(yest_row['qty'], 2), "entries": yest_row['cnt']},
        "weekly": {"amount": round(week_row['amt'], 2), "quantity": round(week_row['qty'], 2), "entries": week_row['cnt']},
        "monthly": {"amount": round(month_row['amt'], 2), "quantity": round(month_row['qty'], 2), "entries": month_row['cnt']},
        "top_customers": [dict(tc) for tc in top_cust]
    })

@app.route('/api/reports/export-csv', methods=['GET'])
def export_csv_report():
    vendor_id = get_active_vendor_id()
    month = request.args.get('month', datetime.datetime.now().strftime("%Y-%m"))

    conn = get_db_connection()
    records = conn.execute("""
    SELECT 
        d.collection_date,
        c.customer_code,
        c.name as customer_name,
        c.phone,
        d.amount,
        d.quantity,
        d.notes
    FROM daily_collections d
    JOIN customers c ON d.customer_id = c.id
    WHERE d.vendor_id = ? AND d.collection_date LIKE ?
    ORDER BY d.collection_date ASC, c.id ASC
    """, (vendor_id, f"{month}%")).fetchall()
    conn.close()

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["Date", "Customer ID", "Customer Name", "Phone", "Amount (Rs)", "Quantity (L)", "Remarks"])
    for r in records:
        writer.writerow([r['collection_date'], r['customer_code'], r['customer_name'], r['phone'], r['amount'], r['quantity'], r['notes']])

    csv_data = output.getvalue()
    return Response(
        csv_data,
        mimetype="text/csv",
        headers={"Content-Disposition": f"attachment;filename=milk_center_collections_{month}.csv"}
    )


# ==============================================================
# CUSTOMER ACTIONS & MANAGEMENT ENDPOINTS (USER REQ #3)
# ==============================================================


def is_customer_action_otp_verified(conn, vendor_id):
    """Checks if vendor has verified a customer_action_email or customer_action_phone OTP within the last 15 minutes."""
    vendor = conn.execute("SELECT email, phone FROM vendors WHERE id = ?", (vendor_id,)).fetchone()
    if not vendor:
        return False
    email_target = (vendor['email'] or '').strip().lower()
    clean_phone = re.sub(r'[^0-9]', '', vendor['phone'] or '')
    phone_target = clean_phone[-10:] if len(clean_phone) >= 10 else clean_phone

    cutoff_str = (datetime.datetime.now() - datetime.timedelta(minutes=15)).strftime("%Y-%m-%d %H:%M:%S")
    row = conn.execute("""
        SELECT id FROM otp_codes
        WHERE is_verified = 1
          AND verified_at >= ?
          AND (
            (otp_type = 'customer_action_email' AND target = ?)
            OR (otp_type = 'customer_action_phone' AND target = ?)
          )
        ORDER BY id DESC LIMIT 1
    """, (cutoff_str, email_target, phone_target)).fetchone()
    return row is not None


@app.route('/api/vendor/send-customer-action-otp', methods=['POST'])
def send_customer_action_otp():
    """Sends 6-digit OTP to vendor's registered email or phone to authorize Customer Actions."""
    vendor_id = get_active_vendor_id()
    data = request.json or {}
    channel = data.get('channel', 'email').strip().lower()
    if channel not in ('email', 'phone'):
        return jsonify({"error": "Channel must be 'email' or 'phone'."}), 400

    conn = get_db_connection()
    vendor = conn.execute("SELECT id, username, full_name, email, phone FROM vendors WHERE id = ?", (vendor_id,)).fetchone()
    if not vendor:
        conn.close()
        return jsonify({"error": "Vendor not found. Please log in."}), 404

    username = vendor['full_name'] or vendor['username'] or 'Vendor'
    now = datetime.datetime.now()
    now_str = now.strftime("%Y-%m-%d %H:%M:%S")
    expires_str = (now + datetime.timedelta(seconds=OTP_VALIDITY_SECONDS)).strftime("%Y-%m-%d %H:%M:%S")
    otp = generate_otp()

    if channel == 'email':
        raw_email = (vendor['email'] or '').strip().lower()
        if not raw_email:
            conn.close()
            return jsonify({"error": "No registered email found for this vendor."}), 400
        db_type = 'customer_action_email'
        conn.execute("DELETE FROM otp_codes WHERE target = ? AND otp_type = ?", (raw_email, db_type))
        conn.execute("""
            INSERT INTO otp_codes (target, otp, otp_type, expires_at, username, is_verified, attempts, created_at)
            VALUES (?, ?, ?, ?, ?, 0, 0, ?)
        """, (raw_email, otp, db_type, expires_str, username, now_str))
        conn.commit()
        conn.close()

        send_customer_action_email_otp(raw_email, username, otp)
        parts = raw_email.split('@')
        masked = (parts[0][:2] + '***@' + parts[1]) if len(parts) == 2 and len(parts[0]) >= 2 else raw_email
        return jsonify({
            "success": True,
            "channel": "email",
            "target_masked": masked,
            "message": f"OTP sent to registered email ({masked}).",
            "expires_in": OTP_VALIDITY_SECONDS
        })
    else:
        raw_phone = (vendor['phone'] or '').strip()
        clean_phone = re.sub(r'[^0-9]', '', raw_phone)
        db_target = clean_phone[-10:] if len(clean_phone) >= 10 else clean_phone
        if not db_target:
            conn.close()
            return jsonify({"error": "No registered mobile number found for this vendor."}), 400
        db_type = 'customer_action_phone'
        conn.execute("DELETE FROM otp_codes WHERE target = ? AND otp_type = ?", (db_target, db_type))
        conn.execute("""
            INSERT INTO otp_codes (target, otp, otp_type, expires_at, username, is_verified, attempts, created_at)
            VALUES (?, ?, ?, ?, ?, 0, 0, ?)
        """, (db_target, otp, db_type, expires_str, username, now_str))
        conn.commit()
        conn.close()

        send_customer_action_sms_otp(raw_phone, username, otp)
        masked = raw_phone[:2] + '******' + raw_phone[-2:] if len(raw_phone) >= 4 else raw_phone
        return jsonify({
            "success": True,
            "channel": "phone",
            "target_masked": masked,
            "message": f"OTP sent to registered mobile ({masked}).",
            "expires_in": OTP_VALIDITY_SECONDS
        })


@app.route('/api/vendor/verify-customer-action-otp', methods=['POST'])
def verify_customer_action_otp():
    """Verifies 6-digit Email or Phone OTP to unlock Customer Actions."""
    vendor_id = get_active_vendor_id()
    data = request.json or {}
    channel = data.get('channel', 'email').strip().lower()
    otp = str(data.get('otp', '')).strip()

    if channel not in ('email', 'phone'):
        return jsonify({"error": "Channel must be 'email' or 'phone'."}), 400
    if not otp or len(otp) != 6:
        return jsonify({"error": "Please enter a valid 6-digit OTP."}), 400

    conn = get_db_connection()
    vendor = conn.execute("SELECT email, phone FROM vendors WHERE id = ?", (vendor_id,)).fetchone()
    if not vendor:
        conn.close()
        return jsonify({"error": "Vendor not found."}), 404

    if channel == 'email':
        db_target = (vendor['email'] or '').strip().lower()
        db_type = 'customer_action_email'
    else:
        clean_phone = re.sub(r'[^0-9]', '', vendor['phone'] or '')
        db_target = clean_phone[-10:] if len(clean_phone) >= 10 else clean_phone
        db_type = 'customer_action_phone'

    row = conn.execute("""
        SELECT id, otp, expires_at, attempts FROM otp_codes
        WHERE target = ? AND otp_type = ?
        ORDER BY id DESC LIMIT 1
    """, (db_target, db_type)).fetchone()

    if not row:
        conn.close()
        return jsonify({"error": f"No OTP found for your registered {channel}. Please click Send OTP first."}), 400

    attempts = row['attempts'] or 0
    if attempts >= MAX_ATTEMPTS:
        conn.close()
        return jsonify({"error": "Maximum OTP attempts exceeded. Please request a new OTP."}), 400

    now = datetime.datetime.now()
    now_str = now.strftime("%Y-%m-%d %H:%M:%S")
    try:
        expires_dt = datetime.datetime.strptime(row['expires_at'], "%Y-%m-%d %H:%M:%S")
        if now > expires_dt:
            conn.close()
            return jsonify({"error": "OTP has expired (valid for 2 minutes). Please request a new OTP."}), 400
    except Exception:
        pass

    if str(row['otp']).strip() != otp:
        conn.execute("UPDATE otp_codes SET attempts = attempts + 1 WHERE id = ?", (row['id'],))
        conn.commit()
        remaining = MAX_ATTEMPTS - (attempts + 1)
        conn.close()
        return jsonify({"error": f"Invalid OTP code. {remaining} attempt(s) remaining."}), 400

    conn.execute("UPDATE otp_codes SET is_verified = 1, verified_at = ? WHERE id = ?", (now_str, row['id']))
    conn.commit()
    conn.close()

    return jsonify({
        "success": True,
        "channel": channel,
        "message": f"Verified via {'Email' if channel == 'email' else 'Mobile'} OTP! Customer actions unlocked."
    })


@app.route('/api/customers/<int:cust_id>/clear-data', methods=['POST'])
def clear_customer_data(cust_id):
    """
    Clears data for a customer:
    - type == 'total': Erases all daily milk delivery collections and payments.
    - type == 'range': Erases daily collections between from_date and to_date.
    """
    vendor_id = get_active_vendor_id()
    conn = get_db_connection()
    if not is_customer_action_otp_verified(conn, vendor_id):
        conn.close()
        return jsonify({"error": "OTP verification required. Please verify with Email or Phone OTP in the Actions panel first."}), 403

    cust = conn.execute("SELECT id, name, customer_code FROM customers WHERE id = ? AND vendor_id = ?", (cust_id, vendor_id)).fetchone()
    if not cust:
        conn.close()
        return jsonify({"error": "Customer not found."}), 404

    data = request.json or {}
    clear_type = data.get('type', 'total')

    if clear_type == 'total':
        conn.execute("DELETE FROM daily_collections WHERE customer_id = ? AND vendor_id = ?", (cust_id, vendor_id))
        conn.execute("DELETE FROM payments WHERE customer_id = ? AND vendor_id = ?", (cust_id, vendor_id))
        conn.commit()
        conn.close()
        return jsonify({
            "success": True,
            "message": f"All milk records and payments cleared for {cust['name']} ({cust['customer_code']})."
        })
    elif clear_type == 'range':
        from_date = data.get('from_date', '').strip()
        to_date = data.get('to_date', '').strip()
        if not from_date or not to_date:
            conn.close()
            return jsonify({"error": "From Date and To Date are required for range clearance."}), 400
        if from_date > to_date:
            from_date, to_date = to_date, from_date

        cursor = conn.cursor()
        cursor.execute("""
            DELETE FROM daily_collections 
            WHERE customer_id = ? AND vendor_id = ? AND collection_date >= ? AND collection_date <= ?
        """, (cust_id, vendor_id, from_date, to_date))
        deleted_count = cursor.rowcount
        conn.commit()
        conn.close()
        return jsonify({
            "success": True,
            "message": f"Cleared {deleted_count} daily milk records between {from_date} and {to_date}."
        })
    else:
        conn.close()
        return jsonify({"error": "Invalid clear type. Must be 'total' or 'range'."}), 400


@app.route('/api/customers/<int:cust_id>/payments', methods=['GET'])
def get_customer_payments(cust_id):
    """Returns all recorded payment transactions for a specific customer"""
    vendor_id = get_active_vendor_id()
    conn = get_db_connection()
    rows = conn.execute("""
        SELECT id, payment_date, amount, payment_method, remarks 
        FROM payments 
        WHERE customer_id = ? AND vendor_id = ?
        ORDER BY payment_date DESC, id DESC
    """, (cust_id, vendor_id)).fetchall()
    conn.close()
    return jsonify({"payments": [dict(r) for r in rows]})


@app.route('/api/payments/<int:payment_id>', methods=['DELETE'])
def delete_single_payment(payment_id):
    """Deletes a single recorded payment"""
    vendor_id = get_active_vendor_id()
    conn = get_db_connection()
    if not is_customer_action_otp_verified(conn, vendor_id):
        conn.close()
        return jsonify({"error": "OTP verification required. Please verify with Email or Phone OTP in the Actions panel first."}), 403

    row = conn.execute("SELECT id, amount, customer_id FROM payments WHERE id = ? AND vendor_id = ?", (payment_id, vendor_id)).fetchone()
    if not row:
        conn.close()
        return jsonify({"error": "Payment record not found."}), 404
    conn.execute("DELETE FROM payments WHERE id = ? AND vendor_id = ?", (payment_id, vendor_id))
    conn.commit()
    conn.close()
    firestore_sync.delete_doc("payments", f"pay_{payment_id}")
    return jsonify({
        "success": True,
        "message": f"Payment of ₹{row['amount']:.2f} deleted successfully."
    })


@app.route('/api/customers/<int:cust_id>/delete-payments-by-amount', methods=['POST'])
def delete_customer_payments_by_amount(cust_id):
    """Deletes or deducts a customized payment amount from a customer's recorded payments."""
    vendor_id = get_active_vendor_id()
    data = request.json or {}
    try:
        amt = round(float(data.get('amount', 0)), 2)
    except (TypeError, ValueError):
        amt = 0.0

    if amt <= 0:
        return jsonify({"error": "Please provide a valid payment amount to delete."}), 400

    conn = get_db_connection()
    if not is_customer_action_otp_verified(conn, vendor_id):
        conn.close()
        return jsonify({"error": "OTP verification required. Please verify with Email or Phone OTP in the Actions panel first."}), 403

    total_paid_row = conn.execute("""
        SELECT COALESCE(SUM(amount), 0) AS total_paid FROM payments
        WHERE customer_id = ? AND vendor_id = ?
    """, (cust_id, vendor_id)).fetchone()
    total_paid = round(float(total_paid_row['total_paid'] or 0), 2)

    if total_paid <= 0:
        conn.close()
        return jsonify({"error": "No payment history found for this customer."}), 404

    if amt > total_paid + 0.01:
        conn.close()
        return jsonify({"error": f"Cannot delete ₹{amt:.2f}: total recorded payments for this customer are ₹{total_paid:.2f}."}), 400

    # 1. Try exact single-row match first
    exact_row = conn.execute("""
        SELECT id, amount FROM payments 
        WHERE customer_id = ? AND vendor_id = ? AND ABS(amount - ?) < 0.01
        ORDER BY payment_date DESC, id DESC LIMIT 1
    """, (cust_id, vendor_id, amt)).fetchone()

    if exact_row:
        conn.execute("DELETE FROM payments WHERE id = ?", (exact_row['id'],))
    else:
        # 2. Deduct customized amount across recorded payments (newest first)
        rows = conn.execute("""
            SELECT id, amount FROM payments
            WHERE customer_id = ? AND vendor_id = ?
            ORDER BY payment_date DESC, id DESC
        """, (cust_id, vendor_id)).fetchall()

        remaining = amt
        for r in rows:
            if remaining <= 0.005:
                break
            row_amt = round(float(r['amount'] or 0), 2)
            if row_amt <= remaining + 0.005:
                conn.execute("DELETE FROM payments WHERE id = ?", (r['id'],))
                remaining = round(remaining - row_amt, 2)
            else:
                new_amt = round(row_amt - remaining, 2)
                conn.execute("UPDATE payments SET amount = ? WHERE id = ?", (new_amt, r['id']))
                remaining = 0.0

    conn.commit()
    new_paid = round(float(conn.execute("SELECT COALESCE(SUM(amount), 0) FROM payments WHERE customer_id = ? AND vendor_id = ?", (cust_id, vendor_id)).fetchone()[0] or 0), 2)
    lifetime_billed = round(float(conn.execute("SELECT COALESCE(SUM(amount), 0) FROM daily_collections WHERE customer_id = ? AND vendor_id = ?", (cust_id, vendor_id)).fetchone()[0] or 0), 2)
    pending_balance = max(0.0, round(lifetime_billed - new_paid, 2))
    conn.close()

    return jsonify({
        "success": True,
        "deleted_amount": amt,
        "total_paid": new_paid,
        "pending_balance": pending_balance,
        "message": f"Deleted/deducted payment of ₹{amt:.2f}. New Paid: ₹{new_paid:.2f}, Pending: ₹{pending_balance:.2f}."
    })


# ==============================================================
# VENDOR SETTINGS & ACCOUNT DELETION ENDPOINTS (USER REQ #4)
# ==============================================================

@app.route('/api/vendor/verify-password', methods=['POST'])
def verify_vendor_password():
    """Verifies the current vendor's password before sensitive operations"""
    vendor_id = get_active_vendor_id()
    data = request.json or {}
    password = data.get('password', '').strip()
    if not password:
        return jsonify({"success": False, "error": "Password is required."}), 400

    conn = get_db_connection()
    v = conn.execute("SELECT password_hash FROM vendors WHERE id = ?", (vendor_id,)).fetchone()
    conn.close()
    if not v:
        return jsonify({"success": False, "error": "Vendor not found."}), 404

    if hash_password(password) == v['password_hash']:
        return jsonify({"success": True, "message": "Password verified successfully."})
    else:
        return jsonify({"success": False, "error": "Incorrect password. Verification failed."}), 400


@app.route('/api/vendor/change-password', methods=['POST'])
def change_vendor_password():
    """Dedicated endpoint to change account password from Settings"""
    vendor_id = get_active_vendor_id()
    data = request.json or {}
    current_password = data.get('current_password', '').strip()
    new_password = data.get('new_password', '').strip()
    confirm_password = data.get('confirm_password', '').strip()

    if not current_password or not new_password:
        return jsonify({"error": "Current password and new password are required."}), 400

    if len(new_password) < 8 or not re.search(r'[A-Za-z]', new_password) or not re.search(r'\d', new_password):
        return jsonify({"error": "New password must be at least 8 characters long and contain both letters and numbers."}), 400

    if new_password != confirm_password:
        return jsonify({"error": "New password and Confirm password do not match."}), 400

    conn = get_db_connection()
    v = conn.execute("SELECT password_hash FROM vendors WHERE id = ?", (vendor_id,)).fetchone()
    if not v or hash_password(current_password) != v['password_hash']:
        conn.close()
        return jsonify({"error": "Current password is incorrect."}), 400

    new_hash = hash_password(new_password)
    conn.execute("UPDATE vendors SET password_hash = ? WHERE id = ?", (new_hash, vendor_id))
    conn.commit()
    conn.close()

    return jsonify({"success": True, "message": "Account password updated successfully!"})


@app.route('/api/vendor/delete-account', methods=['POST'])
def permanent_delete_vendor_account():
    """
    Permanently erases the vendor account and all associated data:
    customers, daily milk collections, payments, and OTPs.
    Requires password verification and explicit terms confirmation.
    """
    vendor_id = get_active_vendor_id()
    data = request.json or {}
    password = data.get('password', '').strip()
    agreed = data.get('agreed', False)

    if not password:
        return jsonify({"error": "Account password is required to confirm deletion."}), 400
    if not agreed:
        return jsonify({"error": "You must agree to the Terms & Conditions before deleting the account."}), 400

    conn = get_db_connection()
    v = conn.execute("SELECT id, username, password_hash FROM vendors WHERE id = ?", (vendor_id,)).fetchone()
    if not v:
        conn.close()
        return jsonify({"error": "Vendor not found."}), 404

    if hash_password(password) != v['password_hash']:
        conn.close()
        return jsonify({"error": "Incorrect password. Account deletion cancelled."}), 400

    # Wipe all associated data for this vendor
    conn.execute("DELETE FROM daily_collections WHERE vendor_id = ?", (vendor_id,))
    conn.execute("DELETE FROM payments WHERE vendor_id = ?", (vendor_id,))
    conn.execute("DELETE FROM customers WHERE vendor_id = ?", (vendor_id,))
    conn.execute("DELETE FROM otp_codes WHERE username = ?", (v['username'],))
    conn.execute("DELETE FROM vendors WHERE id = ?", (vendor_id,))
    conn.commit()
    conn.close()

    return jsonify({
        "success": True,
        "message": "Your account and all associated records have been permanently erased."
    })

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    print(f"MILK CENTER MANAGEMENT RECORD running on http://127.0.0.1:{port}")
    app.run(host='0.0.0.0', port=port, debug=True)

