/**
 * Static / Serverless API Adapter for Vercel Static Hosting
 * Uses localStorage + Cloud Firestore (MilkFirebase) when no Flask backend is running.
 */
(function () {
  const STORAGE_KEY = 'milk_center_static_db_v1';

  function loadDb() {
    try {
      const raw = localStorage.getItem(STORAGE_KEY);
      if (raw) return JSON.parse(raw);
    } catch (e) {}
    return {
      vendors: [],
      customers: [],
      daily_collections: [],
      payments: [],
      otps: {},
      captchas: {},
      seq: { vendor: 1, customer: 1, collection: 1, payment: 1 }
    };
  }

  function saveDb(db) {
    try {
      localStorage.setItem(STORAGE_KEY, JSON.stringify(db));
    } catch (e) {
      console.warn('localStorage save failed:', e);
    }
  }

  function nextCode(index) {
    const letterIdx = Math.floor(index / 11);
    const numIdx = index % 11;
    const letter = String.fromCharCode(65 + (letterIdx % 26));
    return `${letter}${numIdx}`;
  }

  function getNextCustomerCode(db, vendorId) {
    const used = new Set(
      db.customers
        .filter((c) => Number(c.vendor_id) === Number(vendorId))
        .map((c) => c.customer_code)
    );
    for (let i = 0; i < 286; i++) {
      const code = nextCode(i);
      if (!used.has(code)) return code;
    }
    return `C${Date.now().toString().slice(-4)}`;
  }

  async function sha256(text) {
    const enc = new TextEncoder().encode(String(text || ''));
    const buf = await crypto.subtle.digest('SHA-256', enc);
    return Array.from(new Uint8Array(buf))
      .map((b) => b.toString(16).padStart(2, '0'))
      .join('');
  }

  function genOtp() {
    return String(Math.floor(100000 + Math.random() * 900000));
  }

  function nowStr() {
    return new Date().toISOString().replace('T', ' ').slice(0, 19);
  }

  function todayStr() {
    return new Date().toISOString().slice(0, 10);
  }

  function parseQuery(urlStr) {
    const qIdx = urlStr.indexOf('?');
    const path = qIdx === -1 ? urlStr : urlStr.slice(0, qIdx);
    const params = new URLSearchParams(qIdx === -1 ? '' : urlStr.slice(qIdx + 1));
    return { path, params };
  }

  function jsonRes(ok, status, data) {
    return { ok, status, data };
  }

  async function syncVendorFirestore(vendor) {
    try {
      if (window.MilkFirebase && window.MilkFirebase.isReady() && window.MilkFirebase.db) {
        await window.MilkFirebase.db
          .collection('vendors')
          .doc(String(vendor.username))
          .set(
            {
              id: vendor.id,
              username: vendor.username,
              full_name: vendor.full_name,
              email: vendor.email,
              phone: vendor.phone,
              dairy_name: vendor.dairy_name,
              tagline: vendor.tagline,
              address: vendor.address,
              default_milk_rate: vendor.default_milk_rate,
              updated_at: new Date().toISOString()
            },
            { merge: true }
          );
      }
    } catch (e) {
      console.warn('Firestore vendor sync skipped:', e);
    }
  }

  window.StaticMilkAPI = {
    exportCsv(month, vendorId) {
      const db = loadDb();
      const rows = db.daily_collections.filter(
        (d) =>
          Number(d.vendor_id) === Number(vendorId) &&
          String(d.collection_date || '').startsWith(month)
      );
      const custMap = {};
      db.customers.forEach((c) => {
        custMap[c.id] = c;
      });
      const lines = ['Date,Session,Customer Code,Customer Name,Amount,Quantity (L)'];
      rows.forEach((r) => {
        const c = custMap[r.customer_id] || {};
        lines.push(
          `${r.collection_date},${r.shift || 'Morning'},${c.customer_code || ''},"${(c.name || '').replace(/"/g, '""')}",${r.amount},${r.quantity}`
        );
      });
      const blob = new Blob([lines.join('\n')], { type: 'text/csv;charset=utf-8;' });
      const a = document.createElement('a');
      a.href = URL.createObjectURL(blob);
      a.download = `milk_center_collections_${month}.csv`;
      document.body.appendChild(a);
      a.click();
      document.body.removeChild(a);
    },

    async handle(endpoint, options = {}) {
      const db = loadDb();
      const method = (options.method || 'GET').toUpperCase();
      const headers = options.headers || {};
      const vendorId = Number(headers['X-Vendor-ID'] || headers['x-vendor-id'] || 1);
      let body = {};
      if (options.body && typeof options.body === 'string') {
        try {
          body = JSON.parse(options.body);
        } catch (e) {}
      }
      const { path, params } = parseQuery(endpoint);

      // 1. CAPTCHA
      if (path === '/api/auth/captcha' && method === 'GET') {
        const a = Math.floor(1 + Math.random() * 9);
        const b = Math.floor(1 + Math.random() * 9);
        const token = 'cap_' + Date.now() + '_' + Math.random().toString(36).slice(2, 7);
        db.captchas[token] = String(a + b);
        saveDb(db);
        return jsonRes(true, 200, { token, captcha_key: token, question: `${a} + ${b} = ?` });
      }

      // 2. SEND REGISTRATION OTP
      if ((path === '/api/auth/send-registration-otp' || path === '/api/auth/send-otp') && method === 'POST') {
        const target = String(body.target || '').trim().toLowerCase();
        const type = String(body.type || 'email').toLowerCase();
        if (!target) return jsonRes(false, 400, { error: 'Target is required.' });
        const otp = genOtp();
        db.otps[`reg_${type}_${target}`] = { otp, verified: false, exp: Date.now() + 120000 };
        saveDb(db);
        if (typeof window.showToast === 'function') {
          window.showToast(`Static Mode OTP (${type}): ${otp}`);
        }
        return jsonRes(true, 200, { success: true, static_otp: otp, message: `OTP: ${otp}` });
      }

      // 3. VERIFY REGISTRATION OTP
      if (path === '/api/auth/verify-registration-otp' && method === 'POST') {
        const target = String(body.target || '').trim().toLowerCase();
        const type = String(body.type || 'email').toLowerCase();
        const otp = String(body.otp || '').trim();
        const rec = db.otps[`reg_${type}_${target}`];
        if (!rec || rec.otp !== otp || Date.now() > rec.exp) {
          return jsonRes(false, 400, { error: 'Invalid or expired OTP.' });
        }
        rec.verified = true;
        saveDb(db);
        return jsonRes(true, 200, { success: true, message: 'Verified successfully.' });
      }

      // 4. REGISTER VENDOR
      if (path === '/api/auth/register-vendor' && method === 'POST') {
        const username = String(body.username || '').trim().toLowerCase();
        const fullName = String(body.full_name || '').trim();
        const email = String(body.email || '').trim().toLowerCase();
        const phone = String(body.phone || '').trim();
        const password = String(body.password || '');
        const dairyName = String(body.dairy_name || 'MILK CENTER MANAGEMENT RECORD').trim();

        if (!username || !fullName || !email || !phone || !password) {
          return jsonRes(false, 400, { error: 'All fields are required.' });
        }
        const exists = db.vendors.find(
          (v) => v.username === username || v.email === email || v.phone === phone
        );
        if (exists) {
          return jsonRes(false, 409, { error: 'Username, email, or phone already registered.' });
        }

        const newVendor = {
          id: db.seq.vendor++,
          username,
          full_name: fullName,
          email,
          phone,
          password_hash: await sha256(password),
          dairy_name: dairyName,
          tagline: 'Fresh & Pure Farm Milk',
          address: 'Local Dairy Center',
          default_milk_rate: 60.0,
          is_verified: 1,
          created_at: nowStr()
        };
        db.vendors.push(newVendor);
        saveDb(db);
        syncVendorFirestore(newVendor);
        return jsonRes(true, 201, {
          success: true,
          vendor_id: newVendor.id,
          username: newVendor.username,
          full_name: newVendor.full_name,
          dairy_name: newVendor.dairy_name,
          message: `Welcome to MILK CENTER MANAGEMENT RECORD! Account created for ${fullName}.`
        });
      }

      // 5. LOGIN
      if (path === '/api/auth/login' && method === 'POST') {
        const capToken = body.captcha_key || body.captcha_token;
        const capAns = String(body.captcha_answer || '').trim();
        if (!capToken || db.captchas[capToken] !== capAns) {
          return jsonRes(false, 400, { error: 'Incorrect CAPTCHA answer.' });
        }
        delete db.captchas[capToken];

        const ident = String(body.username || body.identifier || '').trim().toLowerCase();
        const pwdHash = await sha256(body.password || '');
        const v = db.vendors.find(
          (x) =>
            (x.username === ident || x.email === ident || x.phone === ident) &&
            x.password_hash === pwdHash
        );
        saveDb(db);
        if (!v) return jsonRes(false, 401, { error: 'Invalid credentials.' });
        return jsonRes(true, 200, {
          success: true,
          vendor_id: v.id,
          username: v.username,
          full_name: v.full_name,
          dairy_name: v.dairy_name,
          email: v.email,
          phone: v.phone,
          tagline: v.tagline,
          address: v.address,
          default_milk_rate: v.default_milk_rate
        });
      }

      // 6. SEND / VERIFY LOGIN OTP & FORGOT PASSWORD (EMAIL ONLY)
      if (path === '/api/auth/send-login-otp' && method === 'POST') {
        const target = String(body.identifier || body.target || '').trim().toLowerCase();
        if (!target || !target.includes('@')) return jsonRes(false, 400, { error: 'Please enter your registered email address.' });
        const v = db.vendors.find((x) => x.email === target);
        if (!v) return jsonRes(false, 404, { error: 'Vendor account not found.' });
        const otp = genOtp();
        db.otps[`login_${target}`] = { otp, vendorId: v.id, exp: Date.now() + 600000 };
        saveDb(db);
        if (typeof window.showToast === 'function') window.showToast(`Login OTP: ${otp}`);
        return jsonRes(true, 200, { success: true, static_otp: otp, masked_target: target, message: `Login OTP: ${otp}` });
      }

      if (path === '/api/auth/login-with-otp' && method === 'POST') {
        const target = String(body.identifier || body.target || '').trim().toLowerCase();
        const otp = String(body.otp || '').trim();
        const rec = db.otps[`login_${target}`];
        if (!rec || rec.otp !== otp || Date.now() > rec.exp) {
          return jsonRes(false, 401, { error: 'Invalid or expired OTP.' });
        }
        const v = db.vendors.find((x) => x.id === rec.vendorId);
        delete db.otps[`login_${target}`];
        saveDb(db);
        if (!v) return jsonRes(false, 404, { error: 'Vendor not found.' });
        return jsonRes(true, 200, {
          success: true,
          vendor_id: v.id,
          username: v.username,
          full_name: v.full_name,
          dairy_name: v.dairy_name,
          email: v.email,
          phone: v.phone,
          tagline: v.tagline,
          address: v.address,
          default_milk_rate: v.default_milk_rate
        });
      }

      if (path === '/api/auth/forgot-password' && method === 'POST') {
        const ident = String(body.username_or_email || body.identifier || '').trim().toLowerCase();
        const v = db.vendors.find((x) => x.username === ident || x.email === ident);
        if (!v) return jsonRes(false, 404, { error: 'Account not found.' });
        const otp = genOtp();
        db.otps[`reset_${v.email}`] = { otp, vendorId: v.id, exp: Date.now() + 300000 };
        saveDb(db);
        return jsonRes(true, 200, { success: true, email: v.email, message: `Reset OTP sent to ${v.email}.` });
      }

      if (path === '/api/auth/reset-password' && method === 'POST') {
        const ident = String(body.identifier || '').trim().toLowerCase();
        const otp = String(body.otp || '').trim();
        const newPwd = String(body.new_password || '');
        if (newPwd.length < 8 || !/[A-Za-z]/.test(newPwd) || !/\d/.test(newPwd)) {
          return jsonRes(false, 400, { error: 'Password must be at least 8 characters long and contain both letters and numbers.' });
        }
        const rec = db.otps[`reset_${ident}`];
        if (!rec || rec.otp !== otp || Date.now() > rec.exp) {
          return jsonRes(false, 400, { error: 'Invalid or expired OTP.' });
        }
        const v = db.vendors.find((x) => x.id === rec.vendorId);
        if (v) v.password_hash = await sha256(newPwd);
        delete db.otps[`reset_${ident}`];
        saveDb(db);
        return jsonRes(true, 200, { success: true, message: 'Password reset successfully.' });
      }

      // 7. VENDOR PROFILE & RATE
      if (path === '/api/vendor/profile') {
        const v = db.vendors.find((x) => Number(x.id) === vendorId);
        if (method === 'GET') {
          if (!v) return jsonRes(false, 404, { error: 'Vendor not found.' });
          return jsonRes(true, 200, v);
        }
        if (method === 'POST' || method === 'PUT') {
          if (!v) return jsonRes(false, 404, { error: 'Vendor not found.' });
          if (body.full_name) v.full_name = body.full_name;
          if (body.dairy_name) v.dairy_name = body.dairy_name;
          if (body.tagline !== undefined) v.tagline = body.tagline;
          if (body.address !== undefined) v.address = body.address;
          if (body.email) v.email = body.email;
          if (body.phone) v.phone = body.phone;
          saveDb(db);
          syncVendorFirestore(v);
          return jsonRes(true, 200, { success: true, profile: v });
        }
      }

      if (path === '/api/vendor/rate') {
        const v = db.vendors.find((x) => Number(x.id) === vendorId);
        if (method === 'GET') {
          return jsonRes(true, 200, { default_milk_rate: v ? v.default_milk_rate : 60.0 });
        }
        if (method === 'POST') {
          const rate = Number(body.rate || body.default_milk_rate || 60.0);
          if (v) v.default_milk_rate = rate;
          db.customers.forEach((c) => {
            if (Number(c.vendor_id) === vendorId) c.milk_price = rate;
          });
          saveDb(db);
          return jsonRes(true, 200, { success: true, default_milk_rate: rate });
        }
      }

      if (path === '/api/vendor/verify-password' && method === 'POST') {
        const v = db.vendors.find((x) => Number(x.id) === vendorId);
        const h = await sha256(body.password || '');
        if (!v || v.password_hash !== h) return jsonRes(false, 401, { error: 'Incorrect password.' });
        return jsonRes(true, 200, { success: true });
      }

      if (path === '/api/vendor/change-password' && method === 'POST') {
        const v = db.vendors.find((x) => Number(x.id) === vendorId);
        const oldH = await sha256(body.current_password || body.old_password || '');
        if (!v || v.password_hash !== oldH) return jsonRes(false, 401, { error: 'Current password is incorrect.' });
        const newP = String(body.new_password || '');
        if (newP.length < 8 || !/[A-Za-z]/.test(newP) || !/\d/.test(newP)) {
          return jsonRes(false, 400, { error: 'New password must be at least 8 characters long and contain both letters and numbers.' });
        }
        v.password_hash = await sha256(newP);
        saveDb(db);
        return jsonRes(true, 200, { success: true, message: 'Password updated.' });
      }

      if (path === '/api/vendor/delete-account' && method === 'POST') {
        db.vendors = db.vendors.filter((x) => Number(x.id) !== vendorId);
        db.customers = db.customers.filter((x) => Number(x.vendor_id) !== vendorId);
        db.daily_collections = db.daily_collections.filter((x) => Number(x.vendor_id) !== vendorId);
        db.payments = db.payments.filter((x) => Number(x.vendor_id) !== vendorId);
        saveDb(db);
        return jsonRes(true, 200, { success: true });
      }

      // 8. PROFILE / REOPEN / CUSTOMER ACTION OTPS
      if (
        (path === '/api/vendor/send-profile-otp' ||
          path === '/api/vendor/send-customer-action-otp' ||
          path === '/api/auth/send-reopen-otp') &&
        method === 'POST'
      ) {
        const otp = genOtp();
        db.otps[`action_${vendorId}`] = { otp, exp: Date.now() + 120000 };
        saveDb(db);
        if (typeof window.showToast === 'function') window.showToast(`Verification OTP: ${otp}`);
        return jsonRes(true, 200, { success: true, static_otp: otp, message: `OTP: ${otp}` });
      }

      if (
        (path === '/api/vendor/verify-customer-action-otp' || path === '/api/auth/verify-reopen-otp') &&
        method === 'POST'
      ) {
        const otp = String(body.otp || '').trim();
        const rec = db.otps[`action_${vendorId}`];
        if (!rec || rec.otp !== otp || Date.now() > rec.exp) {
          return jsonRes(false, 400, { error: 'Invalid or expired OTP.' });
        }
        return jsonRes(true, 200, { success: true });
      }

      // 9. CUSTOMERS
      if (path === '/api/customers/next-id' && method === 'GET') {
        return jsonRes(true, 200, { next_code: getNextCustomerCode(db, vendorId) });
      }

      if (path === '/api/customers' && method === 'GET') {
        const list = db.customers.filter((c) => Number(c.vendor_id) === vendorId);
        return jsonRes(true, 200, list);
      }

      if (path === '/api/customers' && method === 'POST') {
        const v = db.vendors.find((x) => Number(x.id) === vendorId);
        const code = body.customer_code || getNextCustomerCode(db, vendorId);
        const cust = {
          id: db.seq.customer++,
          vendor_id: vendorId,
          customer_code: code,
          name: String(body.name || '').trim(),
          phone: String(body.phone || '').trim(),
          email: String(body.email || '').trim(),
          address: String(body.address || '').trim(),
          registration_date: body.registration_date || todayStr(),
          milk_price: Number(body.milk_price || (v ? v.default_milk_rate : 60.0)),
          status: 'Active'
        };
        db.customers.push(cust);
        saveDb(db);
        return jsonRes(true, 201, { success: true, customer: cust, id: cust.id, customer_code: cust.customer_code });
      }

      const custMatch = path.match(/^\/api\/customers\/(\d+)$/);
      if (custMatch) {
        const cid = Number(custMatch[1]);
        const idx = db.customers.findIndex((c) => Number(c.id) === cid && Number(c.vendor_id) === vendorId);
        if (idx === -1) return jsonRes(false, 404, { error: 'Customer not found.' });
        if (method === 'PUT') {
          Object.assign(db.customers[idx], {
            name: body.name !== undefined ? body.name : db.customers[idx].name,
            phone: body.phone !== undefined ? body.phone : db.customers[idx].phone,
            email: body.email !== undefined ? body.email : db.customers[idx].email,
            address: body.address !== undefined ? body.address : db.customers[idx].address,
            milk_price: body.milk_price !== undefined ? Number(body.milk_price) : db.customers[idx].milk_price
          });
          saveDb(db);
          return jsonRes(true, 200, { success: true, customer: db.customers[idx] });
        }
        if (method === 'DELETE') {
          db.customers.splice(idx, 1);
          db.daily_collections = db.daily_collections.filter((d) => Number(d.customer_id) !== cid);
          db.payments = db.payments.filter((p) => Number(p.customer_id) !== cid);
          saveDb(db);
          return jsonRes(true, 200, { success: true });
        }
      }

      const custHistMatch = path.match(/^\/api\/customers\/(\d+)\/history$/);
      if (custHistMatch && method === 'GET') {
        const cid = Number(custHistMatch[1]);
        const cust = db.customers.find((c) => Number(c.id) === cid && Number(c.vendor_id) === vendorId);
        if (!cust) return jsonRes(false, 404, { error: 'Customer not found.' });
        const collections = db.daily_collections.filter((d) => Number(d.customer_id) === cid);
        const payments = db.payments.filter((p) => Number(p.customer_id) === cid);
        const totalBilled = collections.reduce((s, d) => s + Number(d.amount || 0), 0);
        const totalPaid = payments.reduce((s, p) => s + Number(p.amount || 0), 0);
        return jsonRes(true, 200, {
          customer: cust,
          collections,
          payments,
          summary: {
            total_days: new Set(collections.map((c) => c.collection_date)).size,
            total_billed: totalBilled,
            total_paid: totalPaid,
            pending_balance: totalBilled - totalPaid
          }
        });
      }

      // 10. DAILY ENTRY
      if (path === '/api/daily-entry' && method === 'GET') {
        const date = params.get('date') || todayStr();
        const session = params.get('session') || 'Morning';
        const custs = db.customers.filter((c) => Number(c.vendor_id) === vendorId);
        const entries = custs.map((c) => {
          const rec = db.daily_collections.find(
            (d) =>
              Number(d.vendor_id) === vendorId &&
              Number(d.customer_id) === Number(c.id) &&
              d.collection_date === date &&
              (d.shift || 'Morning') === session
          );
          return {
            customer_id: c.id,
            customer_code: c.customer_code,
            name: c.name,
            milk_price: c.milk_price,
            amount: rec ? rec.amount : 0,
            quantity: rec ? rec.quantity : 0
          };
        });
        const isClosed = entries.some((e) => Number(e.amount) > 0);
        return jsonRes(true, 200, { date, session, is_closed: isClosed, entries });
      }

      if (path === '/api/daily-entry/save-all' && method === 'POST') {
        const date = body.date || todayStr();
        const session = body.session || 'Morning';
        const entries = Array.isArray(body.entries) ? body.entries : [];
        db.daily_collections = db.daily_collections.filter(
          (d) =>
            !(
              Number(d.vendor_id) === vendorId &&
              d.collection_date === date &&
              (d.shift || 'Morning') === session
            )
        );
        entries.forEach((e) => {
          const amt = Number(e.amount || 0);
          if (amt > 0) {
            db.daily_collections.push({
              id: db.seq.collection++,
              vendor_id: vendorId,
              customer_id: Number(e.customer_id),
              collection_date: date,
              shift: session,
              amount: amt,
              quantity: Number(e.quantity || 0),
              created_at: nowStr()
            });
          }
        });
        saveDb(db);
        return jsonRes(true, 200, { success: true, saved_count: entries.length });
      }

      if (path === '/api/daily-records' && method === 'GET') {
        const custMap = {};
        db.customers.forEach((c) => (custMap[c.id] = c));
        const monthF = params.get('month') || '';
        const qF = (params.get('q') || '').trim().toLowerCase();
        const list = db.daily_collections
          .filter((d) => Number(d.vendor_id) === vendorId)
          .filter((d) => !monthF || String(d.collection_date || '').startsWith(monthF))
          .map((d) => ({
            ...d,
            record_id: d.id,
            customer_code: custMap[d.customer_id]?.customer_code || '',
            customer_name: custMap[d.customer_id]?.name || '',
            phone: custMap[d.customer_id]?.phone || ''
          }))
          .filter((d) => !qF || d.customer_name.toLowerCase().includes(qF) || d.customer_code.toLowerCase().includes(qF))
          .reverse();
        return jsonRes(true, 200, { records: list });
      }

      // 11. PAYMENTS
      if (path === '/api/payments' && method === 'GET') {
        const custMap = {};
        db.customers.forEach((c) => (custMap[c.id] = c));
        const list = db.payments
          .filter((p) => Number(p.vendor_id) === vendorId)
          .map((p) => ({
            ...p,
            customer_code: custMap[p.customer_id]?.customer_code || '',
            customer_name: custMap[p.customer_id]?.name || ''
          }))
          .reverse();
        return jsonRes(true, 200, list);
      }

      if (path === '/api/payments' && method === 'POST') {
        const p = {
          id: db.seq.payment++,
          vendor_id: vendorId,
          customer_id: Number(body.customer_id),
          payment_date: body.payment_date || todayStr(),
          amount: Number(body.amount || 0),
          payment_method: body.payment_method || 'Cash',
          remarks: body.remarks || '',
          created_at: nowStr()
        };
        db.payments.push(p);
        saveDb(db);
        return jsonRes(true, 201, { success: true, payment: p });
      }

      // 12. BILLING & DASHBOARD STATS
      if (path === '/api/billing/monthly' && method === 'GET') {
        const month = params.get('month') || todayStr().slice(0, 7);
        const custs = db.customers.filter((c) => Number(c.vendor_id) === vendorId);
        const rows = custs.map((c) => {
          const cols = db.daily_collections.filter(
            (d) =>
              Number(d.customer_id) === Number(c.id) &&
              String(d.collection_date || '').startsWith(month)
          );
          const pays = db.payments.filter(
            (p) =>
              Number(p.customer_id) === Number(c.id) &&
              String(p.payment_date || '').startsWith(month)
          );
          const billed = cols.reduce((s, d) => s + Number(d.amount || 0), 0);
          const paid = pays.reduce((s, p) => s + Number(p.amount || 0), 0);
          return {
            customer_id: c.id,
            customer_code: c.customer_code,
            name: c.name,
            phone: c.phone,
            total_qty: cols.reduce((s, d) => s + Number(d.quantity || 0), 0),
            total_billed: billed,
            total_paid: paid,
            pending: billed - paid
          };
        });
        return jsonRes(true, 200, { month, customers: rows });
      }

      if (path === '/api/dashboard/stats' && method === 'GET') {
        const custs = db.customers.filter((c) => Number(c.vendor_id) === vendorId);
        const t = todayStr();
        const todayCols = db.daily_collections.filter(
          (d) => Number(d.vendor_id) === vendorId && d.collection_date === t
        );
        const totalBilled = db.daily_collections
          .filter((d) => Number(d.vendor_id) === vendorId)
          .reduce((s, d) => s + Number(d.amount || 0), 0);
        const totalPaid = db.payments
          .filter((p) => Number(p.vendor_id) === vendorId)
          .reduce((s, p) => s + Number(p.amount || 0), 0);
        return jsonRes(true, 200, {
          total_customers: custs.length,
          today_collection: todayCols.reduce((s, d) => s + Number(d.amount || 0), 0),
          today_liters: todayCols.reduce((s, d) => s + Number(d.quantity || 0), 0),
          pending_balance: totalBilled - totalPaid
        });
      }

      return jsonRes(true, 200, { success: true });
    }
  };
})();
