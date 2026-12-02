"""
Cloud Firestore REST Sync for MILK CENTER MANAGEMENT RECORD.
Keeps Vercel ephemeral /tmp/milk_center.db hydrated from Cloud Firestore
and persists vendors, customers, daily_milk_records, and payments across cold starts.
"""

import json
import urllib.request
import urllib.parse
import urllib.error

PROJECT_ID = "milk-center-management-record"
BASE_URL = f"https://firestore.googleapis.com/v1/projects/{PROJECT_ID}/databases/(default)/documents"
TIMEOUT_SEC = 4


def _to_fs_value(val):
    if val is None:
        return {"nullValue": None}
    if isinstance(val, bool):
        return {"booleanValue": val}
    if isinstance(val, int):
        return {"integerValue": str(val)}
    if isinstance(val, float):
        return {"doubleValue": val}
    return {"stringValue": str(val)}


def _from_fs_value(field):
    if not isinstance(field, dict):
        return None
    if "stringValue" in field:
        return field["stringValue"]
    if "integerValue" in field:
        try:
            return int(field["integerValue"])
        except (ValueError, TypeError):
            return 0
    if "doubleValue" in field:
        try:
            return float(field["doubleValue"])
        except (ValueError, TypeError):
            return 0.0
    if "booleanValue" in field:
        return bool(field["booleanValue"])
    if "nullValue" in field:
        return None
    return None


def _to_fs_fields(data):
    return {"fields": {k: _to_fs_value(v) for k, v in data.items()}}


def _from_fs_doc(doc):
    fields = doc.get("fields", {})
    out = {k: _from_fs_value(v) for k, v in fields.items()}
    name = doc.get("name", "")
    if name and "_doc_id" not in out:
        out["_doc_id"] = name.rsplit("/", 1)[-1]
    return out


def upsert_doc(collection, doc_id, data):
    """Create or overwrite a Firestore document via REST API (non-fatal on error)."""
    try:
        safe_id = urllib.parse.quote(str(doc_id), safe="")
        url = f"{BASE_URL}/{collection}/{safe_id}"
        payload = json.dumps(_to_fs_fields(data)).encode("utf-8")
        req = urllib.request.Request(
            url,
            data=payload,
            method="PATCH",
            headers={"Content-Type": "application/json"}
        )
        with urllib.request.urlopen(req, timeout=TIMEOUT_SEC) as resp:
            return resp.status in (200, 201)
    except Exception as exc:
        print(f"[Firestore Sync] upsert {collection}/{doc_id} skipped: {exc}")
        return False


def delete_doc(collection, doc_id):
    """Delete a Firestore document via REST API (non-fatal on error)."""
    try:
        safe_id = urllib.parse.quote(str(doc_id), safe="")
        url = f"{BASE_URL}/{collection}/{safe_id}"
        req = urllib.request.Request(url, method="DELETE")
        with urllib.request.urlopen(req, timeout=TIMEOUT_SEC) as resp:
            return resp.status in (200, 204)
    except Exception as exc:
        print(f"[Firestore Sync] delete {collection}/{doc_id} skipped: {exc}")
        return False


def list_docs(collection):
    """Fetch all documents from a Firestore collection."""
    docs = []
    page_token = None
    try:
        while True:
            url = f"{BASE_URL}/{collection}?pageSize=500"
            if page_token:
                url += f"&pageToken={urllib.parse.quote(page_token, safe='')}"
            req = urllib.request.Request(url, method="GET")
            with urllib.request.urlopen(req, timeout=TIMEOUT_SEC) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            for d in data.get("documents", []):
                docs.append(_from_fs_doc(d))
            page_token = data.get("nextPageToken")
            if not page_token:
                break
    except Exception as exc:
        print(f"[Firestore Sync] list {collection} skipped: {exc}")
    return docs


def hydrate_sqlite_from_firestore(conn):
    """Restore vendors, customers, daily_collections, and payments into empty SQLite DB."""
    cursor = conn.cursor()

    # 1. Vendors
    if cursor.execute("SELECT COUNT(*) FROM vendors").fetchone()[0] == 0:
        vendors = list_docs("vendors")
        for v in vendors:
            if not v.get("username") or not v.get("password_hash"):
                continue
            cursor.execute(
                """
                INSERT OR IGNORE INTO vendors
                (id, username, full_name, email, phone, password_hash, dairy_name, tagline, address, default_milk_rate, is_verified, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    v.get("id"),
                    v.get("username", ""),
                    v.get("full_name", ""),
                    v.get("email", ""),
                    v.get("phone", ""),
                    v.get("password_hash", ""),
                    v.get("dairy_name", "MILK CENTER MANAGEMENT RECORD"),
                    v.get("tagline", "Good for your health"),
                    v.get("address", "Local Dairy Center"),
                    float(v.get("default_milk_rate", 60.0) or 60.0),
                    int(v.get("is_verified", 1) or 1),
                    v.get("created_at", "")
                )
            )
        conn.commit()

    # 2. Customers
    if cursor.execute("SELECT COUNT(*) FROM customers").fetchone()[0] == 0:
        customers = list_docs("customers")
        for c in customers:
            code = c.get("customer_code") or c.get("customer_id") or c.get("_doc_id")
            if not code or not c.get("name"):
                continue
            cursor.execute(
                """
                INSERT OR IGNORE INTO customers
                (id, vendor_id, customer_code, name, phone, email, address, registration_date, milk_price, status)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    c.get("id"),
                    int(c.get("vendor_id", 1) or 1),
                    str(code),
                    c.get("name", ""),
                    c.get("phone", ""),
                    c.get("email", ""),
                    c.get("address", "Local Milk Customer"),
                    c.get("registration_date", ""),
                    float(c.get("milk_price", 60.0) or 60.0),
                    c.get("status", "Active")
                )
            )
        conn.commit()

    # 3. Daily Milk Records
    if cursor.execute("SELECT COUNT(*) FROM daily_collections").fetchone()[0] == 0:
        records = list_docs("daily_milk_records")
        for r in records:
            cid = r.get("customer_id")
            if not cid or not r.get("collection_date"):
                continue
            cursor.execute(
                """
                INSERT OR IGNORE INTO daily_collections
                (id, vendor_id, customer_id, collection_date, amount, quantity, shift, notes, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    r.get("id"),
                    int(r.get("vendor_id", 1) or 1),
                    int(cid),
                    r.get("collection_date", ""),
                    float(r.get("amount", 0.0) or 0.0),
                    float(r.get("quantity", 0.0) or 0.0),
                    r.get("shift", "Morning"),
                    r.get("notes", ""),
                    r.get("created_at", ""),
                    r.get("updated_at", "")
                )
            )
        conn.commit()

    # 4. Payments
    if cursor.execute("SELECT COUNT(*) FROM payments").fetchone()[0] == 0:
        payments = list_docs("payments")
        for p in payments:
            cid = p.get("customer_id")
            if not cid or not p.get("payment_date"):
                continue
            cursor.execute(
                """
                INSERT OR IGNORE INTO payments
                (id, vendor_id, customer_id, payment_date, amount, payment_method, remarks, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    p.get("id"),
                    int(p.get("vendor_id", 1) or 1),
                    int(cid),
                    p.get("payment_date", ""),
                    float(p.get("amount", 0.0) or 0.0),
                    p.get("payment_method", "Cash"),
                    p.get("remarks", ""),
                    p.get("created_at", "")
                )
            )
        conn.commit()
