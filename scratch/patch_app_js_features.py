with open('static/app.js', 'r', encoding='utf-8') as f:
    js = f.read()

# 1. Update handleVendorRegistration in static/app.js
old_reg_handler = """  const payload = {
    username: document.getElementById('regUsername').value,
    full_name: document.getElementById('regFullName').value,
    email: document.getElementById('regEmail').value,
    phone: document.getElementById('regPhone').value,
    password: document.getElementById('regPassword').value,
    confirm_password: document.getElementById('regConfirmPassword').value,
    dairy_name: document.getElementById('regDairyName').value || 'My Milk Center',
    captcha_key: document.getElementById('regCaptchaKey').value,
    captcha_answer: document.getElementById('regCaptchaAnswer').value
  };"""

new_reg_handler = """  const uName = document.getElementById('regUsername').value.trim().toLowerCase();
  const fName = document.getElementById('regFullName').value.trim().toUpperCase();
  const dName = (document.getElementById('regDairyName').value.trim() || 'NAGARJUNA DAIRY').toUpperCase();
  const pwd = document.getElementById('regPassword').value;
  const confPwd = document.getElementById('regConfirmPassword').value;

  // Rule 1: Username lowercase, numbers, _ and - only, max 20
  if (!/^[a-z0-9_-]{1,20}$/.test(uName)) {
    playSound('chord');
    showToast("Username must use lowercase letters, numbers, and only _ or - (max 20 chars).", true);
    return;
  }

  // Rule 2: Dairy center name uppercase letters and numbers, max 20, no special chars
  if (!/^[A-Z0-9 ]{1,20}$/.test(dName)) {
    playSound('chord');
    showToast("Dairy center name must contain uppercase letters & numbers only (max 20 chars, no special characters).", true);
    return;
  }

  // Rule 3: Vendor full name uppercase letters & spaces only, max 20
  if (!/^[A-Z ]{1,20}$/.test(fName)) {
    playSound('chord');
    showToast("Owner full name must contain uppercase letters and spaces only (max 20 chars).", true);
    return;
  }

  // Rule 4: Password at least 8 characters with letters & numbers
  if (pwd.length < 8 || !/[A-Za-z]/.test(pwd) || !/\d/.test(pwd)) {
    playSound('chord');
    showToast("Password must be at least 8 characters long and contain both letters and numbers.", true);
    return;
  }

  if (pwd !== confPwd) {
    playSound('chord');
    showToast("Passwords do not match.", true);
    return;
  }

  const payload = {
    username: uName,
    full_name: fName,
    dairy_name: dName,
    email: document.getElementById('regEmail').value,
    phone: document.getElementById('regPhone').value,
    password: pwd,
    confirm_password: confPwd,
    captcha_key: document.getElementById('regCaptchaKey').value,
    captcha_answer: document.getElementById('regCaptchaAnswer').value
  };"""

if old_reg_handler in js:
    js = js.replace(old_reg_handler, new_reg_handler, 1)
    print("Updated handleVendorRegistration validation in static/app.js")
else:
    print("WARNING: old_reg_handler not found in static/app.js")

# 2. Append Customer Actions & Vendor Settings JS logic
new_js_features = """
// ==============================================================
// 19. CUSTOMER ACTIONS IN VIEW DETAILS (USER REQ #3)
// ==============================================================

function toggleCdmActionsDropdown() {
  playSound('click');
  const dd = document.getElementById('cdmActionsDropdown');
  if (dd) dd.classList.toggle('hidden');
}

// Close dropdown on outside click
document.addEventListener('click', (e) => {
  const dd = document.getElementById('cdmActionsDropdown');
  const btn = document.getElementById('cdmActionsBtn');
  if (dd && !dd.classList.contains('hidden')) {
    if (btn && !btn.contains(e.target) && !dd.contains(e.target)) {
      dd.classList.add('hidden');
    }
  }
});

// Action 1: Permanent delete customer
async function confirmPermanentDeleteCustomer() {
  const dd = document.getElementById('cdmActionsDropdown');
  if (dd) dd.classList.add('hidden');

  const cust = STATE.activeDetailCustomer;
  const custId = STATE.activeDetailCustomerId;
  if (!custId) return;

  const conf = confirm(`⚠️ PERMANENT DELETE WARNING:\\n\\nAre you sure you want to permanently delete customer ${cust ? cust.customer_code + ' - ' + cust.name : ''}?\\n\\nAll recorded milk delivery collections and payments for this customer will be permanently erased and cannot be recovered!`);
  if (!conf) return;

  playSound('click');
  const res = await apiFetch(`/api/customers/${custId}`, { method: 'DELETE' });
  if (res.ok) {
    playSound('chime');
    showToast(res.data.message || "Customer deleted permanently.");
    closeCustomerDetailsModal();
    loadCustomersTable();
    loadDailyEntrySheet();
    populateCustomerDropdowns();
    loadDashboardStats();
  } else {
    playSound('chord');
    showToast(res.data.error || "Failed to delete customer.", true);
  }
}

// Action 2: Clear total data (reset transaction history to 0)
async function confirmClearTotalCustomerData() {
  const dd = document.getElementById('cdmActionsDropdown');
  if (dd) dd.classList.add('hidden');

  const cust = STATE.activeDetailCustomer;
  const custId = STATE.activeDetailCustomerId;
  if (!custId) return;

  const conf = confirm(`⚠️ CLEAR TOTAL DATA WARNING:\\n\\nClear ALL transaction history for customer ${cust ? cust.name : ''}?\\n\\nThis will delete all daily milk delivery entries and payments for this customer. The customer profile will be retained.`);
  if (!conf) return;

  playSound('click');
  const res = await apiFetch(`/api/customers/${custId}/clear-data`, {
    method: 'POST',
    body: JSON.stringify({ type: 'total' })
  });

  if (res.ok) {
    playSound('chime');
    showToast(res.data.message || "All records cleared for this customer.");
    loadCustomerFullDetails(custId);
    loadDailyEntrySheet();
    loadDashboardStats();
  } else {
    playSound('chord');
    showToast(res.data.error || "Failed to clear records.", true);
  }
}

// Action 3: Clear customized date range data
function openClearDataRangeModal() {
  const dd = document.getElementById('cdmActionsDropdown');
  if (dd) dd.classList.add('hidden');

  const todayStr = new Date().toISOString().split('T')[0];
  const fromEl = document.getElementById('cdmClearFromDate');
  const toEl = document.getElementById('cdmClearToDate');
  if (fromEl) fromEl.value = todayStr;
  if (toEl) toEl.value = todayStr;

  const modal = document.getElementById('cdmClearRangeModal');
  if (modal) modal.classList.remove('hidden');
  if (window.lucide) window.lucide.createIcons();
}

function closeClearRangeModal() {
  const modal = document.getElementById('cdmClearRangeModal');
  if (modal) modal.classList.add('hidden');
}

async function submitClearRangeData() {
  const custId = STATE.activeDetailCustomerId;
  if (!custId) return;

  const fromDate = document.getElementById('cdmClearFromDate').value;
  const toDate = document.getElementById('cdmClearToDate').value;

  if (!fromDate || !toDate) {
    showToast("Please select both From Date and To Date.", true);
    return;
  }

  const conf = confirm(`Are you sure you want to delete milk collection records between ${fromDate} and ${toDate}?`);
  if (!conf) return;

  playSound('click');
  const res = await apiFetch(`/api/customers/${custId}/clear-data`, {
    method: 'POST',
    body: JSON.stringify({ type: 'range', from_date: fromDate, to_date: toDate })
  });

  if (res.ok) {
    playSound('chime');
    showToast(res.data.message || "Range records cleared successfully.");
    closeClearRangeModal();
    loadCustomerFullDetails(custId);
    loadDailyEntrySheet();
    loadDashboardStats();
  } else {
    playSound('chord');
    showToast(res.data.error || "Failed to clear range records.", true);
  }
}

// Action 4: Manage & Delete Payments
async function openDeletePaymentsModal() {
  const dd = document.getElementById('cdmActionsDropdown');
  if (dd) dd.classList.add('hidden');

  const custId = STATE.activeDetailCustomerId;
  if (!custId) return;

  const modal = document.getElementById('cdmDeletePaymentsModal');
  if (modal) modal.classList.remove('hidden');

  const amtInput = document.getElementById('cdmCustomDeleteAmount');
  if (amtInput) amtInput.value = '';

  await loadCdmPaymentsList(custId);
  if (window.lucide) window.lucide.createIcons();
}

function closeDeletePaymentsModal() {
  const modal = document.getElementById('cdmDeletePaymentsModal');
  if (modal) modal.classList.add('hidden');
}

async function loadCdmPaymentsList(custId) {
  const container = document.getElementById('cdmPaymentsListContainer');
  if (!container) return;
  container.innerHTML = `<p class="text-xs text-slate-400 py-3 text-center">Loading payments...</p>`;

  const res = await apiFetch(`/api/customers/${custId}/payments`);
  if (!res.ok || !res.data.payments || !res.data.payments.length) {
    container.innerHTML = `<p class="text-xs text-slate-400 py-4 text-center">No payment transactions found for this customer.</p>`;
    return;
  }

  container.innerHTML = res.data.payments.map(p => `
    <div class="flex items-center justify-between p-3 bg-white border border-slate-200 rounded-xl hover:border-slate-300 transition text-xs">
      <div>
        <div class="font-extrabold text-slate-900">₹${parseFloat(p.amount).toFixed(2)}</div>
        <div class="text-[11px] text-slate-500">${p.payment_date} &bull; ${p.payment_method || 'Cash'}${p.remarks ? ' &bull; ' + p.remarks : ''}</div>
      </div>
      <button type="button" onclick="deleteSingleCustomerPayment(${p.id}, ${p.amount})" class="px-3 py-1.5 bg-rose-50 hover:bg-rose-100 text-rose-700 font-bold rounded-lg border border-rose-200 transition flex items-center gap-1 text-xs">
        <i data-lucide="trash-2" class="w-3.5 h-3.5"></i> Delete
      </button>
    </div>
  `).join('');

  if (window.lucide) window.lucide.createIcons();
}

async function deleteSingleCustomerPayment(paymentId, amount) {
  const conf = confirm(`Delete recorded payment of ₹${parseFloat(amount).toFixed(2)}?`);
  if (!conf) return;

  playSound('click');
  const res = await apiFetch(`/api/payments/${paymentId}`, { method: 'DELETE' });
  if (res.ok) {
    playSound('chime');
    showToast(res.data.message || "Payment deleted.");
    const custId = STATE.activeDetailCustomerId;
    if (custId) {
      loadCdmPaymentsList(custId);
      loadCustomerFullDetails(custId);
      loadPaymentsTable();
      loadDashboardStats();
    }
  } else {
    playSound('chord');
    showToast(res.data.error || "Failed to delete payment.", true);
  }
}

async function submitDeletePaymentByAmount() {
  const custId = STATE.activeDetailCustomerId;
  if (!custId) return;

  const amt = parseFloat(document.getElementById('cdmCustomDeleteAmount')?.value || '0');
  if (amt <= 0) {
    showToast("Please enter a valid payment amount.", true);
    return;
  }

  const conf = confirm(`Are you sure you want to delete a recorded payment matching ₹${amt.toFixed(2)}?`);
  if (!conf) return;

  playSound('click');
  const res = await apiFetch(`/api/customers/${custId}/delete-payments-by-amount`, {
    method: 'POST',
    body: JSON.stringify({ amount: amt })
  });

  if (res.ok) {
    playSound('chime');
    showToast(res.data.message || "Payment deleted successfully.");
    document.getElementById('cdmCustomDeleteAmount').value = '';
    loadCdmPaymentsList(custId);
    loadCustomerFullDetails(custId);
    loadPaymentsTable();
    loadDashboardStats();
  } else {
    playSound('chord');
    showToast(res.data.error || "Payment not found.", true);
  }
}

// ==============================================================
// 20. VENDOR SETTINGS & PERMANENT ACCOUNT ERASURE (USER REQ #4)
// ==============================================================

function openVendorSettingsModal() {
  playSound('click');
  closeVendorProfileModal();
  const modal = document.getElementById('vendorSettingsModal');
  if (modal) modal.classList.remove('hidden');

  ['setCurrPass', 'setNewPass', 'setConfPass'].forEach(id => {
    const el = document.getElementById(id);
    if (el) el.value = '';
  });
  if (window.lucide) window.lucide.createIcons();
}

function closeVendorSettingsModal() {
  const modal = document.getElementById('vendorSettingsModal');
  if (modal) modal.classList.add('hidden');
}

async function handleSettingsPasswordChange(e) {
  e.preventDefault();
  playSound('click');

  const currPass = document.getElementById('setCurrPass').value.trim();
  const newPass = document.getElementById('setNewPass').value.trim();
  const confPass = document.getElementById('setConfPass').value.trim();

  if (newPass.length < 8 || !/[A-Za-z]/.test(newPass) || !/\d/.test(newPass)) {
    playSound('chord');
    showToast("New password must be at least 8 characters long and contain both letters and numbers.", true);
    return;
  }

  if (newPass !== confPass) {
    playSound('chord');
    showToast("New password and Confirm password do not match.", true);
    return;
  }

  const res = await apiFetch('/api/vendor/change-password', {
    method: 'POST',
    body: JSON.stringify({
      current_password: currPass,
      new_password: newPass,
      confirm_password: confPass
    })
  });

  if (res.ok) {
    playSound('chime');
    showToast(res.data.message || "Account password updated successfully!");
    ['setCurrPass', 'setNewPass', 'setConfPass'].forEach(id => {
      const el = document.getElementById(id);
      if (el) el.value = '';
    });
  } else {
    playSound('chord');
    showToast(res.data.error || "Failed to update password.", true);
  }
}

// Account Deletion Flow: Step 1 (Password) -> Step 2 (Terms & Conditions) -> Execute
function openDeleteAccountPasswordModal() {
  playSound('click');
  const modal = document.getElementById('vendorDeletePasswordModal');
  if (modal) modal.classList.remove('hidden');
  const input = document.getElementById('delAccVerifyPass');
  if (input) input.value = '';
  if (window.lucide) window.lucide.createIcons();
}

function closeDeletePasswordModal() {
  const modal = document.getElementById('vendorDeletePasswordModal');
  if (modal) modal.classList.add('hidden');
}

async function verifyPasswordForAccountDeletion() {
  const pass = document.getElementById('delAccVerifyPass')?.value.trim();
  if (!pass) {
    showToast("Please enter your account password.", true);
    return;
  }

  playSound('click');
  const res = await apiFetch('/api/vendor/verify-password', {
    method: 'POST',
    body: JSON.stringify({ password: pass })
  });

  if (res.ok) {
    STATE._verifiedDeletePassword = pass;
    closeDeletePasswordModal();
    openDeleteTermsModal();
  } else {
    playSound('chord');
    showToast(res.data.error || "Incorrect password.", true);
  }
}

function openDeleteTermsModal() {
  const modal = document.getElementById('vendorDeleteTermsModal');
  if (modal) modal.classList.remove('hidden');
  const chk = document.getElementById('chkAgreeDeleteAccount');
  if (chk) chk.checked = false;
  toggleDeleteAccountButton(false);
  if (window.lucide) window.lucide.createIcons();
}

function closeDeleteTermsModal() {
  const modal = document.getElementById('vendorDeleteTermsModal');
  if (modal) modal.classList.add('hidden');
  STATE._verifiedDeletePassword = '';
}

function toggleDeleteAccountButton(isChecked) {
  const btn = document.getElementById('btnConfirmDeleteAccount');
  if (!btn) return;
  if (isChecked) {
    btn.disabled = false;
    btn.classList.remove('opacity-50', 'cursor-not-allowed');
  } else {
    btn.disabled = true;
    btn.classList.add('opacity-50', 'cursor-not-allowed');
  }
}

async function executePermanentAccountDeletion() {
  const chk = document.getElementById('chkAgreeDeleteAccount');
  if (!chk || !chk.checked) {
    showToast("Please agree to the Terms & Conditions before deleting your account.", true);
    return;
  }

  const pass = STATE._verifiedDeletePassword;
  if (!pass) {
    showToast("Session verification expired. Please re-enter your password.", true);
    closeDeleteTermsModal();
    return;
  }

  playSound('chord');
  const res = await apiFetch('/api/vendor/delete-account', {
    method: 'POST',
    body: JSON.stringify({ password: pass, agreed: true })
  });

  if (res.ok) {
    alert("ACCOUNT PERMANENTLY ERASED\\n\\nYour dairy owner account and all associated customer, daily milk, and billing records have been permanently deleted from the database.");
    closeDeleteTermsModal();
    closeVendorSettingsModal();
    logoutVendor();
  } else {
    showToast(res.data.error || "Account deletion failed.", true);
  }
}
"""

js = js + "\n" + new_js_features
with open('static/app.js', 'w', encoding='utf-8') as f:
    f.write(js)
print("Added Customer Actions & Vendor Settings to static/app.js")
