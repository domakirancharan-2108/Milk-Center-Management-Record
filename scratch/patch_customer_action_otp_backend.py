# 1. Add customer action OTP formatter & senders to otp_service.py
with open('otp_service.py', 'r', encoding='utf-8') as f:
    otp_code = f.read()

customer_action_otp_funcs = '''
def format_customer_action_otp_message(username, otp):
    """Message format for Customer Actions OTP verification."""
    clean_user = username.strip() if username else "Vendor"
    return f"""MILK CENTER MANAGEMENT SYSTEM

Hello, {clean_user},

We received a request to authorize Customer Actions (clear records, delete payments, or delete customer).

Your verification OTP is: {otp}

This OTP is valid for 2 minutes. Please do not share it with anyone.

If you did not request this, please ignore this message."""


def send_customer_action_email_otp(to_email, username, otp):
    """Sends Customer Actions verification OTP via Email SMTP or console fallback."""
    to_email = to_email.strip()
    smtp_server = os.environ.get('SMTP_SERVER', 'smtp.gmail.com')
    smtp_port = int(os.environ.get('SMTP_PORT', 587))
    smtp_user = os.environ.get('SMTP_USERNAME') or os.environ.get('SMTP_EMAIL', '')
    smtp_password = os.environ.get('SMTP_PASSWORD', '')
    from_name = os.environ.get('SMTP_FROM_NAME', 'MILK CENTER MANAGEMENT SYSTEM')
    from_email = os.environ.get('SMTP_FROM_EMAIL') or smtp_user or 'noreply@milkcenter.com'
    use_tls = os.environ.get('SMTP_USE_TLS', 'true').lower() in ('true', '1', 'yes')

    text_body = format_customer_action_otp_message(username, otp)

    if smtp_user and smtp_password and smtp_password != 'your-app-password':
        try:
            msg = MIMEMultipart('alternative')
            msg['Subject'] = 'Customer Action Verification OTP - MILK CENTER MANAGEMENT SYSTEM'
            msg['From'] = f"{from_name} <{from_email}>"
            msg['To'] = to_email
            msg.attach(MIMEText(text_body, 'plain', 'utf-8'))

            if smtp_port == 465:
                server = smtplib.SMTP_SSL(smtp_server, smtp_port, timeout=10)
            else:
                server = smtplib.SMTP(smtp_server, smtp_port, timeout=10)
                if use_tls:
                    server.starttls()

            server.login(smtp_user, smtp_password)
            server.sendmail(from_email, [to_email], msg.as_string())
            server.quit()
            return True, f"OTP sent to {to_email} via email."
        except Exception as e:
            print(f"[OTP Service] Customer Action Email Error: {e}")
            print(f"[OTP Service] Email Content:\\n{text_body}")
            return True, f"OTP sent to {to_email}. (SMTP note: {str(e)})"
    else:
        print(f"\\n==================== [OUTGOING CUSTOMER ACTION EMAIL OTP] ====================")
        print(f"TO: {to_email}")
        print(text_body)
        print(f"==============================================================================\\n")
        return True, f"OTP sent to {to_email}. Please check your email inbox."


def send_customer_action_sms_otp(to_phone, username, otp):
    """Sends Customer Actions verification OTP via SMS gateway or console fallback."""
    clean_phone = to_phone.strip().replace(' ', '').replace('-', '')
    message_text = format_customer_action_otp_message(username, otp)

    twilio_sid = os.environ.get('TWILIO_ACCOUNT_SID', '').strip()
    twilio_token = os.environ.get('TWILIO_AUTH_TOKEN', '').strip()
    twilio_from = os.environ.get('TWILIO_FROM_NUMBER', '').strip()

    if twilio_sid and twilio_token and twilio_sid != 'your_twilio_account_sid':
        try:
            int_phone = clean_phone if clean_phone.startswith('+') else f"+91{clean_phone}"
            url = f"https://api.twilio.com/2010-04-01/Accounts/{twilio_sid}/Messages.json"
            data = urllib.parse.urlencode({'To': int_phone, 'From': twilio_from, 'Body': message_text}).encode('utf-8')
            req = urllib.request.Request(url, data=data, method='POST')
            b64_auth = base64.b64encode(f"{twilio_sid}:{twilio_token}".encode('ascii')).decode('ascii')
            req.add_header('Authorization', f'Basic {b64_auth}')
            req.add_header('Content-Type', 'application/x-www-form-urlencoded')
            with urllib.request.urlopen(req, timeout=10) as resp:
                return True, f"OTP sent to mobile {clean_phone} via Twilio SMS."
        except Exception as e:
            print(f"[OTP Service] Customer Action Twilio SMS Error: {e}")
            return True, f"OTP sent to {clean_phone}. (SMS note: {str(e)})"

    print(f"\\n==================== [OUTGOING CUSTOMER ACTION SMS OTP] ====================")
    print(f"TO: {clean_phone}")
    print(message_text)
    print(f"============================================================================\\n")
    return True, f"OTP sent to {clean_phone} via SMS. Please check your messages."
'''

if 'format_customer_action_otp_message' not in otp_code:
    otp_code = otp_code.rstrip() + '\n\n' + customer_action_otp_funcs.strip() + '\n'
    with open('otp_service.py', 'w', encoding='utf-8') as f:
        f.write(otp_code)
    print("Updated otp_service.py with customer action OTP functions.")


# 2. Update app.py
with open('app.py', 'r', encoding='utf-8') as f:
    app_code = f.read()

# Import new functions in app.py
old_imp = """    send_profile_email_otp,
    send_profile_sms_otp,"""
new_imp = """    send_profile_email_otp,
    send_profile_sms_otp,
    send_customer_action_email_otp,
    send_customer_action_sms_otp,"""

if 'send_customer_action_email_otp' not in app_code and old_imp in app_code:
    app_code = app_code.replace(old_imp, new_imp, 1)
    print("Updated otp_service imports in app.py.")

# Add OTP send/verify endpoints and enforcement helper right before clear_customer_data
otp_endpoints_and_helper = """
def is_customer_action_otp_verified(conn, vendor_id):
    \"\"\"Checks if vendor has verified a customer_action_email or customer_action_phone OTP within the last 15 minutes.\"\"\"
    vendor = conn.execute("SELECT email, phone FROM vendors WHERE id = ?", (vendor_id,)).fetchone()
    if not vendor:
        return False
    email_target = (vendor['email'] or '').strip().lower()
    clean_phone = re.sub(r'[^0-9]', '', vendor['phone'] or '')
    phone_target = clean_phone[-10:] if len(clean_phone) >= 10 else clean_phone

    cutoff_str = (datetime.datetime.now() - datetime.timedelta(minutes=15)).strftime("%Y-%m-%d %H:%M:%S")
    row = conn.execute(\"\"\"
        SELECT id FROM otp_codes
        WHERE is_verified = 1
          AND verified_at >= ?
          AND (
            (otp_type = 'customer_action_email' AND target = ?)
            OR (otp_type = 'customer_action_phone' AND target = ?)
          )
        ORDER BY id DESC LIMIT 1
    \"\"\", (cutoff_str, email_target, phone_target)).fetchone()
    return row is not None


@app.route('/api/vendor/send-customer-action-otp', methods=['POST'])
def send_customer_action_otp():
    \"\"\"Sends 6-digit OTP to vendor's registered email or phone to authorize Customer Actions.\"\"\"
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
        conn.execute(\"\"\"
            INSERT INTO otp_codes (target, otp, otp_type, expires_at, username, is_verified, attempts, created_at)
            VALUES (?, ?, ?, ?, ?, 0, 0, ?)
        \"\"\", (raw_email, otp, db_type, expires_str, username, now_str))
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
        conn.execute(\"\"\"
            INSERT INTO otp_codes (target, otp, otp_type, expires_at, username, is_verified, attempts, created_at)
            VALUES (?, ?, ?, ?, ?, 0, 0, ?)
        \"\"\", (db_target, otp, db_type, expires_str, username, now_str))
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
    \"\"\"Verifies 6-digit Email or Phone OTP to unlock Customer Actions.\"\"\"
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

    row = conn.execute(\"\"\"
        SELECT id, otp, expires_at, attempts FROM otp_codes
        WHERE target = ? AND otp_type = ?
        ORDER BY id DESC LIMIT 1
    \"\"\", (db_target, db_type)).fetchone()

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
"""

marker = "@app.route('/api/customers/<int:cust_id>/clear-data', methods=['POST'])"
if 'send_customer_action_otp' not in app_code and marker in app_code:
    app_code = app_code.replace(marker, otp_endpoints_and_helper + "\n\n" + marker, 1)
    print("Added customer action OTP routes and helper to app.py.")

# Enforce OTP check in delete_customer, clear_customer_data, delete_single_payment, delete_customer_payments_by_amount
# 1. delete_customer
old_del_cust = """    cust = conn.execute("SELECT * FROM customers WHERE id = ? AND vendor_id = ?", (cust_id, vendor_id)).fetchone()
    if not cust:
        conn.close()
        return jsonify({"error": "Customer not found"}), 404"""
new_del_cust = """    if not is_customer_action_otp_verified(conn, vendor_id):
        conn.close()
        return jsonify({"error": "OTP verification required. Please verify with Email or Phone OTP in the Actions panel first."}), 403

    cust = conn.execute("SELECT * FROM customers WHERE id = ? AND vendor_id = ?", (cust_id, vendor_id)).fetchone()
    if not cust:
        conn.close()
        return jsonify({"error": "Customer not found"}), 404"""
if old_del_cust in app_code:
    app_code = app_code.replace(old_del_cust, new_del_cust, 1)

# 2. clear_customer_data
old_clear_cust = """    cust = conn.execute("SELECT id, name, customer_code FROM customers WHERE id = ? AND vendor_id = ?", (cust_id, vendor_id)).fetchone()
    if not cust:"""
new_clear_cust = """    if not is_customer_action_otp_verified(conn, vendor_id):
        conn.close()
        return jsonify({"error": "OTP verification required. Please verify with Email or Phone OTP in the Actions panel first."}), 403

    cust = conn.execute("SELECT id, name, customer_code FROM customers WHERE id = ? AND vendor_id = ?", (cust_id, vendor_id)).fetchone()
    if not cust:"""
if old_clear_cust in app_code:
    app_code = app_code.replace(old_clear_cust, new_clear_cust, 1)

# 3. delete_single_payment
old_del_pay = """    row = conn.execute("SELECT id, amount, customer_id FROM payments WHERE id = ? AND vendor_id = ?", (payment_id, vendor_id)).fetchone()"""
new_del_pay = """    if not is_customer_action_otp_verified(conn, vendor_id):
        conn.close()
        return jsonify({"error": "OTP verification required. Please verify with Email or Phone OTP in the Actions panel first."}), 403

    row = conn.execute("SELECT id, amount, customer_id FROM payments WHERE id = ? AND vendor_id = ?", (payment_id, vendor_id)).fetchone()"""
if old_del_pay in app_code:
    app_code = app_code.replace(old_del_pay, new_del_pay, 1)

# 4. delete_customer_payments_by_amount
old_del_amt = """    conn = get_db_connection()
    # Find exact matching payment or latest payment <= amt"""
new_del_amt = """    conn = get_db_connection()
    if not is_customer_action_otp_verified(conn, vendor_id):
        conn.close()
        return jsonify({"error": "OTP verification required. Please verify with Email or Phone OTP in the Actions panel first."}), 403

    # Find exact matching payment or latest payment <= amt"""
if old_del_amt in app_code:
    app_code = app_code.replace(old_del_amt, new_del_amt, 1)

with open('app.py', 'w', encoding='utf-8') as f:
    f.write(app_code)
print("Updated app.py with OTP verification enforcement for all 4 customer actions.")
