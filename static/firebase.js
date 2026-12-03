/**
 * Firebase Firestore Configuration & Data Service
 * Project: Milk-Center-Management-Record
 * Database: Cloud Firestore
 */

// Your web app's Firebase configuration
const firebaseConfig = {
  apiKey: "AIzaSyCL3JCSdqP4gVER2eTYlFqkoVu8VdxOlZ4",
  authDomain: "milk-center-management-record.firebaseapp.com",
  projectId: "milk-center-management-record",
  storageBucket: "milk-center-management-record.firebasestorage.app",
  messagingSenderId: "38774806424",
  appId: "1:38774806424:web:bdaf7166b1951ec86f7ded",
  measurementId: "G-8Y0CVZ9CFL"
};

// Initialize Firebase, Auth, Firestore & Analytics
let firebaseApp = null;
let firestoreDb = null;
let firebaseAuth = null;
let firebaseAnalytics = null;

try {
  if (typeof firebase !== 'undefined') {
    firebaseApp = !firebase.apps.length ? firebase.initializeApp(firebaseConfig) : firebase.app();
    firestoreDb = firebase.firestore();
    if (typeof firebase.auth === 'function') {
      firebaseAuth = firebase.auth();
      firebaseAuth.setPersistence(firebase.auth.Auth.Persistence.LOCAL).catch((pErr) => {
        console.warn("Firebase Auth local persistence warning:", pErr.message);
      });
    }
    try {
      if (typeof firebase.analytics === 'function') {
        firebaseAnalytics = firebase.analytics(firebaseApp);
      }
    } catch (analyticsErr) {
      console.warn("Firebase Analytics skipped:", analyticsErr.message);
    }
    console.log("✅ Firebase Auth & Cloud Firestore initialized successfully for Milk Center Management Record");
  } else {
    console.warn("Firebase SDK script not loaded yet.");
  }
} catch (err) {
  console.error("Firebase initialization error:", err);
}

const MilkFirebase = {
  get db() {
    if (!firestoreDb && typeof firebase !== 'undefined') {
      try {
        firebaseApp = !firebase.apps.length ? firebase.initializeApp(firebaseConfig) : firebase.app();
        firestoreDb = firebase.firestore();
      } catch (e) {
        console.error("Failed to lazy init Firestore:", e);
      }
    }
    return firestoreDb;
  },

  get auth() {
    if (!firebaseAuth && typeof firebase !== 'undefined' && typeof firebase.auth === 'function') {
      try {
        firebaseApp = !firebase.apps.length ? firebase.initializeApp(firebaseConfig) : firebase.app();
        firebaseAuth = firebase.auth();
        firebaseAuth.setPersistence(firebase.auth.Auth.Persistence.LOCAL).catch(() => {});
      } catch (e) {
        console.error("Failed to lazy init Firebase Auth:", e);
      }
    }
    return firebaseAuth;
  },

  isReady() {
    return Boolean(this.db);
  },

  isAuthReady() {
    return Boolean(this.auth);
  },

  async ensureLocalPersistence() {
    const auth = this.auth;
    if (!auth) return;
    try {
      await auth.setPersistence(firebase.auth.Auth.Persistence.LOCAL);
    } catch (e) {
      console.warn("[Firebase Auth] Persistence set warning:", e.message);
    }
  },

  onAuthStateChanged(callback) {
    const auth = this.auth;
    if (!auth || typeof callback !== 'function') return () => {};
    return auth.onAuthStateChanged(callback);
  },

  async saveVendorProfileByUid(uid, profile) {
    const db = this.db;
    if (!db || !uid) return null;
    try {
      const safeProfile = {
        uid: String(uid),
        id: profile.id || 1,
        username: String(profile.username || '').trim().toLowerCase(),
        full_name: String(profile.full_name || '').trim(),
        email: String(profile.email || '').trim().toLowerCase(),
        phone: String(profile.phone || '').trim(),
        dairy_name: String(profile.dairy_name || 'MILK CENTER MANAGEMENT RECORD').trim(),
        tagline: String(profile.tagline || 'Fresh & Pure Farm Milk').trim(),
        address: String(profile.address || 'Local Dairy Center').trim(),
        default_milk_rate: Number(profile.default_milk_rate || 60.0),
        is_verified: 1,
        updated_at: new Date().toISOString()
      };
      if (profile.created_at) safeProfile.created_at = profile.created_at;
      await db.collection('vendors').doc(String(uid)).set(safeProfile, { merge: true });
      return safeProfile;
    } catch (err) {
      console.warn("[Firestore] saveVendorProfileByUid warning:", err.message);
      return null;
    }
  },

  async getVendorProfileByUid(uid) {
    const db = this.db;
    if (!db || !uid) return null;
    try {
      const doc = await db.collection('vendors').doc(String(uid)).get();
      if (doc.exists) return doc.data();
    } catch (err) {
      console.warn("[Firestore] getVendorProfileByUid warning:", err.message);
    }
    return null;
  },

  async getVendorByUsernameOrEmail(identifier) {
    const db = this.db;
    if (!db || !identifier) return null;
    const ident = String(identifier).trim().toLowerCase();
    try {
      let snap = await db.collection('vendors').where('email', '==', ident).limit(1).get();
      if (!snap.empty) return snap.docs[0].data();
      snap = await db.collection('vendors').where('username', '==', ident).limit(1).get();
      if (!snap.empty) return snap.docs[0].data();
    } catch (err) {
      console.warn("[Firestore] getVendorByUsernameOrEmail warning:", err.message);
    }
    return null;
  },

  async registerAuthUser(email, password, profile = {}) {
    const auth = this.auth;
    if (!auth) throw new Error("Firebase Authentication not initialized.");
    await this.ensureLocalPersistence();
    const cleanEmail = String(email || '').trim().toLowerCase();
    const cred = await auth.createUserWithEmailAndPassword(cleanEmail, password);
    const user = cred.user;
    if (profile.full_name && user && typeof user.updateProfile === 'function') {
      user.updateProfile({ displayName: profile.full_name }).catch(() => {});
    }
    const saved = await this.saveVendorProfileByUid(user.uid, { ...profile, email: cleanEmail });
    return { user, uid: user.uid, profile: saved };
  },

  async loginAuthUser(email, password) {
    const auth = this.auth;
    if (!auth) throw new Error("Firebase Authentication not initialized.");
    await this.ensureLocalPersistence();
    const cleanEmail = String(email || '').trim().toLowerCase();
    const cred = await auth.signInWithEmailAndPassword(cleanEmail, password);
    const user = cred.user;
    let profile = await this.getVendorProfileByUid(user.uid);
    if (!profile) {
      profile = await this.getVendorByUsernameOrEmail(cleanEmail);
      if (profile) {
        await this.saveVendorProfileByUid(user.uid, profile);
      }
    }
    return { user, uid: user.uid, profile };
  },

  async signOutAuthUser() {
    const auth = this.auth;
    if (!auth) return;
    try {
      await auth.signOut();
    } catch (err) {
      console.warn("[Firebase Auth] signOut warning:", err.message);
    }
  },

  async deleteAuthUser(email, password) {
    const auth = this.auth;
    if (!auth) return false;
    try {
      let user = auth.currentUser;
      if (!user && email && password) {
        const cred = await auth.signInWithEmailAndPassword(String(email).trim().toLowerCase(), password);
        user = cred.user;
      }
      if (!user) return false;
      const uid = user.uid;
      if (email && password && typeof firebase.auth.EmailAuthProvider !== 'undefined') {
        try {
          const credential = firebase.auth.EmailAuthProvider.credential(String(email).trim().toLowerCase(), password);
          await user.reauthenticateWithCredential(credential);
        } catch (reauthErr) {
          console.warn("[Firebase Auth] Re-auth note:", reauthErr.message);
        }
      }
      const db = this.db;
      if (db && uid) {
        await db.collection('vendors').doc(String(uid)).delete().catch(() => {});
      }
      await user.delete();
      return true;
    } catch (err) {
      console.error("[Firebase Auth] deleteAuthUser error:", err);
      return false;
    }
  },

  /**
   * Requirement 4: Store or update customer details in Firestore 'customers' collection
   * Document ID: customer_code (e.g., 'A0', 'A1', etc.)
   */
  async saveCustomer(customer) {
    const db = this.db;
    if (!db) {
      console.warn("[Firestore] Database not initialized yet.");
      return null;
    }
    try {
      const code = String(customer.customer_code || customer.code || customer.id || 'A0').trim();
      const docRef = db.collection('customers').doc(code);
      const data = {
        customer_id: code,
        customer_code: code,
        name: customer.name || '',
        phone: customer.phone || '',
        address: customer.address || '',
        milk_price: Number(customer.milk_price || 60.0),
        registration_date: customer.registration_date || new Date().toISOString().split('T')[0],
        status: customer.status || 'Active',
        updated_at: new Date().toISOString()
      };
      await docRef.set(data, { merge: true });
      console.log(`[Firestore] Customer ${code} (${data.name}) saved successfully.`);
      return data;
    } catch (err) {
      console.error("[Firestore] Error saving customer:", err);
      return null;
    }
  },

  /**
   * Sync list of customers to Firestore in batch
   */
  async syncAllCustomers(customersList) {
    const db = this.db;
    if (!db || !Array.isArray(customersList) || customersList.length === 0) return;
    try {
      const batch = db.batch();
      customersList.forEach(c => {
        const code = String(c.customer_code || c.code || c.id).trim();
        const docRef = db.collection('customers').doc(code);
        batch.set(docRef, {
          customer_id: code,
          customer_code: code,
          name: c.name || '',
          phone: c.phone || '',
          address: c.address || '',
          milk_price: Number(c.milk_price || 60.0),
          registration_date: c.registration_date || new Date().toISOString().split('T')[0],
          status: c.status || 'Active',
          updated_at: new Date().toISOString()
        }, { merge: true });
      });
      await batch.commit();
      console.log(`[Firestore] Synced ${customersList.length} customers to Firestore.`);
    } catch (err) {
      console.error("[Firestore] Error batch syncing customers:", err);
    }
  },

  /**
   * Requirement 6: Retrieve all saved customers from Firestore
   */
  async getCustomers() {
    const db = this.db;
    if (!db) return [];
    try {
      const snapshot = await db.collection('customers').get();
      const list = [];
      snapshot.forEach(doc => {
        list.push(doc.data());
      });
      return list;
    } catch (err) {
      console.error("[Firestore] Error fetching customers:", err);
      return [];
    }
  },

  /**
   * Requirement 5: Save milk records with customer ID, date, morning milk, evening milk, total liters, rate and amount.
   * Document ID: `${date}_${customer_code}` (e.g., '2026-11-30_A1')
   */
  async saveMilkRecord({ customer_id, date, morning_milk, evening_milk, total_liters, rate, amount }) {
    const db = this.db;
    if (!db) return null;
    try {
      const docId = `${date}_${customer_id}`;
      const docRef = db.collection('daily_milk_records').doc(docId);

      let morning = Number(morning_milk || 0);
      let evening = Number(evening_milk || 0);
      const appliedRate = Number(rate || 60.0);

      const existingDoc = await docRef.get();
      if (existingDoc.exists) {
        const existingData = existingDoc.data();
        if (morning_milk === undefined && existingData.morning_milk !== undefined) {
          morning = Number(existingData.morning_milk || 0);
        }
        if (evening_milk === undefined && existingData.evening_milk !== undefined) {
          evening = Number(existingData.evening_milk || 0);
        }
      }

      const totLiters = total_liters !== undefined ? Number(total_liters) : (morning + evening);
      const totAmount = amount !== undefined ? Number(amount) : (totLiters * appliedRate);

      const recordData = {
        customer_id: String(customer_id),
        date: String(date),
        morning_milk: Number(morning.toFixed(2)),
        evening_milk: Number(evening.toFixed(2)),
        total_liters: Number(totLiters.toFixed(2)),
        rate: Number(appliedRate.toFixed(2)),
        amount: Number(totAmount.toFixed(2)),
        updated_at: new Date().toISOString()
      };

      await docRef.set(recordData, { merge: true });
      return recordData;
    } catch (err) {
      console.error(`[Firestore] Error saving milk record for ${customer_id}:`, err);
      return null;
    }
  },

  /**
   * Save full daily session entries to Firestore
   * entries: [{ customer_id, customer_code, amount, quantity, rate }]
   */
  async saveAllDailyMilkEntries(date, session, entries) {
    const db = this.db;
    if (!db || !Array.isArray(entries) || entries.length === 0) return;
    try {
      const promises = entries.map(async (entry) => {
        const code = String(entry.customer_code || entry.customer_id);
        const docId = `${date}_${code}`;
        const docRef = db.collection('daily_milk_records').doc(docId);
        
        let morning = 0;
        let evening = 0;
        const rate = Number(entry.rate || 60.0);
        const qty = Number(entry.quantity || 0);

        if (session === 'Morning') {
          morning = qty;
        } else {
          evening = qty;
        }

        const existingDoc = await docRef.get();
        if (existingDoc.exists) {
          const ex = existingDoc.data();
          if (session === 'Morning') {
            evening = Number(ex.evening_milk || 0);
          } else {
            morning = Number(ex.morning_milk || 0);
          }
        }

        const totLiters = Number((morning + evening).toFixed(2));
        const totAmount = Number((totLiters * rate).toFixed(2));

        const record = {
          customer_id: code,
          date: String(date),
          morning_milk: Number(morning.toFixed(2)),
          evening_milk: Number(evening.toFixed(2)),
          total_liters: totLiters,
          rate: rate,
          amount: totAmount,
          updated_at: new Date().toISOString()
        };

        return docRef.set(record, { merge: true });
      });

      await Promise.all(promises);
      console.log(`[Firestore] Successfully saved ${entries.length} ${session} milk records for ${date} into Cloud Firestore.`);
    } catch (err) {
      console.error("[Firestore] Error saving daily milk entries:", err);
    }
  },

  /**
   * Requirement 6: Retrieve saved records for a date from Firestore
   */
  async getDailyMilkRecords(date) {
    const db = this.db;
    if (!db) return [];
    try {
      const snapshot = await db.collection('daily_milk_records')
        .where('date', '==', String(date))
        .get();
      const records = [];
      snapshot.forEach(doc => records.push(doc.data()));
      return records;
    } catch (err) {
      console.error(`[Firestore] Error fetching records for ${date}:`, err);
      return [];
    }
  },

  /**
   * Requirement 6: Retrieve history for a specific customer from Firestore
   */
  async getCustomerMilkHistory(customerId) {
    const db = this.db;
    if (!db) return [];
    try {
      const snapshot = await db.collection('daily_milk_records')
        .where('customer_id', '==', String(customerId))
        .get();
      const records = [];
      snapshot.forEach(doc => records.push(doc.data()));
      records.sort((a, b) => b.date.localeCompare(a.date));
      return records;
    } catch (err) {
      console.error(`[Firestore] Error fetching customer ${customerId} history:`, err);
      return [];
    }
  }
};

window.MilkFirebase = MilkFirebase;
