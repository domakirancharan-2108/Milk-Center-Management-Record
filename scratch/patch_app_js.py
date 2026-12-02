with open('static/app.js', 'r', encoding='utf-8') as f:
    c = f.read()

# 1. Update selectVendor to save session in localStorage
old_select = """function selectVendor(id, name, dairy) {
  STATE.activeVendorId = id;
  STATE.activeVendorName = name;
  STATE.activeDairyName = dairy;"""

new_select = """function selectVendor(id, name, dairy) {
  STATE.activeVendorId = id;
  STATE.activeVendorName = name;
  STATE.activeDairyName = dairy;
  try {
    localStorage.setItem('milk_center_vendor_session', JSON.stringify({ id, name, dairy }));
  } catch (err) {}"""

if old_select in c:
    c = c.replace(old_select, new_select, 1)

# 2. Update logoutVendor to remove session from localStorage
old_logout = """function logoutVendor() {
  playSound('click');
  
  // Reset state
  STATE.activeVendorId = null;"""

new_logout = """function logoutVendor() {
  playSound('click');
  try {
    localStorage.removeItem('milk_center_vendor_session');
  } catch (err) {}
  
  // Reset state
  STATE.activeVendorId = null;"""

if old_logout in c:
    c = c.replace(old_logout, new_logout, 1)

# 3. Update DOMContentLoaded to restore session
old_dom_content = """  // DO NOT load vendor data here - wait until user logs in
  // The welcome screen is shown by default; data loads only after enterApplication()"""

new_dom_content = """  // Restore persisted vendor session across browser refresh
  const savedSessionStr = localStorage.getItem('milk_center_vendor_session');
  if (savedSessionStr) {
    try {
      const savedSession = JSON.parse(savedSessionStr);
      if (savedSession && savedSession.id) {
        STATE.activeVendorId = savedSession.id;
        STATE.activeVendorName = savedSession.name || '';
        STATE.activeDairyName = savedSession.dairy || '';

        const welcome = document.getElementById('welcomeScreen');
        if (welcome) {
          welcome.classList.add('opacity-0', 'pointer-events-none', 'hidden');
        }
        enterApplication();
      }
    } catch (e) {
      console.error('Session restore error:', e);
    }
  }"""

if old_dom_content in c:
    c = c.replace(old_dom_content, new_dom_content, 1)

# 4. Form resets for login, register, payment modals
old_close_login = """function closeLoginModal() {
  const modal = document.getElementById('loginModal');
  if (modal) modal.classList.add('hidden');
}"""

new_close_login = """function closeLoginModal() {
  const modal = document.getElementById('loginModal');
  if (modal) modal.classList.add('hidden');
  const u = document.getElementById('loginUsername'); if (u) u.value = '';
  const p = document.getElementById('loginPassword'); if (p) p.value = '';
  const a = document.getElementById('loginCaptchaAnswer'); if (a) a.value = '';
  document.querySelectorAll('#loginOtpBoxes .otp-digit').forEach(i => i.value = '');
}"""

if old_close_login in c:
    c = c.replace(old_close_login, new_close_login, 1)

old_close_reg = """function closeRegisterModal() {
  const modal = document.getElementById('registerModal');
  if (modal) modal.classList.add('hidden');
}"""

new_close_reg = """function closeRegisterModal() {
  const modal = document.getElementById('registerModal');
  if (modal) modal.classList.add('hidden');
  const form = document.getElementById('vendorRegForm');
  if (form) form.reset();
  STATE.regEmailVerified = false;
  STATE.regPhoneVerified = false;
  const eb = document.getElementById('regEmailVerifyBadge'); if (eb) eb.classList.add('hidden');
  const pb = document.getElementById('regPhoneVerifyBadge'); if (pb) pb.classList.add('hidden');
  document.querySelectorAll('#regEmailOtpBoxes .otp-digit, #regPhoneOtpBoxes .otp-digit').forEach(i => i.value = '');
}"""

if old_close_reg in c:
    c = c.replace(old_close_reg, new_close_reg, 1)

old_close_pay = """function closePaymentModal() {
  const modal = document.getElementById('paymentModal');
  if (modal) modal.classList.add('hidden');
}"""

new_close_pay = """function closePaymentModal() {
  const modal = document.getElementById('paymentModal');
  if (modal) modal.classList.add('hidden');
  const pa = document.getElementById('payAmount'); if (pa) pa.value = '';
  const pr = document.getElementById('payRemarks'); if (pr) pr.value = '';
}"""

if old_close_pay in c:
    c = c.replace(old_close_pay, new_close_pay, 1)

# Also clear inputs inside handlePaymentSubmit, handleVendorLogin, handleVendorRegistration
old_handle_login = """  if (res.ok) {
    playSound('chime');
    closeLoginModal();
    showToast(res.data.message);
    selectVendor(res.data.vendor.id, res.data.vendor.full_name, res.data.vendor.dairy_name);
    enterApplication();"""

new_handle_login = """  if (res.ok) {
    playSound('chime');
    closeLoginModal();
    showToast(res.data.message);
    selectVendor(res.data.vendor.id, res.data.vendor.full_name, res.data.vendor.dairy_name);
    enterApplication();"""

# In handlePaymentSubmit:
old_pay_submit_success = """  if (res.ok) {
    playSound('coin');
    closePaymentModal();"""

new_pay_submit_success = """  if (res.ok) {
    playSound('coin');
    closePaymentModal();
    const pa = document.getElementById('payAmount'); if (pa) pa.value = '';
    const pr = document.getElementById('payRemarks'); if (pr) pr.value = '';"""

if old_pay_submit_success in c:
    c = c.replace(old_pay_submit_success, new_pay_submit_success, 1)

# In handleVendorRegistration:
old_reg_submit_success = """  if (res.ok) {
    playSound('chime');
    closeRegisterModal();
    // After registration completed, ask to login, do not login directly"""

new_reg_submit_success = """  if (res.ok) {
    playSound('chime');
    closeRegisterModal();
    const regForm = document.getElementById('vendorRegForm');
    if (regForm) regForm.reset();
    STATE.regEmailVerified = false;
    STATE.regPhoneVerified = false;
    // After registration completed, ask to login, do not login directly"""

if old_reg_submit_success in c:
    c = c.replace(old_reg_submit_success, new_reg_submit_success, 1)

# 5. Profile Edit Modal functions:
old_profile_section = """async function openVendorProfileModal() {
  playSound('click');
  if (STATE.activeVendorId) {
    const res = await apiFetch('/api/vendor/profile');
    if (res.ok && res.data.vendor) {
      const v = res.data.vendor;
      STATE.activeDairyName = v.dairy_name || STATE.activeDairyName;
      STATE.activeVendorName = v.full_name || STATE.activeVendorName;
      STATE.activeVendorPhone = v.phone || STATE.activeVendorPhone;
      STATE.activeVendorEmail = v.email || STATE.activeVendorEmail;
      STATE.activeVendorTagline = v.tagline || STATE.activeVendorTagline;
      STATE.activeVendorAddress = v.address || STATE.activeVendorAddress;
    }
  }

  const dName = document.getElementById('vpDairyName');
  if (dName) dName.value = STATE.activeDairyName || '';
  const fName = document.getElementById('vpFullName');
  if (fName) fName.value = STATE.activeVendorName || '';
  const phone = document.getElementById('vpPhone');
  if (phone) phone.value = STATE.activeVendorPhone || '';
  const email = document.getElementById('vpEmail');
  if (email) email.value = STATE.activeVendorEmail || '';
  const tag = document.getElementById('vpTagline');
  if (tag) tag.value = STATE.activeVendorTagline || '';
  const addr = document.getElementById('vpAddress');
  if (addr) addr.value = STATE.activeVendorAddress || '';

  const modal = document.getElementById('vendorProfileModal');
  if (modal) modal.classList.remove('hidden');
  if (window.lucide) window.lucide.createIcons();
}

function closeVendorProfileModal() {
  const modal = document.getElementById('vendorProfileModal');
  if (modal) modal.classList.add('hidden');
}

async function saveVendorProfile(e) {
  e.preventDefault();
  playSound('click');

  const payload = {
    dairy_name: document.getElementById('vpDairyName').value.trim(),
    full_name: document.getElementById('vpFullName').value.trim(),
    phone: document.getElementById('vpPhone').value.trim(),
    email: document.getElementById('vpEmail').value.trim(),
    tagline: document.getElementById('vpTagline').value.trim(),
    address: document.getElementById('vpAddress').value.trim()
  };

  const res = await apiFetch('/api/vendor/profile', {
    method: 'POST',
    body: JSON.stringify(payload)
  });

  if (res.ok) {
    playSound('chime');
    showToast(res.data.message || "Dairy profile updated successfully!");
    closeVendorProfileModal();

    const v = res.data.vendor;
    STATE.activeDairyName = v.dairy_name;
    STATE.activeVendorName = v.full_name;
    STATE.activeVendorPhone = v.phone;
    STATE.activeVendorEmail = v.email;
    STATE.activeVendorTagline = v.tagline;
    STATE.activeVendorAddress = v.address;

    // Update all live elements
    const vName = document.getElementById('activeVendorName');
    if (vName) vName.innerText = v.full_name;
    const vDairy = document.getElementById('dashDairyNameBanner');
    if (vDairy) vDairy.innerText = v.dairy_name;
    const vGreet = document.getElementById('dashVendorGreeting');
    if (vGreet) vGreet.innerText = v.full_name;
    const vAvatar = document.getElementById('sidebarAvatarChar');
    if (vAvatar) vAvatar.innerText = (v.full_name || 'V').trim().charAt(0).toUpperCase();

    // Update bill and master template headers
    const dNameEl = document.getElementById('a4DairyName');
    if (dNameEl) dNameEl.innerText = v.dairy_name;
    const dTagEl = document.getElementById('a4DairyTagline');
    if (dTagEl) dTagEl.innerText = `"${v.tagline}"`;
    const dContactEl = document.getElementById('a4DairyContact');
    if (dContactEl) {
      dContactEl.innerText = `Proprietor: ${v.full_name} | Contact: ${v.phone} | Email: ${v.email}`;
    }
    const dAddrEl = document.getElementById('a4DairyAddress');
    if (dAddrEl) dAddrEl.innerText = v.address;
  } else {
    showToast(res.data.error || "Failed to update profile", true);
  }
}"""

new_profile_section = """function checkProfilePhoneChanged() {
  const phone = document.getElementById('vpPhone')?.value.trim() || '';
  const cleanPhone = phone.replace(/[^0-9]/g, '');
  const cleanOrig = (STATE.originalVendorPhone || '').replace(/[^0-9]/g, '');
  const sec = document.getElementById('vpPhoneOtpSection');
  if (sec) {
    if (cleanPhone && cleanPhone !== cleanOrig) {
      sec.classList.remove('hidden');
      const disp = document.getElementById('vpOldPhoneDisplay');
      if (disp) disp.innerText = STATE.originalVendorPhone || 'Registered Mobile';
    } else {
      sec.classList.add('hidden');
      const otpInput = document.getElementById('vpPhoneOtp');
      if (otpInput) otpInput.value = '';
    }
  }
}

function checkProfileEmailChanged() {
  const email = (document.getElementById('vpEmail')?.value.trim() || '').toLowerCase();
  const origEmail = (STATE.originalVendorEmail || '').trim().toLowerCase();
  const sec = document.getElementById('vpEmailOtpSection');
  if (sec) {
    if (email && email !== origEmail) {
      sec.classList.remove('hidden');
      const disp = document.getElementById('vpOldEmailDisplay');
      if (disp) disp.innerText = STATE.originalVendorEmail || 'Registered Email';
    } else {
      sec.classList.add('hidden');
      const otpInput = document.getElementById('vpEmailOtp');
      if (otpInput) otpInput.value = '';
    }
  }
}

function toggleProfilePasswordSection() {
  playSound('click');
  const fields = document.getElementById('profilePasswordFields');
  const indicator = document.getElementById('profilePwdToggleIndicator');
  if (!fields) return;
  const isHidden = fields.classList.contains('hidden');
  if (isHidden) {
    fields.classList.remove('hidden');
    if (indicator) indicator.innerText = 'Hide ▴';
  } else {
    fields.classList.add('hidden');
    if (indicator) indicator.innerText = 'Show ▾';
    ['vpCurrentPassword', 'vpNewPassword', 'vpConfirmPassword'].forEach(id => {
      const el = document.getElementById(id);
      if (el) el.value = '';
    });
  }
  if (window.lucide) window.lucide.createIcons();
}

let profileOtpCooldowns = { phone: 0, email: 0 };
let profileOtpTimers = { phone: null, email: null };

async function sendProfileChangeOtp(type) {
  playSound('click');
  if (profileOtpCooldowns[type] > 0) {
    showToast(`Please wait ${profileOtpCooldowns[type]}s before resending OTP.`);
    return;
  }

  const btnId = type === 'phone' ? 'btnSendPhoneChangeOtp' : 'btnSendEmailChangeOtp';
  const btn = document.getElementById(btnId);
  const countdownEl = document.getElementById(type === 'phone' ? 'vpPhoneCountdown' : 'vpEmailCountdown');
  
  if (btn) btn.disabled = true;

  const res = await apiFetch('/api/vendor/send-profile-otp', {
    method: 'POST',
    body: JSON.stringify({ type })
  });

  if (res.ok) {
    playSound('chime');
    showToast(res.data.message || `OTP sent to your old registered ${type}!`);
    profileOtpCooldowns[type] = 30;
    if (btn) btn.innerText = `Resend (${profileOtpCooldowns[type]}s)`;
    if (countdownEl) countdownEl.innerText = `Valid 2m`;

    if (profileOtpTimers[type]) clearInterval(profileOtpTimers[type]);
    profileOtpTimers[type] = setInterval(() => {
      profileOtpCooldowns[type]--;
      if (profileOtpCooldowns[type] <= 0) {
        clearInterval(profileOtpTimers[type]);
        if (btn) {
          btn.disabled = false;
          btn.innerText = type === 'phone' ? 'Send OTP to Old Phone' : 'Send OTP to Old Email';
        }
        if (countdownEl) countdownEl.innerText = '';
      } else {
        if (btn) btn.innerText = `Resend (${profileOtpCooldowns[type]}s)`;
      }
    }, 1000);
  } else {
    if (btn) btn.disabled = false;
    showToast(res.data.error || "Failed to send verification OTP", true);
  }
}

async function openVendorProfileModal() {
  playSound('click');
  if (STATE.activeVendorId) {
    const res = await apiFetch('/api/vendor/profile');
    if (res.ok && res.data.vendor) {
      const v = res.data.vendor;
      STATE.activeDairyName = v.dairy_name || STATE.activeDairyName;
      STATE.activeVendorName = v.full_name || STATE.activeVendorName;
      STATE.activeVendorPhone = v.phone || STATE.activeVendorPhone;
      STATE.activeVendorEmail = v.email || STATE.activeVendorEmail;
      STATE.activeVendorTagline = v.tagline || STATE.activeVendorTagline;
      STATE.activeVendorAddress = v.address || STATE.activeVendorAddress;
      STATE.originalVendorPhone = v.phone || '';
      STATE.originalVendorEmail = v.email || '';
    }
  }

  const dName = document.getElementById('vpDairyName');
  if (dName) dName.value = STATE.activeDairyName || '';
  const fName = document.getElementById('vpFullName');
  if (fName) fName.value = STATE.activeVendorName || '';
  const phone = document.getElementById('vpPhone');
  if (phone) phone.value = STATE.activeVendorPhone || '';
  const email = document.getElementById('vpEmail');
  if (email) email.value = STATE.activeVendorEmail || '';
  const tag = document.getElementById('vpTagline');
  if (tag) tag.value = STATE.activeVendorTagline || '';
  const addr = document.getElementById('vpAddress');
  if (addr) addr.value = STATE.activeVendorAddress || '';

  // Reset OTP sections
  const pSec = document.getElementById('vpPhoneOtpSection');
  if (pSec) pSec.classList.add('hidden');
  const eSec = document.getElementById('vpEmailOtpSection');
  if (eSec) eSec.classList.add('hidden');
  const pOtp = document.getElementById('vpPhoneOtp');
  if (pOtp) pOtp.value = '';
  const eOtp = document.getElementById('vpEmailOtp');
  if (eOtp) eOtp.value = '';

  // Reset password section
  const pwdFields = document.getElementById('profilePasswordFields');
  if (pwdFields) pwdFields.classList.add('hidden');
  const indicator = document.getElementById('profilePwdToggleIndicator');
  if (indicator) indicator.innerText = 'Show ▾';
  ['vpCurrentPassword', 'vpNewPassword', 'vpConfirmPassword'].forEach(id => {
    const el = document.getElementById(id);
    if (el) el.value = '';
  });

  const modal = document.getElementById('vendorProfileModal');
  if (modal) modal.classList.remove('hidden');
  if (window.lucide) window.lucide.createIcons();
}

function closeVendorProfileModal() {
  const modal = document.getElementById('vendorProfileModal');
  if (modal) modal.classList.add('hidden');
  ['vpPhoneOtp', 'vpEmailOtp', 'vpCurrentPassword', 'vpNewPassword', 'vpConfirmPassword'].forEach(id => {
    const el = document.getElementById(id);
    if (el) el.value = '';
  });
}

async function saveVendorProfile(e) {
  e.preventDefault();
  playSound('click');

  const newPhone = document.getElementById('vpPhone').value.trim();
  const newEmail = document.getElementById('vpEmail').value.trim();
  const cleanPhone = newPhone.replace(/[^0-9]/g, '');
  const cleanOrigPhone = (STATE.originalVendorPhone || '').replace(/[^0-9]/g, '');
  const isPhoneChanged = cleanPhone !== cleanOrigPhone;
  const isEmailChanged = newEmail.toLowerCase() !== (STATE.originalVendorEmail || '').trim().toLowerCase();

  const phoneOtp = (document.getElementById('vpPhoneOtp')?.value || '').trim();
  const emailOtp = (document.getElementById('vpEmailOtp')?.value || '').trim();

  if (isPhoneChanged && !phoneOtp) {
    playSound('chord');
    showToast("Please enter the OTP sent to your old registered mobile number.", true);
    alert("Phone Change Verification Required:\\n\\nPlease click 'Send OTP to Old Phone' and enter the 6-digit OTP code to update your mobile number.");
    return;
  }

  if (isEmailChanged && !emailOtp) {
    playSound('chord');
    showToast("Please enter the OTP sent to your old registered email address.", true);
    alert("Email Change Verification Required:\\n\\nPlease click 'Send OTP to Old Email' and enter the 6-digit OTP code to update your email address.");
    return;
  }

  const currPass = (document.getElementById('vpCurrentPassword')?.value || '').trim();
  const newPass = (document.getElementById('vpNewPassword')?.value || '').trim();
  const confPass = (document.getElementById('vpConfirmPassword')?.value || '').trim();

  if (currPass || newPass || confPass) {
    if (!currPass) {
      playSound('chord');
      showToast("Please enter your current password to update password.", true);
      return;
    }
    if (!newPass) {
      playSound('chord');
      showToast("Please enter a new password.", true);
      return;
    }
    if (newPass.length < 6) {
      playSound('chord');
      showToast("New password must be at least 6 characters.", true);
      return;
    }
    if (newPass !== confPass) {
      playSound('chord');
      showToast("New password and Confirm password do not match.", true);
      return;
    }
  }

  const payload = {
    dairy_name: document.getElementById('vpDairyName').value.trim(),
    full_name: document.getElementById('vpFullName').value.trim(),
    phone: newPhone,
    email: newEmail,
    tagline: document.getElementById('vpTagline').value.trim(),
    address: document.getElementById('vpAddress').value.trim(),
    phone_otp: phoneOtp,
    email_otp: emailOtp,
    current_password: currPass,
    new_password: newPass,
    confirm_password: confPass
  };

  const res = await apiFetch('/api/vendor/profile', {
    method: 'POST',
    body: JSON.stringify(payload)
  });

  if (res.ok) {
    playSound('chime');
    showToast(res.data.message || "Dairy profile updated successfully!");
    closeVendorProfileModal();

    const v = res.data.vendor;
    STATE.activeDairyName = v.dairy_name;
    STATE.activeVendorName = v.full_name;
    STATE.activeVendorPhone = v.phone;
    STATE.activeVendorEmail = v.email;
    STATE.activeVendorTagline = v.tagline;
    STATE.activeVendorAddress = v.address;
    STATE.originalVendorPhone = v.phone;
    STATE.originalVendorEmail = v.email;

    try {
      localStorage.setItem('milk_center_vendor_session', JSON.stringify({
        id: STATE.activeVendorId,
        name: v.full_name,
        dairy: v.dairy_name
      }));
    } catch (err) {}

    // Update all live elements
    const vName = document.getElementById('activeVendorName');
    if (vName) vName.innerText = v.full_name;
    const vDairy = document.getElementById('dashDairyNameBanner');
    if (vDairy) vDairy.innerText = v.dairy_name;
    const vGreet = document.getElementById('dashVendorGreeting');
    if (vGreet) vGreet.innerText = v.full_name;
    const vAvatar = document.getElementById('sidebarAvatarChar');
    if (vAvatar) vAvatar.innerText = (v.full_name || 'V').trim().charAt(0).toUpperCase();

    // Update bill and master template headers
    const dNameEl = document.getElementById('a4DairyName');
    if (dNameEl) dNameEl.innerText = v.dairy_name;
    const dTagEl = document.getElementById('a4DairyTagline');
    if (dTagEl) dTagEl.innerText = `"${v.tagline}"`;
    const dContactEl = document.getElementById('a4DairyContact');
    if (dContactEl) {
      dContactEl.innerText = `Proprietor: ${v.full_name} | Contact: ${v.phone} | Email: ${v.email}`;
    }
    const dAddrEl = document.getElementById('a4DairyAddress');
    if (dAddrEl) dAddrEl.innerText = v.address;
  } else {
    playSound('chord');
    showToast(res.data.error || "Failed to update profile", true);
  }
}"""

if old_profile_section in c:
    c = c.replace(old_profile_section, new_profile_section, 1)
    print("SUCCESS: profile section replaced in static/app.js!")
else:
    print("WARNING: old_profile_section exact match failed, investigating...")

with open('static/app.js', 'w', encoding='utf-8') as f:
    f.write(c)

print("Finished patch_app_js.py")
