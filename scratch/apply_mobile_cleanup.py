import re

# 1. Update static/styles.css
with open('static/styles.css', 'r', encoding='utf-8') as f:
    css_content = f.read()

old_mobile_css = """/* Mobile Compress Ratio: compact layout, optimized touch targets, zero horizontal overflow */
@media (max-width: 640px) {
  body, html {
    overflow-x: hidden;
    width: 100%;
    -webkit-text-size-adjust: 100%;
    font-size: 14px;
  }

  /* Compact inputs on mobile so buttons and tables fit cleanly */
  input, select, textarea {
    font-size: 14px !important;
  }

  .daily-entry-input {
    padding: 0.35rem 0.45rem !important;
    font-size: 13px !important;
    min-width: 68px;
  }

  .app-view {
    padding-left: 0.15rem !important;
    padding-right: 0.15rem !important;
  }

  /* Compress headings, cards & tables on phone screens */
  main h2 {
    font-size: 1.15rem !important;
    line-height: 1.4rem !important;
  }

  main .rounded-3xl {
    border-radius: 1.1rem !important;
  }

  #dailyEntryTable th,
  #dailyEntryTable td {
    padding: 0.45rem 0.35rem !important;
    font-size: 0.72rem !important;
  }

  .csub-tab-btn {
    padding: 0.45rem 0.65rem !important;
    font-size: 0.72rem !important;
    border-radius: 0.85rem !important;
  }

  /* Compress modal paddings on small phones */
  .modal-backdrop > div {
    padding: 0.9rem !important;
    border-radius: 1.35rem !important;
    margin-top: 0.5rem !important;
    margin-bottom: 0.5rem !important;
  }

  /* Table horizontally scrollable without breaking page container */
  .mobile-table-scroll {
    overflow-x: auto;
    -webkit-overflow-scrolling: touch;
  }
}"""

new_mobile_css = """/* Mobile Compress Ratio: compact layout, optimized touch targets, zero horizontal overflow */
@media (max-width: 640px) {
  body, html {
    overflow-x: hidden;
    width: 100%;
    -webkit-text-size-adjust: 100%;
    font-size: 14px;
  }

  /* Compact inputs on mobile, prevent iOS zoom-in glitch */
  input, select, textarea {
    font-size: 14px !important;
  }
  input:focus, select:focus, textarea:focus {
    font-size: 16px !important;
  }

  .daily-entry-input {
    padding: 0.35rem 0.45rem !important;
    font-size: 13px !important;
    min-width: 64px;
  }

  .app-view {
    padding-left: 0.1rem !important;
    padding-right: 0.1rem !important;
  }

  /* Compress headings, cards & tables on phone screens */
  main h2 {
    font-size: 1.15rem !important;
    line-height: 1.4rem !important;
  }

  main .rounded-3xl {
    border-radius: 1.1rem !important;
  }

  #dailyEntryTable th,
  #dailyEntryTable td {
    padding: 0.45rem 0.35rem !important;
    font-size: 0.75rem !important;
  }

  .csub-tab-btn {
    padding: 0.45rem 0.35rem !important;
    font-size: 0.7rem !important;
    border-radius: 0.75rem !important;
  }

  /* Compress modal paddings on small phones */
  .modal-backdrop {
    padding: 0.35rem !important;
  }

  .modal-backdrop > div {
    padding: 0.85rem !important;
    border-radius: 1.25rem !important;
    margin-top: 0.25rem !important;
    margin-bottom: 0.25rem !important;
    max-height: 94vh !important;
    width: 100% !important;
  }

  /* Table horizontally scrollable without breaking page container */
  .mobile-table-scroll {
    overflow-x: auto;
    -webkit-overflow-scrolling: touch;
  }

  /* Bottom navigation bar active styling */
  .mobile-nav-item.active {
    color: #059669 !important;
  }
  .mobile-nav-item.active svg {
    stroke: #059669 !important;
  }
}"""

if old_mobile_css in css_content:
    css_content = css_content.replace(old_mobile_css, new_mobile_css)
    with open('static/styles.css', 'w', encoding='utf-8') as f:
        f.write(css_content)
    print("Updated static/styles.css")
else:
    print("WARNING: Could not find exact old_mobile_css block in static/styles.css")

# 2. Update static/index.html
with open('static/index.html', 'r', encoding='utf-8') as f:
    html_content = f.read()

# Update main padding for bottom navigation
html_content = html_content.replace(
    '<main class="flex-1 min-w-0 p-2.5 sm:p-7 space-y-4 sm:space-y-6">',
    '<main class="flex-1 min-w-0 p-2.5 sm:p-7 space-y-4 sm:space-y-6 pb-24 lg:pb-6">'
)

# Update dailyEntryTable header (# hidden sm:table-cell, Rate hidden md:table-cell)
old_th_block = """                <tr>
                  <th class="py-2 sm:py-3.5 px-1.5 sm:px-3.5 w-8 sm:w-14 text-center">#</th>
                  <th class="py-2 sm:py-3.5 px-1.5 sm:px-3 w-16 sm:w-32">ID</th>
                  <th class="py-2 sm:py-3.5 px-2 sm:px-4">Name</th>
                  <th class="py-2 sm:py-3.5 px-1.5 sm:px-4 sm:w-60">Amount (₹)</th>
                  <th class="py-2 sm:py-3.5 px-1.5 sm:px-4 sm:w-48 text-right">Qty (L)</th>
                  <th class="py-2 sm:py-3.5 px-1.5 sm:px-3 sm:w-32 text-center">Rate</th>
                </tr>"""

new_th_block = """                <tr>
                  <th class="py-2 sm:py-3.5 px-1.5 sm:px-3.5 w-8 sm:w-14 text-center hidden sm:table-cell">#</th>
                  <th class="py-2 sm:py-3.5 px-1.5 sm:px-3 w-16 sm:w-32">ID</th>
                  <th class="py-2 sm:py-3.5 px-2 sm:px-4">Name</th>
                  <th class="py-2 sm:py-3.5 px-1.5 sm:px-4 sm:w-60">Amount (₹)</th>
                  <th class="py-2 sm:py-3.5 px-1.5 sm:px-4 sm:w-48 text-right">Qty (L)</th>
                  <th class="py-2 sm:py-3.5 px-1.5 sm:px-3 sm:w-32 text-center hidden md:table-cell">Rate</th>
                </tr>"""

if old_th_block in html_content:
    html_content = html_content.replace(old_th_block, new_th_block)
    print("Updated dailyEntryTable headers in static/index.html")
else:
    print("WARNING: Could not find exact old_th_block in static/index.html")

# Update customer management subtabs to grid on mobile
old_csub_tabs = """          <!-- STREAMLINED CUSTOMER SUBTABS (3 CLEAN TABS) -->
          <div class="flex flex-wrap items-center gap-1.5 sm:gap-2 pt-2 border-t border-slate-100">
            
            <button onclick="switchCustomerSubtab('cust-subtab-directory')" id="csubBtn-directory" class="csub-tab-btn active px-3 sm:px-5 py-2 sm:py-2.5 rounded-xl sm:rounded-2xl font-bold text-xs sm:text-sm transition flex items-center gap-1.5">
              <i data-lucide="users" class="w-3.5 h-3.5 sm:w-4 sm:h-4"></i> <span>Customers List</span>
            </button>

            <button onclick="switchCustomerSubtab('cust-subtab-monthly')" id="csubBtn-monthly" class="csub-tab-btn px-3 sm:px-5 py-2 sm:py-2.5 rounded-xl sm:rounded-2xl font-bold text-xs sm:text-sm transition flex items-center gap-1.5">
              <i data-lucide="file-spreadsheet" class="w-3.5 h-3.5 sm:w-4 sm:h-4"></i> <span>Monthly Billing</span>
            </button>

            <button onclick="switchCustomerSubtab('cust-subtab-payments')" id="csubBtn-payments" class="csub-tab-btn px-3 sm:px-5 py-2 sm:py-2.5 rounded-xl sm:rounded-2xl font-bold text-xs sm:text-sm transition flex items-center gap-1.5">
              <i data-lucide="credit-card" class="w-3.5 h-3.5 sm:w-4 sm:h-4"></i> <span>Payments</span>
            </button>

          </div>"""

new_csub_tabs = """          <!-- STREAMLINED CUSTOMER SUBTABS (3 CLEAN TABS) -->
          <div class="grid grid-cols-3 sm:flex sm:flex-wrap items-center gap-1 sm:gap-2 pt-2 border-t border-slate-100">
            
            <button onclick="switchCustomerSubtab('cust-subtab-directory')" id="csubBtn-directory" class="csub-tab-btn active px-1.5 sm:px-5 py-2 sm:py-2.5 rounded-xl sm:rounded-2xl font-bold text-[11px] sm:text-sm transition flex items-center justify-center gap-1 sm:gap-1.5 text-center">
              <i data-lucide="users" class="w-3.5 h-3.5 sm:w-4 sm:h-4"></i> <span class="truncate">Customers</span>
            </button>

            <button onclick="switchCustomerSubtab('cust-subtab-monthly')" id="csubBtn-monthly" class="csub-tab-btn px-1.5 sm:px-5 py-2 sm:py-2.5 rounded-xl sm:rounded-2xl font-bold text-[11px] sm:text-sm transition flex items-center justify-center gap-1 sm:gap-1.5 text-center">
              <i data-lucide="file-spreadsheet" class="w-3.5 h-3.5 sm:w-4 sm:h-4"></i> <span class="truncate">Monthly</span>
            </button>

            <button onclick="switchCustomerSubtab('cust-subtab-payments')" id="csubBtn-payments" class="csub-tab-btn px-1.5 sm:px-5 py-2 sm:py-2.5 rounded-xl sm:rounded-2xl font-bold text-[11px] sm:text-sm transition flex items-center justify-center gap-1 sm:gap-1.5 text-center">
              <i data-lucide="credit-card" class="w-3.5 h-3.5 sm:w-4 sm:h-4"></i> <span class="truncate">Payments</span>
            </button>

          </div>"""

if old_csub_tabs in html_content:
    html_content = html_content.replace(old_csub_tabs, new_csub_tabs)
    print("Updated customer subtabs in static/index.html")
else:
    print("WARNING: Could not find exact old_csub_tabs in static/index.html")

# Update customer details modal action buttons (Edit, Pay, Actions)
old_cdm_actions = """        <!-- Quick Action Buttons -->
        <div class="flex flex-wrap items-center gap-2">
          <button onclick="toggleCustomerEditForm()" class="px-4 py-2.5 bg-slate-100 hover:bg-slate-200 text-slate-800 rounded-xl text-xs font-bold transition flex items-center gap-1.5">
            <i data-lucide="edit-2" class="w-4 h-4 text-amber-600"></i> Edit Customer
          </button>
          <button onclick="openPaymentForActiveCustomer()" class="px-4 py-2.5 bg-emerald-600 hover:bg-emerald-700 text-white rounded-xl text-xs font-bold transition flex items-center gap-1.5 shadow-sm">
            <i data-lucide="credit-card" class="w-4 h-4"></i> Record Payment
          </button>
          
          <!-- Actions Button (Toggles Inline Working Form) -->
          <button type="button" onclick="toggleCustomerActionsForm()" id="cdmActionsToggleBtn" class="px-4 py-2.5 bg-slate-100 hover:bg-slate-200 text-slate-800 rounded-xl text-xs font-bold transition flex items-center gap-1.5 border border-slate-200">
            <i data-lucide="shield-alert" class="w-4 h-4 text-amber-600"></i>
            <span>Actions</span>
            <span id="cdmActionsChevron" class="text-[10px] text-slate-500">▾</span>
          </button>
        </div>"""

new_cdm_actions = """        <!-- Quick Action Buttons -->
        <div class="grid grid-cols-3 sm:flex items-center gap-1.5 sm:gap-2 w-full sm:w-auto">
          <button onclick="toggleCustomerEditForm()" class="px-2 sm:px-4 py-2 sm:py-2.5 bg-slate-100 hover:bg-slate-200 text-slate-800 rounded-xl text-xs font-bold transition flex items-center justify-center gap-1 sm:gap-1.5">
            <i data-lucide="edit-2" class="w-3.5 h-3.5 sm:w-4 sm:h-4 text-amber-600"></i> <span class="truncate">Edit</span>
          </button>
          <button onclick="openPaymentForActiveCustomer()" class="px-2 sm:px-4 py-2 sm:py-2.5 bg-emerald-600 hover:bg-emerald-700 text-white rounded-xl text-xs font-bold transition flex items-center justify-center gap-1 sm:gap-1.5 shadow-sm">
            <i data-lucide="credit-card" class="w-3.5 h-3.5 sm:w-4 sm:h-4"></i> <span class="truncate">Record Pay</span>
          </button>
          
          <!-- Actions Button (Toggles Inline Working Form) -->
          <button type="button" onclick="toggleCustomerActionsForm()" id="cdmActionsToggleBtn" class="px-2 sm:px-4 py-2 sm:py-2.5 bg-slate-100 hover:bg-slate-200 text-slate-800 rounded-xl text-xs font-bold transition flex items-center justify-center gap-1 sm:gap-1.5 border border-slate-200">
            <i data-lucide="shield-alert" class="w-3.5 h-3.5 sm:w-4 sm:h-4 text-amber-600"></i>
            <span class="truncate">Actions</span>
            <span id="cdmActionsChevron" class="text-[10px] text-slate-500">▾</span>
          </button>
        </div>"""

if old_cdm_actions in html_content:
    html_content = html_content.replace(old_cdm_actions, new_cdm_actions)
    print("Updated cdm actions in static/index.html")
else:
    print("WARNING: Could not find exact old_cdm_actions in static/index.html")

# Add Mobile Bottom Navigation Bar before </body>
bottom_nav_html = """  <!-- ============================================================== -->
  <!-- MOBILE BOTTOM STICKY NAVIGATION BAR (NATIVE APP FEEL)          -->
  <!-- ============================================================== -->
  <nav id="mobileBottomNav" class="lg:hidden fixed bottom-0 left-0 right-0 z-40 bg-white/95 backdrop-blur-md border-t border-slate-200 px-2 py-1.5 flex justify-around items-center shadow-lg">
    <button onclick="switchTab('daily-entry-view')" id="mobNav-daily" class="mobile-nav-item active flex flex-col items-center justify-center py-1 px-2 text-emerald-700 font-bold transition">
      <i data-lucide="clipboard-edit" class="w-5 h-5"></i>
      <span class="text-[10px] mt-0.5">Daily Entry</span>
    </button>
    <button onclick="switchTab('customers-view')" id="mobNav-customers" class="mobile-nav-item flex flex-col items-center justify-center py-1 px-2 text-slate-500 hover:text-emerald-700 font-bold transition">
      <i data-lucide="users" class="w-5 h-5"></i>
      <span class="text-[10px] mt-0.5">Customers</span>
    </button>
    <button onclick="switchTab('customers-view'); switchCustomerSubtab('cust-subtab-monthly')" id="mobNav-billing" class="mobile-nav-item flex flex-col items-center justify-center py-1 px-2 text-slate-500 hover:text-emerald-700 font-bold transition">
      <i data-lucide="file-spreadsheet" class="w-5 h-5"></i>
      <span class="text-[10px] mt-0.5">Billing</span>
    </button>
    <button onclick="switchTab('records-view')" id="mobNav-records" class="mobile-nav-item flex flex-col items-center justify-center py-1 px-2 text-slate-500 hover:text-emerald-700 font-bold transition">
      <i data-lucide="history" class="w-5 h-5"></i>
      <span class="text-[10px] mt-0.5">History</span>
    </button>
    <button onclick="openVendorProfileModal()" id="mobNav-profile" class="mobile-nav-item flex flex-col items-center justify-center py-1 px-2 text-slate-500 hover:text-emerald-700 font-bold transition">
      <i data-lucide="user-cog" class="w-5 h-5"></i>
      <span class="text-[10px] mt-0.5">Profile</span>
    </button>
  </nav>

</body>"""

if 'id="mobileBottomNav"' not in html_content:
    html_content = html_content.replace('</body>', bottom_nav_html)
    print("Added mobile bottom nav to static/index.html")

with open('static/index.html', 'w', encoding='utf-8') as f:
    f.write(html_content)

# 3. Update static/app.js
with open('static/app.js', 'r', encoding='utf-8') as f:
    js_content = f.read()

# Update renderDailyEntryTable in static/app.js:
# hide # on mobile, hide Rate on mobile
old_row_html = """        <td class="py-2 px-1.5 sm:py-3.5 sm:px-3.5 text-center font-bold text-slate-400 text-xs sm:text-sm">${idx + 1}</td>
        
        <td class="py-2 px-1.5 sm:py-3.5 sm:px-3 font-mono font-black text-emerald-800 text-xs sm:text-sm">
          <span class="bg-emerald-100 text-emerald-900 px-1.5 sm:px-2.5 py-0.5 sm:py-1 rounded-md sm:rounded-lg border border-emerald-300">
            ${c.customer_code}
          </span>
        </td>
        
        <td class="py-2 px-2 sm:py-3.5 sm:px-4 font-bold text-slate-900 text-xs sm:text-base leading-tight">
          ${c.customer_name}
        </td>
        
        <!-- Editable Amount Input (Required Primary Field) -->
        <td class="py-1.5 px-1.5 sm:py-3 sm:px-4">
          <div class="relative flex items-center">
            <span class="absolute left-2 sm:left-3 text-emerald-700 font-extrabold text-xs sm:text-base">₹</span>
            <input 
              type="number" 
              min="0" 
              step="1"
              ${disabledAttr}
              value="${c.current_amount > 0 ? c.current_amount : ''}" 
              placeholder="0" 
              data-custid="${c.customer_id}"
              data-rate="${rate}"
              oninput="handleDailyAmountInput(${c.customer_id})"
              class="daily-entry-input ${lockClass} w-full bg-white border border-slate-300 rounded-xl sm:rounded-2xl pl-5 sm:pl-8 pr-2 sm:pr-3 py-1.5 sm:py-2 text-xs sm:text-base text-slate-900 font-black shadow-sm focus:ring-2 focus:ring-emerald-500">
          </div>
        </td>

        <!-- Milk Quantity Display (Auto-calculated as per vendor rate) -->
        <td class="py-2 px-1.5 sm:py-3 sm:px-4 text-right whitespace-nowrap">
          <span id="rowQty-${c.customer_id}" class="font-mono font-black text-[11px] sm:text-sm px-2 sm:px-3 py-1 sm:py-1.5 rounded-lg sm:rounded-xl border ${
            hasEntry 
              ? 'text-teal-900 bg-teal-100 border-teal-300' 
              : 'text-slate-400 bg-slate-100 border-slate-200'
          }">
            ${calculatedQty > 0 ? calculatedQty.toFixed(2) + ' L' : '0.00 L'}
          </span>
        </td>

        <!-- Milk Rate Applied -->
        <td class="py-2 px-1.5 sm:py-3 sm:px-3 text-center whitespace-nowrap">
          <span class="text-[10px] sm:text-xs font-bold text-emerald-800 bg-emerald-50 px-1.5 sm:px-2.5 py-0.5 sm:py-1 rounded-md sm:rounded-lg border border-emerald-200">
            ₹${rate.toFixed(1)}
          </span>
        </td>"""

new_row_html = """        <td class="py-2 px-1.5 sm:py-3.5 sm:px-3.5 text-center font-bold text-slate-400 text-xs sm:text-sm hidden sm:table-cell">${idx + 1}</td>
        
        <td class="py-2 px-1.5 sm:py-3.5 sm:px-3 font-mono font-black text-emerald-800 text-xs sm:text-sm">
          <span class="bg-emerald-100 text-emerald-900 px-1.5 sm:px-2.5 py-0.5 sm:py-1 rounded-md sm:rounded-lg border border-emerald-300">
            ${c.customer_code}
          </span>
        </td>
        
        <td class="py-2 px-2 sm:py-3.5 sm:px-4 font-bold text-slate-900 text-xs sm:text-base leading-tight">
          ${c.customer_name}
        </td>
        
        <!-- Editable Amount Input (Required Primary Field) -->
        <td class="py-1.5 px-1.5 sm:py-3 sm:px-4">
          <div class="relative flex items-center">
            <span class="absolute left-2 sm:left-3 text-emerald-700 font-extrabold text-xs sm:text-base">₹</span>
            <input 
              type="number" 
              min="0" 
              step="1"
              ${disabledAttr}
              value="${c.current_amount > 0 ? c.current_amount : ''}" 
              placeholder="0" 
              data-custid="${c.customer_id}"
              data-rate="${rate}"
              oninput="handleDailyAmountInput(${c.customer_id})"
              class="daily-entry-input ${lockClass} w-full bg-white border border-slate-300 rounded-xl sm:rounded-2xl pl-5 sm:pl-8 pr-2 sm:pr-3 py-1.5 sm:py-2 text-xs sm:text-base text-slate-900 font-black shadow-sm focus:ring-2 focus:ring-emerald-500">
          </div>
        </td>

        <!-- Milk Quantity Display (Auto-calculated as per vendor rate) -->
        <td class="py-2 px-1.5 sm:py-3 sm:px-4 text-right whitespace-nowrap">
          <span id="rowQty-${c.customer_id}" class="font-mono font-black text-[11px] sm:text-sm px-2 sm:px-3 py-1 sm:py-1.5 rounded-lg sm:rounded-xl border ${
            hasEntry 
              ? 'text-teal-900 bg-teal-100 border-teal-300' 
              : 'text-slate-400 bg-slate-100 border-slate-200'
          }">
            ${calculatedQty > 0 ? calculatedQty.toFixed(2) + ' L' : '0.00 L'}
          </span>
        </td>

        <!-- Milk Rate Applied -->
        <td class="py-2 px-1.5 sm:py-3 sm:px-3 text-center whitespace-nowrap hidden md:table-cell">
          <span class="text-[10px] sm:text-xs font-bold text-emerald-800 bg-emerald-50 px-1.5 sm:px-2.5 py-0.5 sm:py-1 rounded-md sm:rounded-lg border border-emerald-200">
            ₹${rate.toFixed(1)}
          </span>
        </td>"""

if old_row_html in js_content:
    js_content = js_content.replace(old_row_html, new_row_html)
    print("Updated renderDailyEntryTable in static/app.js")
else:
    print("WARNING: Could not find exact old_row_html in static/app.js")

# Update switchTab in static/app.js to sync with mobile bottom nav
old_switch_tab = """  // Highlight tab button
  const activeBtn = document.getElementById(`tabBtn-${viewId}`);
  if (activeBtn) {
    activeBtn.classList.add('active', 'bg-emerald-100', 'text-emerald-950', 'border-emerald-300');
    activeBtn.classList.remove('text-slate-700');
  }"""

new_switch_tab = """  // Highlight tab button
  const activeBtn = document.getElementById(`tabBtn-${viewId}`);
  if (activeBtn) {
    activeBtn.classList.add('active', 'bg-emerald-100', 'text-emerald-950', 'border-emerald-300');
    activeBtn.classList.remove('text-slate-700');
  }

  // Highlight mobile bottom nav item
  document.querySelectorAll('.mobile-nav-item').forEach(item => {
    item.classList.remove('active', 'text-emerald-700');
    item.classList.add('text-slate-500');
  });
  let mobId = 'mobNav-daily';
  if (viewId === 'customers-view') mobId = 'mobNav-customers';
  else if (viewId === 'records-view') mobId = 'mobNav-records';
  const mobActive = document.getElementById(mobId);
  if (mobActive) {
    mobActive.classList.add('active', 'text-emerald-700');
    mobActive.classList.remove('text-slate-500');
  }"""

if old_switch_tab in js_content:
    js_content = js_content.replace(old_switch_tab, new_switch_tab)
    print("Updated switchTab in static/app.js")
else:
    print("WARNING: Could not find exact old_switch_tab in static/app.js")

# Also ensure lucide icons are initialized on mobile bottom nav
if "if (window.lucide) { lucide.createIcons(); }" not in js_content:
    js_content = js_content.replace(
        "if (viewId === 'records-view') {\n    loadDailyRecords();\n  }",
        "if (viewId === 'records-view') {\n    loadDailyRecords();\n  }\n  if (window.lucide) { lucide.createIcons(); }"
    )

with open('static/app.js', 'w', encoding='utf-8') as f:
    f.write(js_content)

print("All mobile layout cleanups applied successfully!")
