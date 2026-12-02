import sqlite3

conn = sqlite3.connect('milk_center.db')
cur = conn.cursor()
cur.execute("SELECT name FROM sqlite_master WHERE type='table';")
tables = cur.fetchall()
print('Tables in milk_center.db:')
for t in tables:
    cur.execute(f"SELECT count(*) FROM {t[0]}")
    print(f"  {t[0]}: {cur.fetchone()[0]}")
conn.close()

