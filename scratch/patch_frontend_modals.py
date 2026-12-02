with open('static/index.html', 'r', encoding='utf-8') as f:
    html = f.read()

# 1. Update customerDetailsModal header action buttons to include Actions dropdown
old_cdm_actions = """        <!-- Quick Action Buttons -->
        <div class="flex items-center gap-2">
          <button onclick="toggleCustomerEditForm()" class="px-4 py-2.5 bg-slate-100 hover:bg-slate-200 text-slate-800 rounded-xl text-xs font-bold transition flex items-center gap-1.5">
            <i data-lucide="edit-2" class="w-4 h-4 text-amber-600"></i> Edit Customer
          </button>
          <button onclick="openPaymentForActiveCustomer()" class="px-4 py-2.5 bg-emerald-600 hover:bg-emerald-700 text-white rounded-xl text-xs font-bold transition flex items-center gap-1.5 shadow-sm">
            <i data-lucide="credit-card" class="w-4 h-4"></i> Record Payment
          </button>
        </div>"""

new_cdm_actions = """        <!-- Quick Action Buttons -->
        <div class="flex flex-wrap items-center gap-2">
          <button onclick="toggleCustomerEditForm()" class="px-4 py-2.5 bg-slate-100 hover:bg-slate-200 text-slate-800 rounded-xl text-xs font-bold transition flex items-center gap-1.5">
            <i data-lucide="edit-2" class="w-4 h-4 text-amber-600"></i> Edit Customer
          </button>
          <button onclick="openPaymentForActiveCustomer()" class="px-4 py-2.5 bg-emerald-600 hover:bg-emerald-700 text-white rounded-xl text-xs font-bold transition flex items-center gap-1.5 shadow-sm">
            <i data-lucide="credit-card" class="w-4 h-4"></i> Record Payment
          </button>
          
          <!-- Actions Dropdown (User Req #3) -->
          <div class="relative">
            <button type="button" onclick="toggleCdmActionsDropdown()" id="cdmActionsBtn" class="px-4 py-2.5 bg-slate-800 hover:bg-slate-900 text-white rounded-xl text-xs font-bold transition flex items-center gap-1.5 shadow-sm">
              <i data-lucide="shield-alert" class="w-4 h-4 text-amber-400"></i>
              <span>Actions</span>
              <i data-lucide="chevron-down" class="w-3.5 h-3.5"></i>
            </button>
            <div id="cdmActionsDropdown" class="hidden absolute right-0 mt-2 w-72 bg-white rounded-2xl shadow-2xl border border-slate-200 py-2 z-30 animate-in fade-in zoom-in-95 text-left">
              <div class="px-4 py-1.5 text-[11px] font-black uppercase text-slate-400 border-b border-slate-100">Customer Actions</div>
              <button type="button" onclick="openClearDataRangeModal()" class="w-full text-left px-4 py-2.5 hover:bg-slate-50 flex items-center gap-2.5 text-xs font-bold text-slate-700 transition">
                <i data-lucide="calendar-x" class="w-4 h-4 text-amber-600 shrink-0"></i>
                <div>
                  <div class="font-extrabold text-slate-800">Clear Data of Customized Range</div>
                  <div class="text-[10px] text-slate-400 font-normal">Delete milk records for specific dates</div>
                </div>
              </button>
              <button type="button" onclick="openDeletePaymentsModal()" class="w-full text-left px-4 py-2.5 hover:bg-slate-50 flex items-center gap-2.5 text-xs font-bold text-slate-700 transition">
                <i data-lucide="receipt" class="w-4 h-4 text-teal-600 shrink-0"></i>
                <div>
                  <div class="font-extrabold text-slate-800">Delete Recorded Payments</div>
                  <div class="text-[10px] text-slate-400 font-normal">Delete by payment amount or transaction</div>
                </div>
              </button>
              <button type="button" onclick="confirmClearTotalCustomerData()" class="w-full text-left px-4 py-2.5 hover:bg-amber-50 flex items-center gap-2.5 text-xs font-bold text-amber-700 transition border-t border-slate-100">
                <i data-lucide="refresh-cw" class="w-4 h-4 text-amber-600 shrink-0"></i>
                <div>
                  <div class="font-extrabold text-amber-900">Clear Total Data</div>
                  <div class="text-[10px] text-amber-700/70 font-normal">Wipe all delivery entries & payments</div>
                </div>
              </button>
              <button type="button" onclick="confirmPermanentDeleteCustomer()" class="w-full text-left px-4 py-2.5 hover:bg-rose-50 flex items-center gap-2.5 text-xs font-bold text-rose-600 transition border-t border-slate-100">
                <i data-lucide="trash-2" class="w-4 h-4 text-rose-600 shrink-0"></i>
                <div>
                  <div class="font-extrabold text-rose-700">Permanent Delete Customer</div>
                  <div class="text-[10px] text-rose-500/70 font-normal">Remove customer profile completely</div>
                </div>
              </button>
            </div>
          </div>
        </div>"""

if old_cdm_actions in html:
    html = html.replace(old_cdm_actions, new_cdm_actions, 1)
    print("Added Actions dropdown to customer details modal in index.html")

# 2. Update vendorProfileModal header to add Settings button and remove inline password section
old_profile_header = """      <div class="bg-gradient-to-r from-emerald-700 via-green-600 to-teal-600 px-6 sm:px-8 pt-7 pb-5 text-white relative">
        <button onclick="closeVendorProfileModal()" class="absolute right-5 top-5 text-white/70 hover:text-white transition">
          <i data-lucide="x" class="w-7 h-7"></i>
        </button>"""

new_profile_header = """      <div class="bg-gradient-to-r from-emerald-700 via-green-600 to-teal-600 px-6 sm:px-8 pt-7 pb-5 text-white relative">
        <div class="absolute right-5 top-5 flex items-center gap-2">
          <button type="button" onclick="openVendorSettingsModal()" title="Settings" class="px-3 py-1.5 rounded-xl bg-white/20 hover:bg-white/30 text-white transition flex items-center gap-1.5 text-xs font-bold border border-white/30 shadow-sm">
            <i data-lucide="settings" class="w-4 h-4"></i>
            <span>Settings</span>
          </button>
          <button type="button" onclick="closeVendorProfileModal()" class="text-white/70 hover:text-white transition">
            <i data-lucide="x" class="w-7 h-7"></i>
          </button>
        </div>"""

if old_profile_header in html:
    html = html.replace(old_profile_header, new_profile_header, 1)
    print("Added Settings button to vendorProfileModal header")

# 3. Add Settings Modal & Action Dialog Modals before </body>
new_modals_html = """
<!-- ============================================================== -->
<!-- MODAL: CLEAR CUSTOMIZED DATE RANGE (CUSTOMER ACTION #3)        -->
<!-- ============================================================== -->
<div id="cdmClearRangeModal" class="hidden fixed inset-0 z-[70] flex items-center justify-center p-4 modal-backdrop">
  <div class="bg-white rounded-3xl max-w-md w-full p-6 sm:p-7 shadow-2xl border border-amber-200 relative animate-in fade-in zoom-in duration-150">
    <div class="flex items-center gap-3 mb-4">
      <div class="w-12 h-12 rounded-2xl bg-amber-100 text-amber-700 flex items-center justify-center shrink-0">
        <i data-lucide="calendar-x" class="w-6 h-6"></i>
      </div>
      <div>
        <h4 class="font-display font-extrabold text-lg text-slate-900">Clear Customized Date Range</h4>
        <p class="text-xs text-slate-500">Delete milk records between selected dates</p>
      </div>
    </div>
    <div class="space-y-3.5 my-4">
      <div>
        <label class="block text-xs font-bold text-slate-700 mb-1">From Date *</label>
        <input type="date" id="cdmClearFromDate" class="w-full bg-slate-50 border border-slate-300 rounded-xl px-3.5 py-2.5 font-bold text-slate-900 focus:ring-2 focus:ring-amber-500 text-sm">
      </div>
      <div>
        <label class="block text-xs font-bold text-slate-700 mb-1">To Date *</label>
        <input type="date" id="cdmClearToDate" class="w-full bg-slate-50 border border-slate-300 rounded-xl px-3.5 py-2.5 font-bold text-slate-900 focus:ring-2 focus:ring-amber-500 text-sm">
      </div>
      <p class="text-[11px] text-amber-800 bg-amber-50 p-2.5 rounded-xl border border-amber-200">
        ⚠️ Daily milk deliveries recorded between these dates for this customer will be permanently erased.
      </p>
    </div>
    <div class="flex gap-2.5 pt-2">
      <button type="button" onclick="closeClearRangeModal()" class="w-1/3 px-4 py-2.5 border border-slate-300 rounded-xl text-xs font-bold text-slate-600 hover:bg-slate-100">
        Cancel
      </button>
      <button type="button" onclick="submitClearRangeData()" class="w-2/3 bg-amber-600 hover:bg-amber-700 text-white rounded-xl text-xs font-extrabold py-2.5 shadow-md transition">
        Clear Selected Range
      </button>
    </div>
  </div>
</div>

<!-- ============================================================== -->
<!-- MODAL: DELETE PAYMENTS / CUSTOMIZED AMOUNT (CUSTOMER ACTION #4) -->
<!-- ============================================================== -->
<div id="cdmDeletePaymentsModal" class="hidden fixed inset-0 z-[70] flex items-center justify-center p-4 modal-backdrop">
  <div class="bg-white rounded-3xl max-w-lg w-full p-6 sm:p-7 shadow-2xl border border-slate-200 relative animate-in fade-in zoom-in duration-150 max-h-[90vh] overflow-y-auto">
    <div class="flex items-center justify-between pb-3 border-b border-slate-100">
      <div class="flex items-center gap-3">
        <div class="w-12 h-12 rounded-2xl bg-teal-100 text-teal-700 flex items-center justify-center shrink-0">
          <i data-lucide="receipt" class="w-6 h-6"></i>
        </div>
        <div>
          <h4 class="font-display font-extrabold text-lg text-slate-900">Manage &amp; Delete Payments</h4>
          <p class="text-xs text-slate-500">Reverse a payment by amount or delete a specific transaction</p>
        </div>
      </div>
      <button type="button" onclick="closeDeletePaymentsModal()" class="text-slate-400 hover:text-slate-600">
        <i data-lucide="x" class="w-6 h-6"></i>
      </button>
    </div>

    <!-- Customized Amount Deletion -->
    <div class="my-4 p-4 bg-slate-50 rounded-2xl border border-slate-200 space-y-2">
      <label class="block text-xs font-bold text-slate-700">Delete Payment by Customized Amount (₹)</label>
      <div class="flex gap-2">
        <input type="number" step="0.01" id="cdmCustomDeleteAmount" placeholder="Enter amount e.g. 500" class="w-full bg-white border border-slate-300 rounded-xl px-3.5 py-2 font-bold text-slate-900 text-sm focus:ring-2 focus:ring-teal-500">
        <button type="button" onclick="submitDeletePaymentByAmount()" class="shrink-0 px-4 py-2 bg-teal-600 hover:bg-teal-700 text-white rounded-xl text-xs font-extrabold transition shadow-sm">
          Delete Amount
        </button>
      </div>
    </div>

    <!-- Recorded Payments List -->
    <div>
      <h5 class="text-xs font-black uppercase tracking-wider text-slate-500 mb-2">Recorded Payments History</h5>
      <div id="cdmPaymentsListContainer" class="space-y-2 max-h-56 overflow-y-auto pr-1">
        <!-- Rendered dynamically -->
        <p class="text-xs text-slate-400 py-3 text-center">Loading payments...</p>
      </div>
    </div>

    <div class="pt-4 mt-4 border-t border-slate-100 flex justify-end">
      <button type="button" onclick="closeDeletePaymentsModal()" class="px-5 py-2.5 border border-slate-300 rounded-xl text-xs font-bold text-slate-600 hover:bg-slate-100">
        Close
      </button>
    </div>
  </div>
</div>

<!-- ============================================================== -->
<!-- MODAL: VENDOR SETTINGS (PASSWORD & ACCOUNT DELETE) (USER REQ #4)-->
<!-- ============================================================== -->
<div id="vendorSettingsModal" class="hidden fixed inset-0 z-50 flex items-center justify-center p-4 sm:p-6 modal-backdrop overflow-y-auto">
  <div class="bg-white rounded-3xl max-w-lg w-full shadow-2xl border border-slate-200 relative my-6 overflow-hidden animate-in fade-in zoom-in duration-150">
    <div class="bg-gradient-to-r from-slate-900 via-slate-800 to-slate-900 px-6 sm:px-8 pt-6 pb-5 text-white flex items-center justify-between">
      <div class="flex items-center gap-3">
        <div class="w-11 h-11 rounded-2xl bg-white/10 flex items-center justify-center border border-white/20">
          <i data-lucide="settings" class="w-6 h-6 text-emerald-400"></i>
        </div>
        <div>
          <h3 class="font-display font-extrabold text-xl">Account Settings</h3>
          <p class="text-xs text-slate-300">Security &amp; Account Management</p>
        </div>
      </div>
      <button onclick="closeVendorSettingsModal()" class="text-white/70 hover:text-white transition">
        <i data-lucide="x" class="w-6 h-6"></i>
      </button>
    </div>

    <div class="p-6 sm:p-8 space-y-6">
      <!-- Section 1: Change Password -->
      <div class="p-5 bg-slate-50 rounded-2xl border border-slate-200 space-y-3.5">
        <div class="flex items-center gap-2 pb-2 border-b border-slate-200">
          <i data-lucide="key-round" class="w-4 h-4 text-emerald-600"></i>
          <h4 class="font-bold text-sm text-slate-900">Change Account Password</h4>
        </div>
        <form onsubmit="handleSettingsPasswordChange(event)" class="space-y-3 text-xs">
          <div>
            <label class="block font-bold text-slate-700 mb-1">Current Password *</label>
            <div class="relative">
              <input type="password" id="setCurrPass" required placeholder="Enter current password" class="w-full bg-white border border-slate-300 rounded-xl px-3.5 py-2.5 font-bold text-slate-800 pr-10 focus:ring-2 focus:ring-emerald-500">
              <button type="button" onclick="togglePasswordVisibility('setCurrPass', 'setCurrEye')" class="absolute right-3 top-2.5 text-slate-400 hover:text-slate-600">
                <i id="setCurrEye" data-lucide="eye" class="w-4 h-4"></i>
              </button>
            </div>
          </div>
          <div class="grid grid-cols-1 sm:grid-cols-2 gap-3">
            <div>
              <label class="block font-bold text-slate-700 mb-1">New Password (Min 8 chars) *</label>
              <div class="relative">
                <input type="password" id="setNewPass" required minlength="8" placeholder="Letters & numbers" class="w-full bg-white border border-slate-300 rounded-xl px-3.5 py-2.5 font-bold text-slate-800 pr-10 focus:ring-2 focus:ring-emerald-500">
                <button type="button" onclick="togglePasswordVisibility('setNewPass', 'setNewEye')" class="absolute right-3 top-2.5 text-slate-400 hover:text-slate-600">
                  <i id="setNewEye" data-lucide="eye" class="w-4 h-4"></i>
                </button>
              </div>
            </div>
            <div>
              <label class="block font-bold text-slate-700 mb-1">Confirm New Password *</label>
              <div class="relative">
                <input type="password" id="setConfPass" required minlength="8" placeholder="Repeat new password" class="w-full bg-white border border-slate-300 rounded-xl px-3.5 py-2.5 font-bold text-slate-800 pr-10 focus:ring-2 focus:ring-emerald-500">
                <button type="button" onclick="togglePasswordVisibility('setConfPass', 'setConfEye')" class="absolute right-3 top-2.5 text-slate-400 hover:text-slate-600">
                  <i id="setConfEye" data-lucide="eye" class="w-4 h-4"></i>
                </button>
              </div>
            </div>
          </div>
          <div class="flex justify-end pt-1">
            <button type="submit" class="px-5 py-2.5 bg-emerald-600 hover:bg-emerald-700 text-white rounded-xl font-bold shadow-sm transition">
              Update Password
            </button>
          </div>
        </form>
      </div>

      <!-- Section 2: Danger Zone - Permanent Account Deletion -->
      <div class="p-5 bg-rose-50/70 rounded-2xl border border-rose-200 space-y-3">
        <div class="flex items-center gap-2 pb-2 border-b border-rose-200">
          <i data-lucide="alert-triangle" class="w-4 h-4 text-rose-600"></i>
          <h4 class="font-bold text-sm text-rose-900">Danger Zone</h4>
        </div>
        <p class="text-xs text-rose-800/80">
          Permanently delete your dairy owner account and erase all customer records, collections, and billing history.
        </p>
        <button type="button" onclick="openDeleteAccountPasswordModal()" class="w-full px-4 py-3 bg-rose-600 hover:bg-rose-700 text-white rounded-xl text-xs font-black shadow-md shadow-rose-700/20 transition flex items-center justify-center gap-2">
          <i data-lucide="trash-2" class="w-4 h-4"></i> Permanently Delete Owner Account
        </button>
      </div>
    </div>
  </div>
</div>

<!-- ============================================================== -->
<!-- MODAL: ACCOUNT DELETION STEP 1 - PASSWORD VERIFICATION        -->
<!-- ============================================================== -->
<div id="vendorDeletePasswordModal" class="hidden fixed inset-0 z-[60] flex items-center justify-center p-4 modal-backdrop">
  <div class="bg-white rounded-3xl max-w-md w-full p-6 sm:p-7 shadow-2xl border border-slate-200 relative animate-in fade-in zoom-in duration-150">
    <div class="flex items-center gap-3 mb-4">
      <div class="w-12 h-12 rounded-2xl bg-rose-100 text-rose-700 flex items-center justify-center shrink-0">
        <i data-lucide="lock" class="w-6 h-6"></i>
      </div>
      <div>
        <h4 class="font-display font-extrabold text-lg text-slate-900">Confirm Your Identity</h4>
        <p class="text-xs text-slate-500">Enter your password to verify account ownership</p>
      </div>
    </div>
    <div class="my-4 space-y-2">
      <label class="block text-xs font-bold text-slate-700">Account Password *</label>
      <div class="relative">
        <input type="password" id="delAccVerifyPass" placeholder="Enter password" class="w-full bg-slate-50 border border-slate-300 rounded-xl px-3.5 py-2.5 font-bold text-slate-900 pr-10 focus:ring-2 focus:ring-rose-500 text-sm">
        <button type="button" onclick="togglePasswordVisibility('delAccVerifyPass', 'delAccEye')" class="absolute right-3 top-2.5 text-slate-400 hover:text-slate-600">
          <i id="delAccEye" data-lucide="eye" class="w-4 h-4"></i>
        </button>
      </div>
    </div>
    <div class="flex gap-2.5 pt-2">
      <button type="button" onclick="closeDeletePasswordModal()" class="w-1/3 px-4 py-2.5 border border-slate-300 rounded-xl text-xs font-bold text-slate-600 hover:bg-slate-100">
        Cancel
      </button>
      <button type="button" onclick="verifyPasswordForAccountDeletion()" class="w-2/3 bg-rose-600 hover:bg-rose-700 text-white rounded-xl text-xs font-extrabold py-2.5 shadow-md transition">
        Verify Password
      </button>
    </div>
  </div>
</div>

<!-- ============================================================== -->
<!-- MODAL: ACCOUNT DELETION STEP 2 - TERMS & CONDITIONS           -->
<!-- ============================================================== -->
<div id="vendorDeleteTermsModal" class="hidden fixed inset-0 z-[70] flex items-center justify-center p-4 modal-backdrop">
  <div class="bg-white rounded-3xl max-w-md w-full p-6 sm:p-7 shadow-2xl border border-rose-300 relative animate-in fade-in zoom-in duration-150">
    <div class="text-center mb-4">
      <div class="w-16 h-16 rounded-3xl bg-rose-100 text-rose-600 mx-auto flex items-center justify-center mb-3">
        <i data-lucide="alert-octagon" class="w-8 h-8"></i>
      </div>
      <h4 class="font-display font-black text-xl text-slate-900">Permanent Account Erasure</h4>
      <p class="text-xs text-rose-600 font-bold mt-1">This action is irreversible</p>
    </div>

    <div class="p-4 bg-rose-50 rounded-2xl border border-rose-200 text-xs text-rose-900 leading-relaxed mb-4">
      <strong>⚠️ Warning:</strong> Their total information will be erased. It cannot be recovered again. All customer details, daily milk collection records, rate setups, and billing history will be permanently deleted from the database.
    </div>

    <label class="flex items-start gap-3 p-3 bg-slate-50 rounded-xl border border-slate-200 cursor-pointer mb-5">
      <input type="checkbox" id="chkAgreeDeleteAccount" onchange="toggleDeleteAccountButton(this.checked)" class="mt-0.5 rounded text-rose-600 focus:ring-rose-500 w-4 h-4">
      <span class="text-xs text-slate-700 font-semibold select-none">
        I agree to the terms and confirm that my total information will be permanently erased and cannot be recovered again.
      </span>
    </label>

    <div class="flex gap-2.5">
      <button type="button" onclick="closeDeleteTermsModal()" class="w-1/3 px-4 py-3 border border-slate-300 rounded-xl text-xs font-bold text-slate-600 hover:bg-slate-100">
        Cancel
      </button>
      <button type="button" id="btnConfirmDeleteAccount" disabled onclick="executePermanentAccountDeletion()" class="w-2/3 bg-rose-600 opacity-50 cursor-not-allowed hover:bg-rose-700 text-white rounded-xl text-xs font-black py-3 shadow-lg shadow-rose-700/20 transition flex items-center justify-center gap-1.5">
        <i data-lucide="trash-2" class="w-4 h-4"></i> Permanently Delete
      </button>
    </div>
  </div>
</div>
"""

# Insert new modals before the closing toast notification / scripts
if '<!-- TOAST NOTIFICATION -->' in html:
    html = html.replace('<!-- TOAST NOTIFICATION -->', new_modals_html + '\n<!-- TOAST NOTIFICATION -->', 1)
    with open('static/index.html', 'w', encoding='utf-8') as f:
        f.write(html)
    print("Added new modals to static/index.html")
else:
    print("WARNING: TOAST NOTIFICATION not found in index.html")
