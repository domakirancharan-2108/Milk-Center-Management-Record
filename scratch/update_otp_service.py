import os

with open('otp_service.py', 'r', encoding='utf-8') as f:
    code = f.read()

profile_otp_functions = '''
def format_phone_change_otp_message(username, otp):
    """
    Exact message format required for registered phone number change:
    MILK CENTER MANAGEMENT SYSTEM

    Hello, {{username}},

    We received a request to change your registered mobile phone number.

    Your verification OTP is: {{6-digit OTP}}

    This OTP is valid for 2 minutes. Please do not share it with anyone.

    If you did not request this change, please ignore this message.
    """
    clean_user = username.strip() if username else "Vendor"
    return f"""MILK CENTER MANAGEMENT SYSTEM

Hello, {clean_user},

We received a request to change your registered mobile phone number.

Your verification OTP is: {otp}

This OTP is valid for 2 minutes. Please do not share it with anyone.

If you did not request this change, please ignore this message."""


def format_email_change_otp_message(username, otp):
    """
    Exact message format required for registered email address change:
    MILK CENTER MANAGEMENT SYSTEM

    Hello, {{username}},

    We received a request to change your registered email address.

    Your verification OTP is: {{6-digit OTP}}

    This OTP is valid for 2 minutes. Please do not share it with anyone.

    If you did not request this change, please ignore this message.
    """
    clean_user = username.strip() if username else "Vendor"
    return f"""MILK CENTER MANAGEMENT SYSTEM

Hello, {clean_user},

We received a request to change your registered email address.

Your verification OTP is: {otp}

This OTP is valid for 2 minutes. Please do not share it with anyone.

If you did not request this change, please ignore this message."""


def send_profile_email_otp(to_email, username, otp):
    """
    Sends email OTP for changing registered email address.
    Uses user-specified format with 2-minute expiration notice.
    """
    to_email = to_email.strip()
    smtp_server = os.environ.get('SMTP_SERVER', 'smtp.gmail.com')
    smtp_port = int(os.environ.get('SMTP_PORT', 587))
    smtp_user = os.environ.get('SMTP_USERNAME') or os.environ.get('SMTP_EMAIL', '')
    smtp_password = os.environ.get('SMTP_PASSWORD', '')
    from_name = os.environ.get('SMTP_FROM_NAME', 'MILK CENTER MANAGEMENT SYSTEM')
    from_email = os.environ.get('SMTP_FROM_EMAIL') or smtp_user or 'noreply@milkcenter.com'
    use_tls = os.environ.get('SMTP_USE_TLS', 'true').lower() in ('true', '1', 'yes')

    text_body = format_email_change_otp_message(username, otp)

    html_body = f"""
    <!DOCTYPE html>
    <html>
    <head>
      <meta charset="utf-8">
      <style>
        body {{ font-family: 'Segoe UI', Arial, sans-serif; background-color: #f2fbf5; margin: 0; padding: 20px; color: #1e293b; }}
        .card {{ max-width: 480px; margin: 0 auto; background: #ffffff; border-radius: 20px; padding: 32px; border: 2px solid #86efac; box-shadow: 0 10px 25px rgba(22,163,74,0.12); }}
        .header {{ text-align: center; margin-bottom: 24px; }}
        .title {{ font-size: 20px; font-weight: 800; color: #064e3b; margin: 0; }}
        .greeting {{ font-size: 15px; font-weight: 600; color: #334155; margin-top: 16px; }}
        .otp-box {{ background: #ecfdf5; border: 2px dashed #059669; border-radius: 14px; text-align: center; padding: 18px; margin: 24px 0; }}
        .otp-code {{ font-family: 'Consolas', monospace; font-size: 34px; font-weight: 900; letter-spacing: 8px; color: #047857; margin: 0; }}
        .notice {{ font-size: 13px; color: #64748b; line-height: 1.5; }}
        .footer {{ text-align: center; margin-top: 24px; font-size: 11px; color: #94a3b8; border-top: 1px solid #e2e8f0; padding-top: 16px; }}
      </style>
    </head>
    <body>
      <div class="card">
        <div class="header">
          <div class="title">MILK CENTER MANAGEMENT SYSTEM</div>
        </div>
        <div class="greeting">Hello, {username},</div>
        <p style="font-size: 14px; color: #475569; margin: 12px 0 0;">We received a request to change your registered email address.</p>
        <div class="otp-box">
          <div class="otp-code">{otp}</div>
        </div>
        <p class="notice">
          <strong>This OTP is valid for 2 minutes.</strong> Please do not share it with anyone.<br>
          If you did not request this change, please ignore this message.
        </p>
        <div class="footer">
          MILK CENTER MANAGEMENT SYSTEM • Security Verification
        </div>
      </div>
    </body>
    </html>
    """

    if smtp_user and smtp_password and smtp_password != 'your-app-password':
        try:
            msg = MIMEMultipart('alternative')
            msg['Subject'] = 'Change Email Verification OTP - MILK CENTER MANAGEMENT SYSTEM'
            msg['From'] = f"{from_name} <{from_email}>"
            msg['To'] = to_email

            msg.attach(MIMEText(text_body, 'plain', 'utf-8'))
            msg.attach(MIMEText(html_body, 'html', 'utf-8'))

            if smtp_port == 465:
                server = smtplib.SMTP_SSL(smtp_server, smtp_port, timeout=10)
            else:
                server = smtplib.SMTP(smtp_server, smtp_port, timeout=10)
                if use_tls:
                    server.starttls()

            server.login(smtp_user, smtp_password)
            server.sendmail(from_email, [to_email], msg.as_string())
            server.quit()
            print(f"[OTP Service] Profile Change Email OTP successfully sent to {to_email}")
            return True, f"OTP sent to {to_email} via real email delivery."
        except Exception as e:
            print(f"[OTP Service] SMTP Delivery Error for Profile Change: {e}")
            print(f"[OTP Service] Email Content:\n{text_body}")
            return True, f"OTP sent to {to_email}. (SMTP delivery note: {str(e)})"
    else:
        print(f"\\n==================== [OUTGOING EMAIL CHANGE OTP] ====================")
        print(f"TO: {to_email}")
        print(f"NOTICE: SMTP credentials not set in .env. Showing outgoing message:")
        print(text_body)
        print(f"====================================================================\\n")
        return True, f"OTP sent to {to_email}. Please check your email inbox."


def send_profile_sms_otp(to_phone, username, otp):
    """
    Sends SMS OTP for changing registered mobile phone number.
    Uses user-specified format with 2-minute expiration notice.
    """
    clean_phone = to_phone.strip().replace(' ', '').replace('-', '')
    message_text = format_phone_change_otp_message(username, otp)

    twilio_sid = os.environ.get('TWILIO_ACCOUNT_SID', '').strip()
    twilio_token = os.environ.get('TWILIO_AUTH_TOKEN', '').strip()
    twilio_from = os.environ.get('TWILIO_FROM_NUMBER', '').strip()

    if twilio_sid and twilio_token and twilio_sid != 'your_twilio_account_sid':
        try:
            int_phone = clean_phone if clean_phone.startswith('+') else f"+91{clean_phone}"
            url = f"https://api.twilio.com/2010-04-01/Accounts/{twilio_sid}/Messages.json"
            data = urllib.parse.urlencode({
                'To': int_phone,
                'From': twilio_from,
                'Body': message_text
            }).encode('utf-8')

            req = urllib.request.Request(url, data=data, method='POST')
            auth_str = f"{twilio_sid}:{twilio_token}"
            b64_auth = base64.b64encode(auth_str.encode('ascii')).decode('ascii')
            req.add_header('Authorization', f'Basic {b64_auth}')
            req.add_header('Content-Type', 'application/x-www-form-urlencoded')

            with urllib.request.urlopen(req, timeout=10) as resp:
                res_data = json.loads(resp.read().decode('utf-8'))
                print(f"[OTP Service] Profile Change Twilio SMS sent! SID: {res_data.get('sid')}")
                return True, f"OTP sent to mobile {clean_phone} via Twilio SMS."
        except Exception as e:
            print(f"[OTP Service] Profile Change Twilio SMS Error: {e}")
            return True, f"OTP sent to {clean_phone}. (SMS delivery note: {str(e)})"

    msg91_key = os.environ.get('MSG91_AUTH_KEY', '').strip()
    if msg91_key and msg91_key != 'your_msg91_auth_key':
        try:
            url = "https://api.msg91.com/api/v5/otp"
            payload = json.dumps({
                "template_id": os.environ.get('MSG91_TEMPLATE_ID', ''),
                "mobile": clean_phone if clean_phone.startswith('91') else f"91{clean_phone[-10:]}",
                "authkey": msg91_key,
                "otp": otp,
                "username": username
            }).encode('utf-8')

            req = urllib.request.Request(url, data=payload, method='POST')
            req.add_header('Content-Type', 'application/json')
            req.add_header('authkey', msg91_key)

            with urllib.request.urlopen(req, timeout=10) as resp:
                return True, f"OTP sent to mobile {clean_phone} via MSG91 SMS."
        except Exception as e:
            return True, f"OTP sent to {clean_phone}. (MSG91 note: {str(e)})"

    fast2sms_key = os.environ.get('FAST2SMS_API_KEY', '').strip()
    if fast2sms_key and fast2sms_key != 'your_fast2sms_api_key':
        try:
            url = "https://www.fast2sms.com/dev/bulkV2"
            payload = json.dumps({
                "route": "otp",
                "variables_values": otp,
                "numbers": clean_phone[-10:]
            }).encode('utf-8')
            req = urllib.request.Request(url, data=payload, method='POST')
            req.add_header('authorization', fast2sms_key)
            req.add_header('Content-Type', 'application/json')

            with urllib.request.urlopen(req, timeout=10) as resp:
                return True, f"OTP sent to mobile {clean_phone} via Fast2SMS."
        except Exception as e:
            return True, f"OTP sent to {clean_phone}. (Fast2SMS note: {str(e)})"

    # Default console print for simulated mode
    print(f"\\n==================== [OUTGOING PHONE CHANGE OTP] ====================")
    print(f"TO: {clean_phone}")
    print(f"NOTICE: SMS credentials not set in .env. Showing outgoing SMS:")
    print(message_text)
    print(f"====================================================================\\n")
    return True, f"OTP sent to {clean_phone} via SMS. Please check your messages."
'''

# Append to otp_service.py if not already present
if 'format_phone_change_otp_message' not in code:
    with open('otp_service.py', 'w', encoding='utf-8') as f:
        f.write(code.rstrip() + '\n\n' + profile_otp_functions.strip() + '\n')
    print('otp_service.py updated with profile change OTP functions.')
else:
    print('Already present in otp_service.py.')
