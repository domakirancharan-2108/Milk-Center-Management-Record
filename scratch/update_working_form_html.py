with open('static/index.html', 'r', encoding='utf-8') as f:
    html = f.read()

# Replace the dropdown button and dropdown menu with the Actions Form toggle button
old_actions_btn_block = """          <!-- Actions Dropdown (User Req #3) -->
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
          </div>"""

new_actions_btn_block = """          <!-- Actions Button (Toggles Inline Working Form) -->
          <button type="button" onclick="toggleCustomerActionsForm()" id="cdmActionsToggleBtn" class="px-4 py-2.5 bg-slate-900 hover:bg-slate-800 text-white rounded-xl text-xs font-extrabold transition flex items-center gap-1.5 shadow-md shadow-slate-900/20 border border-slate-700">
            <i data-lucide="shield-alert" class="w-4 h-4 text-amber-400"></i>
            <span>Actions</span>
            <span id="cdmActionsChevron" class="text-[10px] text-slate-400">▾</span>
          </button>"""

if old_actions_btn_block in html:
    html = html.replace(old_actions_btn_block, new_actions_btn_block, 1)
    print("Replaced dropdown with Actions working form toggle button in index.html")
else:
    print("WARNING: old_actions_btn_block not found in index.html")

# Insert the complete Customer Actions Working Form directly below cdmEditFormContainer
actions_working_form = """
      <!-- ============================================================== -->
      <!-- INLINE CUSTOMER ACTIONS WORKING FORM (USER REQ #3)             -->
      <!-- ============================================================== -->
      <div id="cdmActionsFormContainer" class="hidden p-5 sm:p-6 bg-slate-950 text-white rounded-3xl border border-slate-800 shadow-2xl space-y-5 animate-in fade-in duration-200">
        <div class="flex flex-wrap items-center justify-between pb-3 border-b border-slate-800/80 gap-2">
          <div class="flex items-center gap-3">
            <div class="w-10 h-10 rounded-2xl bg-amber-500/20 text-amber-400 flex items-center justify-center border border-amber-500/30">
              <i data-lucide="shield-alert" class="w-5 h-5"></i>
            </div>
            <div>
              <h4 class="font-display font-extrabold text-base text-white">Customer Actions Form</h4>
              <p class="text-xs text-slate-400">Perform record resets, range clearances, payment deletions, or customer deletion</p>
            </div>
          </div>
          <button type="button" onclick="toggleCustomerActionsForm()" class="text-xs text-slate-400 hover:text-white px-3 py-1.5 bg-white/10 hover:bg-white/20 rounded-xl transition font-bold">
            Close Panel ✕
          </button>
        </div>

        <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
          <!-- 1. CLEAR DATA OF CUSTOMIZED DATE RANGE -->
          <div class="p-4 bg-slate-900/90 rounded-2xl border border-slate-800 space-y-3">
            <div class="flex items-center gap-2 text-amber-400 font-extrabold text-xs">
              <i data-lucide="calendar-range" class="w-4 h-4"></i>
              <span>1. Clear Data of Customized Date Range</span>
            </div>
            <p class="text-[11px] text-slate-400">
              Erase all daily milk deliveries recorded for this customer between From Date and To Date:
            </p>
            <div class="grid grid-cols-2 gap-2 text-xs">
              <div>
                <label class="block text-[11px] font-bold text-slate-400 mb-1">From Date</label>
                <input type="date" id="cdmActionFromDate" class="w-full bg-slate-950 border border-slate-700 rounded-xl px-3 py-2 text-white font-bold text-xs focus:ring-2 focus:ring-amber-500">
              </div>
              <div>
                <label class="block text-[11px] font-bold text-slate-400 mb-1">To Date</label>
                <input type="date" id="cdmActionToDate" class="w-full bg-slate-950 border border-slate-700 rounded-xl px-3 py-2 text-white font-bold text-xs focus:ring-2 focus:ring-amber-500">
              </div>
            </div>
            <button type="button" onclick="executeActionClearRange()" class="w-full py-2.5 px-4 bg-gradient-to-r from-amber-600 to-amber-700 hover:from-amber-500 hover:to-amber-600 text-white font-extrabold rounded-xl text-xs transition shadow-md flex items-center justify-center gap-1.5">
              <i data-lucide="calendar-x" class="w-4 h-4"></i> Clear Range Milk Records
            </button>
          </div>

          <!-- 2. DELETION OF ALREADY RECORDED PAYMENTS -->
          <div class="p-4 bg-slate-900/90 rounded-2xl border border-slate-800 space-y-3">
            <div class="flex items-center gap-2 text-teal-400 font-extrabold text-xs">
              <i data-lucide="receipt" class="w-4 h-4"></i>
              <span>2. Deletion of Already Recorded Payments</span>
            </div>
            <p class="text-[11px] text-slate-400">
              Enter customized amount to reverse, or pick a specific transaction below:
            </p>
            <div class="flex gap-2">
              <input type="number" step="0.01" id="cdmActionDeleteAmount" placeholder="Enter amount (₹)" class="w-full bg-slate-950 border border-slate-700 rounded-xl px-3 py-2 text-white font-bold text-xs focus:ring-2 focus:ring-teal-500">
              <button type="button" onclick="executeActionDeletePaymentAmount()" class="shrink-0 px-4 py-2 bg-teal-600 hover:bg-teal-500 text-white font-extrabold rounded-xl text-xs transition shadow-md">
                Delete Amount
              </button>
            </div>
            <!-- Collapsible Payment History for this customer -->
            <div class="pt-1">
              <button type="button" onclick="toggleActionPaymentsList()" class="text-[11px] text-teal-400 hover:text-teal-300 font-bold flex items-center gap-1">
                <i data-lucide="list" class="w-3.5 h-3.5"></i>
                <span id="cdmActionPayToggleLabel">View Recorded Payments List ▾</span>
              </button>
              <div id="cdmActionPaymentsContainer" class="hidden mt-2 space-y-1.5 max-h-36 overflow-y-auto pr-1"></div>
            </div>
          </div>

          <!-- 3. CLEAR TOTAL DATA -->
          <div class="p-4 bg-slate-900/90 rounded-2xl border border-slate-800 space-y-3">
            <div class="flex items-center gap-2 text-amber-400 font-extrabold text-xs">
              <i data-lucide="refresh-cw" class="w-4 h-4"></i>
              <span>3. Clear Total Data</span>
            </div>
            <p class="text-[11px] text-slate-400">
              Resets all delivery entries and payments for this customer to ₹0. Customer profile is retained:
            </p>
            <button type="button" onclick="executeActionClearTotal()" class="w-full py-2.5 px-4 bg-amber-950/60 hover:bg-amber-900 border border-amber-600/70 text-amber-200 hover:text-white font-extrabold rounded-xl text-xs transition flex items-center justify-center gap-1.5 shadow-md">
              <i data-lucide="rotate-ccw" class="w-4 h-4"></i> Clear Total Customer Records
            </button>
          </div>

          <!-- 4. PERMANENT DELETE CUSTOMER -->
          <div class="p-4 bg-rose-950/40 rounded-2xl border border-rose-900/60 space-y-3">
            <div class="flex items-center gap-2 text-rose-400 font-extrabold text-xs">
              <i data-lucide="trash-2" class="w-4 h-4"></i>
              <span>4. Permanent Delete Customer</span>
            </div>
            <p class="text-[11px] text-slate-400">
              Completely erase this customer and all their transaction history from the system:
            </p>
            <button type="button" onclick="executeActionPermanentDelete()" class="w-full py-2.5 px-4 bg-gradient-to-r from-rose-600 to-red-700 hover:from-rose-500 hover:to-red-600 text-white font-black rounded-xl text-xs transition flex items-center justify-center gap-1.5 shadow-lg shadow-rose-950">
              <i data-lucide="trash-2" class="w-4 h-4"></i> Permanent Delete Customer
            </button>
          </div>
        </div>
      </div>
"""

# Place right after </form>\n      </div> (end of cdmEditFormContainer)
edit_form_close = """          <div class="sm:col-span-3 flex justify-end gap-2 pt-2">
            <button type="submit" class="bg-orange-600 hover:bg-orange-700 text-white font-bold px-6 py-2 rounded-xl text-xs transition">
              Save Changes
            </button>
          </div>
        </form>
      </div>"""

if edit_form_close in html:
    html = html.replace(edit_form_close, edit_form_close + '\n' + actions_working_form, 1)
    print("Inserted cdmActionsFormContainer in index.html")
else:
    print("WARNING: edit_form_close not found in index.html")

with open('static/index.html', 'w', encoding='utf-8') as f:
    f.write(html)
