# 1. Update static/styles.css with customer subtab active button styles
with open('static/styles.css', 'r', encoding='utf-8') as f:
    css = f.read()

subtab_css = """
/* ============================================================== */
/* CUSTOMER MANAGEMENT SUBTABS SOLID GREEN THEME (USER REQ #2)    */
/* ============================================================== */
.csub-tab-btn {
  cursor: pointer;
  outline: none;
  font-weight: 700;
  transition: all 0.15s ease-in-out;
}

.csub-tab-btn.active {
  background-color: #059669 !important; /* solid vibrant emerald-600 */
  color: #ffffff !important;
  border: 1px solid #059669 !important;
  box-shadow: 0 4px 6px -1px rgba(5, 150, 105, 0.25), 0 2px 4px -2px rgba(5, 150, 105, 0.2) !important;
}

.csub-tab-btn.active i,
.csub-tab-btn.active svg,
.csub-tab-btn.active span {
  color: #ffffff !important;
  stroke: #ffffff !important;
}

.csub-tab-btn:not(.active) {
  background-color: #ffffff !important;
  color: #334155 !important;
  border: 1px solid #e2e8f0 !important;
}

.csub-tab-btn:not(.active):hover {
  background-color: #ecfdf5 !important;
  border-color: #a7f3d0 !important;
  color: #065f46 !important;
}

.csub-tab-btn:not(.active) i,
.csub-tab-btn:not(.active) svg {
  color: #059669 !important;
  stroke: #059669 !important;
}
"""

if 'CUSTOMER MANAGEMENT SUBTABS SOLID GREEN THEME' not in css:
    css = css + '\n' + subtab_css
    with open('static/styles.css', 'w', encoding='utf-8') as f:
        f.write(css)
    print("Updated static/styles.css with solid green subtab styling.")

# 2. Update Add Customer Modal in static/index.html
with open('static/index.html', 'r', encoding='utf-8') as f:
    html = f.read()

# Update subtab buttons in index.html to clean classes
old_subtab_markup = """            <button onclick="switchCustomerSubtab('cust-subtab-directory')" id="csubBtn-directory" class="csub-tab-btn active px-5 py-2.5 rounded-2xl bg-emerald-600 text-white font-bold text-sm shadow-sm transition flex items-center gap-2">
              <i data-lucide="users" class="w-4 h-4"></i> Customers List
            </button>

            <button onclick="switchCustomerSubtab('cust-subtab-monthly')" id="csubBtn-monthly" class="csub-tab-btn px-5 py-2.5 rounded-2xl bg-white hover:bg-emerald-50 text-slate-700 font-bold text-sm border border-slate-200 transition flex items-center gap-2">
              <i data-lucide="file-spreadsheet" class="w-4 h-4 text-emerald-600"></i> Monthly Billing System
            </button>

            <button onclick="switchCustomerSubtab('cust-subtab-payments')" id="csubBtn-payments" class="csub-tab-btn px-5 py-2.5 rounded-2xl bg-white hover:bg-emerald-50 text-slate-700 font-bold text-sm border border-slate-200 transition flex items-center gap-2">
              <i data-lucide="credit-card" class="w-4 h-4 text-teal-600"></i> Payment Management
            </button>"""

new_subtab_markup = """            <button onclick="switchCustomerSubtab('cust-subtab-directory')" id="csubBtn-directory" class="csub-tab-btn active px-5 py-2.5 rounded-2xl font-bold text-sm transition flex items-center gap-2">
              <i data-lucide="users" class="w-4 h-4"></i> <span>Customers List</span>
            </button>

            <button onclick="switchCustomerSubtab('cust-subtab-monthly')" id="csubBtn-monthly" class="csub-tab-btn px-5 py-2.5 rounded-2xl font-bold text-sm transition flex items-center gap-2">
              <i data-lucide="file-spreadsheet" class="w-4 h-4"></i> <span>Monthly Billing System</span>
            </button>

            <button onclick="switchCustomerSubtab('cust-subtab-payments')" id="csubBtn-payments" class="csub-tab-btn px-5 py-2.5 rounded-2xl font-bold text-sm transition flex items-center gap-2">
              <i data-lucide="credit-card" class="w-4 h-4"></i> <span>Payment Management</span>
            </button>"""

if old_subtab_markup in html:
    html = html.replace(old_subtab_markup, new_subtab_markup, 1)

# Update Add Customer modal
old_add_cust_modal = """      <div class="text-center mb-6">
        <div class="w-14 h-14 rounded-2xl bg-orange-100 text-orange-700 mx-auto flex items-center justify-center mb-2 shadow-sm">
          <i data-lucide="user-plus" class="w-7 h-7"></i>
        </div>
        <h3 class="font-display font-black text-2xl text-slate-900" id="custModalTitle">Add New Customer</h3>
        
        <!-- Auto Generated Customer ID & Date Badge -->
        <div class="mt-3 inline-flex items-center gap-2 bg-orange-50 border border-orange-200 px-3.5 py-1.5 rounded-full text-xs font-bold text-orange-900">
          <span>Auto Customer ID:</span>
          <span id="custAutoIdBadge" class="font-mono bg-orange-600 text-white px-2 py-0.5 rounded font-black">A0</span>
          <span class="text-slate-400">&bull;</span>
          <span class="text-slate-600">Today's Date</span>
        </div>
      </div>

      <form id="customerForm" onsubmit="handleCustomerFormSubmit(event)" class="space-y-4 text-sm">
        <input type="hidden" id="custFormId" value="">
        <input type="hidden" id="custFormCode" value="">
        <input type="hidden" id="custFormRegDate" value="">
        <input type="hidden" id="custFormPrice" value="60.0">

        <div>
          <label class="block font-extrabold text-slate-700 mb-1.5">Customer Full Name *</label>
          <input type="text" id="custFormName" required placeholder="Enter customer name" class="w-full bg-slate-50 border border-slate-300 rounded-2xl px-4 py-3 font-bold text-slate-900 focus:ring-2 focus:ring-orange-500 text-base">
        </div>

        <div>
          <label class="block font-extrabold text-slate-700 mb-1.5">Mobile Number *</label>
          <input type="tel" id="custFormPhone" required placeholder="10-digit mobile number" class="w-full bg-slate-50 border border-slate-300 rounded-2xl px-4 py-3 font-bold text-slate-900 focus:ring-2 focus:ring-orange-500 text-base">
        </div>

        <button type="submit" class="w-full bg-gradient-to-r from-orange-600 to-amber-600 hover:from-orange-500 hover:to-amber-500 text-white font-black py-4 rounded-2xl shadow-lg transition flex items-center justify-center gap-2 text-base mt-2">
          <i data-lucide="check-circle" class="w-5 h-5"></i> Add Customer
        </button>
      </form>"""

new_add_cust_modal = """      <div class="text-center mb-6">
        <div class="w-14 h-14 rounded-2xl bg-emerald-100 text-emerald-700 mx-auto flex items-center justify-center mb-2 shadow-sm">
          <i data-lucide="user-plus" class="w-7 h-7"></i>
        </div>
        <h3 class="font-display font-black text-2xl text-slate-900" id="custModalTitle">Add New Customer</h3>
        
        <!-- Auto Generated Customer ID & Date Badge (Green Theme) -->
        <div class="mt-3 inline-flex items-center gap-2 bg-emerald-50 border border-emerald-200 px-3.5 py-1.5 rounded-full text-xs font-bold text-emerald-900">
          <span>Auto Customer ID:</span>
          <span id="custAutoIdBadge" class="font-mono bg-emerald-600 text-white px-2 py-0.5 rounded font-black">A0</span>
          <span class="text-slate-400">&bull;</span>
          <span class="text-slate-600">Today's Date</span>
        </div>
      </div>

      <form id="customerForm" onsubmit="handleCustomerFormSubmit(event)" class="space-y-4 text-sm">
        <input type="hidden" id="custFormId" value="">
        <input type="hidden" id="custFormCode" value="">
        <input type="hidden" id="custFormRegDate" value="">
        <input type="hidden" id="custFormPrice" value="60.0">

        <div>
          <label class="block font-extrabold text-slate-700 mb-1.5">Customer Full Name *</label>
          <input type="text" id="custFormName" required placeholder="Enter customer name" class="w-full bg-slate-50 border border-slate-300 rounded-2xl px-4 py-3 font-bold text-slate-900 focus:ring-2 focus:ring-emerald-500 text-base">
        </div>

        <div>
          <label class="block font-extrabold text-slate-700 mb-1.5">Mobile Number *</label>
          <input type="tel" id="custFormPhone" required placeholder="10-digit mobile number" class="w-full bg-slate-50 border border-slate-300 rounded-2xl px-4 py-3 font-bold text-slate-900 focus:ring-2 focus:ring-emerald-500 text-base">
        </div>

        <button type="submit" id="custSubmitBtn" class="w-full bg-gradient-to-r from-emerald-600 to-green-600 hover:from-emerald-500 hover:to-green-500 text-white font-black py-4 rounded-2xl shadow-lg shadow-emerald-700/20 transition flex items-center justify-center gap-2 text-base mt-2">
          <i data-lucide="check-circle" class="w-5 h-5"></i> <span>Add Customer</span>
        </button>
      </form>"""

if old_add_cust_modal in html:
    html = html.replace(old_add_cust_modal, new_add_cust_modal, 1)

with open('static/index.html', 'w', encoding='utf-8') as f:
    f.write(html)
print("Updated static/index.html with green Add Customer modal and subtabs.")

# 3. Update static/app.js switchCustomerSubtab()
with open('static/app.js', 'r', encoding='utf-8') as f:
    app_js = f.read()

old_switch_subtab = """function switchCustomerSubtab(subtabId) {
  playSound('click');

  // Hide all subtab contents
  document.querySelectorAll('.csub-content').forEach(el => {
    el.classList.add('hidden');
  });

  // Reset all subtab buttons to default inactive style
  document.querySelectorAll('.csub-tab-btn').forEach(btn => {
    btn.classList.remove('active', 'bg-emerald-600', 'bg-orange-600', 'text-white', 'shadow-sm', 'border-emerald-600', 'border-orange-600');
    btn.classList.add('bg-white', 'text-slate-700', 'border', 'border-slate-200');
  });

  // Show target subtab
  const target = document.getElementById(subtabId);
  if (target) {
    target.classList.remove('hidden');
  }

  // Highlight active button
  const btnMap = {
    'cust-subtab-directory': 'csubBtn-directory',
    'cust-subtab-monthly': 'csubBtn-monthly',
    'cust-subtab-payments': 'csubBtn-payments'
  };

  const btnId = btnMap[subtabId];
  if (btnId) {
    const activeBtn = document.getElementById(btnId);
    if (activeBtn) {
      activeBtn.classList.remove('bg-white', 'text-slate-700', 'border-slate-200');
      activeBtn.classList.add('active', 'bg-emerald-600', 'text-white', 'shadow-sm', 'border-emerald-600');
    }
  }

  // Load relevant data for the selected subtab
  if (subtabId === 'cust-subtab-directory') {
    loadCustomersTable();
  } else if (subtabId === 'cust-subtab-monthly') {
    loadMonthlyMasterBilling();
  } else if (subtabId === 'cust-subtab-payments') {
    loadPaymentsTable();
  }

  if (window.lucide) window.lucide.createIcons();
}"""

new_switch_subtab = """function switchCustomerSubtab(subtabId) {
  playSound('click');

  // Hide all subtab contents
  document.querySelectorAll('.csub-content').forEach(el => {
    el.classList.add('hidden');
  });

  // Reset all subtab buttons (CSS .csub-tab-btn handles inactive styling)
  document.querySelectorAll('.csub-tab-btn').forEach(btn => {
    btn.classList.remove('active');
  });

  // Show target subtab
  const target = document.getElementById(subtabId);
  if (target) {
    target.classList.remove('hidden');
  }

  // Highlight active button with .active class (solid emerald green #059669)
  const btnMap = {
    'cust-subtab-directory': 'csubBtn-directory',
    'cust-subtab-monthly': 'csubBtn-monthly',
    'cust-subtab-payments': 'csubBtn-payments'
  };

  const btnId = btnMap[subtabId];
  if (btnId) {
    const activeBtn = document.getElementById(btnId);
    if (activeBtn) {
      activeBtn.classList.add('active');
    }
  }

  // Load relevant data for the selected subtab
  if (subtabId === 'cust-subtab-directory') {
    loadCustomersTable();
  } else if (subtabId === 'cust-subtab-monthly') {
    loadMonthlyMasterBilling();
  } else if (subtabId === 'cust-subtab-payments') {
    loadPaymentsTable();
  }

  if (window.lucide) window.lucide.createIcons();
}"""

if old_switch_subtab in app_js:
    app_js = app_js.replace(old_switch_subtab, new_switch_subtab, 1)
    with open('static/app.js', 'w', encoding='utf-8') as f:
        f.write(app_js)
    print("Updated static/app.js switchCustomerSubtab().")
else:
    print("WARNING: old_switch_subtab not matched in static/app.js")
