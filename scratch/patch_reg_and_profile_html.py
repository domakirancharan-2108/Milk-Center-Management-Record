with open('static/index.html', 'r', encoding='utf-8') as f:
    html = f.read()

# 1. Update Registration Form inputs in index.html
old_reg_username = """            <input type="text" id="regUsername" required placeholder="e.g. venkat_dairy" class="w-full bg-slate-50 border border-slate-300 rounded-2xl px-4 py-2.5 text-sm font-semibold focus:ring-2 focus:ring-emerald-400 focus:bg-white transition">"""
new_reg_username = """            <input type="text" id="regUsername" required maxlength="20" oninput="this.value = this.value.toLowerCase().replace(/[^a-z0-9_-]/g, '').slice(0, 20);" placeholder="e.g. venkat_dairy" class="w-full bg-slate-50 border border-slate-300 rounded-2xl px-4 py-2.5 text-sm font-semibold focus:ring-2 focus:ring-emerald-400 focus:bg-white transition font-mono">
            <span class="text-[10px] text-slate-500 mt-1 block">Lowercase letters, numbers, and _ or - only (max 20 chars)</span>"""

if old_reg_username in html:
    html = html.replace(old_reg_username, new_reg_username, 1)
    print("Updated regUsername in index.html")

old_reg_dairy = """            <input type="text" id="regDairyName" placeholder="e.g. Nagarjuna Sub-center" class="w-full bg-slate-50 border border-slate-300 rounded-2xl px-4 py-2.5 text-sm font-semibold focus:ring-2 focus:ring-emerald-400 focus:bg-white transition">"""
new_reg_dairy = """            <input type="text" id="regDairyName" maxlength="20" oninput="this.value = this.value.toUpperCase().replace(/[^A-Z0-9 ]/g, '').slice(0, 20);" placeholder="e.g. NAGARJUNA SUB-CENTER" class="w-full bg-slate-50 border border-slate-300 rounded-2xl px-4 py-2.5 text-sm font-bold focus:ring-2 focus:ring-emerald-400 focus:bg-white transition">
            <span class="text-[10px] text-slate-500 mt-1 block">Uppercase letters & numbers only, no special chars (max 20 chars)</span>"""

if old_reg_dairy in html:
    html = html.replace(old_reg_dairy, new_reg_dairy, 1)
    print("Updated regDairyName in index.html")

old_reg_fullname = """          <input type="text" id="regFullName" required placeholder="e.g. P. Venkat Rao" class="w-full bg-slate-50 border border-slate-300 rounded-2xl px-4 py-2.5 text-sm font-semibold focus:ring-2 focus:ring-emerald-400 focus:bg-white transition">"""
new_reg_fullname = """          <input type="text" id="regFullName" required maxlength="20" oninput="this.value = this.value.toUpperCase().replace(/[^A-Z ]/g, '').slice(0, 20);" placeholder="e.g. P VENKAT RAO" class="w-full bg-slate-50 border border-slate-300 rounded-2xl px-4 py-2.5 text-sm font-bold focus:ring-2 focus:ring-emerald-400 focus:bg-white transition">
          <span class="text-[10px] text-slate-500 mt-1 block">Uppercase letters and space only (max 20 chars)</span>"""

if old_reg_fullname in html:
    html = html.replace(old_reg_fullname, new_reg_fullname, 1)
    print("Updated regFullName in index.html")

old_reg_pass = """              <input type="password" id="regPassword" required placeholder="Enter password" class="w-full bg-slate-50 border border-slate-300 rounded-2xl px-4 py-2.5 pr-10 text-sm font-semibold focus:ring-2 focus:ring-emerald-400 focus:bg-white transition">"""
new_reg_pass = """              <input type="password" id="regPassword" required minlength="8" placeholder="At least 8 chars" class="w-full bg-slate-50 border border-slate-300 rounded-2xl px-4 py-2.5 pr-10 text-sm font-semibold focus:ring-2 focus:ring-emerald-400 focus:bg-white transition">
              <span class="text-[10px] text-slate-500 mt-1 block">Min 8 chars, must include letters & numbers</span>"""

if old_reg_pass in html:
    html = html.replace(old_reg_pass, new_reg_pass, 1)
    print("Updated regPassword in index.html")

# 2. Remove inline password section from vendorProfileModal
old_profile_pass_section = """          <!-- Password Change Section (Optional) -->
          <div class="pt-2 border-t border-emerald-100">
            <button type="button" onclick="toggleProfilePasswordSection()" class="w-full flex items-center justify-between text-left p-2.5 bg-emerald-50/70 hover:bg-emerald-100/60 rounded-xl border border-emerald-200/80 transition">
              <div class="flex items-center gap-2">
                <i data-lucide="key-round" class="w-4 h-4 text-emerald-700"></i>
                <span class="font-extrabold text-xs text-emerald-950 uppercase tracking-wide">Change Password (Optional)</span>
              </div>
              <span id="profilePwdToggleIndicator" class="text-xs font-bold text-emerald-700">Show ▾</span>
            </button>

            <div id="profilePasswordFields" class="hidden space-y-3 mt-3 p-3.5 bg-slate-50/90 rounded-2xl border border-slate-200">
              <div>
                <label class="block font-bold text-slate-700 text-xs mb-1">Current Password *</label>
                <div class="relative">
                  <input type="password" id="vpCurrentPassword" placeholder="Enter current password" class="w-full bg-white border border-slate-300 rounded-xl px-3.5 py-2 text-sm text-slate-800 pr-10 focus:ring-2 focus:ring-emerald-400">
                  <button type="button" onclick="togglePasswordVisibility('vpCurrentPassword', 'vpCurrEyeIcon')" class="absolute right-3 top-2.5 text-slate-400 hover:text-slate-600">
                    <i id="vpCurrEyeIcon" data-lucide="eye" class="w-4 h-4"></i>
                  </button>
                </div>
              </div>

              <div class="grid grid-cols-1 sm:grid-cols-2 gap-3">
                <div>
                  <label class="block font-bold text-slate-700 text-xs mb-1">New Password *</label>
                  <div class="relative">
                    <input type="password" id="vpNewPassword" placeholder="Min 6 characters" class="w-full bg-white border border-slate-300 rounded-xl px-3.5 py-2 text-sm text-slate-800 pr-10 focus:ring-2 focus:ring-emerald-400">
                    <button type="button" onclick="togglePasswordVisibility('vpNewPassword', 'vpNewEyeIcon')" class="absolute right-3 top-2.5 text-slate-400 hover:text-slate-600">
                      <i id="vpNewEyeIcon" data-lucide="eye" class="w-4 h-4"></i>
                    </button>
                  </div>
                </div>
                <div>
                  <label class="block font-bold text-slate-700 text-xs mb-1">Confirm New Password *</label>
                  <div class="relative">
                    <input type="password" id="vpConfirmPassword" placeholder="Repeat new password" class="w-full bg-white border border-slate-300 rounded-xl px-3.5 py-2 text-sm text-slate-800 pr-10 focus:ring-2 focus:ring-emerald-400">
                    <button type="button" onclick="togglePasswordVisibility('vpConfirmPassword', 'vpConfEyeIcon')" class="absolute right-3 top-2.5 text-slate-400 hover:text-slate-600">
                      <i id="vpConfEyeIcon" data-lucide="eye" class="w-4 h-4"></i>
                    </button>
                  </div>
                </div>
              </div>
            </div>
          </div>"""

if old_profile_pass_section in html:
    html = html.replace(old_profile_pass_section, '', 1)
    print("Removed inline password section from vendorProfileModal")

with open('static/index.html', 'w', encoding='utf-8') as f:
    f.write(html)
print("Updated static/index.html registration rules and profile modal.")
