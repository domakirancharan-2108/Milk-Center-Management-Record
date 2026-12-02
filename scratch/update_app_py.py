with open('app.py', 'r', encoding='utf-8') as f:
    content = f.read()

# 1. Update otp_service imports
old_import = """from otp_service import (
    generate_otp,
    send_email_otp,
    send_sms_otp,
    format_otp_message,
    OTP_VALIDITY_SECONDS,
    RATE_LIMIT_SECONDS,
    MAX_ATTEMPTS
)"""

new_import = """from otp_service import (
    generate_otp,
    send_email_otp,
    send_sms_otp,
    format_otp_message,
    format_phone_change_otp_message,
    format_email_change_otp_message,
    send_profile_email_otp,
    send_profile_sms_otp,
    OTP_VALIDITY_SECONDS,
    RATE_LIMIT_SECONDS,
    MAX_ATTEMPTS
)"""

if old_import in content:
    content = content.replace(old_import, new_import, 1)

# 2. Add /api/vendor/send-profile-otp and update /api/vendor/profile
old_profile_endpoint = """@app.route('/api/vendor/profile', methods=['GET', 'POST', 'PUT'])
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
    dairy_name = data.get('dairy_name', '').strip()
    full_name = data.get('full_name', '').strip()
    phone = data.get('phone', '').strip()
    email = data.get('email', '').strip()
    tagline = data.get('tagline', '').strip() or 'Good for your health'
    address = data.get('address', '').strip() or 'Main Road, Dairy Farm Cluster'

    if not dairy_name or not full_name or not phone or not email:
        conn.close()
        return jsonify({"error": "Dairy name, Owner name, Phone, and Email are all required"}), 400

    # Ensure uniqueness of phone/email among other vendors
    existing = conn.execute("SELECT id FROM vendors WHERE (email = ? OR phone = ?) AND id != ?", (email, phone, vendor_id)).fetchone()
    if existing:
        conn.close()
        return jsonify({"error": "Another vendor is already registered with this phone number or email address."}), 400

    conn.execute(\"\"\"
        UPDATE vendors 
        SET dairy_name = ?, full_name = ?, phone = ?, email = ?, tagline = ?, address = ?
        WHERE id = ?
    \"\"\", (dairy_name, full_name, phone, email, tagline, address, vendor_id))
    conn.commit()

    updated = conn.execute("SELECT id, username, full_name, email, phone, dairy_name, tagline, address, default_milk_rate FROM vendors WHERE id = ?", (vendor_id,)).fetchone()
    conn.close()

    return jsonify({
        "success": True,
        "message": "Vendor profile updated successfully!",
        "vendor": dict(updated)
    })"""

new_profile_endpoint = """@app.route('/api/vendor/send-profile-otp', methods=['POST'])
def send_profile_otp_endpoint():
    \"\"\"
    Sends verification OTP to old registered phone or email when vendor requests a change.
    - Strictly 2 minutes validity.
    - Uses exact specified message templates.
    - Strictly NO OTP in response.
    \"\"\"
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
        conn.execute(\"\"\"
            INSERT INTO otp_codes (target, otp, otp_type, expires_at, username, is_verified, attempts, created_at)
            VALUES (?, ?, ?, ?, ?, 0, 0, ?)
        \"\"\", (db_target, otp, db_otp_type, expires_str, username, now_str))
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
        conn.execute(\"\"\"
            INSERT INTO otp_codes (target, otp, otp_type, expires_at, username, is_verified, attempts, created_at)
            VALUES (?, ?, ?, ?, ?, 0, 0, ?)
        \"\"\", (db_target, otp, db_otp_type, expires_str, username, now_str))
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
        row = conn.execute(\"\"\"
            SELECT id, otp, expires_at, attempts FROM otp_codes
            WHERE target = ? AND otp_type = 'profile_phone'
            ORDER BY id DESC LIMIT 1
        \"\"\", (db_phone_target,)).fetchone()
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
        row = conn.execute(\"\"\"
            SELECT id, otp, expires_at, attempts FROM otp_codes
            WHERE target = ? AND otp_type = 'profile_email'
            ORDER BY id DESC LIMIT 1
        \"\"\", (old_email,)).fetchone()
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

    conn.execute(\"\"\"
        UPDATE vendors 
        SET dairy_name = ?, full_name = ?, phone = ?, email = ?, tagline = ?, address = ?
        WHERE id = ?
    \"\"\", (dairy_name, full_name, phone, email, tagline, address, vendor_id))
    conn.commit()

    updated = conn.execute("SELECT id, username, full_name, email, phone, dairy_name, tagline, address, default_milk_rate FROM vendors WHERE id = ?", (vendor_id,)).fetchone()
    conn.close()

    return jsonify({
        "success": True,
        "message": "Vendor profile updated successfully!",
        "vendor": dict(updated)
    })"""

if old_profile_endpoint in content:
    content = content.replace(old_profile_endpoint, new_profile_endpoint, 1)
    with open('app.py', 'w', encoding='utf-8') as f:
        f.write(content)
    print("SUCCESS: app.py updated with profile OTP and password change routes!")
else:
    print("ERROR: old_profile_endpoint not found in app.py")
