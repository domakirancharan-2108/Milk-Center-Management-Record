with open('app.py', 'r', encoding='utf-8') as f:
    code = f.read()

# 1. Update registration endpoint in app.py
old_reg_logic = """    username = data.get('username', '').strip()
    full_name = data.get('full_name', '').strip()
    email = data.get('email', '').strip()
    phone = data.get('phone', '').strip()
    password = data.get('password', '')
    confirm_password = data.get('confirm_password', '')
    dairy_name = data.get('dairy_name', 'My Milk Center').strip()
    captcha_key = data.get('captcha_key', '')
    captcha_answer = data.get('captcha_answer', '')

    if not all([username, full_name, email, phone, password]):
        return jsonify({"error": "All fields are required"}), 400

    if password != confirm_password:
        return jsonify({"error": "Passwords do not match"}), 400"""

new_reg_logic = """    raw_username = data.get('username', '').strip()
    raw_full_name = data.get('full_name', '').strip()
    email = data.get('email', '').strip()
    phone = data.get('phone', '').strip()
    password = data.get('password', '')
    confirm_password = data.get('confirm_password', '')
    raw_dairy_name = data.get('dairy_name', '').strip() or 'NAGARJUNA DAIRY'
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
        return jsonify({"error": "Passwords do not match."}), 400"""

if old_reg_logic in code:
    code = code.replace(old_reg_logic, new_reg_logic, 1)
    print("Updated registration rules in app.py")
else:
    print("WARNING: old_reg_logic not found in app.py")

# 2. Add Customer Actions & Vendor Settings endpoints
endpoints_to_add = """
# ==============================================================
# CUSTOMER ACTIONS & MANAGEMENT ENDPOINTS (USER REQ #3)
# ==============================================================

@app.route('/api/customers/<int:cust_id>/clear-data', methods=['POST'])
def clear_customer_data(cust_id):
    \"\"\"
    Clears data for a customer:
    - type == 'total': Erases all daily milk delivery collections and payments.
    - type == 'range': Erases daily collections between from_date and to_date.
    \"\"\"
    vendor_id = get_active_vendor_id()
    conn = get_db_connection()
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
        cursor.execute(\"\"\"
            DELETE FROM daily_collections 
            WHERE customer_id = ? AND vendor_id = ? AND collection_date >= ? AND collection_date <= ?
        \"\"\", (cust_id, vendor_id, from_date, to_date))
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
    \"\"\"Returns all recorded payment transactions for a specific customer\"\"\"
    vendor_id = get_active_vendor_id()
    conn = get_db_connection()
    rows = conn.execute(\"\"\"
        SELECT id, payment_date, amount, payment_method, remarks 
        FROM payments 
        WHERE customer_id = ? AND vendor_id = ?
        ORDER BY payment_date DESC, id DESC
    \"\"\", (cust_id, vendor_id)).fetchall()
    conn.close()
    return jsonify({"payments": [dict(r) for r in rows]})


@app.route('/api/payments/<int:payment_id>', methods=['DELETE'])
def delete_single_payment(payment_id):
    \"\"\"Deletes a single recorded payment\"\"\"
    vendor_id = get_active_vendor_id()
    conn = get_db_connection()
    row = conn.execute("SELECT id, amount, customer_id FROM payments WHERE id = ? AND vendor_id = ?", (payment_id, vendor_id)).fetchone()
    if not row:
        conn.close()
        return jsonify({"error": "Payment record not found."}), 404
    conn.execute("DELETE FROM payments WHERE id = ? AND vendor_id = ?", (payment_id, vendor_id))
    conn.commit()
    conn.close()
    return jsonify({
        "success": True,
        "message": f"Payment of ₹{row['amount']:.2f} deleted successfully."
    })


@app.route('/api/customers/<int:cust_id>/delete-payments-by-amount', methods=['POST'])
def delete_customer_payments_by_amount(cust_id):
    \"\"\"Deletes payments matching a customized amount for a customer\"\"\"
    vendor_id = get_active_vendor_id()
    data = request.json or {}
    try:
        amt = float(data.get('amount', 0))
    except (TypeError, ValueError):
        amt = 0

    if amt <= 0:
        return jsonify({"error": "Please provide a valid payment amount to delete."}), 400

    conn = get_db_connection()
    # Find exact matching payment or latest payment <= amt
    row = conn.execute(\"\"\"
        SELECT id, amount FROM payments 
        WHERE customer_id = ? AND vendor_id = ? AND ABS(amount - ?) < 0.01
        ORDER BY id DESC LIMIT 1
    \"\"\", (cust_id, vendor_id, amt)).fetchone()

    if row:
        conn.execute("DELETE FROM payments WHERE id = ?", (row['id'],))
        conn.commit()
        conn.close()
        return jsonify({
            "success": True,
            "message": f"Deleted recorded payment of ₹{amt:.2f}."
        })

    # If no exact match, look for any payment
    any_row = conn.execute(\"\"\"
        SELECT id, amount FROM payments 
        WHERE customer_id = ? AND vendor_id = ?
        ORDER BY id DESC LIMIT 1
    \"\"\", (cust_id, vendor_id)).fetchone()
    if not any_row:
        conn.close()
        return jsonify({"error": f"No payment history found for this customer."}), 404

    conn.close()
    return jsonify({"error": f"No recorded payment matching ₹{amt:.2f} found. Please select from the payment list below."}), 400


# ==============================================================
# VENDOR SETTINGS & ACCOUNT DELETION ENDPOINTS (USER REQ #4)
# ==============================================================

@app.route('/api/vendor/verify-password', methods=['POST'])
def verify_vendor_password():
    \"\"\"Verifies the current vendor's password before sensitive operations\"\"\"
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
    \"\"\"Dedicated endpoint to change account password from Settings\"\"\"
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
    \"\"\"
    Permanently erases the vendor account and all associated data:
    customers, daily milk collections, payments, and OTPs.
    Requires password verification and explicit terms confirmation.
    \"\"\"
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
"""

# Append endpoints before the main if __name__ == '__main__': block
if "if __name__ == '__main__':" in code:
    code = code.replace("if __name__ == '__main__':", endpoints_to_add + "\nif __name__ == '__main__':", 1)
    with open('app.py', 'w', encoding='utf-8') as f:
        f.write(code)
    print("Added Customer Actions & Vendor Settings endpoints to app.py.")
else:
    print("ERROR: if __name__ == '__main__' not found in app.py")
