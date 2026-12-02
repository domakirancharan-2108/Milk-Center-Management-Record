with open('static/index.html', 'r', encoding='utf-8') as f:
    content = f.read()

old_modal = """      <div class="px-6 sm:px-8 py-6">
        <form id="vendorProfileForm" onsubmit="saveVendorProfile(event)" class="space-y-4 text-sm">
          <div>
            <label class="block font-bold text-emerald-900 mb-1">Dairy Center Name *</label>
            <input type="text" id="vpDairyName" required placeholder="e.g. Nagarjuna Dairy" class="w-full bg-emerald-50/40 border border-emerald-200 rounded-xl px-4 py-2.5 font-bold text-slate-800 focus:ring-2 focus:ring-emerald-400">
          </div>

          <div>
            <label class="block font-bold text-emerald-900 mb-1">Owner Full Name *</label>
            <input type="text" id="vpFullName" required placeholder="e.g. K. Nagarjuna Rao" class="w-full bg-emerald-50/40 border border-emerald-200 rounded-xl px-4 py-2.5 font-bold text-slate-800 focus:ring-2 focus:ring-emerald-400">
          </div>

          <div class="grid grid-cols-1 sm:grid-cols-2 gap-3.5">
            <div>
              <label class="block font-bold text-emerald-900 mb-1">Contact Phone *</label>
              <input type="tel" id="vpPhone" required placeholder="9848012345" class="w-full bg-emerald-50/40 border border-emerald-200 rounded-xl px-4 py-2.5 font-bold text-slate-800 focus:ring-2 focus:ring-emerald-400">
            </div>
            <div>
              <label class="block font-bold text-emerald-900 mb-1">Email Address *</label>
              <input type="email" id="vpEmail" required placeholder="vendor@dairy.com" class="w-full bg-emerald-50/40 border border-emerald-200 rounded-xl px-4 py-2.5 font-bold text-slate-800 focus:ring-2 focus:ring-emerald-400">
            </div>
          </div>

          <div>
            <label class="block font-bold text-emerald-900 mb-1">Dairy Tagline / Slogan</label>
            <input type="text" id="vpTagline" placeholder="e.g. Good for your health" class="w-full bg-emerald-50/40 border border-emerald-200 rounded-xl px-4 py-2.5 text-slate-800 focus:ring-2 focus:ring-emerald-400">
          </div>

          <div>
            <label class="block font-bold text-emerald-900 mb-1">Center Address / Location</label>
            <textarea id="vpAddress" rows="2" placeholder="e.g. Main Road, Dairy Farm Cluster" class="w-full bg-emerald-50/40 border border-emerald-200 rounded-xl px-4 py-2.5 text-slate-800 focus:ring-2 focus:ring-emerald-400 resize-none"></textarea>
          </div>

          <div class="flex gap-3 pt-3 border-t border-slate-100">
            <button type="button" onclick="closeVendorProfileModal()" class="w-1/3 px-4 py-3 rounded-xl border border-slate-300 font-bold text-slate-600 hover:bg-slate-100 text-sm">
              Cancel
            </button>
            <button type="submit" class="w-2/3 bg-gradient-to-r from-emerald-700 to-green-600 hover:from-emerald-600 hover:to-green-500 text-white font-extrabold py-3 rounded-xl shadow-lg shadow-emerald-700/20 transition flex items-center justify-center gap-2 text-sm">
              <i data-lucide="check" class="w-4 h-4"></i>
              <span>Save Profile Changes</span>
            </button>
          </div>
        </form>
      </div>"""

new_modal = """      <div class="px-6 sm:px-8 py-6">
        <form id="vendorProfileForm" onsubmit="saveVendorProfile(event)" class="space-y-4 text-sm">
          <div>
            <label class="block font-bold text-emerald-900 mb-1">Dairy Center Name *</label>
            <input type="text" id="vpDairyName" required placeholder="e.g. Nagarjuna Dairy" class="w-full bg-emerald-50/40 border border-emerald-200 rounded-xl px-4 py-2.5 font-bold text-slate-800 focus:ring-2 focus:ring-emerald-400">
          </div>

          <div>
            <label class="block font-bold text-emerald-900 mb-1">Owner Full Name *</label>
            <input type="text" id="vpFullName" required placeholder="e.g. K. Nagarjuna Rao" class="w-full bg-emerald-50/40 border border-emerald-200 rounded-xl px-4 py-2.5 font-bold text-slate-800 focus:ring-2 focus:ring-emerald-400">
          </div>

          <div class="grid grid-cols-1 sm:grid-cols-2 gap-3.5">
            <div>
              <label class="block font-bold text-emerald-900 mb-1">Contact Phone *</label>
              <input type="tel" id="vpPhone" required oninput="checkProfilePhoneChanged()" placeholder="9848012345" class="w-full bg-emerald-50/40 border border-emerald-200 rounded-xl px-4 py-2.5 font-bold text-slate-800 focus:ring-2 focus:ring-emerald-400">
              <div id="vpPhoneOtpSection" class="hidden mt-2 p-3 bg-amber-50 rounded-xl border border-amber-200 animate-in fade-in">
                <div class="flex items-center justify-between text-xs text-amber-900 font-semibold mb-1.5">
                  <span>Verify Old Mobile: <span id="vpOldPhoneDisplay" class="font-bold"></span></span>
                  <span id="vpPhoneCountdown" class="text-amber-700 font-mono text-[11px]"></span>
                </div>
                <div class="flex gap-2">
                  <button type="button" id="btnSendPhoneChangeOtp" onclick="sendProfileChangeOtp('phone')" class="shrink-0 px-3 py-1.5 bg-amber-600 hover:bg-amber-700 text-white text-xs font-bold rounded-lg shadow-sm transition">
                    Send OTP to Old Phone
                  </button>
                  <input type="text" id="vpPhoneOtp" maxlength="6" placeholder="6-digit OTP" class="w-full text-center tracking-widest font-mono font-bold text-sm border border-amber-300 rounded-lg px-2 py-1.5 bg-white text-slate-900 focus:ring-2 focus:ring-amber-400">
                </div>
              </div>
            </div>

            <div>
              <label class="block font-bold text-emerald-900 mb-1">Email Address *</label>
              <input type="email" id="vpEmail" required oninput="checkProfileEmailChanged()" placeholder="vendor@dairy.com" class="w-full bg-emerald-50/40 border border-emerald-200 rounded-xl px-4 py-2.5 font-bold text-slate-800 focus:ring-2 focus:ring-emerald-400">
              <div id="vpEmailOtpSection" class="hidden mt-2 p-3 bg-amber-50 rounded-xl border border-amber-200 animate-in fade-in">
                <div class="flex items-center justify-between text-xs text-amber-900 font-semibold mb-1.5">
                  <span>Verify Old Email: <span id="vpOldEmailDisplay" class="font-bold"></span></span>
                  <span id="vpEmailCountdown" class="text-amber-700 font-mono text-[11px]"></span>
                </div>
                <div class="flex gap-2">
                  <button type="button" id="btnSendEmailChangeOtp" onclick="sendProfileChangeOtp('email')" class="shrink-0 px-3 py-1.5 bg-amber-600 hover:bg-amber-700 text-white text-xs font-bold rounded-lg shadow-sm transition">
                    Send OTP to Old Email
                  </button>
                  <input type="text" id="vpEmailOtp" maxlength="6" placeholder="6-digit OTP" class="w-full text-center tracking-widest font-mono font-bold text-sm border border-amber-300 rounded-lg px-2 py-1.5 bg-white text-slate-900 focus:ring-2 focus:ring-amber-400">
                </div>
              </div>
            </div>
          </div>

          <div>
            <label class="block font-bold text-emerald-900 mb-1">Dairy Tagline / Slogan</label>
            <input type="text" id="vpTagline" placeholder="e.g. Good for your health" class="w-full bg-emerald-50/40 border border-emerald-200 rounded-xl px-4 py-2.5 text-slate-800 focus:ring-2 focus:ring-emerald-400">
          </div>

          <div>
            <label class="block font-bold text-emerald-900 mb-1">Center Address / Location</label>
            <textarea id="vpAddress" rows="2" placeholder="e.g. Main Road, Dairy Farm Cluster" class="w-full bg-emerald-50/40 border border-emerald-200 rounded-xl px-4 py-2.5 text-slate-800 focus:ring-2 focus:ring-emerald-400 resize-none"></textarea>
          </div>

          <!-- Password Change Section (Optional) -->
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
          </div>

          <div class="flex gap-3 pt-3 border-t border-slate-100">
            <button type="button" onclick="closeVendorProfileModal()" class="w-1/3 px-4 py-3 rounded-xl border border-slate-300 font-bold text-slate-600 hover:bg-slate-100 text-sm">
              Cancel
            </button>
            <button type="submit" class="w-2/3 bg-gradient-to-r from-emerald-700 to-green-600 hover:from-emerald-600 hover:to-green-500 text-white font-extrabold py-3 rounded-xl shadow-lg shadow-emerald-700/20 transition flex items-center justify-center gap-2 text-sm">
              <i data-lucide="check" class="w-4 h-4"></i>
              <span>Save Profile Changes</span>
            </button>
          </div>
        </form>
      </div>"""

if old_modal in content:
    content = content.replace(old_modal, new_modal, 1)
    with open('static/index.html', 'w', encoding='utf-8') as f:
        f.write(content)
    print("SUCCESS: static/index.html updated with phone/email change OTP and Change Password section!")
else:
    print("ERROR: old_modal block not found in static/index.html")
