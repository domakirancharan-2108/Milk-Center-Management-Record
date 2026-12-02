with open('static/app.js', 'r', encoding='utf-8') as f:
    lines = f.readlines()

start_idx = -1
end_idx = -1

for i, line in enumerate(lines):
    if '// 19. CUSTOMER ACTIONS IN VIEW DETAILS' in line:
        start_idx = i
    if start_idx != -1 and '// 20. VENDOR SETTINGS & PERMANENT ACCOUNT ERASURE' in line:
        end_idx = i
        break

print(f"Customer Actions block: start={start_idx}, end={end_idx}")

new_actions_js = """// ==============================================================
// 19. CUSTOMER ACTIONS WORKING FORM (USER REQ #3)
// ==============================================================

function loadCustomerFullDetails(custId) {
  return openCustomerDetailsModal(custId);
}

function toggleCustomerActionsForm() {
  playSound('click');
  const container = document.getElementById('cdmActionsFormContainer');
  const chevron = document.getElementById('cdmActionsChevron');
  if (!container) return;

  const isHidden = container.classList.contains('hidden');
  if (isHidden) {
    container.classList.remove('hidden');
    if (chevron) chevron.innerText = '▴';

    // Set default dates to today
    const todayStr = new Date().toISOString().split('T')[0];
    const fromEl = document.getElementById('cdmActionFromDate');
    const toEl = document.getElementById('cdmActionToDate');
    if (fromEl && !fromEl.value) fromEl.value = todayStr;
    if (toEl && !toEl.value) toEl.value = todayStr;

    // Load payments list
    const custId = STATE.activeDetailCustomerId;
    if (custId) loadActionPaymentsList(custId);
  } else {
    container.classList.add('hidden');
    if (chevron) chevron.innerText = '▾';
  }

  if (window.lucide) window.lucide.createIcons();
}

function toggleActionPaymentsList() {
  playSound('click');
  const container = document.getElementById('cdmActionPaymentsContainer');
  const label = document.getElementById('cdmActionPayToggleLabel');
  if (!container) return;

  const isHidden = container.classList.contains('hidden');
  if (isHidden) {
    container.classList.remove('hidden');
    if (label) label.innerText = 'Hide Payments List ▴';
    const custId = STATE.activeDetailCustomerId;
    if (custId) loadActionPaymentsList(custId);
  } else {
    container.classList.add('hidden');
    if (label) label.innerText = 'View Recorded Payments List ▾';
  }
}

async function loadActionPaymentsList(custId) {
  const container = document.getElementById('cdmActionPaymentsContainer');
  if (!container) return;
  container.innerHTML = `<p class="text-[11px] text-slate-400 py-2 text-center">Loading payments...</p>`;

  const res = await apiFetch(`/api/customers/${custId}/payments`);
  if (!res.ok || !res.data.payments || !res.data.payments.length) {
    container.innerHTML = `<p class="text-[11px] text-slate-400 py-2 text-center">No recorded payment history found.</p>`;
    return;
  }

  container.innerHTML = res.data.payments.map(p => `
    <div class="flex items-center justify-between p-2.5 bg-slate-900 border border-slate-750 rounded-xl text-xs hover:border-slate-600 transition">
      <div>
        <div class="font-extrabold text-white">₹${parseFloat(p.amount).toFixed(2)}</div>
        <div class="text-[10px] text-slate-400">${p.payment_date} &bull; ${p.payment_method || 'Cash'}${p.remarks ? ' &bull; ' + p.remarks : ''}</div>
      </div>
      <button type="button" onclick="executeActionDeletePaymentSingle(${p.id}, ${p.amount})" class="px-2.5 py-1 bg-rose-500/20 hover:bg-rose-500/40 text-rose-300 font-bold rounded-lg border border-rose-500/30 transition text-[11px] flex items-center gap-1">
        <i data-lucide="trash-2" class="w-3 h-3"></i> Delete
      </button>
    </div>
  `).join('');

  if (window.lucide) window.lucide.createIcons();
}

// 1. Clear Data of Customized Date Range
async function executeActionClearRange() {
  const custId = STATE.activeDetailCustomerId;
  const cust = STATE.activeDetailCustomer;
  if (!custId) return;

  const fromDate = document.getElementById('cdmActionFromDate')?.value;
  const toDate = document.getElementById('cdmActionToDate')?.value;

  if (!fromDate || !toDate) {
    playSound('chord');
    showToast("Please select both From Date and To Date.", true);
    return;
  }

  const conf = confirm(`⚠️ CLEAR DATE RANGE MILK RECORDS:\\n\\nAre you sure you want to delete milk delivery entries for ${cust ? cust.name : 'this customer'} between ${fromDate} and ${toDate}?\\n\\nThis action cannot be undone.`);
  if (!conf) return;

  playSound('click');
  const res = await apiFetch(`/api/customers/${custId}/clear-data`, {
    method: 'POST',
    body: JSON.stringify({ type: 'range', from_date: fromDate, to_date: toDate })
  });

  if (res.ok) {
    playSound('chime');
    showToast(res.data.message || "Date range milk records cleared successfully!");
    await openCustomerDetailsModal(custId);
    loadDailyEntrySheet();
    loadDashboardStats();
  } else {
    playSound('chord');
    showToast(res.data.error || "Failed to clear range records.", true);
  }
}

// 2. Deletion of Already Recorded Payments by Customized Amount
async function executeActionDeletePaymentAmount() {
  const custId = STATE.activeDetailCustomerId;
  if (!custId) return;

  const amtInput = document.getElementById('cdmActionDeleteAmount');
  const amt = parseFloat(amtInput?.value || '0');
  if (amt <= 0) {
    playSound('chord');
    showToast("Please enter a valid payment amount.", true);
    return;
  }

  const conf = confirm(`⚠️ DELETE PAYMENT AMOUNT:\\n\\nDelete recorded payment matching ₹${amt.toFixed(2)} for this customer?`);
  if (!conf) return;

  playSound('click');
  const res = await apiFetch(`/api/customers/${custId}/delete-payments-by-amount`, {
    method: 'POST',
    body: JSON.stringify({ amount: amt })
  });

  if (res.ok) {
    playSound('chime');
    showToast(res.data.message || "Payment deleted successfully!");
    if (amtInput) amtInput.value = '';
    await openCustomerDetailsModal(custId);
    loadActionPaymentsList(custId);
    loadPaymentsTable();
    loadDashboardStats();
  } else {
    playSound('chord');
    showToast(res.data.error || "No matching payment found. Check payments list below.", true);
  }
}

// 2b. Delete Single Payment
async function executeActionDeletePaymentSingle(paymentId, amount) {
  const conf = confirm(`Delete payment entry of ₹${parseFloat(amount).toFixed(2)}?`);
  if (!conf) return;

  playSound('click');
  const res = await apiFetch(`/api/payments/${paymentId}`, { method: 'DELETE' });
  if (res.ok) {
    playSound('chime');
    showToast(res.data.message || "Payment entry deleted.");
    const custId = STATE.activeDetailCustomerId;
    if (custId) {
      await openCustomerDetailsModal(custId);
      loadActionPaymentsList(custId);
      loadPaymentsTable();
      loadDashboardStats();
    }
  } else {
    playSound('chord');
    showToast(res.data.error || "Failed to delete payment.", true);
  }
}

// 3. Clear Total Data
async function executeActionClearTotal() {
  const custId = STATE.activeDetailCustomerId;
  const cust = STATE.activeDetailCustomer;
  if (!custId) return;

  const conf = confirm(`⚠️ CLEAR TOTAL DATA WARNING:\\n\\nAre you sure you want to clear ALL delivery collections and payment records for ${cust ? cust.name : 'this customer'}?\\n\\nThe customer profile will remain, but transaction history will reset to ₹0.00.`);
  if (!conf) return;

  playSound('click');
  const res = await apiFetch(`/api/customers/${custId}/clear-data`, {
    method: 'POST',
    body: JSON.stringify({ type: 'total' })
  });

  if (res.ok) {
    playSound('chime');
    showToast(res.data.message || "Total customer transaction data cleared!");
    await openCustomerDetailsModal(custId);
    loadDailyEntrySheet();
    loadPaymentsTable();
    loadDashboardStats();
  } else {
    playSound('chord');
    showToast(res.data.error || "Failed to clear records.", true);
  }
}

// 4. Permanent Delete Customer
async function executeActionPermanentDelete() {
  const custId = STATE.activeDetailCustomerId;
  const cust = STATE.activeDetailCustomer;
  if (!custId) return;

  const conf = confirm(`⚠️ PERMANENT DELETE CUSTOMER:\\n\\nAre you sure you want to permanently delete customer ${cust ? cust.customer_code + ' - ' + cust.name : ''}?\\n\\nAll customer records, delivery collections, and payment history will be permanently deleted from the database.`);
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

"""

if start_idx != -1 and end_idx != -1:
    lines[start_idx:end_idx] = [new_actions_js]
    with open('static/app.js', 'w', encoding='utf-8') as f:
        f.writelines(lines)
    print("SUCCESS: Replaced Customer Actions block in static/app.js!")
else:
    print(f"FAILED to find block boundaries: start={start_idx}, end={end_idx}")
