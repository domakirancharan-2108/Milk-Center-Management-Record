# MILK CENTER MANAGEMENT RECORD

A professional, full-featured **Milk Center Management System** built with **Python Flask**, **SQLite3**, **Cloud Firestore**, **Tailwind CSS**, and modern vanilla JavaScript.

![MILK CENTER MANAGEMENT RECORD Logo](static/logo.jpg)

---

## Key Features

### 1. Vendor Milk Rate Custom Setter (Applies to All Customers)
- Dedicated rate setter allows the vendor to set their standard milk price per liter (e.g. ₹60.0/L).
- Clicking **Apply** updates the rate in the vendor profile and automatically propagates it across all vendor-related customers in the database.
- Individual customer rates can also be customized directly in the customer profile.

### 2. Streamlined Customer ID Sequence: A0 to A10, B0 to B10, ..., Z0 to Z10
- Customer IDs follow a structured, operator-friendly sequence:
  - `A0, A1, A2, ..., A10` (first 11 customers)
  - `B0, B1, B2, ..., B10` (next 11 customers)
  - `C0, C1, ..., C10`, up to `Z0 to Z10` (286 total slots).
- 50 pre-registered customers are automatically migrated to `A0` through `E5`.
- Adding a new customer auto-assigns the next available ID in sequence (e.g. `E6`).

### 3. Twice-Daily Milk Collection Entry & Quick Custom Value Tools
- **Twice Daily Operations:** Toggle between **🌅 Morning** and **🌙 Evening** collection sessions for any date.
- **Session Closed & Saved Locking:** Once daily entries are saved, the session is marked **CLOSED & SAVED** and inputs are locked to prevent accidental edits. A **"Reopen & Edit"** button allows quick unlocking if corrections are needed, with seamless 1-click toggling to the other session (e.g. switch to Evening).
- **Quick Custom Value Money Entry:**
  - One-click presets: `All ₹15`, `All ₹20`, `All ₹25`, `All ₹30`, `All ₹50`, `All ₹60`.
  - **Custom Value Money Input:** Enter any custom money amount (e.g. ₹20, ₹35) in the quick box and click **Apply All** to instantly fill all 50 customer amounts at once.
- **Real-Time Auto Quantity Calculation:** As the operator enters or applies daily money amounts (₹), the system automatically calculates the milk quantity in Liters based on the customer's active rate (`Qty = Amount / Rate`).
- **One-Click Save All Entries:** Persists session entries to the database with complete isolation and duplicate prevention.

### 4. Simplified Customer Management Hub & Monthly Master Sheet
- **Focused Customer List:** Displays Customer IDs and Names cleanly, removing unnecessary status clutter.
- **Monthly Master Billing Sheet (A4 & PDF):** 
  - Viewing in the middle of a month displays **Current Month Up-to-Date** statement (e.g. 01 Nov 2026 to 07 Nov 2026).
  - Dedicated **Print Master Sheet (A4)** and **Download PDF Master Report** modal with summary cards, itemized 50-customer breakdown, and grand totals.
- **Tap to Open Complete Profile:** Clicking on any customer opens a comprehensive profile modal containing:
  - Full details: ID, Name, Phone, Registration Date, Milk Rate.
  - Financial summary: Total delivery days, lifetime billed, amount paid, and net pending balance.
  - ✏️ **Edit Customer:** Quick inline editor to update name, mobile number, or allocate a custom milk rate.
  - 💳 **Record Payment:** Pre-filled payment form for cash or UPI settlement.
  - 📅 **Monthly Wise Data & Print:** Select any month to view itemized deliveries with **Print A4 Bill** and **Download PDF** options.
  - 📆 **Custom Date Range Data & Print:** Choose any start and end date to generate itemized statements with **Print A4 Bill** and **Download PDF** options.
- **Fast Customer Creation:** Adding a customer only requires **Full Name** and **Phone Number**; Customer ID and Registration Date are auto-generated.

### 5. Fresh Lightish Green Dairy Theme
- Fresh dairy pasture aesthetic with soft light green backgrounds (`#f2fbf5`), emerald green headers, badges, and accents, with glowing logo animations.

### 5. Multi-Vendor Security & Isolation
- Each vendor has private accounts, customers, collections, and payments.
- One vendor can never view or modify another vendor's data.

---

## Quick Start Guide

### 1. Run the Server
```bash
python app.py
```
Server runs on: **`http://127.0.0.1:5000`**

### 2. Getting Started
- Open `http://127.0.0.1:5000` in your browser.
- Click **Register** to create your vendor account (with email & mobile OTP verification), then **Login** to manage your dairy center, customers, daily milk entries, and billing.
