/**
 * MILK CENTER MANAGEMENT RECORD - Frontend Controller
 * Full Frontend Controller: Audio Synthesizer, Live Digital Clock,
 * Single-Page Daily Entry, Multi-Vendor State, Digital Board, and A4 PDF Billing.
 */

// Global State
const STATE = {
  activeVendorId: 1,
  activeVendorName: 'Milk Center Owner',
  activeDairyName: 'MILK CENTER MANAGEMENT RECORD',
  activeVendorPhone: '9848012345',
  activeVendorEmail: 'owner@milkcenter.com',
  activeVendorTagline: 'Good for your health',
  activeVendorAddress: 'Main Road, Dairy Farm Cluster',
  activeVendorRate: 60.0,
  dailyEntrySession: 'Morning',
  currentSessionClosed: false,
  sessionExpiredByIST: false,
  activeDetailCustomerId: null,
  activeDetailCustomer: null,
  activeDetailHistory: null,
  soundEnabled: true,
  dailyEntriesCache: [],
  regEmailVerified: false,
  regPhoneVerified: false,
  regEmailTimerInterval: null,
  regPhoneTimerInterval: null,
  customersList: [],
  audioCtx: null
};

// ==============================================================
// 1. SOUND EFFECTS SYNTHESIZER (WEB AUDIO API - ZERO EXTERNAL ASSETS)
// ==============================================================
function initAudio() {
  if (!STATE.audioCtx) {
    const AudioContext = window.AudioContext || window.webkitAudioContext;
    if (AudioContext) {
      STATE.audioCtx = new AudioContext();
    }
  }
}

function playSound(type = 'chime') {
  if (!STATE.soundEnabled) return;
  try {
    initAudio();
    if (!STATE.audioCtx) return;
    if (STATE.audioCtx.state === 'suspended') {
      STATE.audioCtx.resume();
    }

    const now = STATE.audioCtx.currentTime;

    if (type === 'chime' || type === 'success') {
      // Pleasant multi-tone success chime (E5 -> G#5 -> B5 -> E6)
      const freqs = [659.25, 830.61, 987.77, 1318.51];
      freqs.forEach((f, idx) => {
        const osc = STATE.audioCtx.createOscillator();
        const gain = STATE.audioCtx.createGain();
        osc.type = 'sine';
        osc.frequency.setValueAtTime(f, now + idx * 0.08);
        gain.gain.setValueAtTime(0.18, now + idx * 0.08);
        gain.gain.exponentialRampToValueAtTime(0.001, now + idx * 0.08 + 0.45);
        osc.connect(gain);
        gain.connect(STATE.audioCtx.destination);
        osc.start(now + idx * 0.08);
        osc.stop(now + idx * 0.08 + 0.45);
      });
    } else if (type === 'coin') {
      // Cash register payment chime
      const osc1 = STATE.audioCtx.createOscillator();
      const osc2 = STATE.audioCtx.createOscillator();
      const gain = STATE.audioCtx.createGain();
      osc1.type = 'sine';
      osc2.type = 'triangle';
      osc1.frequency.setValueAtTime(987.77, now);
      osc2.frequency.setValueAtTime(1318.51, now + 0.07);
      gain.gain.setValueAtTime(0.2, now);
      gain.gain.exponentialRampToValueAtTime(0.001, now + 0.4);
      osc1.connect(gain);
      osc2.connect(gain);
      gain.connect(STATE.audioCtx.destination);
      osc1.start(now);
      osc2.start(now + 0.07);
      osc1.stop(now + 0.4);
      osc2.stop(now + 0.4);
    } else if (type === 'click') {
      // Soft mechanical click
      const osc = STATE.audioCtx.createOscillator();
      const gain = STATE.audioCtx.createGain();
      osc.type = 'triangle';
      osc.frequency.setValueAtTime(440, now);
      gain.gain.setValueAtTime(0.08, now);
      gain.gain.exponentialRampToValueAtTime(0.001, now + 0.08);
      osc.connect(gain);
      gain.connect(STATE.audioCtx.destination);
      osc.start(now);
      osc.stop(now + 0.08);
    }
  } catch (err) {
    console.warn("Audio play prevented:", err);
  }
}

function toggleSound() {
  STATE.soundEnabled = !STATE.soundEnabled;
  const label = document.getElementById('soundLabel');
  const icon = document.getElementById('soundIcon');
  if (label) label.innerText = `Sound Effects: ${STATE.soundEnabled ? 'Active' : 'Muted'}`;
  if (icon) icon.className = STATE.soundEnabled ? 'w-4 h-4 text-emerald-400' : 'w-4 h-4 text-slate-500';
  if (STATE.soundEnabled) playSound('click');
}

// ==============================================================
// 2. LIVE DIGITAL CLOCK & INITIALIZATION
// ==============================================================
function updateLiveClock() {
  const now = new Date();
  let hours = now.getHours();
  const minutes = String(now.getMinutes()).padStart(2, '0');
  const seconds = String(now.getSeconds()).padStart(2, '0');
  const ampm = hours >= 12 ? 'PM' : 'AM';
  hours = hours % 12;
  hours = hours ? hours : 12;
  const hoursStr = String(hours).padStart(2, '0');
  const timeStr = `${hoursStr}:${minutes}:${seconds} ${ampm}`;

  const months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
  const days = ['Sunday', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday'];
  const dateStr = `${days[now.getDay()]}, ${months[now.getMonth()]} ${String(now.getDate()).padStart(2, '0')}, ${now.getFullYear()}`;
  const isoDate = now.toISOString().split('T')[0];

  const headerClock = document.getElementById('headerLiveClock');
  if (headerClock) headerClock.innerText = timeStr;

  const headerDate = document.getElementById('headerLiveDate');
  if (headerDate) headerDate.innerText = isoDate;

  const ledClock = document.getElementById('ledBoardClock');
  if (ledClock) ledClock.innerText = timeStr;

  const ledDate = document.getElementById('ledBoardDate');
  if (ledDate) ledDate.innerText = dateStr;
}

// ==============================================================
// 3. TOAST NOTIFICATIONS & TAB NAVIGATION
// ==============================================================
function showToast(message, isError = false) {
  const toast = document.getElementById('toastNotification');
  const msgEl = document.getElementById('toastMessage');
  if (!toast || !msgEl) return;

  msgEl.innerText = message;
  toast.className = `fixed bottom-5 right-5 z-50 transform transition-all duration-300 pointer-events-none ${
    isError ? 'bg-rose-900 border-rose-700' : 'bg-slate-900 border-slate-700'
  } text-white px-5 py-3.5 rounded-2xl shadow-2xl flex items-center gap-3 text-xs font-bold border`;

  // Animate in
  toast.classList.remove('translate-y-24', 'opacity-0');
  toast.classList.add('translate-y-0', 'opacity-100');

  setTimeout(() => {
    toast.classList.remove('translate-y-0', 'opacity-100');
    toast.classList.add('translate-y-24', 'opacity-0');
  }, 3500);
}

function switchTab(viewId) {
  playSound('click');
  // Hide all views
  document.querySelectorAll('.app-view').forEach(view => {
    view.classList.add('hidden');
  });

  // Remove active styling from all tab buttons
  document.querySelectorAll('.nav-tab-btn').forEach(btn => {
    btn.classList.remove('active', 'bg-emerald-100', 'text-emerald-950', 'border-emerald-300', 'bg-amber-100', 'text-amber-950', 'border-amber-300');
    btn.classList.add('text-slate-700');
  });

  // Show target view
  const targetView = document.getElementById(viewId);
  if (targetView) targetView.classList.remove('hidden');

  // Highlight tab button
  const activeBtn = document.getElementById(`tabBtn-${viewId}`);
  if (activeBtn) {
    activeBtn.classList.add('active', 'bg-emerald-100', 'text-emerald-950', 'border-emerald-300');
    activeBtn.classList.remove('text-slate-700');
  }

  // Blur active element so mobile touch focus doesn't stick on previous nav button
  if (document.activeElement && typeof document.activeElement.blur === 'function') {
    document.activeElement.blur();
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
  }

  // Load specific data on view enter
  if (viewId === 'daily-entry-view') {
    loadDailyEntrySheet();
  } else if (viewId === 'customers-view') {
    loadCustomersTable();
    populateCustomerDropdowns();
  } else if (viewId === 'records-view') {
    loadDailyRecords();
  }
  if (window.lucide) { lucide.createIcons(); }

  // Scroll to top
  window.scrollTo({ top: 0, behavior: 'smooth' });
}

// Subtab switcher inside Customer Management (Directory, Monthly Billing, Payments)
function switchCustomerSubtab(subtabId) {
  playSound('click');

  // Hide all subtab contents
  document.querySelectorAll('.csub-content').forEach(el => {
    el.classList.add('hidden');
  });

  // Reset all subtab buttons (CSS .csub-tab-btn handles inactive and active styling)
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
    loadMonthlyBills();
  } else if (subtabId === 'cust-subtab-payments') {
    loadPaymentsTable();
  }

  if (window.lucide) window.lucide.createIcons();
}

// ==============================================================
// 3.5 VENDOR MILK RATE CUSTOM SETTING (APPLIES TO ALL CUSTOMERS)
// ==============================================================
async function loadVendorMilkRate() {
  const res = await apiFetch('/api/vendor/rate');
  if (res.ok && res.data) {
    STATE.activeVendorRate = parseFloat(res.data.rate) || 60.0;
    const input = document.getElementById('dashVendorRateInput');
    if (input) input.value = STATE.activeVendorRate;
  }
}

async function saveGlobalVendorMilkRate() {
  playSound('click');
  const input = document.getElementById('dashVendorRateInput');
  const rate = parseFloat(input ? input.value : 60) || 60;

  const res = await apiFetch('/api/vendor/rate', {
    method: 'POST',
    body: JSON.stringify({ rate: rate })
  });

  if (res.ok) {
    playSound('coin');
    STATE.activeVendorRate = rate;
    showToast(res.data.message || `Milk rate set to ₹${rate}/L and applied to all customers!`);
    loadDailyEntrySheet();
    loadCustomersTable();
  } else {
    showToast("Failed to update vendor rate", true);
  }
}

// ==============================================================
// 4. WELCOME SCREEN & VENDOR SELECTION
// ==============================================================
function populateBillingMonthOptions() {
  const shortMonths = ['JAN','FEB','MAR','APR','MAY','JUN','JUL','AUG','SEP','OCT','NOV','DEC'];
  const now = new Date();
  const curVal = `${now.getFullYear()}-${String(now.getMonth() + 1).padStart(2, '0')}`;

  const sel = document.getElementById('billingMonthInput');
  if (sel && sel.tagName === 'SELECT') {
    const options = [];
    for (let offset = -5; offset <= 2; offset++) {
      const d = new Date(now.getFullYear(), now.getMonth() + offset, 1);
      const val = `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}`;
      const label = `${shortMonths[d.getMonth()]} ${d.getFullYear()}`;
      options.push(`<option value="${val}" ${val === curVal ? 'selected' : ''}>${label}</option>`);
    }
    sel.innerHTML = options.join('');
  }

  const histSel = document.getElementById('recordFilterMonth');
  if (histSel && histSel.tagName === 'SELECT') {
    const hOpts = ['<option value="">ALL MONTHS</option>'];
    for (let offset = -5; offset <= 2; offset++) {
      const d = new Date(now.getFullYear(), now.getMonth() + offset, 1);
      const val = `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}`;
      const label = `${shortMonths[d.getMonth()]} ${d.getFullYear()}`;
      hOpts.push(`<option value="${val}">${label}</option>`);
    }
    histSel.innerHTML = hOpts.join('');
  }
}

function formatDateDDMMYYYY(isoDate) {
  if (!isoDate || !String(isoDate).includes('-')) return isoDate || '';
  const [y, m, d] = String(isoDate).split('-');
  return `${d}/${m}/${y}`;
}

function enterApplication() {
  playSound('chime');
  closeLoginModal();
  closeRegisterModal();
  const welcome = document.getElementById('welcomeScreen');
  if (welcome) {
    welcome.classList.add('opacity-0', 'pointer-events-none');
    setTimeout(() => {
      welcome.classList.add('hidden');
    }, 400);
  }

  // Load all vendor data in parallel for fast startup
  const correctSession = getCorrectSessionFromIST();
  STATE.dailyEntrySession = correctSession;
  populateBillingMonthOptions();
  switchDailySession(correctSession);
  Promise.all([
    loadActiveVendorProfile(),
    loadVendorMilkRate(),
    populateCustomerDropdowns(),
    loadCustomersTable()
  ]).catch(err => console.warn('Parallel init warning:', err));

  switchTab('daily-entry-view');

  // Refresh icons
  if (window.lucide) window.lucide.createIcons();
}

function showWelcomeScreen() {
  playSound('click');
  closeLoginModal();
  closeRegisterModal();
  const welcome = document.getElementById('welcomeScreen');
  if (welcome) {
    welcome.classList.remove('hidden');
    setTimeout(() => {
      welcome.classList.remove('opacity-0', 'pointer-events-none');
    }, 50);
  }
  if (window.lucide) window.lucide.createIcons();
}

function toggleVendorMenu() {
  playSound('click');
  const menu = document.getElementById('vendorMenuDropdown');
  if (menu) menu.classList.toggle('hidden');
}

async function loadActiveVendorProfile() {
  if (!STATE.activeVendorId) return;
  const res = await apiFetch('/api/vendor/profile');
  if (res.ok && res.data.vendor) {
    const v = res.data.vendor;
    STATE.activeVendorUsername = v.username || STATE.activeVendorUsername;
    STATE.activeVendorName = v.full_name || STATE.activeVendorName;
    STATE.activeDairyName = v.dairy_name || STATE.activeDairyName;
    STATE.activeVendorPhone = v.phone || STATE.activeVendorPhone;
    STATE.activeVendorEmail = v.email || STATE.activeVendorEmail;
    STATE.activeVendorTagline = v.tagline || STATE.activeVendorTagline;
    STATE.activeVendorAddress = v.address || STATE.activeVendorAddress;
    STATE.activeVendorRate = v.default_milk_rate || STATE.activeVendorRate;

    const btn = document.getElementById('activeVendorName');
    if (btn) btn.innerText = STATE.activeVendorName;
    const banner = document.getElementById('dashDairyNameBanner');
    if (banner) banner.innerText = STATE.activeDairyName;
    const greeting = document.getElementById('dashVendorGreeting');
    if (greeting) greeting.innerText = STATE.activeVendorName;
    const avatar = document.getElementById('sidebarAvatarChar');
    if (avatar) avatar.innerText = (STATE.activeVendorName || 'V').trim().charAt(0).toUpperCase();
  }
}

function selectVendor(id, name, dairy) {
  STATE.activeVendorId = id;
  STATE.activeVendorName = name;
  STATE.activeDairyName = dairy;
  try {
    localStorage.setItem('milk_center_vendor_session', JSON.stringify({ id, name, dairy }));
  } catch (err) {}

  const btn = document.getElementById('activeVendorName');
  if (btn) btn.innerText = name;

  const banner = document.getElementById('dashDairyNameBanner');
  if (banner) banner.innerText = dairy;

  const greeting = document.getElementById('dashVendorGreeting');
  if (greeting) greeting.innerText = name;

  const avatar = document.getElementById('sidebarAvatarChar');
  if (avatar) avatar.innerText = (name || 'V').trim().charAt(0).toUpperCase();

  const menu = document.getElementById('vendorMenuDropdown');
  if (menu) menu.classList.add('hidden');

  showToast(`Switched vendor profile to ${dairy} (${name}).`);
  playSound('chime');
  loadActiveVendorProfile();
  loadVendorMilkRate();
  populateCustomerDropdowns();
  loadDailyEntrySheet();
  loadCustomersTable();
}

async function logoutVendor() {
  playSound('click');
  STATE._suppressAuthAutoEnter = true;
  if (window.MilkFirebase && window.MilkFirebase.isAuthReady()) {
    await window.MilkFirebase.signOutAuthUser();
  }
  try {
    localStorage.removeItem('milk_center_vendor_session');
  } catch (err) {}
  
  // Reset state (only ends current session; never deletes Firebase Auth or DB records)
  STATE.activeVendorId = null;
  STATE.activeVendorUid = null;
  STATE.activeVendorName = '';
  STATE.activeDairyName = '';
  STATE.activeVendorPhone = '';
  STATE.activeVendorEmail = '';
  STATE.activeVendorTagline = '';
  STATE.activeVendorAddress = '';
  STATE.activeDetailCustomerId = null;
  STATE.activeDetailCustomer = null;
  STATE.activeDetailHistory = null;
  STATE.dailyEntriesCache = [];
  STATE.customersList = [];
  STATE.currentSessionClosed = false;
  STATE.sessionExpiredByIST = false;
  STATE._sessionVerified = false;

  // Clear all visible data from the dashboard
  const clearIds = [
    'dailySheetServedCount', 'dailySheetTotalSum', 'dailySheetTotalQty',
    'dashVendorGreeting', 'dashDairyNameBanner'
  ];
  clearIds.forEach(id => {
    const el = document.getElementById(id);
    if (el) el.innerText = '';
  });

  // Clear daily entry table
  const dailyBody = document.getElementById('dailyEntryTableBody');
  if (dailyBody) dailyBody.innerHTML = '';

  // Clear customer table
  const custBody = document.getElementById('customersTableBody');
  if (custBody) custBody.innerHTML = '';

  // Close any open modals
  ['customerDetailsModal', 'printBillModal', 'monthlyMasterModal', 'phoneVerifyModal'].forEach(id => {
    const m = document.getElementById(id);
    if (m) m.classList.add('hidden');
  });

  showToast("Logged out successfully.");
  showWelcomeScreen();
}

// Helper to make API calls with vendor ID
async function apiFetch(endpoint, options = {}) {
  options.headers = options.headers || {};
  options.headers['X-Vendor-ID'] = String(STATE.activeVendorId);
  if (!options.headers['Content-Type'] && options.body && typeof options.body === 'string') {
    options.headers['Content-Type'] = 'application/json';
  }

  if (window.__USE_STATIC_API && window.StaticMilkAPI) {
    return window.StaticMilkAPI.handle(endpoint, options);
  }

  try {
    const res = await fetch(endpoint, options);
    const contentType = res.headers.get('content-type') || '';
    if ((res.status === 404 || res.status === 405 || !contentType.includes('application/json')) && window.StaticMilkAPI) {
      window.__USE_STATIC_API = true;
      return window.StaticMilkAPI.handle(endpoint, options);
    }
    const data = await res.json();
    return { ok: res.ok, status: res.status, data };
  } catch (err) {
    if (window.StaticMilkAPI) {
      window.__USE_STATIC_API = true;
      return window.StaticMilkAPI.handle(endpoint, options);
    }
    console.error("API Fetch Error:", endpoint, err);
    return { ok: false, data: { error: "Network connection or server error" } };
  }
}

// ==============================================================
// 5. MAIN DASHBOARD DATA & TREND CHART (SAFELY SKIPPED IF VIEW NOT IN DOM)
// ==============================================================
async function loadDashboardStats() {
  const elTotal = document.getElementById('dashTotalCustomers');
  if (!elTotal) return; // Safely skip if dashboard view is not in DOM

  const res = await apiFetch('/api/dashboard/stats');
  if (!res.ok) return;

  const s = res.data;
  if (elTotal) elTotal.innerText = s.total_customers || 50;
  const elCol = document.getElementById('dashTodayCollection');
  if (elCol) elCol.innerText = Number(s.today_collection || 0).toFixed(2);
  const elQty = document.getElementById('dashTodayQuantity');
  if (elQty) elQty.innerText = Number(s.today_quantity || 0).toFixed(1);
  const elSrv = document.getElementById('dashCustomersServed');
  if (elSrv) elSrv.innerText = `${s.today_customers_served || 0} / ${s.total_customers || 50}`;
  const elMon = document.getElementById('dashMonthlyCollection');
  if (elMon) elMon.innerText = Number(s.monthly_collection || 0).toFixed(2);
  const elPen = document.getElementById('dashPendingPayments');
  if (elPen) elPen.innerText = Number(s.total_pending_payments || 0).toFixed(2);

  // Render 7-day trend bars if container exists
  renderTrendBars(s.chart_days || [], s.chart_amounts || []);
}

function renderTrendBars(days, amounts) {
  const container = document.getElementById('trendBarsContainer');
  if (!container) return;

  const maxAmt = Math.max(...amounts, 100);
  container.innerHTML = days.map((day, idx) => {
    const amt = amounts[idx] || 0;
    const heightPercent = Math.max(12, Math.round((amt / maxAmt) * 100));
    return `
      <div class="flex-1 flex flex-col items-center h-full justify-end group cursor-pointer" title="${day}: ₹${amt.toFixed(2)}">
        <span class="text-[10px] font-bold text-slate-700 opacity-0 group-hover:opacity-100 transition-opacity mb-1">₹${Math.round(amt)}</span>
        <div class="w-full bg-slate-100 hover:bg-orange-100 rounded-t-xl transition-all relative overflow-hidden flex items-end" style="height: ${heightPercent}%;">
          <div class="w-full bg-gradient-to-t from-orange-600 to-amber-500 rounded-t-xl" style="height: 100%;"></div>
        </div>
        <span class="text-[10px] font-semibold text-slate-400 mt-2 whitespace-nowrap">${day}</span>
      </div>
    `;
  }).join('');
}

// ==============================================================
// 6. DAILY MILK COLLECTION ENTRY (TWICE DAILY & AUTO QUANTITY)
// ==============================================================
function setDailyEntryToday() {
  const todayStr = new Date().toISOString().split('T')[0];
  const dateInput = document.getElementById('dailyEntryDate');
  if (dateInput) {
    dateInput.value = todayStr;
    loadDailyEntrySheet();
  }
}

function switchDailySession(session) {
  playSound('click');
  STATE.dailyEntrySession = session;
  
  const mBtn = document.getElementById('sessionBtn-Morning');
  const eBtn = document.getElementById('sessionBtn-Evening');
  
  if (session === 'Morning') {
    if (mBtn) {
      mBtn.className = 'session-btn px-3.5 py-1.5 rounded-xl text-xs font-black bg-emerald-600 text-white shadow-sm transition flex items-center gap-1.5';
    }
    if (eBtn) {
      eBtn.className = 'session-btn px-3.5 py-1.5 rounded-xl text-xs font-black text-slate-600 hover:text-slate-900 transition flex items-center gap-1.5';
    }
  } else {
    if (eBtn) {
      eBtn.className = 'session-btn px-3.5 py-1.5 rounded-xl text-xs font-black bg-teal-700 text-white shadow-sm transition flex items-center gap-1.5';
    }
    if (mBtn) {
      mBtn.className = 'session-btn px-3.5 py-1.5 rounded-xl text-xs font-black text-slate-600 hover:text-slate-900 transition flex items-center gap-1.5';
    }
  }

  loadDailyEntrySheet();
}

async function loadDailyEntrySheet() {
  const dateInput = document.getElementById('dailyEntryDate');
  const todayObj = new Date();
  const todayIso = todayObj.toISOString().split('T')[0];
  const yestObj = new Date(todayObj.getTime() - 86400000);
  const yesterdayIso = yestObj.toISOString().split('T')[0];
  const selectedDate = (dateInput && dateInput.value) ? dateInput.value : todayIso;
  const formattedDate = formatDateDDMMYYYY(selectedDate);

  // Update DD/MM/YYYY visible label and dynamic Today/Yesterday badge
  const fmtEl = document.getElementById('dailyEntryDateFormatted');
  if (fmtEl) fmtEl.innerText = formattedDate;
  const badgeBtn = document.getElementById('dailyDateBadgeBtn');
  if (badgeBtn) {
    if (selectedDate === todayIso) {
      badgeBtn.innerText = 'Today';
      badgeBtn.className = 'bg-emerald-200 hover:bg-emerald-300 text-emerald-950 text-[11px] font-bold px-2.5 py-1 rounded-lg transition whitespace-nowrap';
    } else if (selectedDate === yesterdayIso) {
      badgeBtn.innerText = 'Yesterday';
      badgeBtn.className = 'bg-amber-100 hover:bg-amber-200 text-amber-900 text-[11px] font-bold px-2.5 py-1 rounded-lg transition whitespace-nowrap';
    } else {
      badgeBtn.innerText = formattedDate;
      badgeBtn.className = 'bg-slate-200 hover:bg-emerald-200 text-slate-800 text-[11px] font-bold px-2.5 py-1 rounded-lg transition whitespace-nowrap';
    }
  }

  // Update header text
  const dispDate = document.getElementById('dailySheetSelectedDateDisplay');
  if (dispDate) dispDate.innerText = `${formattedDate} (${STATE.dailyEntrySession})`;
  const botDate = document.getElementById('dailyBottomDateDisplay');
  if (botDate) botDate.innerText = `${formattedDate} (${STATE.dailyEntrySession})`;

  const res = await apiFetch(`/api/daily-entry?date=${selectedDate}&session=${STATE.dailyEntrySession}`);
  if (!res.ok) {
    showToast("Error loading daily sheet", true);
    return;
  }

  const data = res.data;
  STATE.dailyEntriesCache = data.entries || [];
  STATE.activeVendorRate = data.vendor_rate || 60.0;

  // Sync vendor rate input if present
  const rateInput = document.getElementById('dashVendorRateInput');
  if (rateInput && !rateInput.matches(':focus')) rateInput.value = STATE.activeVendorRate;

  document.getElementById('dailySheetTotalCust').innerText = data.total_customers;
  document.getElementById('dailySheetServedCount').innerText = data.customers_served;
  document.getElementById('dailySheetTotalSum').innerText = Number(data.daily_total_amount || 0).toFixed(2);
  document.getElementById('dailySheetTotalQty').innerText = Number(data.daily_total_quantity || 0).toFixed(2);

  // Check Session Closed / Locked state
  const isClosed = Boolean(data.is_closed);
  STATE.currentSessionClosed = isClosed;

  const badge = document.getElementById('sessionStatusBadge');
  const badgeText = document.getElementById('sessionStatusText');
  const banner = document.getElementById('sessionLockedBanner');
  const bannerName = document.getElementById('sessionLockedSessionName');
  const switchBtn = document.getElementById('switchOtherSessionBtn');

  // Show/hide reopen & edit buttons
  const headerReopenBtn = document.getElementById('headerReopenEditBtn');
  const bottomReopenBtn = document.getElementById('bottomReopenEditBtn');

  if (isClosed) {
    if (badge) {
      badge.classList.remove('hidden');
      badge.classList.add('inline-flex');
    }
    if (badgeText) badgeText.innerText = `${STATE.dailyEntrySession} Saved & Closed`;
    if (banner) banner.classList.remove('hidden');
    if (bannerName) bannerName.innerText = STATE.dailyEntrySession;
    if (switchBtn) {
      switchBtn.innerText = STATE.dailyEntrySession === 'Morning' ? '🌙 Switch to Evening' : '🌅 Switch to Morning';
    }
    // Show reopen buttons
    if (headerReopenBtn) headerReopenBtn.classList.remove('hidden');
    if (bottomReopenBtn) bottomReopenBtn.classList.remove('hidden');
  } else {
    if (badge) {
      badge.classList.add('hidden');
      badge.classList.remove('inline-flex');
    }
    if (banner) banner.classList.add('hidden');
    // Hide reopen buttons
    if (headerReopenBtn) headerReopenBtn.classList.add('hidden');
    if (bottomReopenBtn) bottomReopenBtn.classList.add('hidden');
  }

  renderDailyEntryTable(STATE.dailyEntriesCache, isClosed);
}

function renderDailyEntryTable(entries, isLocked = false) {
  const tbody = document.getElementById('dailyEntryTableBody');
  if (!tbody) return;

  if (entries.length === 0) {
    tbody.innerHTML = `<tr><td colspan="6" class="text-center py-8 text-slate-400 font-bold">No registered customers found. Please add customers.</td></tr>`;
    return;
  }

  tbody.innerHTML = entries.map((c, idx) => {
    const hasEntry = c.current_amount > 0;
    const rowClass = hasEntry ? 'row-has-entry' : 'hover:bg-slate-50/80';
    const rate = c.milk_price || STATE.activeVendorRate || 60.0;
    const calculatedQty = (rate > 0 && c.current_amount > 0) ? (c.current_amount / rate) : (c.current_quantity || 0);
    const disabledAttr = isLocked ? 'disabled' : '';
    const lockClass = isLocked ? 'session-locked-input' : '';

    return `
      <tr class="${rowClass} transition-colors" id="dailyRow-${c.customer_id}">
        <td class="py-2 px-1.5 sm:py-3.5 sm:px-3.5 text-center font-bold text-slate-400 text-xs sm:text-sm hidden sm:table-cell">${idx + 1}</td>
        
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
        </td>
      </tr>
    `;
  }).join('');

  // Setup Keyboard Navigation: Enter or Down Arrow moves to next customer amount input
  setupDailyTableKeyboardNav();
}

// ==============================================================
// SECURITY VERIFICATION FOR REOPENING SESSION & EDITING CUSTOMERS (OTP-BASED)
// ==============================================================
let pendingVerificationAction = null;
let reopenOtpCooldownTimer = null;

async function sendReopenOtp() {
  const btn = document.getElementById('btnSendReopenOtp');
  const btnText = document.getElementById('btnSendReopenOtpText');
  const noticeBox = document.getElementById('otpNoticeBox');
  const noticeText = document.getElementById('otpNoticeText');
  const otpInput = document.getElementById('verifyOtpInput');
  const maskedPhone = document.getElementById('verifyMaskedPhone');

  if (btn) btn.disabled = true;
  if (btnText) btnText.innerText = "Sending...";

  try {
    const res = await apiFetch('/api/auth/send-reopen-otp', {
      method: 'POST'
    });

    if (res.ok && res.data && res.data.success) {
      if (maskedPhone && (res.data.masked_email || res.data.masked_phone)) {
        maskedPhone.innerText = res.data.masked_email || res.data.masked_phone;
      }
      if (noticeBox) noticeBox.classList.remove('hidden');
      if (noticeText) noticeText.innerText = res.data.message || `OTP sent to your registered email`;

      playSound('chime');
      showToast(res.data.message || "OTP sent to your registered email address!");

      // Setup 6 boxes and keep them empty (never show or pre-fill OTP in UI)
      setupOtpBoxes('verifyOtpBoxes');
      setOtpToBoxes('verifyOtpBoxes', '');
      if (otpInput) otpInput.value = '';

      if (btnText) btnText.innerText = "Resend OTP";
      if (btn) {
        setTimeout(() => { btn.disabled = false; }, 2000);
      }
    } else {
      playSound('chord');
      showToast((res.data && res.data.error) ? res.data.error : "Failed to send OTP", true);
      if (btn) btn.disabled = false;
      if (btnText) btnText.innerText = "Send OTP";
    }
  } catch (err) {
    console.error("sendReopenOtp error:", err);
    showToast("Error sending OTP. Please check connection.", true);
    if (btn) btn.disabled = false;
    if (btnText) btnText.innerText = "Send OTP";
  }
}

function requestPhoneVerification(actionType, callback) {
  pendingVerificationAction = callback;
  const modal = document.getElementById('phoneVerifyModal');
  const title = document.getElementById('verifyActionTitle');
  const subtitle = document.getElementById('verifyActionSubtitle');
  const otpInput = document.getElementById('verifyOtpInput');
  const noticeBox = document.getElementById('otpNoticeBox');
  const maskedPhone = document.getElementById('verifyMaskedPhone');

  if (actionType === 'reopen') {
    if (title) title.innerText = "Reopen Daily Session";
    if (subtitle) subtitle.innerText = "This session was saved & closed. Verify OTP sent to your registered phone to unlock editing.";
  } else if (actionType === 'edit_customer') {
    if (title) title.innerText = "Customer Edit Authorization";
    if (subtitle) subtitle.innerText = "Verify OTP sent to your registered phone to authorize editing customer details & milk rate.";
  } else {
    if (title) title.innerText = "Security Authorization";
    if (subtitle) subtitle.innerText = "Verify OTP sent to your registered phone to unlock.";
  }

  if (otpInput) {
    otpInput.value = '';
  }
  if (noticeBox) noticeBox.classList.add('hidden');

  // Display vendor's phone if known in STATE
  if (maskedPhone) {
    if (STATE.vendorProfile && STATE.vendorProfile.phone) {
      const p = STATE.vendorProfile.phone;
      maskedPhone.innerText = p.length >= 4 ? (p.substring(0, 2) + "******" + p.substring(p.length - 2)) : p;
    } else {
      maskedPhone.innerText = "Registered Phone";
    }
  }

  if (modal) modal.classList.remove('hidden');

  // Automatically trigger OTP send for seamless user convenience
  setTimeout(() => {
    sendReopenOtp();
  }, 100);
}

function closePhoneVerifyModal() {
  const modal = document.getElementById('phoneVerifyModal');
  if (modal) modal.classList.add('hidden');
  pendingVerificationAction = null;
}

async function submitPhoneVerification(e) {
  e.preventDefault();
  const boxOtp = getOtpFromBoxes('verifyOtpBoxes');
  const otpInput = document.getElementById('verifyOtpInput');
  const otpVal = boxOtp || (otpInput ? otpInput.value.trim() : '');

  if (!otpVal || otpVal.length < 4) {
    showToast("Please enter the 6-digit OTP received on your registered phone", true);
    if (otpInput) otpInput.focus();
    return;
  }

  const res = await apiFetch('/api/auth/verify-reopen-otp', {
    method: 'POST',
    body: JSON.stringify({ otp: otpVal })
  });

  if (res.ok && res.data && res.data.success) {
    playSound('chime');
    showToast(res.data.message || "OTP verified successfully! Editing unlocked.");
    const cb = pendingVerificationAction;
    closePhoneVerifyModal();
    if (typeof cb === 'function') {
      cb();
    }
  } else {
    playSound('chord');
    showToast(res.data ? res.data.error : "Verification failed. Invalid or expired OTP!", true);
    if (otpInput) otpInput.focus();
  }
}

function reopenCurrentSession() {
  playSound('click');
  // Require phone verification before reopening/editing closed session
  requestPhoneVerification('reopen', () => {
    executeReopenCurrentSession();
  });
}

function executeReopenCurrentSession() {
  STATE.currentSessionClosed = false;
  const banner = document.getElementById('sessionLockedBanner');
  if (banner) banner.classList.add('hidden');
  const badgeText = document.getElementById('sessionStatusText');
  if (badgeText) badgeText.innerText = `${STATE.dailyEntrySession} (Editing Unlocked)`;
  // Hide reopen buttons since session is now open
  const headerReopenBtn = document.getElementById('headerReopenEditBtn');
  const bottomReopenBtn = document.getElementById('bottomReopenEditBtn');
  if (headerReopenBtn) headerReopenBtn.classList.add('hidden');
  if (bottomReopenBtn) bottomReopenBtn.classList.add('hidden');

  const inputs = document.querySelectorAll('.daily-entry-input');
  inputs.forEach(inp => {
    inp.disabled = false;
    inp.classList.remove('session-locked-input');
  });
  showToast(`Session unlocked. You can now edit amounts and click SAVE ALL ENTRIES.`);
}

function switchToOtherSession() {
  playSound('click');
  const next = STATE.dailyEntrySession === 'Morning' ? 'Evening' : 'Morning';
  switchDailySession(next);
}

function fillCustomMoneyAll() {
  playSound('click');
  const customInput = document.getElementById('quickCustomMoneyInput');
  const val = parseFloat(customInput ? customInput.value : 0);
  if (isNaN(val) || val <= 0) {
    showToast("Please enter an amount (e.g. 15, 20, 25)", true);
    return;
  }
  
  if (STATE.currentSessionClosed) {
    reopenCurrentSession();
  }

  const amountInputs = document.querySelectorAll('input[data-custid]');
  amountInputs.forEach(inp => {
    inp.value = val;
    const cid = inp.getAttribute('data-custid');
    handleDailyAmountInput(cid);
  });
  playSound('chime');
  showToast(`Applied custom ₹${val} to all customers (${STATE.dailyEntrySession}). Click SAVE ALL ENTRIES when ready!`);
}

function handleDailyAmountInput(custId) {
  const row = document.getElementById(`dailyRow-${custId}`);
  const input = document.querySelector(`input[data-custid="${custId}"]`);
  const qtyEl = document.getElementById(`rowQty-${custId}`);

  const amt = parseFloat(input ? input.value : 0) || 0;
  const rate = parseFloat(input ? input.getAttribute('data-rate') : STATE.activeVendorRate) || STATE.activeVendorRate || 60;
  const qty = (rate > 0 && amt > 0) ? (amt / rate) : 0;

  if (qtyEl) {
    qtyEl.innerText = `${qty.toFixed(2)} L`;
    if (amt > 0) {
      qtyEl.className = 'font-mono font-black text-sm px-3 py-1.5 rounded-xl border text-sky-800 bg-sky-100 border-sky-300';
    } else {
      qtyEl.className = 'font-mono font-black text-sm px-3 py-1.5 rounded-xl border text-slate-400 bg-slate-100 border-slate-200';
    }
  }

  if (amt > 0) {
    if (row) row.classList.add('row-has-entry');
  } else {
    if (row) row.classList.remove('row-has-entry');
  }

  recalculateDailySheetLive();
}

function recalculateDailySheetLive() {
  const amountInputs = document.querySelectorAll('input[data-custid]');

  let totalSum = 0;
  let servedCount = 0;
  let totalQty = 0;

  amountInputs.forEach(inp => {
    const val = parseFloat(inp.value) || 0;
    const rate = parseFloat(inp.getAttribute('data-rate') || STATE.activeVendorRate) || 60;
    if (val > 0) {
      totalSum += val;
      servedCount += 1;
      totalQty += (rate > 0 ? (val / rate) : 0);
    }
  });

  document.getElementById('dailySheetServedCount').innerText = servedCount;
  document.getElementById('dailySheetTotalSum').innerText = totalSum.toFixed(2);
  document.getElementById('dailySheetTotalQty').innerText = totalQty.toFixed(2);
}

function setupDailyTableKeyboardNav() {
  const inputs = Array.from(document.querySelectorAll('.daily-entry-input'));
  inputs.forEach((inp, idx) => {
    inp.onkeydown = (e) => {
      if (e.key === 'ArrowDown' || e.key === 'Enter') {
        e.preventDefault();
        const next = inputs[idx + 1];
        if (next) {
          next.focus();
          next.select();
        }
      } else if (e.key === 'ArrowUp') {
        e.preventDefault();
        const prev = inputs[idx - 1];
        if (prev) {
          prev.focus();
          prev.select();
        }
      }
    };
  });
}

function filterDailySheetRows() {
  const q = document.getElementById('dailySheetSearchInput').value.toLowerCase().trim();
  const rows = document.querySelectorAll('#dailyEntryTableBody tr');

  rows.forEach(r => {
    const text = r.innerText.toLowerCase();
    r.style.display = text.includes(q) ? '' : 'none';
  });
}

function fillPresetAll(amount) {
  playSound('click');
  if (STATE.currentSessionClosed) {
    reopenCurrentSession();
  }
  const amountInputs = document.querySelectorAll('input[data-custid]');
  amountInputs.forEach(inp => {
    inp.value = amount;
    const cid = inp.getAttribute('data-custid');
    handleDailyAmountInput(cid);
  });
  showToast(`Autofilled ₹${amount} for all customers (${STATE.dailyEntrySession}). Click SAVE ALL ENTRIES.`);
}

async function copyPreviousDayAmounts() {
  playSound('click');
  if (STATE.currentSessionClosed) {
    reopenCurrentSession();
  }
  const dateInput = document.getElementById('dailyEntryDate');
  const selectedDate = dateInput ? dateInput.value : new Date().toISOString().split('T')[0];

  const res = await apiFetch(`/api/daily-entry/copy-previous?date=${selectedDate}&session=${STATE.dailyEntrySession}`);
  if (!res.ok || !res.data.success) {
    showToast(res.data ? res.data.message : "No previous entries found to copy", true);
    return;
  }

  const entries = res.data.entries || [];
  let copiedCount = 0;
  entries.forEach(e => {
    const amtInput = document.querySelector(`input[data-custid="${e.customer_id}"]`);
    if (amtInput && e.amount > 0) {
      amtInput.value = e.amount;
      handleDailyAmountInput(e.customer_id);
      copiedCount++;
    }
  });

  playSound('chime');
  showToast(`Copied ${copiedCount} entries from ${res.data.previous_date} (${STATE.dailyEntrySession})! Click SAVE ALL ENTRIES.`);
}

function clearAllDailyInputs() {
  playSound('click');
  const amountInputs = document.querySelectorAll('input[data-custid]');
  amountInputs.forEach(inp => {
    inp.value = '';
    const cid = inp.getAttribute('data-custid');
    handleDailyAmountInput(cid);
  });
  showToast(`Cleared all inputs for ${STATE.dailyEntrySession}.`);
}

async function saveAllDailyEntries() {
  const dateInput = document.getElementById('dailyEntryDate');
  const selectedDate = dateInput ? dateInput.value : new Date().toISOString().split('T')[0];

  const amountInputs = document.querySelectorAll('input[data-custid]');
  const payloadEntries = [];

  amountInputs.forEach(inp => {
    const custId = parseInt(inp.getAttribute('data-custid'));
    const amt = parseFloat(inp.value) || 0;
    const rate = parseFloat(inp.getAttribute('data-rate') || STATE.activeVendorRate) || 60;
    const qty = (rate > 0 && amt > 0) ? (amt / rate) : 0;

    payloadEntries.push({
      customer_id: custId,
      amount: amt,
      quantity: qty
    });
  });

  const res = await apiFetch('/api/daily-entry/save-all', {
    method: 'POST',
    body: JSON.stringify({
      date: selectedDate,
      session: STATE.dailyEntrySession,
      entries: payloadEntries
    })
  });

  if (res.ok) {
    playSound('chime');
    const prevSession = STATE.dailyEntrySession;
    const nextSession = prevSession === 'Morning' ? 'Evening' : 'Morning';
    showToast(`SUCCESS! Saved ${prevSession} entries for ${selectedDate}. Automatically switching to ${nextSession} session!`);

    // Sync to Cloud Firestore (Requirement 4 & 5)
    if (window.MilkFirebase && window.MilkFirebase.isReady()) {
      const firestoreEntries = payloadEntries.map(p => {
        const cached = (STATE.dailyEntriesCache || []).find(x => x.customer_id === p.customer_id);
        const code = cached ? (cached.customer_code || cached.customer_id) : p.customer_id;
        const rate = cached ? (cached.milk_price || STATE.activeVendorRate) : STATE.activeVendorRate;
        return {
          customer_id: p.customer_id,
          customer_code: code,
          amount: p.amount,
          quantity: p.quantity,
          rate: rate
        };
      });
      window.MilkFirebase.saveAllDailyMilkEntries(selectedDate, prevSession, firestoreEntries).catch(err => {
        console.warn("[Firestore] Daily entries sync error:", err);
      });
    }

    // Reload daily sheet and lock previous session
    await loadDailyEntrySheet();
    loadDashboardStats();

    // Automatically shift to the next session (Morning -> Evening, Evening -> Morning)
    setTimeout(() => {
      switchDailySession(nextSession);
    }, 900);
  } else {
    showToast(res.data.error || "Failed to save daily entries", true);
  }
}

// ==============================================================
// 7. CUSTOMER MANAGEMENT (STREAMLINED ID & NAME, DETAILS MODAL)
// ==============================================================
async function loadCustomersTable() {
  const q = document.getElementById('custSearchInput') ? document.getElementById('custSearchInput').value.trim() : '';

  const res = await apiFetch(`/api/customers?q=${encodeURIComponent(q)}`);
  if (!res.ok) return;

  STATE.customersList = res.data.customers || [];
  const countBadge = document.getElementById('custTotalCountBadge');
  if (countBadge) countBadge.innerText = `${STATE.customersList.length} Customers`;

  // Background sync customers to Cloud Firestore once per session (avoids redundant writes on tab switch)
  if (!STATE._customersSyncedToFirestore && window.MilkFirebase && window.MilkFirebase.isReady() && STATE.customersList.length > 0) {
    STATE._customersSyncedToFirestore = true;
    window.MilkFirebase.syncAllCustomers(STATE.customersList).catch(err => {
      STATE._customersSyncedToFirestore = false;
      console.warn("[Firestore] Sync customers error:", err);
    });
  }

  const tbody = document.getElementById('customersTableBody');
  if (!tbody) return;

  if (STATE.customersList.length === 0) {
    tbody.innerHTML = `<tr><td colspan="3" class="text-center py-8 text-slate-400 font-bold">No customers found.</td></tr>`;
    return;
  }

  tbody.innerHTML = STATE.customersList.map((c, idx) => `
    <tr onclick="openCustomerDetailsModal(${c.id})" class="hover:bg-emerald-50/70 cursor-pointer transition group">
      <td class="py-2.5 px-2.5 sm:py-4 sm:px-5 font-mono font-black text-emerald-700 text-xs sm:text-base">
        <span class="inline-block bg-emerald-100 text-emerald-800 px-2 sm:px-3 py-0.5 sm:py-1 rounded-lg sm:rounded-xl border border-emerald-200 group-hover:bg-emerald-600 group-hover:text-white transition">
          ${c.customer_code}
        </span>
      </td>
      <td class="py-2.5 px-2.5 sm:py-4 sm:px-5">
        <span class="font-display font-black text-slate-900 text-sm sm:text-lg group-hover:text-emerald-700 transition block">
          ${c.name}
        </span>
        <span class="text-[11px] sm:text-xs text-slate-500 font-medium">${c.phone}</span>
      </td>
      <td class="py-2.5 px-2.5 sm:py-4 sm:px-5 text-right whitespace-nowrap">
        <button onclick="event.stopPropagation(); openCustomerDetailsModal(${c.id})" class="px-2.5 py-1.5 sm:px-4 sm:py-2 bg-slate-100 group-hover:bg-emerald-600 group-hover:text-white text-slate-700 font-bold text-[11px] sm:text-xs rounded-xl transition shadow-sm inline-flex items-center gap-1">
          <span>View &amp; Bills</span>
          <i data-lucide="chevron-right" class="w-3.5 h-3.5 sm:w-4 sm:h-4"></i>
        </button>
      </td>
    </tr>
  `).join('');

  if (window.lucide) window.lucide.createIcons();
}

async function openAddCustomerModal() {
  playSound('click');
  
  // Fetch next available customer ID in A0..A10, B0..B10... series
  const nextRes = await apiFetch('/api/customers/next-id');
  const nextCode = (nextRes.ok && nextRes.data && nextRes.data.next_id) ? nextRes.data.next_id : 'A0';

  const badge = document.getElementById('custAutoIdBadge');
  if (badge) badge.innerText = nextCode;

  document.getElementById('custFormId').value = '';
  document.getElementById('custFormCode').value = nextCode;
  document.getElementById('custFormName').value = '';
  document.getElementById('custFormPhone').value = '';
  document.getElementById('custFormRegDate').value = new Date().toISOString().split('T')[0];
  document.getElementById('custFormPrice').value = STATE.activeVendorRate || 60.0;

  const modal = document.getElementById('customerModal');
  if (modal) modal.classList.remove('hidden');
}

function closeCustomerModal() {
  const modal = document.getElementById('customerModal');
  if (modal) modal.classList.add('hidden');
}

async function handleCustomerFormSubmit(e) {
  e.preventDefault();
  const name = document.getElementById('custFormName').value.trim();
  const phone = document.getElementById('custFormPhone').value.trim();
  const custCode = document.getElementById('custFormCode').value.trim();

  if (!name || !phone) {
    showToast("Please provide both Full Name and Mobile Number", true);
    return;
  }

  const payload = {
    customer_code: custCode,
    name: name,
    phone: phone,
    milk_price: STATE.activeVendorRate || 60.0,
    registration_date: new Date().toISOString().split('T')[0]
  };

  const res = await apiFetch('/api/customers', {
    method: 'POST',
    body: JSON.stringify(payload)
  });

  if (res.ok) {
    playSound('chime');
    closeCustomerModal();
    showToast(res.data.message || `Customer ${name} (${custCode}) added successfully!`);

    // Store in Cloud Firestore
    if (window.MilkFirebase && window.MilkFirebase.isReady()) {
      window.MilkFirebase.saveCustomer({
        customer_code: custCode,
        name: name,
        phone: phone,
        milk_price: STATE.activeVendorRate || 60.0,
        registration_date: new Date().toISOString().split('T')[0]
      }).catch(err => console.warn("[Firestore] Add customer error:", err));
    }

    loadCustomersTable();
    loadDailyEntrySheet();
  } else {
    showToast(res.data.error || "Failed to add customer", true);
  }
}

// ==============================================================
// 7.5 CUSTOMER DETAILS MODAL (EDIT, PAYMENT, MONTHLY & CUSTOM BILLS)
// ==============================================================
async function openCustomerDetailsModal(custId, keepActionsUnlocked = false) {
  playSound('click');
  STATE.activeDetailCustomerId = custId;

  const res = await apiFetch(`/api/customers/${custId}/history`);
  if (!res.ok) {
    showToast("Could not load customer details", true);
    return;
  }

  const data = res.data;
  STATE.activeDetailCustomer = data.customer;
  STATE.activeDetailHistory = data;
  const c = data.customer;

  // Populate Header
  document.getElementById('cdmCodeBadge').innerText = c.customer_code;
  document.getElementById('cdmName').innerText = c.name;
  document.getElementById('cdmPhone').innerText = c.phone;
  document.getElementById('cdmRegDate').innerText = c.registration_date;
  document.getElementById('cdmRate').innerText = Number(c.milk_price || 60).toFixed(1);

  // Populate Summary Cards
  document.getElementById('cdmTotalDays').innerText = `${data.total_delivery_days} Days`;
  document.getElementById('cdmTotalBilled').innerText = Number(data.lifetime_billed || 0).toFixed(2);
  document.getElementById('cdmTotalPaid').innerText = Number(data.total_paid || 0).toFixed(2);
  document.getElementById('cdmPendingBalance').innerText = Number(data.pending_balance || 0).toFixed(2);

  // Setup inline edit form values
  document.getElementById('cdmEditId').value = c.id;
  document.getElementById('cdmEditName').value = c.name;
  document.getElementById('cdmEditPhone').value = c.phone;
  document.getElementById('cdmEditRate').value = c.milk_price || 60.0;
  document.getElementById('cdmEditFormContainer').classList.add('hidden');
  if (!keepActionsUnlocked) {
    const actionsContainer = document.getElementById('cdmActionsFormContainer');
    if (actionsContainer) actionsContainer.classList.add('hidden');
    const actionsChevron = document.getElementById('cdmActionsChevron');
    if (actionsChevron) actionsChevron.innerText = '▾';
    resetCustomerActionsOtpGate();
  }

  // Load current month's data
  switchCdmView('monthly');
  loadCdmMonthlyData();

  const modal = document.getElementById('customerDetailsModal');
  if (modal) modal.classList.remove('hidden');

  if (window.lucide) window.lucide.createIcons();
}

function closeCustomerDetailsModal() {
  const modal = document.getElementById('customerDetailsModal');
  if (modal) modal.classList.add('hidden');
}

function switchCdmView(view) {
  playSound('click');
  const secMonthly = document.getElementById('cdmSec-monthly');
  const secCustom = document.getElementById('cdmSec-custom');
  const btnMonthly = document.getElementById('cdmTabBtn-monthly');
  const btnCustom = document.getElementById('cdmTabBtn-custom');

  if (view === 'monthly') {
    if (secMonthly) secMonthly.classList.remove('hidden');
    if (secCustom) secCustom.classList.add('hidden');
    if (btnMonthly) {
      btnMonthly.className = 'cdm-tab-btn active px-3 sm:px-4 py-2 rounded-xl text-xs font-bold bg-emerald-600 text-white transition flex items-center gap-1.5 shadow-sm';
    }
    if (btnCustom) {
      btnCustom.className = 'cdm-tab-btn px-3 sm:px-4 py-2 rounded-xl text-xs font-bold bg-white text-slate-700 hover:bg-emerald-50 border border-slate-200 transition flex items-center gap-1.5';
    }
  } else {
    if (secCustom) secCustom.classList.remove('hidden');
    if (secMonthly) secMonthly.classList.add('hidden');
    if (btnCustom) {
      btnCustom.className = 'cdm-tab-btn active px-3 sm:px-4 py-2 rounded-xl text-xs font-bold bg-emerald-600 text-white transition flex items-center gap-1.5 shadow-sm';
    }
    if (btnMonthly) {
      btnMonthly.className = 'cdm-tab-btn px-3 sm:px-4 py-2 rounded-xl text-xs font-bold bg-white text-slate-700 hover:bg-emerald-50 border border-slate-200 transition flex items-center gap-1.5';
    }
    loadCdmCustomRangeData();
  }
}

async function loadCdmMonthlyData() {
  if (!STATE.activeDetailCustomerId) return;
  const monthInput = document.getElementById('cdmMonthInput');
  const month = monthInput ? monthInput.value : new Date().toISOString().slice(0, 7);

  const res = await apiFetch(`/api/customers/${STATE.activeDetailCustomerId}/history?month=${month}`);
  if (!res.ok) return;

  const entries = res.data.daily_entries || [];
  const tbody = document.getElementById('cdmMonthlyTableBody');
  if (!tbody) return;

  if (entries.length === 0) {
    tbody.innerHTML = `<tr><td colspan="4" class="text-center py-6 text-slate-400 font-bold">No deliveries in ${month}.</td></tr>`;
    return;
  }

  tbody.innerHTML = entries.map(e => `
    <tr class="hover:bg-slate-50 transition">
      <td class="py-2.5 px-3 font-semibold text-slate-900">${e.collection_date}</td>
      <td class="py-2.5 px-3">
        <span class="text-[10px] font-bold px-2 py-0.5 rounded ${e.shift === 'Evening' ? 'bg-indigo-100 text-indigo-800' : 'bg-amber-100 text-amber-800'}">
          ${e.shift || 'Morning'}
        </span>
      </td>
      <td class="py-2.5 px-3 text-right font-black text-orange-700">₹${Number(e.amount).toFixed(2)}</td>
      <td class="py-2.5 px-3 text-right font-mono font-bold text-slate-700">${Number(e.quantity || 0).toFixed(2)} L</td>
    </tr>
  `).join('');
}

async function loadCdmCustomRangeData() {
  if (!STATE.activeDetailCustomerId) return;
  const start = document.getElementById('cdmStartDate') ? document.getElementById('cdmStartDate').value : '2026-11-01';
  const end = document.getElementById('cdmEndDate') ? document.getElementById('cdmEndDate').value : '2026-11-07';

  const res = await apiFetch(`/api/customers/${STATE.activeDetailCustomerId}/history?start_date=${start}&end_date=${end}`);
  if (!res.ok) return;

  const entries = res.data.daily_entries || [];
  const tbody = document.getElementById('cdmCustomTableBody');
  if (!tbody) return;

  if (entries.length === 0) {
    tbody.innerHTML = `<tr><td colspan="4" class="text-center py-6 text-slate-400 font-bold">No deliveries between ${start} and ${end}.</td></tr>`;
    return;
  }

  tbody.innerHTML = entries.map(e => `
    <tr class="hover:bg-slate-50 transition">
      <td class="py-2.5 px-3 font-semibold text-slate-900">${e.collection_date}</td>
      <td class="py-2.5 px-3">
        <span class="text-[10px] font-bold px-2 py-0.5 rounded ${e.shift === 'Evening' ? 'bg-indigo-100 text-indigo-800' : 'bg-amber-100 text-amber-800'}">
          ${e.shift || 'Morning'}
        </span>
      </td>
      <td class="py-2.5 px-3 text-right font-black text-orange-700">₹${Number(e.amount).toFixed(2)}</td>
      <td class="py-2.5 px-3 text-right font-mono font-bold text-slate-700">${Number(e.quantity || 0).toFixed(2)} L</td>
    </tr>
  `).join('');
}

function toggleCustomerEditForm() {
  playSound('click');
  const container = document.getElementById('cdmEditFormContainer');
  if (!container) return;

  // If container is currently hidden, require phone verification to open it
  if (container.classList.contains('hidden')) {
    requestPhoneVerification('edit_customer', () => {
      container.classList.remove('hidden');
      const nameInput = document.getElementById('cdmEditName');
      if (nameInput) nameInput.focus();
    });
  } else {
    container.classList.add('hidden');
  }
}

async function handleCdmEditSubmit(e) {
  e.preventDefault();
  if (!STATE.activeDetailCustomerId) return;

  const name = document.getElementById('cdmEditName').value.trim();
  const phone = document.getElementById('cdmEditPhone').value.trim();
  const rate = parseFloat(document.getElementById('cdmEditRate').value) || 60.0;

  const res = await apiFetch(`/api/customers/${STATE.activeDetailCustomerId}`, {
    method: 'PUT',
    body: JSON.stringify({
      name: name,
      phone: phone,
      milk_price: rate
    })
  });

  if (res.ok) {
    playSound('chime');
    showToast(`Updated customer ${name} successfully! Custom rate: ₹${rate}/L.`);
    toggleCustomerEditForm();

    // Update in Cloud Firestore
    if (window.MilkFirebase && window.MilkFirebase.isReady()) {
      const activeCode = STATE.activeDetailCustomer ? STATE.activeDetailCustomer.customer_code : '';
      window.MilkFirebase.saveCustomer({
        customer_code: activeCode,
        name: name,
        phone: phone,
        milk_price: rate
      }).catch(err => console.warn("[Firestore] Update customer error:", err));
    }

    openCustomerDetailsModal(STATE.activeDetailCustomerId);
    loadCustomersTable();
    loadDailyEntrySheet();
  } else {
    showToast(res.data.error || "Failed to update customer", true);
  }
}

function openPaymentForActiveCustomer() {
  if (!STATE.activeDetailCustomerId) return;
  const custId = STATE.activeDetailCustomerId;
  closeCustomerDetailsModal();
  openPaymentModal();
  const sel = document.getElementById('payCustSelect');
  if (sel) sel.value = custId;
}

// Print & PDF for Customer Current Month
function printCustomerCurrentMonthBill() {
  if (!STATE.activeDetailCustomerId) return;
  const month = document.getElementById('cdmMonthInput') ? document.getElementById('cdmMonthInput').value : '2026-11';
  generateIndividualBillModal(STATE.activeDetailCustomerId, month);
}

function downloadCustomerCurrentMonthPdf() {
  if (!STATE.activeDetailCustomerId) return;
  const month = document.getElementById('cdmMonthInput') ? document.getElementById('cdmMonthInput').value : '2026-11';
  generateIndividualBillModal(STATE.activeDetailCustomerId, month);
  setTimeout(triggerDownloadPdfBill, 300);
}

// Print & PDF for Customer Custom Range
async function printCustomerCustomRangeBill() {
  if (!STATE.activeDetailCustomerId) return;
  const start = document.getElementById('cdmStartDate') ? document.getElementById('cdmStartDate').value : '2026-11-01';
  const end = document.getElementById('cdmEndDate') ? document.getElementById('cdmEndDate').value : '2026-11-07';
  
  await renderCustomRangeBillModal(STATE.activeDetailCustomerId, start, end);
}

async function downloadCustomerCustomRangePdf() {
  if (!STATE.activeDetailCustomerId) return;
  const start = document.getElementById('cdmStartDate') ? document.getElementById('cdmStartDate').value : '2026-11-01';
  const end = document.getElementById('cdmEndDate') ? document.getElementById('cdmEndDate').value : '2026-11-07';
  
  await renderCustomRangeBillModal(STATE.activeDetailCustomerId, start, end);
  setTimeout(triggerDownloadPdfBill, 300);
}

async function renderCustomRangeBillModal(custId, start, end) {
  const res = await apiFetch(`/api/customers/${custId}/history?start_date=${start}&end_date=${end}`);
  if (!res.ok) return;

  const d = res.data;
  const c = d.customer;

  document.getElementById('a4CustName').innerText = c.name;
  document.getElementById('a4CustCode').innerText = c.customer_code;
  document.getElementById('a4CustPhone').innerText = c.phone;
  document.getElementById('a4CustAddress').innerText = c.address || 'Local Resident';
  document.getElementById('a4BillingPeriod').innerText = `${start} to ${end}`;
  document.getElementById('a4DeliveryDays').innerText = `${d.total_delivery_days} Days`;
  document.getElementById('a4TotalQty').innerText = `${d.total_quantity_for_period.toFixed(1)} L`;
  document.getElementById('a4BillNumber').innerText = `BILL-${c.customer_code}-${start.replace(/-/g, '')}`;

  const tbody = document.getElementById('a4BillItemsBody');
  tbody.innerHTML = d.daily_entries.map(e => `
    <tr>
      <td class="py-1.5 px-3 border-r border-slate-200">${e.collection_date}</td>
      <td class="py-1.5 px-3 border-r border-slate-200">${e.shift || 'Delivered'}</td>
      <td class="py-1.5 px-3 text-right border-r border-slate-200 font-mono">${e.quantity.toFixed(1)} L</td>
      <td class="py-1.5 px-3 text-right font-bold">₹${e.amount.toFixed(2)}</td>
    </tr>
  `).join('');

  document.getElementById('a4TotalBilled').innerText = d.total_amount_for_period.toFixed(2);
  document.getElementById('a4AmountPaid').innerText = d.total_paid.toFixed(2);
  document.getElementById('a4NetPending').innerText = d.pending_balance.toFixed(2);
  document.getElementById('a4PaymentStatus').innerText = d.pending_balance <= 0 ? 'PAID' : 'PENDING';

  const modal = document.getElementById('printBillModal');
  if (modal) modal.classList.remove('hidden');
}

// ==============================================================
// 8. DAILY RECORDS & HISTORY (MASTER PROMPT #7)
// ==============================================================
let _dailyRecordsTimer = null;
function loadDailyRecordsDebounced() {
  clearTimeout(_dailyRecordsTimer);
  _dailyRecordsTimer = setTimeout(loadDailyRecords, 180);
}

async function loadDailyRecords() {
  const monthVal = document.getElementById('recordFilterMonth') ? document.getElementById('recordFilterMonth').value : '';
  const qVal = document.getElementById('recordSearchInput') ? document.getElementById('recordSearchInput').value : '';

  let url = `/api/daily-records?`;
  if (monthVal) url += `month=${encodeURIComponent(monthVal)}&`;
  if (qVal) url += `q=${encodeURIComponent(qVal)}&`;

  const res = await apiFetch(url);
  if (!res.ok) return;

  const records = res.data.records || [];
  const tbody = document.getElementById('dailyRecordsTableBody');
  if (!tbody) return;

  if (records.length === 0) {
    tbody.innerHTML = `<tr><td colspan="8" class="text-center py-8 text-slate-400">No records found matching filters.</td></tr>`;
    return;
  }

  tbody.innerHTML = records.map(r => `
    <tr class="hover:bg-slate-50 transition">
      <td class="py-2.5 px-3 font-semibold text-slate-800">${r.collection_date}</td>
      <td class="py-2.5 px-3 font-mono font-bold text-orange-700">${r.customer_code}</td>
      <td class="py-2.5 px-4 font-bold text-slate-900">${r.customer_name}</td>
      <td class="py-2.5 px-3 font-mono text-slate-500 text-[11px]">${r.phone}</td>
      <td class="py-2.5 px-3 text-right font-display font-extrabold text-orange-700">₹${r.amount.toFixed(2)}</td>
      <td class="py-2.5 px-3 text-right font-medium text-slate-700">${r.quantity > 0 ? r.quantity.toFixed(1) + ' L' : '-'}</td>
      <td class="py-2.5 px-3 text-slate-500 text-[11px]">${r.notes || ''}</td>
      <td class="py-2.5 px-3 text-center">
        <button onclick="promptEditRecord(${r.record_id}, ${r.amount})" title="Quick Edit Amount" class="p-1 rounded text-amber-600 hover:bg-amber-50">
          <i data-lucide="edit" class="w-3.5 h-3.5"></i>
        </button>
        <button onclick="deleteRecordItem(${r.record_id})" title="Delete" class="p-1 rounded text-rose-600 hover:bg-rose-50">
          <i data-lucide="trash" class="w-3.5 h-3.5"></i>
        </button>
      </td>
    </tr>
  `).join('');

  lucide.createIcons();
}

function clearRecordFilters() {
  if (document.getElementById('recordFilterMonth')) document.getElementById('recordFilterMonth').value = '';
  if (document.getElementById('recordSearchInput')) document.getElementById('recordSearchInput').value = '';
  loadDailyRecords();
}

async function promptEditRecord(recordId, currentAmt) {
  const newAmt = prompt(`Enter new Amount (₹) for record #${recordId}:`, currentAmt);
  if (newAmt === null) return;
  const num = parseFloat(newAmt);
  if (isNaN(num)) return;

  const res = await apiFetch(`/api/daily-records/${recordId}`, {
    method: 'PUT',
    body: JSON.stringify({ amount: num, quantity: round(num / 30, 2), notes: "Updated by vendor" })
  });
  if (res.ok) {
    playSound('chime');
    showToast("Record updated successfully!");
    loadDailyRecords();
    loadDashboardStats();
  }
}

async function deleteRecordItem(recordId) {
  if (!confirm("Delete this delivery record?")) return;
  const res = await apiFetch(`/api/daily-records/${recordId}`, { method: 'DELETE' });
  if (res.ok) {
    playSound('click');
    showToast("Record deleted.");
    loadDailyRecords();
    loadDashboardStats();
  }
}

// ==============================================================
// 9. CUSTOMER-WISE HISTORY & LEDGER (MASTER PROMPT #8)
// ==============================================================
async function populateCustomerDropdowns() {
  if (STATE.customersList.length === 0) {
    const res = await apiFetch('/api/customers');
    if (res.ok) STATE.customersList = res.data.customers || [];
  }

  const dropdowns = ['historyCustSelect', 'payCustSelect', 'crCustSelect'];
  dropdowns.forEach(id => {
    const sel = document.getElementById(id);
    if (!sel) return;

    const currentVal = sel.value;
    let html = id === 'crCustSelect' ? `<option value="all">All Customers (Master Report)</option>` : '';

    html += STATE.customersList.map(c => `
      <option value="${c.id}">${c.customer_code} - ${c.name} (${c.phone})</option>
    `).join('');

    sel.innerHTML = html;
    if (currentVal && sel.querySelector(`option[value="${currentVal}"]`)) {
      sel.value = currentVal;
    }
  });

  if (document.getElementById('historyCustSelect')) {
    loadCustomerHistory();
  }
}

function inspectCustomerHistory(custId) {
  openCustomerDetailsModal(custId);
}

async function loadCustomerHistory() {
  const sel = document.getElementById('historyCustSelect');
  if (!sel || !sel.value) return;
  const custId = sel.value;

  const res = await apiFetch(`/api/customers/${custId}/history`);
  if (!res.ok) return;

  const d = res.data;
  const c = d.customer;

  // Header Card
  const header = document.getElementById('custHistoryHeaderCard');
  if (header) {
    header.innerHTML = `
      <div class="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-4 pb-4 border-b border-slate-100">
        <div>
          <div class="flex items-center gap-2">
            <h3 class="font-display font-black text-xl text-slate-900">${c.name}</h3>
            <span class="bg-orange-100 text-orange-800 text-xs font-mono font-bold px-2 py-0.5 rounded">${c.customer_code}</span>
          </div>
          <p class="text-xs text-slate-500 mt-0.5">${c.address} &bull; Mobile: ${c.phone}</p>
        </div>
        <div class="flex flex-wrap items-center gap-2">
          <button onclick="generateIndividualBillModal(${c.id})" class="bg-emerald-600 hover:bg-emerald-700 text-white font-bold px-4 py-2 rounded-xl text-xs flex items-center gap-1.5 transition">
            <i data-lucide="printer" class="w-4 h-4"></i> Print Bill
          </button>
        </div>
      </div>

      <div class="grid grid-cols-2 md:grid-cols-4 gap-3 mt-4 text-xs">
        <div class="bg-slate-50 p-3 rounded-xl border border-slate-100">
          <span class="text-slate-400 block mb-0.5">Total Deliveries</span>
          <strong class="text-slate-900 text-base font-bold">${d.total_delivery_days} Days</strong>
        </div>
        <div class="bg-slate-50 p-3 rounded-xl border border-slate-100">
          <span class="text-slate-400 block mb-0.5">Total Billed</span>
          <strong class="text-orange-700 text-base font-bold">₹${d.lifetime_billed.toFixed(2)}</strong>
        </div>
        <div class="bg-slate-50 p-3 rounded-xl border border-slate-100">
          <span class="text-slate-400 block mb-0.5">Amount Paid</span>
          <strong class="text-emerald-700 text-base font-bold">₹${d.total_paid.toFixed(2)}</strong>
        </div>
        <div class="bg-rose-50 p-3 rounded-xl border border-rose-100">
          <span class="text-rose-700 block mb-0.5 font-bold">Pending Balance</span>
          <strong class="text-rose-700 text-base font-display font-extrabold">₹${d.pending_balance.toFixed(2)}</strong>
        </div>
      </div>
    `;
  }

  // Deliveries Table
  const delBody = document.getElementById('custHistoryDeliveriesBody');
  if (delBody) {
    if (d.daily_entries.length === 0) {
      delBody.innerHTML = `<tr><td colspan="4" class="text-center py-6 text-slate-400">No delivery entries recorded.</td></tr>`;
    } else {
      delBody.innerHTML = d.daily_entries.map(e => `
        <tr>
          <td class="py-2 px-3 font-semibold text-slate-800">${e.collection_date}</td>
          <td class="py-2 px-3 text-right font-bold text-orange-700">₹${e.amount.toFixed(2)}</td>
          <td class="py-2 px-3 text-right text-slate-600">${e.quantity > 0 ? e.quantity.toFixed(1) + ' L' : '-'}</td>
          <td class="py-2 px-3 text-slate-500 text-[11px]">${e.notes || ''}</td>
        </tr>
      `).join('');
    }
  }

  // Payments Table
  const payBody = document.getElementById('custHistoryPaymentsBody');
  if (payBody) {
    if (d.payments.length === 0) {
      payBody.innerHTML = `<tr><td colspan="4" class="text-center py-6 text-slate-400">No payments recorded.</td></tr>`;
    } else {
      payBody.innerHTML = d.payments.map(p => `
        <tr>
          <td class="py-2 px-3 font-semibold text-slate-800">${p.payment_date}</td>
          <td class="py-2 px-3 text-right font-bold text-emerald-700">₹${p.amount.toFixed(2)}</td>
          <td class="py-2 px-3 text-slate-600">${p.payment_method}</td>
          <td class="py-2 px-3 text-slate-500 text-[11px]">${p.remarks || ''}</td>
        </tr>
      `).join('');
    }
  }

  lucide.createIcons();
}

// ==============================================================
// 10. DIGITAL LED BOARD (SAFELY SKIPPED IF VIEW NOT IN DOM)
// ==============================================================
async function loadDigitalBoard() {
  const elLed = document.getElementById('ledTotalCust');
  if (!elLed) return; // Safely skip if LED view not in DOM

  const res = await apiFetch('/api/digital-board');
  if (!res.ok) return;

  const d = res.data;
  if (elLed) elLed.innerText = d.total_customers || 50;
  const elCol = document.getElementById('ledTodayCollection');
  if (elCol) elCol.innerText = Number(d.today_collection || 0).toFixed(2);
  const elQty = document.getElementById('ledTodayQty');
  if (elQty) elQty.innerText = Number(d.today_quantity || 0).toFixed(1);
  const elSrv = document.getElementById('ledServedCount');
  if (elSrv) elSrv.innerText = d.customers_served_today || 0;
  const elPen = document.getElementById('ledPendingPayments');
  if (elPen) elPen.innerText = Number(d.total_pending_payments || 0).toFixed(2);

  const tickerBody = document.getElementById('ledTickerBody');
  if (tickerBody) {
    const entries = d.today_entries || [];
    if (entries.length === 0) {
      tickerBody.innerHTML = `<tr><td colspan="4" class="text-center py-6 text-slate-500">No milk collection entries saved yet for today. Use Daily Entry to add records.</td></tr>`;
    } else {
      tickerBody.innerHTML = entries.map(t => `
        <tr class="hover:bg-slate-900 transition">
          <td class="py-2 px-3 text-cyan-400 font-bold">${t.customer_code}</td>
          <td class="py-2 px-3 font-bold text-white">${t.customer_name}</td>
          <td class="py-2 px-3 text-right font-black led-glow-orange">₹${Number(t.amount).toFixed(2)}</td>
          <td class="py-2 px-3 text-right text-slate-400">${t.quantity > 0 ? t.quantity.toFixed(1) + ' L' : '-'}</td>
        </tr>
      `).join('');
    }
  }
}

function openDigitalBoardModal() {
  playSound('click');
  switchTab('digital-board-view');
}

function toggleFullscreenLed() {
  const el = document.querySelector('.led-board-wrapper');
  if (!document.fullscreenElement) {
    if (el && el.requestFullscreen) el.requestFullscreen();
  } else {
    if (document.exitFullscreen) document.exitFullscreen();
  }
}

// ==============================================================
// 11. MONTHLY BILLING SYSTEM (MASTER PROMPT #10)
// ==============================================================
async function loadMonthlyBills() {
  const monthInput = document.getElementById('billingMonthInput');
  const month = monthInput ? monthInput.value : '2026-11';

  const res = await apiFetch(`/api/billing/monthly?month=${month}`);
  if (!res.ok) return;

  const d = res.data;
  document.getElementById('mbSummaryMonth').innerText = month;
  document.getElementById('mbGrandTotalBilled').innerText = Number(d.grand_total_amount || 0).toFixed(2);
  document.getElementById('mbGrandTotalPaid').innerText = Number(d.grand_total_paid || 0).toFixed(2);
  document.getElementById('mbGrandTotalPending').innerText = Number(d.grand_total_pending || 0).toFixed(2);

  const tbody = document.getElementById('monthlyBillingTableBody');
  if (!tbody) return;

  tbody.innerHTML = (d.bills || []).map(b => {
    let statusBadge = 'bg-slate-100 text-slate-600';
    if (b.payment_status === 'Paid') statusBadge = 'bg-emerald-100 text-emerald-800';
    if (b.payment_status === 'Partial') statusBadge = 'bg-amber-100 text-amber-800';
    if (b.payment_status === 'Unpaid') statusBadge = 'bg-rose-100 text-rose-800';

    return `
      <tr class="hover:bg-slate-50 transition">
        <td class="py-3 px-3 font-mono font-bold text-orange-700">${b.customer_code}</td>
        <td class="py-3 px-4 font-bold text-slate-900">${b.customer_name}</td>
        <td class="py-3 px-3 font-mono text-slate-500 text-[11px]">${b.phone}</td>
        <td class="py-3 px-3 text-center font-bold text-slate-800">${b.delivery_days}</td>
        <td class="py-3 px-3 text-right font-medium text-slate-600">${b.total_quantity > 0 ? b.total_quantity.toFixed(1) + ' L' : '-'}</td>
        <td class="py-3 px-3 text-right font-display font-extrabold text-slate-900">₹${b.monthly_amount.toFixed(2)}</td>
        <td class="py-3 px-3 text-right font-bold text-emerald-700">₹${b.amount_paid.toFixed(2)}</td>
        <td class="py-3 px-3 text-right font-bold text-rose-600">₹${b.pending_balance.toFixed(2)}</td>
        <td class="py-3 px-3 text-center">
          <span class="px-2.5 py-1 rounded-full text-xs font-bold ${statusBadge}">${b.payment_status}</span>
        </td>
        <td class="py-3 px-3 text-center">
          <div class="flex items-center justify-center gap-2">
            <button onclick="generateIndividualBillModal(${b.customer_id}, '${month}')" class="px-3.5 py-1.5 bg-emerald-600 hover:bg-emerald-700 text-white rounded-xl text-xs font-bold shadow-sm transition flex items-center gap-1">
              <i data-lucide="printer" class="w-3.5 h-3.5"></i> Print Bill
            </button>
          </div>
        </td>
      </tr>
    `;
  }).join('');
}

function shareBillOnWhatsApp(phone, name, month, days, total, paid, pending) {
  playSound('click');
  const cleanPhone = String(phone).replace(/\D/g, '');
  const phoneWithCountry = cleanPhone.length === 10 ? `91${cleanPhone}` : cleanPhone;
  const msg = encodeURIComponent(
    `*MILK CENTER MANAGEMENT RECORD - MILK BILL STATEMENT*\n\n` +
    `Hello *${name}*,\n` +
    `Here is your milk delivery statement for *${month}*:\n` +
    `• Days Delivered: *${days} days*\n` +
    `• Total Billed Amount: *Rs. ${Number(total).toFixed(2)}*\n` +
    `• Amount Paid: *Rs. ${Number(paid).toFixed(2)}*\n` +
    `• *Pending Outstanding Balance: Rs. ${Number(pending).toFixed(2)}*\n\n` +
    `Kindly settle any pending balance via Cash or UPI.\n` +
    `*MILK CENTER MANAGEMENT RECORD* - "Good for your health"\n` +
    `Helpline: +91 98480 12345`
  );
  window.open(`https://api.whatsapp.com/send?phone=${phoneWithCountry}&text=${msg}`, '_blank');
}

// ==============================================================
// 12. CUSTOM DATE RANGE BILLING (MASTER PROMPT #11)
// ==============================================================
async function generateCustomRangeReport() {
  const custSel = document.getElementById('crCustSelect');
  if (!custSel) return;
  const custId = custSel.value;
  const start = document.getElementById('crStartDate').value;
  const end = document.getElementById('crEndDate').value;

  if (!start || !end) {
    showToast("Please select Start and End date", true);
    return;
  }

  const res = await apiFetch(`/api/billing/custom-range?customer_id=${custId}&start_date=${start}&end_date=${end}`);
  if (!res.ok) {
    showToast(res.data.error || "Failed to generate report", true);
    return;
  }

  const container = document.getElementById('customRangeResultContainer');
  if (!container) return;

  const d = res.data;

  if (d.mode === 'individual') {
    const c = d.customer;
    container.innerHTML = `
      <div class="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-3 pb-4 border-b border-slate-200">
        <div>
          <h3 class="font-display font-bold text-lg text-slate-900">${c.name} (${c.customer_code})</h3>
          <p class="text-xs text-slate-500">Period: ${start} to ${end}</p>
        </div>
        <div class="flex gap-2">
          <button onclick="openPrintBillModalFromData(${JSON.stringify(d).replace(/"/g, '&quot;')})" class="bg-emerald-600 hover:bg-emerald-700 text-white font-bold px-4 py-2 rounded-xl text-xs flex items-center gap-1.5 shadow-sm transition">
            <i data-lucide="printer" class="w-4 h-4"></i> Print Bill
          </button>
        </div>
      </div>

      <div class="grid grid-cols-2 md:grid-cols-4 gap-3 text-xs my-4">
        <div class="bg-slate-50 p-3 rounded-xl border border-slate-100">
          <span class="text-slate-400 block mb-0.5">Delivery Days</span>
          <strong class="text-slate-900 text-base font-bold">${d.delivery_days} Days</strong>
        </div>
        <div class="bg-slate-50 p-3 rounded-xl border border-slate-100">
          <span class="text-slate-400 block mb-0.5">Total Amount</span>
          <strong class="text-orange-700 text-base font-bold">₹${d.total_amount.toFixed(2)}</strong>
        </div>
        <div class="bg-slate-50 p-3 rounded-xl border border-slate-100">
          <span class="text-slate-400 block mb-0.5">Paid</span>
          <strong class="text-emerald-700 text-base font-bold">₹${d.amount_paid.toFixed(2)}</strong>
        </div>
        <div class="bg-rose-50 p-3 rounded-xl border border-rose-100">
          <span class="text-rose-700 block mb-0.5 font-bold">Pending Balance</span>
          <strong class="text-rose-700 text-base font-display font-extrabold">₹${d.pending_balance.toFixed(2)}</strong>
        </div>
      </div>

      <div class="overflow-x-auto">
        <table class="w-full text-left text-xs">
          <thead class="bg-slate-100 text-slate-600 font-bold border-b border-slate-200">
            <tr>
              <th class="py-2.5 px-3">Date</th>
              <th class="py-2.5 px-3 text-right">Amount (₹)</th>
              <th class="py-2.5 px-3 text-right">Quantity (L)</th>
              <th class="py-2.5 px-3">Remarks</th>
            </tr>
          </thead>
          <tbody class="divide-y divide-slate-100">
            ${d.daily_entries.map(e => `
              <tr>
                <td class="py-2 px-3 font-semibold text-slate-800">${e.collection_date}</td>
                <td class="py-2 px-3 text-right font-bold text-orange-700">₹${e.amount.toFixed(2)}</td>
                <td class="py-2 px-3 text-right text-slate-600">${e.quantity > 0 ? e.quantity.toFixed(1) + ' L' : '-'}</td>
                <td class="py-2 px-3 text-slate-500">${e.notes || ''}</td>
              </tr>
            `).join('')}
          </tbody>
        </table>
      </div>
    `;
  } else {
    // All customers master range table
    container.innerHTML = `
      <div class="flex justify-between items-center pb-3 border-b border-slate-200">
        <div>
          <h3 class="font-display font-bold text-lg text-slate-900">All Customers Report (${start} to ${end})</h3>
          <p class="text-xs text-slate-500">${d.total_customers} registered customers summarized</p>
        </div>
        <button onclick="window.print()" class="bg-slate-900 text-white font-bold px-4 py-2 rounded-xl text-xs flex items-center gap-1.5">
          <i data-lucide="printer" class="w-4 h-4"></i> Print Master Sheet
        </button>
      </div>

      <div class="overflow-x-auto max-h-[500px] overflow-y-auto">
        <table class="w-full text-left text-xs">
          <thead class="sticky top-0 bg-slate-100 text-slate-600 font-bold border-b border-slate-200">
            <tr>
              <th class="py-2.5 px-3">Customer ID</th>
              <th class="py-2.5 px-4">Customer Name</th>
              <th class="py-2.5 px-3">Mobile</th>
              <th class="py-2.5 px-3 text-center">Delivery Days</th>
              <th class="py-2.5 px-3 text-right">Total Amount (₹)</th>
              <th class="py-2.5 px-3 text-right">Total Qty (L)</th>
            </tr>
          </thead>
          <tbody class="divide-y divide-slate-100">
            ${d.customers.map(c => `
              <tr class="hover:bg-slate-50">
                <td class="py-2 px-3 font-mono font-bold text-orange-700">${c.customer_code}</td>
                <td class="py-2 px-4 font-bold text-slate-900">${c.customer_name}</td>
                <td class="py-2 px-3 font-mono text-slate-500">${c.phone}</td>
                <td class="py-2 px-3 text-center font-bold">${c.delivery_days}</td>
                <td class="py-2 px-3 text-right font-display font-extrabold text-orange-700">₹${Number(c.total_amount).toFixed(2)}</td>
                <td class="py-2 px-3 text-right">${c.total_qty > 0 ? c.total_qty.toFixed(1) + ' L' : '-'}</td>
              </tr>
            `).join('')}
          </tbody>
        </table>
      </div>
    `;
  }

  lucide.createIcons();
}

// ==============================================================
// 13. PRINT & DOWNLOAD PDF BILLS (MASTER PROMPT #12 - COMPULSORY)
// ==============================================================
async function generateIndividualBillModal(custId, month = '2026-11') {
  playSound('click');
  const res = await apiFetch(`/api/customers/${custId}/history?month=${month}`);
  if (!res.ok) return;

  const d = res.data;
  const c = d.customer;

  openPrintBillModalFromData({
    customer: c,
    start_date: `${month}-01`,
    end_date: `${month}-30`,
    delivery_days: d.total_delivery_days,
    total_quantity: d.total_quantity_for_period,
    total_amount: d.total_amount_for_period,
    amount_paid: d.total_paid,
    pending_balance: d.pending_balance,
    daily_entries: d.daily_entries
  });
}

function openPrintBillModalFromData(data) {
  const c = data.customer;

  // Dynamic Dairy & Owner Details for Bill Header (per user request)
  const dairyName = STATE.activeDairyName || 'MILK CENTER MANAGEMENT RECORD';
  const tagline = STATE.activeVendorTagline || 'Good for your health';
  const address = STATE.activeVendorAddress || 'Main Road, Dairy Farm Cluster';
  const phone = STATE.activeVendorPhone || '9848012345';
  const email = STATE.activeVendorEmail || 'owner@milkcenter.com';
  const owner = STATE.activeVendorName || 'Milk Center Owner';

  const dName = document.getElementById('a4DairyName');
  if (dName) dName.innerText = dairyName;
  const dTag = document.getElementById('a4DairyTagline');
  if (dTag) dTag.innerText = `"${tagline}"`;
  const dContact = document.getElementById('a4DairyContact');
  if (dContact) {
    dContact.innerHTML = `${address} &bull; <strong>Owner:</strong> ${owner} &bull; <strong>Phone:</strong> +91 ${phone} &bull; <strong>Email:</strong> ${email}`;
  }
  const dThanks = document.getElementById('a4ThankYouDairyName');
  if (dThanks) dThanks.innerText = dairyName;

  document.getElementById('a4CustName').innerText = c.name;
  document.getElementById('a4CustCode').innerText = c.customer_code;
  document.getElementById('a4CustPhone').innerText = c.phone;
  document.getElementById('a4CustAddress').innerText = c.address;
  document.getElementById('a4BillingPeriod').innerText = `${data.start_date} to ${data.end_date}`;
  document.getElementById('a4DeliveryDays').innerText = `${data.delivery_days} Days`;
  document.getElementById('a4TotalQty').innerText = `${(data.total_quantity || 0).toFixed(1)} L`;
  document.getElementById('a4TotalBilled').innerText = Number(data.total_amount || 0).toFixed(2);
  document.getElementById('a4AmountPaid').innerText = Number(data.amount_paid || 0).toFixed(2);
  document.getElementById('a4NetPending').innerText = Number(data.pending_balance || 0).toFixed(2);
  document.getElementById('a4BillPrintDate').innerText = new Date().toISOString().split('T')[0];
  document.getElementById('a4BillNumber').innerText = `ND-${c.customer_code}-${new Date().getMonth() + 1}`;

  const statusBadge = document.getElementById('a4PaymentStatus');
  if (statusBadge) {
    if (data.pending_balance === 0 && data.total_amount > 0) {
      statusBadge.className = 'px-2 py-0.5 rounded text-[11px] font-bold bg-emerald-100 text-emerald-800';
      statusBadge.innerText = 'PAID IN FULL';
    } else if (data.amount_paid > 0) {
      statusBadge.className = 'px-2 py-0.5 rounded text-[11px] font-bold bg-amber-100 text-amber-800';
      statusBadge.innerText = 'PARTIALLY PAID';
    } else {
      statusBadge.className = 'px-2 py-0.5 rounded text-[11px] font-bold bg-rose-100 text-rose-800';
      statusBadge.innerText = 'PAYMENT PENDING';
    }
  }

  const tbody = document.getElementById('a4BillItemsBody');
  if (tbody) {
    const entries = data.daily_entries || [];
    if (entries.length === 0) {
      tbody.innerHTML = `<tr><td colspan="4" class="text-center py-4 text-slate-400">No deliveries recorded during this period.</td></tr>`;
    } else {
      tbody.innerHTML = entries.map(e => `
        <tr>
          <td class="py-1.5 px-3 border-r border-slate-200 font-semibold">${e.collection_date}</td>
          <td class="py-1.5 px-3 border-r border-slate-200 text-slate-600">${e.notes || 'Daily Morning Milk'}</td>
          <td class="py-1.5 px-3 text-right border-r border-slate-200">${e.quantity > 0 ? e.quantity.toFixed(1) : '-'}</td>
          <td class="py-1.5 px-3 text-right font-bold text-slate-900">₹${Number(e.amount).toFixed(2)}</td>
        </tr>
      `).join('');
    }
  }

  const modal = document.getElementById('printBillModal');
  if (modal) modal.classList.remove('hidden');
}

function closePrintBillModal() {
  const modal = document.getElementById('printBillModal');
  if (modal) modal.classList.add('hidden');
}

function triggerPrintBill() {
  playSound('click');
  window.print();
}

function triggerDownloadPdfBill() {
  playSound('chime');
  const element = document.getElementById('printableBillArea');
  const custName = document.getElementById('a4CustName').innerText.replace(/\s+/g, '_');
  const filename = `Milk_Center_Bill_${custName}.pdf`;

  showToast("Generating high-definition PDF bill...");

  const opt = {
    margin: [10, 10, 10, 10],
    filename: filename,
    image: { type: 'jpeg', quality: 0.98 },
    html2canvas: { scale: 2, useCORS: true },
    jsPDF: { unit: 'mm', format: 'a4', orientation: 'portrait' }
  };

  if (window.html2pdf) {
    window.html2pdf().set(opt).from(element).save().then(() => {
      showToast(`Downloaded ${filename} successfully!`);
    }).catch(err => {
      console.error(err);
      window.print();
    });
  } else {
    window.print();
  }
}

function printMonthlyMasterReport() {
  playSound('click');
  const monthInput = document.getElementById('billingMonthInput');
  const month = monthInput ? monthInput.value : new Date().toISOString().slice(0, 7);
  openMonthlyMasterReportModal(month);
}

async function openMonthlyMasterReportModal(month = '2026-11') {
  playSound('click');
  showToast("Loading Monthly Master Statement...");

  const res = await apiFetch(`/api/billing/monthly?month=${month}`);
  if (!res.ok) {
    showToast("Failed to load monthly data", true);
    return;
  }

  const d = res.data;

  // Dynamic Dairy & Owner Details for Master Sheet Header (per user request)
  const dairyName = STATE.activeDairyName || 'MILK CENTER MANAGEMENT RECORD';
  const tagline = STATE.activeVendorTagline || 'Good for your health';
  const address = STATE.activeVendorAddress || 'Main Road, Dairy Farm Cluster';
  const phone = STATE.activeVendorPhone || '9848012345';
  const email = STATE.activeVendorEmail || 'owner@milkcenter.com';
  const owner = STATE.activeVendorName || 'Milk Center Owner';

  const mmrName = document.getElementById('mmrDairyName');
  if (mmrName) mmrName.innerText = dairyName;
  const mmrTag = document.getElementById('mmrDairyTagline');
  if (mmrTag) mmrTag.innerText = `"${tagline}"`;
  const mmrContact = document.getElementById('mmrDairyContact');
  if (mmrContact) {
    mmrContact.innerHTML = `${address} &bull; <strong>Owner:</strong> ${owner} &bull; <strong>Phone:</strong> +91 ${phone} &bull; <strong>Email:</strong> ${email}`;
  }

  const [mYr, mMo] = String(month).split('-');
  const shortMonths = ['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'];
  const shortPeriod = (mYr && mMo && shortMonths[Number(mMo) - 1]) ? `${shortMonths[Number(mMo) - 1]} ${mYr}` : month;

  const pLabel = document.getElementById('mmrPeriodLabel');
  if (pLabel) pLabel.innerText = shortPeriod;
  const gDate = document.getElementById('mmrGeneratedDate');
  if (gDate) gDate.innerText = d.generated_date || new Date().toISOString().split('T')[0];
  const tCust = document.getElementById('mmrTotalCust');
  if (tCust) tCust.innerText = d.total_customers;
  const sCust = document.getElementById('mmrServedCust');
  if (sCust) sCust.innerText = d.customers_served;
  const tDays = document.getElementById('mmrTotalDays');
  if (tDays) tDays.innerText = `${d.grand_total_days} Days`;
  const tQty = document.getElementById('mmrTotalQty');
  if (tQty) tQty.innerText = `${Number(d.grand_total_quantity || 0).toFixed(1)} L`;
  const tBilled = document.getElementById('mmrTotalBilled');
  if (tBilled) tBilled.innerText = Number(d.grand_total_amount || 0).toFixed(2);
  const tPending = document.getElementById('mmrTotalPending');
  if (tPending) tPending.innerText = Number(d.grand_total_pending || 0).toFixed(2);

  const fDays = document.getElementById('mmrFootDays');
  if (fDays) fDays.innerText = d.grand_total_days;
  const fQty = document.getElementById('mmrFootQty');
  if (fQty) fQty.innerText = `${Number(d.grand_total_quantity || 0).toFixed(1)} L`;
  const fBilled = document.getElementById('mmrFootBilled');
  if (fBilled) fBilled.innerText = Number(d.grand_total_amount || 0).toFixed(2);
  const fPaid = document.getElementById('mmrFootPaid');
  if (fPaid) fPaid.innerText = Number(d.grand_total_paid || 0).toFixed(2);
  const fPending = document.getElementById('mmrFootPending');
  if (fPending) fPending.innerText = Number(d.grand_total_pending || 0).toFixed(2);

  const tbody = document.getElementById('mmrTableBody');
  if (tbody) {
    const bills = d.bills || [];
    tbody.innerHTML = bills.map(b => {
      let statusBadge = 'bg-slate-100 text-slate-600';
      if (b.payment_status === 'Paid') statusBadge = 'bg-emerald-100 text-emerald-800 font-bold';
      if (b.payment_status === 'Partial') statusBadge = 'bg-amber-100 text-amber-800 font-bold';
      if (b.payment_status === 'Unpaid') statusBadge = 'bg-rose-100 text-rose-800 font-bold';

      return `
        <tr class="hover:bg-emerald-50/50 transition">
          <td class="py-1.5 px-2.5 font-mono font-bold text-emerald-800 border-r border-slate-200">${b.customer_code}</td>
          <td class="py-1.5 px-3 font-bold text-slate-900 border-r border-slate-200">${b.customer_name}</td>
          <td class="py-1.5 px-2.5 font-mono text-slate-500 text-[11px] border-r border-slate-200">${b.phone}</td>
          <td class="py-1.5 px-2 text-center font-bold text-slate-800 border-r border-slate-200">${b.delivery_days}</td>
          <td class="py-1.5 px-2.5 text-right font-medium text-slate-600 border-r border-slate-200">${b.total_quantity > 0 ? b.total_quantity.toFixed(1) + ' L' : '-'}</td>
          <td class="py-1.5 px-2.5 text-right font-bold text-emerald-900 border-r border-slate-200">₹${Number(b.monthly_amount).toFixed(2)}</td>
          <td class="py-1.5 px-2.5 text-right font-bold text-emerald-700 border-r border-slate-200">₹${Number(b.amount_paid).toFixed(2)}</td>
          <td class="py-1.5 px-2.5 text-right font-bold text-rose-700 border-r border-slate-200">₹${Number(b.pending_balance).toFixed(2)}</td>
          <td class="py-1.5 px-2 text-center">
            <span class="px-2 py-0.5 rounded text-[10px] ${statusBadge}">${b.payment_status}</span>
          </td>
        </tr>
      `;
    }).join('');
  }

  const modal = document.getElementById('monthlyMasterModal');
  if (modal) modal.classList.remove('hidden');
  if (window.lucide) window.lucide.createIcons();
}

function closeMonthlyMasterModal() {
  const modal = document.getElementById('monthlyMasterModal');
  if (modal) modal.classList.add('hidden');
}

function triggerPrintMasterSheet() {
  playSound('click');
  window.print();
}

function triggerDownloadPdfMasterSheet() {
  playSound('chime');
  const element = document.getElementById('printableMasterReportArea');
  const monthInput = document.getElementById('billingMonthInput');
  const month = monthInput ? monthInput.value : '2026-11';
  const filename = `Milk_Center_Monthly_Master_Report_${month}.pdf`;

  showToast("Generating high-definition Master Report PDF...");

  const opt = {
    margin: [10, 10, 10, 10],
    filename: filename,
    image: { type: 'jpeg', quality: 0.98 },
    html2canvas: { scale: 2, useCORS: true },
    jsPDF: { unit: 'mm', format: 'a4', orientation: 'landscape' }
  };

  if (window.html2pdf) {
    window.html2pdf().set(opt).from(element).save().then(() => {
      showToast(`Downloaded ${filename} successfully!`);
    }).catch(err => {
      console.error(err);
      window.print();
    });
  } else {
    window.print();
  }
}

// ==============================================================
// 14. PAYMENT MANAGEMENT (MASTER PROMPT #13)
// ==============================================================
async function loadPaymentsTable() {
  const res = await apiFetch('/api/payments');
  if (!res.ok) return;

  const payments = res.data.payments || [];
  const tbody = document.getElementById('paymentsTableBody');
  if (!tbody) return;

  if (payments.length === 0) {
    tbody.innerHTML = `<tr><td colspan="6" class="text-center py-8 text-slate-400">No payment records found.</td></tr>`;
    return;
  }

  tbody.innerHTML = payments.map(p => `
    <tr class="hover:bg-slate-50 transition">
      <td class="py-2.5 px-3 font-semibold text-slate-800">${p.payment_date}</td>
      <td class="py-2.5 px-3 font-mono font-bold text-orange-700">${p.customer_code}</td>
      <td class="py-2.5 px-4 font-bold text-slate-900">${p.customer_name}</td>
      <td class="py-2.5 px-3 text-right font-display font-extrabold text-emerald-700">₹${p.amount.toFixed(2)}</td>
      <td class="py-2.5 px-3">
        <span class="px-2 py-0.5 rounded text-[10px] font-bold bg-slate-100 text-slate-700">${p.payment_method}</span>
      </td>
      <td class="py-2.5 px-4 text-slate-500 text-[11px]">${p.remarks || ''}</td>
    </tr>
  `).join('');
}

function openPaymentModal() {
  playSound('click');
  populateCustomerDropdowns();
  const modal = document.getElementById('paymentModal');
  if (modal) modal.classList.remove('hidden');
}

function openPaymentModalForCustomer() {
  const sel = document.getElementById('historyCustSelect');
  openPaymentModal();
  if (sel && sel.value) {
    const paySel = document.getElementById('payCustSelect');
    if (paySel) paySel.value = sel.value;
  }
}

function closePaymentModal() {
  const modal = document.getElementById('paymentModal');
  if (modal) modal.classList.add('hidden');
  const pa = document.getElementById('payAmount'); if (pa) pa.value = '';
  const pr = document.getElementById('payRemarks'); if (pr) pr.value = '';
}

async function handlePaymentSubmit(e) {
  e.preventDefault();
  const payload = {
    customer_id: parseInt(document.getElementById('payCustSelect').value),
    payment_date: document.getElementById('payDate').value,
    amount: parseFloat(document.getElementById('payAmount').value) || 0,
    payment_method: document.getElementById('payMethod').value,
    remarks: document.getElementById('payRemarks').value
  };

  const res = await apiFetch('/api/payments', {
    method: 'POST',
    body: JSON.stringify(payload)
  });

  if (res.ok) {
    playSound('coin');
    closePaymentModal();
    const pa = document.getElementById('payAmount'); if (pa) pa.value = '';
    const pr = document.getElementById('payRemarks'); if (pr) pr.value = '';
    showToast(res.data.message || "Payment recorded successfully!");
    loadPaymentsTable();
    loadDashboardStats();
    loadDigitalBoard();
    const histTab = document.getElementById('cust-subtab-history');
    if (histTab && !histTab.classList.contains('hidden')) {
      loadCustomerHistory();
    }
  } else {
    showToast(res.data.error || "Failed to record payment", true);
  }
}

// ==============================================================
// 15. REPORTS & EXCEL EXPORT (SAFELY SKIPPED IF VIEW NOT IN DOM)
// ==============================================================
async function loadReportsSummary() {
  const elRep = document.getElementById('repTodayAmt');
  if (!elRep) return; // Safely skip if reports view is not in DOM

  const res = await apiFetch('/api/reports/summary');
  if (!res.ok) return;

  const d = res.data;
  if (elRep) elRep.innerText = `₹${d.today.amount.toFixed(2)}`;
  const elTodayDet = document.getElementById('repTodayDetails');
  if (elTodayDet) elTodayDet.innerText = `${d.today.entries} deliveries (${d.today.quantity.toFixed(1)} L)`;
  const elYest = document.getElementById('repYestAmt');
  if (elYest) elYest.innerText = `₹${d.yesterday.amount.toFixed(2)}`;
  const elYestDet = document.getElementById('repYestDetails');
  if (elYestDet) elYestDet.innerText = `${d.yesterday.entries} deliveries (${d.yesterday.quantity.toFixed(1)} L)`;

  document.getElementById('repWeekAmt').innerText = `₹${d.weekly.amount.toFixed(2)}`;
  document.getElementById('repWeekDetails').innerText = `${d.weekly.entries} deliveries (${d.weekly.quantity.toFixed(1)} L)`;

  document.getElementById('repMonthAmt').innerText = `₹${d.monthly.amount.toFixed(2)}`;
  document.getElementById('repMonthDetails').innerText = `${d.monthly.entries} deliveries (${d.monthly.quantity.toFixed(1)} L)`;

  const topBody = document.getElementById('repTopCustBody');
  if (topBody) {
    topBody.innerHTML = (d.top_customers || []).map(tc => `
      <tr class="hover:bg-slate-50">
        <td class="py-2.5 px-3 font-mono font-bold text-orange-700">${tc.customer_code}</td>
        <td class="py-2.5 px-4 font-bold text-slate-900">${tc.name}</td>
        <td class="py-2.5 px-3 text-right font-display font-extrabold text-slate-900">₹${tc.total_revenue.toFixed(2)}</td>
        <td class="py-2.5 px-3 text-right text-slate-600">${tc.total_qty.toFixed(1)} L</td>
      </tr>
    `).join('');
  }
}

function downloadExcelCsv() {
  playSound('chime');
  const month = document.getElementById('billingMonthInput') ? document.getElementById('billingMonthInput').value : '2026-11';
  showToast("Downloading Milk Center Excel CSV...");
  if (window.__USE_STATIC_API && window.StaticMilkAPI) {
    window.StaticMilkAPI.exportCsv(month, STATE.activeVendorId);
    return;
  }
  window.location.href = `/api/reports/export-csv?month=${month}&vendor_id=${STATE.activeVendorId}`;
}

// ==============================================================
// 16. AUTH, OTP & CAPTCHA (MASTER PROMPT #2 & #3)
// ==============================================================
async function refreshCaptcha(type = 'login') {
  try {
    const res = await apiFetch('/api/auth/captcha');
    const data = res.data || {};
    if (type === 'login') {
      const q = document.getElementById('loginCaptchaQuestion');
      const k = document.getElementById('loginCaptchaKey');
      if (q) q.innerText = data.question;
      if (k) k.value = data.captcha_key;
    } else {
      const q = document.getElementById('regCaptchaQuestion');
      const k = document.getElementById('regCaptchaKey');
      if (q) q.innerText = data.question;
      if (k) k.value = data.captcha_key;
    }
  } catch (e) {
    console.error(e);
  }
}

function startOtpCountdown(type, durationSeconds = 120) {
  // Clear any existing timer for this type
  const intervalKey = type === 'email' ? 'regEmailTimerInterval' : 'regPhoneTimerInterval';
  if (STATE[intervalKey]) clearInterval(STATE[intervalKey]);

  let remaining = durationSeconds;
  const timerBadge = document.getElementById(type === 'email' ? 'regEmailTimerBadge' : 'regPhoneTimerBadge');
  const timerText = document.getElementById(type === 'email' ? 'regEmailTimerText' : 'regPhoneTimerText');
  const noticeEl = document.getElementById(type === 'email' ? 'regEmailOtpNotice' : 'regPhoneOtpNotice');
  const resendBtn = document.getElementById(type === 'email' ? 'btnResendEmailOtp' : 'btnResendPhoneOtp');

  if (timerBadge) {
    timerBadge.classList.remove('hidden', 'bg-rose-100', 'border-rose-300', 'text-rose-800');
    timerBadge.classList.add('bg-amber-100', 'border-amber-300', 'text-amber-900');
  }

  // 30 seconds cooldown before enabling resend button
  if (resendBtn) {
    resendBtn.disabled = true;
    setTimeout(() => {
      if (resendBtn && remaining > 0) resendBtn.disabled = false;
    }, 30000);
  }

  function updateDisplay() {
    const mins = Math.floor(remaining / 60);
    const secs = remaining % 60;
    const formatted = `${mins.toString().padStart(2, '0')}:${secs.toString().padStart(2, '0')}`;
    if (timerText) timerText.innerText = formatted;

    if (remaining <= 0) {
      clearInterval(STATE[intervalKey]);
      STATE[intervalKey] = null;
      if (timerBadge) {
        timerBadge.classList.remove('bg-amber-100', 'border-amber-300', 'text-amber-900');
        timerBadge.classList.add('bg-rose-100', 'border-rose-300', 'text-rose-800');
      }
      if (timerText) timerText.innerText = "00:00 (Expired)";
      if (noticeEl) {
        noticeEl.innerHTML = "<span class='text-rose-600 font-bold'>⚠️ OTP has expired. Please click Resend OTP to get a new code.</span>";
      }
      if (resendBtn) resendBtn.disabled = false;
      return;
    }
    remaining--;
  }

  updateDisplay();
  STATE[intervalKey] = setInterval(updateDisplay, 1000);
}

async function sendOtpFor(type = 'email') {
  playSound('click');
  const usernameInput = document.getElementById('regUsername');
  const username = usernameInput ? usernameInput.value.trim() : '';

  // Requirement 6: Validate username before sending OTP
  if (!username) {
    showToast("Please enter your Username first before requesting an OTP", true);
    if (usernameInput) {
      usernameInput.focus();
      usernameInput.classList.add('ring-2', 'ring-rose-400');
      setTimeout(() => usernameInput.classList.remove('ring-2', 'ring-rose-400'), 2500);
    }
    return;
  }

  const targetInput = type === 'email' ? document.getElementById('regEmail') : document.getElementById('regPhone');
  const target = targetInput ? targetInput.value.trim() : '';

  if (!target) {
    showToast(`Please enter your ${type === 'email' ? 'Email Address' : 'Mobile Number'} first`, true);
    if (targetInput) targetInput.focus();
    return;
  }

  // Format validation
  if (type === 'email') {
    const emailRegex = /^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$/;
    if (!emailRegex.test(target)) {
      showToast("Please enter a valid email address (e.g. name@domain.com)", true);
      if (targetInput) targetInput.focus();
      return;
    }
  } else {
    const phoneClean = target.replace(/[^0-9]/g, '');
    if (phoneClean.length < 10) {
      showToast("Please enter a valid 10-digit mobile number", true);
      if (targetInput) targetInput.focus();
      return;
    }
  }

  const resendBtn = document.getElementById(type === 'email' ? 'btnResendEmailOtp' : 'btnResendPhoneOtp');
  if (resendBtn) resendBtn.disabled = true;

  try {
    const res = await apiFetch('/api/auth/send-registration-otp', {
      method: 'POST',
      body: JSON.stringify({ username: username, target: target, type: type })
    });

    if (res.ok && res.data && res.data.success) {
      playSound('chime');
      // Reveal the 6-digit OTP boxes section
      const sectionId = type === 'email' ? 'regEmailOtpSection' : 'regPhoneOtpSection';
      const boxContainerId = type === 'email' ? 'regEmailOtpBoxes' : 'regPhoneOtpBoxes';
      const noticeEl = document.getElementById(type === 'email' ? 'regEmailOtpNotice' : 'regPhoneOtpNotice');
      const sec = document.getElementById(sectionId);
      if (sec) sec.classList.remove('hidden');

      // Setup 6 boxes
      setupOtpBoxes(boxContainerId, (fullOtp) => {
        // Auto-verify when 6 digits are typed
        verifyRegOtp(type);
      });
      clearOtpBoxes(boxContainerId);

      // Start 2-minute countdown timer (120 seconds)
      startOtpCountdown(type, res.data.expires_in || 120);

      if (noticeEl) {
        noticeEl.innerHTML = res.data.static_otp
          ? `Your ${type === 'email' ? 'Email' : 'Mobile'} OTP: <strong class="text-emerald-800 tracking-widest">${res.data.static_otp}</strong> (Valid for 2 min)`
          : (type === 'email' ? 'Code sent to your email inbox (Valid for 2 min)' : 'Code sent to your mobile messages (Valid for 2 min)');
      }

      showToast(res.data.static_otp
        ? `✅ Your ${type} OTP is: ${res.data.static_otp}`
        : `✅ OTP sent to your ${type === 'email' ? 'email inbox' : 'mobile messages'}. Valid for 2 minutes.`);
      if (window.lucide) window.lucide.createIcons();
    } else {
      playSound('chord');
      showToast((res.data && res.data.error) ? res.data.error : "Failed to send OTP", true);
      if (resendBtn) resendBtn.disabled = false;
    }
  } catch (err) {
    showToast("Network error sending OTP. Please try again.", true);
    if (resendBtn) resendBtn.disabled = false;
  }
}

function togglePasswordVisibility(inputId, iconId) {
  playSound('click');
  const input = document.getElementById(inputId);
  const icon = document.getElementById(iconId);
  if (!input) return;

  if (input.type === 'password') {
    input.type = 'text';
    if (icon) icon.setAttribute('data-lucide', 'eye');
  } else {
    input.type = 'password';
    if (icon) icon.setAttribute('data-lucide', 'eye-off');
  }
  if (window.lucide) window.lucide.createIcons();
}

function openRegisterModal() {
  playSound('click');
  closeLoginModal();
  refreshCaptcha('reg');

  // Reset verification state if inputs are unlocked
  const emailInp = document.getElementById('regEmail');
  const phoneInp = document.getElementById('regPhone');
  if (emailInp && !emailInp.readOnly) {
    STATE.regEmailVerified = false;
    const eb = document.getElementById('regEmailVerifiedBadge');
    if (eb) eb.classList.add('hidden');
    const esec = document.getElementById('regEmailOtpSection');
    if (esec) esec.classList.add('hidden');
  }
  if (phoneInp && !phoneInp.readOnly) {
    STATE.regPhoneVerified = false;
    const pb = document.getElementById('regPhoneVerifiedBadge');
    if (pb) pb.classList.add('hidden');
    const psec = document.getElementById('regPhoneOtpSection');
    if (psec) psec.classList.add('hidden');
  }

  // Setup input reset listeners if user edits email or phone
  if (emailInp && !emailInp.dataset.resetBound) {
    emailInp.dataset.resetBound = "true";
    emailInp.addEventListener('input', () => {
      STATE.regEmailVerified = false;
      const eb = document.getElementById('regEmailVerifiedBadge');
      if (eb) eb.classList.add('hidden');
    });
  }
  if (phoneInp && !phoneInp.dataset.resetBound) {
    phoneInp.dataset.resetBound = "true";
    phoneInp.addEventListener('input', () => {
      STATE.regPhoneVerified = false;
      const pb = document.getElementById('regPhoneVerifiedBadge');
      if (pb) pb.classList.add('hidden');
    });
  }

  const modal = document.getElementById('registerModal');
  if (modal) modal.classList.remove('hidden');
  if (window.lucide) window.lucide.createIcons();
}

function closeRegisterModal() {
  const modal = document.getElementById('registerModal');
  if (modal) modal.classList.add('hidden');
  const form = document.getElementById('vendorRegForm');
  if (form) form.reset();
  STATE.regEmailVerified = false;
  STATE.regPhoneVerified = false;
  const eb = document.getElementById('regEmailVerifyBadge'); if (eb) eb.classList.add('hidden');
  const pb = document.getElementById('regPhoneVerifyBadge'); if (pb) pb.classList.add('hidden');
  document.querySelectorAll('#regEmailOtpBoxes .otp-digit, #regPhoneOtpBoxes .otp-digit').forEach(i => i.value = '');
}

function openLoginModal() {
  playSound('click');
  closeRegisterModal();
  refreshCaptcha('login');
  switchLoginMode('password');
  const modal = document.getElementById('loginModal');
  if (modal) modal.classList.remove('hidden');
  setupOtpBoxes('loginOtpBoxes');
  if (window.lucide) window.lucide.createIcons();
}

function closeLoginModal() {
  const modal = document.getElementById('loginModal');
  if (modal) modal.classList.add('hidden');
  const u = document.getElementById('loginUsername'); if (u) u.value = '';
  const p = document.getElementById('loginPassword'); if (p) p.value = '';
  const a = document.getElementById('loginCaptchaAnswer'); if (a) a.value = '';
  document.querySelectorAll('#loginOtpBoxes .otp-digit').forEach(i => i.value = '');
}

function fillQuickLogin(username, password) {
  document.getElementById('loginUsername').value = username;
  document.getElementById('loginPassword').value = password;
  showToast("Loaded Admin credentials");
}

async function handleVendorRegistration(e) {
  e.preventDefault();

  // Allow registration when Email Address is verified with OTP
  if (!STATE.regEmailVerified) {
    playSound('chord');
    showToast("⚠️ Verification Required: Please verify your Email Address with OTP before registering.", true);
    alert("Verification Required:\n\nPlease click \"Send OTP\" and verify your Email Address to complete registration.");
    return;
  }

  const uName = document.getElementById('regUsername').value.trim().toLowerCase();
  const fName = document.getElementById('regFullName').value.trim().toUpperCase();
  const dName = (document.getElementById('regDairyName').value.trim() || 'MILK CENTER MANAGEMENT RECORD').toUpperCase();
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
  };

  const res = await apiFetch('/api/auth/register-vendor', {
    method: 'POST',
    body: JSON.stringify(payload)
  });

  if (res.ok) {
    playSound('chime');
    if (window.MilkFirebase && window.MilkFirebase.isAuthReady()) {
      STATE._suppressAuthAutoEnter = true;
      try {
        await window.MilkFirebase.registerAuthUser(payload.email, pwd, res.data.vendor || payload);
        await window.MilkFirebase.signOutAuthUser();
      } catch (fbErr) {
        if (fbErr && fbErr.code === 'auth/email-already-in-use') {
          try {
            await window.MilkFirebase.loginAuthUser(payload.email, pwd);
            await window.MilkFirebase.signOutAuthUser();
          } catch (_) {}
        } else {
          console.warn("[Firebase Auth] Registration sync note:", fbErr && fbErr.message);
        }
      } finally {
        STATE._suppressAuthAutoEnter = false;
      }
    }
    closeRegisterModal();
    const regForm = document.getElementById('vendorRegForm');
    if (regForm) regForm.reset();
    STATE.regEmailVerified = false;
    STATE.regPhoneVerified = false;
    // After registration completed, ask to login, do not login directly
    alert("Vendor Registration Successful!\n\nPlease login with your email/username and password to enter the system.");
    showToast("Registration completed! Please login with your credentials.");
    openLoginModal();
  } else {
    showToast(res.data.error || "Registration failed", true);
    refreshCaptcha('reg');
  }
}

async function handleVendorLogin(e) {
  e.preventDefault();
  const identInput = document.getElementById('loginUsername').value.trim();
  const passwordInput = document.getElementById('loginPassword').value;
  const payload = {
    username: identInput,
    password: passwordInput,
    captcha_key: document.getElementById('loginCaptchaKey').value,
    captcha_answer: document.getElementById('loginCaptchaAnswer').value
  };

  const res = await apiFetch('/api/auth/login', {
    method: 'POST',
    body: JSON.stringify(payload)
  });

  if (res.ok) {
    const v = res.data.vendor;
    if (window.MilkFirebase && window.MilkFirebase.isAuthReady() && v && v.email) {
      try {
        const fbLogin = await window.MilkFirebase.loginAuthUser(v.email, passwordInput);
        STATE.activeVendorUid = fbLogin.uid;
      } catch (fbErr) {
        if (fbErr && (fbErr.code === 'auth/user-not-found' || fbErr.code === 'auth/invalid-credential')) {
          // Existing user registered before Firebase Auth: migrate seamlessly without losing data
          try {
            const fbReg = await window.MilkFirebase.registerAuthUser(v.email, passwordInput, v);
            STATE.activeVendorUid = fbReg.uid;
          } catch (migErr) {
            console.warn("[Firebase Auth] Migration note:", migErr && migErr.message);
          }
        } else {
          console.warn("[Firebase Auth] Login sync note:", fbErr && fbErr.message);
        }
      }
    }
    playSound('chime');
    closeLoginModal();
    showToast(res.data.message);
    selectVendor(v.id, v.full_name, v.dairy_name);
    enterApplication();
    return;
  }

  // If CAPTCHA failed, show immediately and refresh
  if (res.status === 400 && res.data && /captcha/i.test(res.data.error || '')) {
    showToast(res.data.error, true);
    refreshCaptcha('login');
    return;
  }

  // Fallback to Firebase Authentication directly (handles Vercel cold starts or cross-device logins)
  if (window.MilkFirebase && window.MilkFirebase.isAuthReady()) {
    try {
      let emailToAuth = identInput.includes('@') ? identInput.toLowerCase() : null;
      if (!emailToAuth) {
        const lookup = await window.MilkFirebase.getVendorByUsernameOrEmail(identInput);
        if (lookup && lookup.email) emailToAuth = lookup.email;
      }
      if (emailToAuth) {
        const fbRes = await window.MilkFirebase.loginAuthUser(emailToAuth, passwordInput);
        const prof = fbRes.profile || {};
        STATE.activeVendorUid = fbRes.uid;
        playSound('chime');
        closeLoginModal();
        showToast(`Welcome back, ${prof.full_name || fbRes.user.displayName || emailToAuth}!`);
        selectVendor(prof.id || 1, prof.full_name || fbRes.user.displayName || 'Owner', prof.dairy_name || 'MILK CENTER MANAGEMENT RECORD');
        enterApplication();
        return;
      }
    } catch (fbAuthErr) {
      console.warn("[Firebase Auth] Direct login failed:", fbAuthErr && fbAuthErr.code);
    }
  }

  showToast((res.data && res.data.error) || "Invalid Email or Password. Please try again.", true);
  refreshCaptcha('login');
}

function openForgotPasswordModal() {
  playSound('click');
  closeLoginModal();
  const modal = document.getElementById('forgotPasswordModal');
  if (modal) modal.classList.remove('hidden');
}

function closeForgotPasswordModal() {
  const modal = document.getElementById('forgotPasswordModal');
  if (modal) modal.classList.add('hidden');
}

let resetTargetEmail = '';

async function sendResetOtp() {
  playSound('click');
  const target = document.getElementById('fpUsernameOrEmail').value.trim();
  if (!target) {
    showToast("Please enter username or registered email", true);
    return;
  }

  const res = await apiFetch('/api/auth/forgot-password', {
    method: 'POST',
    body: JSON.stringify({ username_or_email: target })
  });

  if (res.ok) {
    playSound('chime');
    resetTargetEmail = res.data.email;
    setupOtpBoxes('fpOtpBoxes');
    clearOtpBoxes('fpOtpBoxes');
    showToast("Reset OTP sent to your registered email address.");
  } else {
    showToast(res.data.error || "User account not found", true);
  }
}

async function submitPasswordReset() {
  const boxOtp = getOtpFromBoxes('fpOtpBoxes');
  const otpInput = document.getElementById('fpOtpInput');
  const otp = boxOtp || (otpInput ? otpInput.value.trim() : '');
  const newPwd = document.getElementById('fpNewPassword').value;
  const confirmPwd = document.getElementById('fpConfirmPassword').value;

  if (!otp || !newPwd) {
    showToast("Please enter the 6-digit OTP in the boxes and new password", true);
    return;
  }
  if (newPwd.length < 8 || !/[A-Za-z]/.test(newPwd) || !/\d/.test(newPwd)) {
    playSound('chord');
    showToast("Password must be at least 8 characters long and contain both letters and numbers.", true);
    return;
  }
  if (newPwd !== confirmPwd) {
    showToast("Passwords do not match", true);
    return;
  }

  const res = await apiFetch('/api/auth/reset-password', {
    method: 'POST',
    body: JSON.stringify({
      email: resetTargetEmail || document.getElementById('fpUsernameOrEmail').value.trim(),
      otp: otp,
      new_password: newPwd,
      confirm_password: confirmPwd
    })
  });

  if (res.ok) {
    playSound('chime');
    closeForgotPasswordModal();
    showToast("Password reset successful! Please login.");
    openLoginModal();
  } else {
    showToast(res.data.error || "Reset failed", true);
  }
}

// ==============================================================
// ==============================================================
// 16. VENDOR PROFILE EDIT MANAGEMENT (WITH OTP & PASSWORD CHANGE)
// ==============================================================
function checkProfilePhoneChanged() {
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
      STATE.activeVendorUsername = v.username || STATE.activeVendorUsername || '';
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

  const uName = document.getElementById('vpUsername');
  if (uName) uName.value = STATE.activeVendorUsername || '';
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
  const isEmailChanged = newEmail.toLowerCase() !== (STATE.originalVendorEmail || '').trim().toLowerCase();

  const emailOtp = (document.getElementById('vpEmailOtp')?.value || '').trim();

  if (isEmailChanged && !emailOtp) {
    playSound('chord');
    showToast("Please enter the OTP sent to your old registered email address.", true);
    alert("Email Change Verification Required:\n\nPlease click 'Send OTP to Old Email' and enter the 6-digit OTP code to update your email address.");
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

  const uNameVal = (document.getElementById('vpUsername')?.value || '').trim().toLowerCase();
  if (uNameVal && !/^[a-z0-9_-]{1,20}$/.test(uNameVal)) {
    playSound('chord');
    showToast("Username must use lowercase letters, numbers, and only _ or - (max 20 chars).", true);
    return;
  }

  const payload = {
    username: uNameVal,
    dairy_name: document.getElementById('vpDairyName').value.trim(),
    full_name: document.getElementById('vpFullName').value.trim(),
    phone: newPhone,
    email: newEmail,
    tagline: document.getElementById('vpTagline').value.trim(),
    address: document.getElementById('vpAddress').value.trim(),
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
    STATE.activeVendorUsername = v.username || STATE.activeVendorUsername;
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
      dContactEl.innerHTML = `${v.address} &bull; <strong>Owner:</strong> ${v.full_name} &bull; <strong>Phone:</strong> +91 ${v.phone} &bull; <strong>Email:</strong> ${v.email}`;
    }
    const dThanks = document.getElementById('a4ThankYouDairyName');
    if (dThanks) dThanks.innerText = v.dairy_name;

    const mmrNameEl = document.getElementById('mmrDairyName');
    if (mmrNameEl) mmrNameEl.innerText = v.dairy_name;
    const mmrTagEl = document.getElementById('mmrDairyTagline');
    if (mmrTagEl) mmrTagEl.innerText = `"${v.tagline}"`;
    const mmrContactEl = document.getElementById('mmrDairyContact');
    if (mmrContactEl) {
      mmrContactEl.innerHTML = `${v.address} &bull; <strong>Owner:</strong> ${v.full_name} &bull; <strong>Phone:</strong> +91 ${v.phone} &bull; <strong>Email:</strong> ${v.email}`;
    }
  } else {
    playSound('chord');
    showToast(res.data.error || "Failed to update vendor profile", true);
  }
}

// Arrow and Enter key navigation for fast bulk entry across all 50 customer amount inputs
document.addEventListener('keydown', (e) => {
  if (e.target && e.target.classList.contains('daily-entry-input')) {
    const allInputs = Array.from(document.querySelectorAll('.daily-entry-input'));
    const currentIndex = allInputs.indexOf(e.target);
    if (currentIndex === -1) return;

    if (e.key === 'ArrowDown' || e.key === 'Enter') {
      e.preventDefault();
      if (currentIndex < allInputs.length - 1) {
        allInputs[currentIndex + 1].focus();
        allInputs[currentIndex + 1].select();
      }
    } else if (e.key === 'ArrowUp') {
      e.preventDefault();
      if (currentIndex > 0) {
        allInputs[currentIndex - 1].focus();
        allInputs[currentIndex - 1].select();
      }
    }
  }
});

// ==============================================================
// 17. IST SESSION AUTO-SWITCH & VERIFICATION
// ==============================================================

function getISTDate() {
  const now = new Date();
  const utc = now.getTime() + (now.getTimezoneOffset() * 60000);
  return new Date(utc + (5.5 * 3600000));
}

function getISTHour() {
  return getISTDate().getHours();
}

function getCorrectSessionFromIST() {
  const hour = getISTHour();
  // Morning: 12:00 AM (00:00) to 4:00 PM (15:59:59) IST
  // Evening: 4:00 PM (16:00) to 12:00 AM (23:59:59) IST
  if (hour >= 0 && hour < 16) return 'Morning';
  return 'Evening';
}

function isSessionTimeExpired(session) {
  const hour = getISTHour();
  if (session === 'Morning' && hour >= 16) return true;
  if (session === 'Evening' && hour < 16) return true;
  return false;
}

function checkAndAutoSwitchSession() {
  const correctSession = getCorrectSessionFromIST();
  if (STATE.dailyEntrySession !== correctSession) {
    STATE.sessionExpiredByIST = true;
    switchDailySession(correctSession);
    showToast(`⏰ Session auto-switched to ${correctSession} based on IST time.`, 'info');
  }
  // Check if current session is expired
  if (isSessionTimeExpired(STATE.dailyEntrySession)) {
    STATE.sessionExpiredByIST = true;
  } else {
    STATE.sessionExpiredByIST = false;
  }
}

// Intercept daily amount input - require phone verification if session expired
const _originalHandleDailyAmountInput = handleDailyAmountInput;
handleDailyAmountInput = function(custId) {
  if (STATE.sessionExpiredByIST && !STATE._sessionVerified) {
    const input = document.querySelector(`input[data-custid="${custId}"]`);
    if (input) input.value = ''; // Clear the typed value
    
    showToast('⚠️ Session time has expired. Phone verification required.', 'warning');
    
    if (typeof requestPhoneVerification === 'function') {
      requestPhoneVerification('expired_session', () => {
        STATE._sessionVerified = true;
        STATE.sessionExpiredByIST = false;
        showToast('✅ Verification successful! You can now enter data.', 'success');
        if (input) input.focus();
      });
    }
    return;
  }
  _originalHandleDailyAmountInput(custId);
};

// ==============================================================
// 18. WINDOW INITIALIZATION
// ==============================================================
window.addEventListener('DOMContentLoaded', () => {
  // Start digital clock ticker
  updateLiveClock();
  setInterval(updateLiveClock, 1000);

  // Set default dates
  const todayStr = new Date().toISOString().split('T')[0];
  const dateInputs = ['dailyEntryDate', 'payDate', 'custFormRegDate'];
  dateInputs.forEach(id => {
    const el = document.getElementById(id);
    if (el) el.value = todayStr;
  });

  // Auto-select correct IST session on load
  const correctSession = getCorrectSessionFromIST();
  STATE.dailyEntrySession = correctSession;
  STATE._sessionVerified = false;
  
  // Check if current session is already expired
  if (isSessionTimeExpired(correctSession)) {
    STATE.sessionExpiredByIST = true;
  }

  // Check every 60 seconds for IST session boundary crossing
  setInterval(checkAndAutoSwitchSession, 60000);

  // Pre-fetch CAPTCHAs
  refreshCaptcha('login');
  refreshCaptcha('reg');

  // Restore persisted vendor session across browser refresh & phone restarts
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
  }

  // Subscribe to Firebase Authentication onAuthStateChanged for permanent browserLocalPersistence
  if (window.MilkFirebase && window.MilkFirebase.isAuthReady()) {
    window.MilkFirebase.onAuthStateChanged(async (user) => {
      if (user && !STATE._suppressAuthAutoEnter) {
        STATE.activeVendorUid = user.uid;
        if (!STATE.activeVendorId) {
          let prof = await window.MilkFirebase.getVendorProfileByUid(user.uid);
          if (!prof && user.email) {
            prof = await window.MilkFirebase.getVendorByUsernameOrEmail(user.email);
          }
          const vId = (prof && prof.id) ? prof.id : 1;
          const vName = (prof && prof.full_name) || user.displayName || 'Owner';
          const vDairy = (prof && prof.dairy_name) || 'MILK CENTER MANAGEMENT RECORD';
          STATE.activeVendorId = vId;
          STATE.activeVendorName = vName;
          STATE.activeDairyName = vDairy;
          try {
            localStorage.setItem('milk_center_vendor_session', JSON.stringify({ id: vId, name: vName, dairy: vDairy }));
          } catch (_) {}
          const welcome = document.getElementById('welcomeScreen');
          if (welcome) {
            welcome.classList.add('opacity-0', 'pointer-events-none', 'hidden');
          }
          enterApplication();
        }
      }
    });
  }

  // Refresh icons
  if (window.lucide) window.lucide.createIcons();
});




// ==============================================================
// 18. UNIVERSAL 6-DIGIT OTP ENTER BOXES HANDLER
// ==============================================================
function setupOtpBoxes(containerId, onComplete) {
  const container = document.getElementById(containerId);
  if (!container) return;
  const inputs = container.querySelectorAll('.otp-digit');
  if (!inputs.length) return;

  inputs.forEach((input, index) => {
    // Only bind once
    if (input.dataset.bound) return;
    input.dataset.bound = "true";

    // Input handling - digit entry & auto-advance
    input.addEventListener('input', (e) => {
      const val = e.target.value.replace(/[^0-9]/g, '');
      e.target.value = val ? val[val.length - 1] : '';

      if (e.target.value) {
        e.target.classList.add('border-emerald-500', 'bg-emerald-50/40');
        if (index < inputs.length - 1) {
          inputs[index + 1].focus();
          inputs[index + 1].select();
        }
      } else {
        e.target.classList.remove('border-emerald-500', 'bg-emerald-50/40');
      }

      const fullOtp = getOtpFromBoxes(containerId);
      if (fullOtp.length === inputs.length && typeof onComplete === 'function') {
        onComplete(fullOtp);
      }
    });

    // Keydown handling - Backspace moves back
    input.addEventListener('keydown', (e) => {
      if (e.key === 'Backspace') {
        if (!input.value && index > 0) {
          inputs[index - 1].focus();
          inputs[index - 1].value = '';
          inputs[index - 1].classList.remove('border-emerald-500', 'bg-emerald-50/40');
        } else {
          input.value = '';
          input.classList.remove('border-emerald-500', 'bg-emerald-50/40');
        }
      } else if (e.key === 'ArrowLeft' && index > 0) {
        inputs[index - 1].focus();
      } else if (e.key === 'ArrowRight' && index < inputs.length - 1) {
        inputs[index + 1].focus();
      }
    });

    // Paste handling - distribute digits across all boxes
    input.addEventListener('paste', (e) => {
      e.preventDefault();
      const pasteData = (e.clipboardData || window.clipboardData).getData('text').trim();
      const digits = pasteData.replace(/[^0-9]/g, '').slice(0, inputs.length);
      if (!digits) return;

      digits.split('').forEach((d, i) => {
        if (inputs[i]) {
          inputs[i].value = d;
          inputs[i].classList.add('border-emerald-500', 'bg-emerald-50/40');
        }
      });

      const nextFocus = Math.min(digits.length, inputs.length - 1);
      inputs[nextFocus].focus();

      const fullOtp = getOtpFromBoxes(containerId);
      if (fullOtp.length === inputs.length && typeof onComplete === 'function') {
        onComplete(fullOtp);
      }
    });
  });
}

function getOtpFromBoxes(containerId) {
  const container = document.getElementById(containerId);
  if (!container) return '';
  const inputs = container.querySelectorAll('.otp-digit');
  return Array.from(inputs).map(inp => inp.value || '').join('');
}

function setOtpToBoxes(containerId, otpStr) {
  const container = document.getElementById(containerId);
  if (!container || !otpStr) return;
  const inputs = container.querySelectorAll('.otp-digit');
  const digits = String(otpStr).replace(/[^0-9]/g, '').slice(0, inputs.length);

  inputs.forEach((inp, i) => {
    inp.value = digits[i] || '';
    if (inp.value) {
      inp.classList.add('border-emerald-500', 'bg-emerald-50/40');
    } else {
      inp.classList.remove('border-emerald-500', 'bg-emerald-50/40');
    }
  });
  if (inputs.length) {
    const lastFilled = Math.min(digits.length, inputs.length - 1);
    inputs[lastFilled].focus();
  }
}

function clearOtpBoxes(containerId) {
  const container = document.getElementById(containerId);
  if (!container) return;
  const inputs = container.querySelectorAll('.otp-digit');
  inputs.forEach(inp => {
    inp.value = '';
    inp.classList.remove('border-emerald-500', 'bg-emerald-50/40');
  });
  if (inputs.length) inputs[0].focus();
}

// ==============================================================
// 19. LOGIN WITH OTP (PASSWORDLESS) LOGIC
// ==============================================================
function switchLoginMode(mode) {
  playSound('click');
  const tabPassword = document.getElementById('tabLoginPassword');
  const tabOtp = document.getElementById('tabLoginOtp');
  const passForm = document.getElementById('loginForm');
  const otpContainer = document.getElementById('loginOtpContainer');

  if (mode === 'password') {
    if (tabPassword) {
      tabPassword.classList.add('bg-white', 'text-emerald-900', 'shadow-sm');
      tabPassword.classList.remove('text-slate-600');
    }
    if (tabOtp) {
      tabOtp.classList.remove('bg-white', 'text-emerald-900', 'shadow-sm');
      tabOtp.classList.add('text-slate-600');
    }
    if (passForm) passForm.classList.remove('hidden');
    if (otpContainer) otpContainer.classList.add('hidden');
    // Hide login OTP boxes when switching to password mode
    const loginBoxesSec = document.getElementById('loginOtpBoxesSection');
    if (loginBoxesSec) loginBoxesSec.classList.add('hidden');
  } else {
    if (tabOtp) {
      tabOtp.classList.add('bg-white', 'text-emerald-900', 'shadow-sm');
      tabOtp.classList.remove('text-slate-600');
    }
    if (tabPassword) {
      tabPassword.classList.remove('bg-white', 'text-emerald-900', 'shadow-sm');
      tabPassword.classList.add('text-slate-600');
    }
    if (passForm) passForm.classList.add('hidden');
    if (otpContainer) otpContainer.classList.remove('hidden');

    // Auto-setup 6 OTP boxes
    setupOtpBoxes('loginOtpBoxes', (code) => {
      console.log('Login OTP completed:', code);
    });

    // Auto-focus identifier input
    const idInput = document.getElementById('loginOtpIdentifier');
    if (idInput && !idInput.value) {
      const userVal = document.getElementById('loginUsername') ? document.getElementById('loginUsername').value : '';
      if (userVal) idInput.value = userVal;
      setTimeout(() => idInput.focus(), 100);
    }
  }
  if (window.lucide) window.lucide.createIcons();
}

async function sendLoginOtp() {
  playSound('click');
  const idInput = document.getElementById('loginOtpIdentifier');
  const identifier = idInput ? idInput.value.trim() : '';
  const btnText = document.getElementById('btnSendLoginOtpText');
  const btn = document.getElementById('btnSendLoginOtp');
  const notice = document.getElementById('loginOtpNotice');
  const boxesSection = document.getElementById('loginOtpBoxesSection');

  if (!identifier || !identifier.includes('@')) {
    showToast("Please enter your registered email address", true);
    if (idInput) idInput.focus();
    return;
  }

  if (btn) btn.disabled = true;
  if (btnText) btnText.innerText = "Sending...";

  try {
    const res = await apiFetch('/api/auth/send-login-otp', {
      method: 'POST',
      body: JSON.stringify({ identifier: identifier })
    });

    if (res.ok && res.data && res.data.success) {
      playSound('chime');

      // Show the OTP boxes section (unhide it)
      if (boxesSection) boxesSection.classList.remove('hidden');

      // Setup OTP box event handlers and clear any old values
      setupOtpBoxes('loginOtpBoxes');
      clearOtpBoxes('loginOtpBoxes');

      // Update notice text
      if (notice) {
        notice.innerHTML = res.data.static_otp
          ? `Your Login OTP: <strong class="text-emerald-800 tracking-widest">${res.data.static_otp}</strong> — enter this 6-digit code below.`
          : `OTP sent to ${res.data.masked_target || 'your registered contact'}. Enter the 6-digit code below.`;
      }

      showToast(res.data.static_otp
        ? `✅ Login OTP: ${res.data.static_otp}`
        : `\u2705 Login OTP sent to ${res.data.masked_target || 'your contact'}. Enter the 6-digit code.`);

      // Focus the first OTP box so user can start typing immediately
      const firstBox = document.querySelector('#loginOtpBoxes .otp-digit[data-index="0"]');
      if (firstBox) {
        setTimeout(() => { firstBox.focus(); }, 300);
      }

      if (btnText) btnText.innerText = "Resend OTP";
      if (window.lucide) window.lucide.createIcons();
    } else {
      playSound('chord');
      showToast((res.data && res.data.error) ? res.data.error : "Failed to send OTP", true);
      if (btnText) btnText.innerText = "Send OTP";
    }
  } catch (err) {
    showToast("Error sending OTP. Please try again.", true);
    if (btnText) btnText.innerText = "Send OTP";
  } finally {
    if (btn) {
      setTimeout(() => { btn.disabled = false; }, 1500);
    }
  }
}

async function handleVendorOtpLogin() {
  playSound('click');
  const identifier = document.getElementById('loginOtpIdentifier') ? document.getElementById('loginOtpIdentifier').value.trim() : '';
  const otp = getOtpFromBoxes('loginOtpBoxes');

  if (!identifier) {
    showToast("Please enter your registered mobile or username", true);
    return;
  }
  if (!otp || otp.length < 6) {
    showToast("Please enter the complete 6-digit OTP in the boxes", true);
    const firstEmpty = Array.from(document.querySelectorAll('#loginOtpBoxes .otp-digit')).find(inp => !inp.value);
    if (firstEmpty) firstEmpty.focus();
    return;
  }

  const res = await apiFetch('/api/auth/login-with-otp', {
    method: 'POST',
    body: JSON.stringify({ identifier: identifier, otp: otp })
  });

  if (res.ok && res.data.success) {
    playSound('chime');
    closeLoginModal();
    showToast(res.data.message);
    selectVendor(res.data.vendor.id, res.data.vendor.full_name, res.data.vendor.dairy_name);
    enterApplication();
  } else {
    playSound('chord');
    showToast(res.data.error || "Invalid OTP code", true);
  }
}

// ==============================================================
// 20. REGISTRATION OTP VERIFICATION WITH 6 BOXES
// ==============================================================
async function verifyRegOtp(type) {
  playSound('click');
  const targetInput = type === 'email' ? document.getElementById('regEmail') : document.getElementById('regPhone');
  const target = targetInput ? targetInput.value.trim() : '';
  const boxId = type === 'email' ? 'regEmailOtpBoxes' : 'regPhoneOtpBoxes';
  const badgeId = type === 'email' ? 'regEmailVerifiedBadge' : 'regPhoneVerifiedBadge';
  const timerBadgeId = type === 'email' ? 'regEmailTimerBadge' : 'regPhoneTimerBadge';
  const noticeEl = document.getElementById(type === 'email' ? 'regEmailOtpNotice' : 'regPhoneOtpNotice');
  const otp = getOtpFromBoxes(boxId);

  if (!target) {
    showToast(`Please enter your ${type} first`, true);
    return;
  }
  if (!otp || otp.length < 6) {
    showToast(`Please enter the complete 6-digit OTP in the boxes`, true);
    return;
  }

  const res = await apiFetch('/api/auth/verify-registration-otp', {
    method: 'POST',
    body: JSON.stringify({ target: target, otp: otp, type: type })
  });

  if (res.ok && res.data && res.data.success) {
    playSound('chime');
    // Clear countdown timer
    const intervalKey = type === 'email' ? 'regEmailTimerInterval' : 'regPhoneTimerInterval';
    if (STATE[intervalKey]) {
      clearInterval(STATE[intervalKey]);
      STATE[intervalKey] = null;
    }

    // Mark verified in STATE
    if (type === 'email') {
      STATE.regEmailVerified = true;
    } else {
      STATE.regPhoneVerified = true;
    }

    // UI Updates
    const badge = document.getElementById(badgeId);
    if (badge) badge.classList.remove('hidden');
    const timerBadge = document.getElementById(timerBadgeId);
    if (timerBadge) timerBadge.classList.add('hidden');

    // Lock input
    if (targetInput) targetInput.readOnly = true;

    // Update notice
    if (noticeEl) {
      noticeEl.innerHTML = `<span class='text-emerald-700 font-bold'>✅ ${type === 'email' ? 'Email' : 'Mobile'} verified successfully!</span>`;
    }

    showToast(`✅ ${type === 'email' ? 'Email Address' : 'Mobile Number'} verified successfully!`);
    if (window.lucide) window.lucide.createIcons();
  } else {
    playSound('chord');
    const errMsg = (res.data && res.data.error) ? res.data.error : "Invalid OTP code";
    if (noticeEl) {
      noticeEl.innerHTML = `<span class='text-rose-600 font-bold'>⚠️ ${errMsg}</span>`;
    }
    showToast(errMsg, true);
  }
}


// ==============================================================
// ==============================================================
// 19. CUSTOMER ACTIONS WORKING FORM (WITH EMAIL / PHONE OTP)
// ==============================================================

let custActionOtpChannel = 'email';
let custActionOtpCooldown = 0;
let custActionOtpTimer = null;

function resetCustomerActionsOtpGate() {
  STATE.customerActionOtpVerified = false;
  custActionOtpChannel = 'email';
  const gate = document.getElementById('cdmActionsOtpGate');
  const banner = document.getElementById('cdmActionsVerifiedBanner');
  const grid = document.getElementById('cdmActionsUnlockedGrid');
  const otpInput = document.getElementById('cdmActionOtpInput');
  const statusMsg = document.getElementById('cdmActionOtpStatusMsg');

  if (gate) gate.classList.remove('hidden');
  if (banner) banner.classList.add('hidden');
  if (grid) grid.classList.add('hidden');
  if (otpInput) otpInput.value = '';
  if (statusMsg) {
    statusMsg.classList.add('hidden');
    statusMsg.innerText = '';
  }
  selectCustomerActionOtpChannel('email', true);
}

function selectCustomerActionOtpChannel(channel, silent = false) {
  if (!silent) playSound('click');
  custActionOtpChannel = 'email';
  const sendBtnText = document.getElementById('btnSendCustActionOtpText');
  if (sendBtnText && custActionOtpCooldown <= 0) sendBtnText.innerText = 'Send Email OTP';
}

async function sendCustomerActionOtp() {
  playSound('click');
  if (custActionOtpCooldown > 0) {
    showToast(`Please wait ${custActionOtpCooldown}s before resending OTP.`);
    return;
  }

  const btn = document.getElementById('btnSendCustActionOtp');
  const btnText = document.getElementById('btnSendCustActionOtpText');
  const statusMsg = document.getElementById('cdmActionOtpStatusMsg');
  if (btn) btn.disabled = true;

  const res = await apiFetch('/api/vendor/send-customer-action-otp', {
    method: 'POST',
    body: JSON.stringify({ channel: custActionOtpChannel })
  });

  if (res.ok) {
    playSound('chime');
    showToast(res.data.message || 'Verification OTP sent!');
    if (statusMsg) {
      statusMsg.innerText = `✓ ${res.data.message} (Valid for 2 minutes)`;
      statusMsg.classList.remove('hidden');
    }

    custActionOtpCooldown = 30;
    if (custActionOtpTimer) clearInterval(custActionOtpTimer);
    if (btnText) btnText.innerText = `Resend (${custActionOtpCooldown}s)`;

    custActionOtpTimer = setInterval(() => {
      custActionOtpCooldown--;
      if (custActionOtpCooldown <= 0) {
        clearInterval(custActionOtpTimer);
        if (btn) btn.disabled = false;
        if (btnText) btnText.innerText = custActionOtpChannel === 'email' ? 'Send Email OTP' : 'Send Phone OTP';
      } else {
        if (btnText) btnText.innerText = `Resend (${custActionOtpCooldown}s)`;
      }
    }, 1000);
  } else {
    if (btn) btn.disabled = false;
    playSound('chord');
    showToast(res.data.error || 'Failed to send verification OTP.', true);
  }
}

async function verifyCustomerActionOtp() {
  playSound('click');
  const otp = (document.getElementById('cdmActionOtpInput')?.value || '').trim();
  if (otp.length !== 6) {
    playSound('chord');
    showToast('Please enter the 6-digit OTP code.', true);
    return;
  }

  const res = await apiFetch('/api/vendor/verify-customer-action-otp', {
    method: 'POST',
    body: JSON.stringify({ channel: custActionOtpChannel, otp })
  });

  if (res.ok) {
    playSound('chime');
    STATE.customerActionOtpVerified = true;
    showToast(res.data.message || 'Verified! Customer actions unlocked.');

    const gate = document.getElementById('cdmActionsOtpGate');
    const banner = document.getElementById('cdmActionsVerifiedBanner');
    const verifiedText = document.getElementById('cdmActionsVerifiedText');
    const grid = document.getElementById('cdmActionsUnlockedGrid');

    if (gate) gate.classList.add('hidden');
    if (banner) banner.classList.remove('hidden');
    if (verifiedText) verifiedText.innerText = res.data.message || 'Verified via OTP — Customer Actions Unlocked';
    if (grid) grid.classList.remove('hidden');

    const custId = STATE.activeDetailCustomerId;
    if (custId) loadActionPaymentsList(custId);
    if (window.lucide) window.lucide.createIcons();
  } else {
    playSound('chord');
    showToast(res.data.error || 'Invalid or expired OTP.', true);
  }
}

function loadCustomerFullDetails(custId) {
  return openCustomerDetailsModal(custId, true);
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
    <div class="flex items-center justify-between p-2.5 bg-slate-50 border border-slate-200 rounded-xl text-xs hover:border-slate-300 transition">
      <div>
        <div class="font-extrabold text-slate-900">₹${parseFloat(p.amount).toFixed(2)}</div>
        <div class="text-[10px] text-slate-500">${p.payment_date} &bull; ${p.payment_method || 'Cash'}${p.remarks ? ' &bull; ' + p.remarks : ''}</div>
      </div>
      <button type="button" onclick="executeActionDeletePaymentSingle(${p.id}, ${p.amount})" class="px-2.5 py-1 bg-rose-50 hover:bg-rose-100 text-rose-700 font-bold rounded-lg border border-rose-200 transition text-[11px] flex items-center gap-1">
        <i data-lucide="trash-2" class="w-3 h-3"></i> Delete
      </button>
    </div>
  `).join('');

  if (window.lucide) window.lucide.createIcons();
}

async function refreshAllCustomerAndBillingViews(custId, keepModalOpen = true) {
  if (keepModalOpen && custId) {
    await openCustomerDetailsModal(custId, true);
    await loadActionPaymentsList(custId);
  }
  loadCustomersTable();
  loadMonthlyBills();
  loadPaymentsTable();
  loadDailyEntrySheet();
  loadDashboardStats();
  if (typeof loadDigitalBoard === 'function') loadDigitalBoard();
  if (typeof loadCustomerHistory === 'function') {
    const histTab = document.getElementById('cust-subtab-history');
    if (histTab && !histTab.classList.contains('hidden')) {
      loadCustomerHistory();
    }
  }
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

  const conf = confirm(`⚠️ CLEAR DATE RANGE MILK RECORDS:\n\nAre you sure you want to delete milk delivery entries for ${cust ? cust.name : 'this customer'} between ${fromDate} and ${toDate}?\n\nThis action cannot be undone.`);
  if (!conf) return;

  playSound('click');
  const res = await apiFetch(`/api/customers/${custId}/clear-data`, {
    method: 'POST',
    body: JSON.stringify({ type: 'range', from_date: fromDate, to_date: toDate })
  });

  if (res.ok) {
    playSound('chime');
    showToast(res.data.message || "Date range milk records cleared successfully!");
    await refreshAllCustomerAndBillingViews(custId, true);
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

  const conf = confirm(`⚠️ DELETE PAYMENT AMOUNT:\n\nDelete/deduct ₹${amt.toFixed(2)} from recorded payments for this customer?`);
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
    await refreshAllCustomerAndBillingViews(custId, true);
  } else {
    playSound('chord');
    showToast(res.data.error || "Could not delete payment amount.", true);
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
    await refreshAllCustomerAndBillingViews(custId, true);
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

  const conf = confirm(`⚠️ CLEAR TOTAL DATA WARNING:\n\nAre you sure you want to clear ALL delivery collections and payment records for ${cust ? cust.name : 'this customer'}?\n\nThe customer profile will remain, but transaction history will reset to ₹0.00.`);
  if (!conf) return;

  playSound('click');
  const res = await apiFetch(`/api/customers/${custId}/clear-data`, {
    method: 'POST',
    body: JSON.stringify({ type: 'total' })
  });

  if (res.ok) {
    playSound('chime');
    showToast(res.data.message || "Total customer transaction data cleared!");
    await refreshAllCustomerAndBillingViews(custId, true);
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

  const conf = confirm(`⚠️ PERMANENT DELETE CUSTOMER:\n\nAre you sure you want to permanently delete customer ${cust ? cust.customer_code + ' - ' + cust.name : ''}?\n\nAll customer records, delivery collections, and payment history will be permanently deleted from the database.`);
  if (!conf) return;

  playSound('click');
  const res = await apiFetch(`/api/customers/${custId}`, { method: 'DELETE' });
  if (res.ok) {
    playSound('chime');
    showToast(res.data.message || "Customer deleted permanently.");
    closeCustomerDetailsModal();
    populateCustomerDropdowns();
    await refreshAllCustomerAndBillingViews(null, false);
  } else {
    playSound('chord');
    showToast(res.data.error || "Failed to delete customer.", true);
  }
}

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
    if (window.MilkFirebase && window.MilkFirebase.isAuthReady() && window.MilkFirebase.auth.currentUser) {
      try {
        await window.MilkFirebase.auth.currentUser.updatePassword(newPass);
      } catch (fbPwdErr) {
        console.warn("[Firebase Auth] Password update note:", fbPwdErr && fbPwdErr.message);
      }
    }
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
    if (window.MilkFirebase && window.MilkFirebase.isAuthReady()) {
      await window.MilkFirebase.deleteAuthUser(STATE.activeVendorEmail, pass);
    }
    alert("ACCOUNT PERMANENTLY ERASED\n\nYour dairy owner account and all associated customer, daily milk, and billing records have been permanently deleted from the database.");
    closeDeleteTermsModal();
    closeVendorSettingsModal();
    await logoutVendor();
  } else {
    showToast(res.data.error || "Account deletion failed.", true);
  }
}

if ('serviceWorker' in navigator) {
  window.addEventListener('load', () => {
    navigator.serviceWorker.register('/sw.js').catch(() => {});
  });
}

