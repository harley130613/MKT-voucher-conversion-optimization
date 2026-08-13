"""
build_db.py
------------
Nap CSV trong data/ vao mot SQLite database (data/vouchers.db).

Chay: python scripts/build_db.py
"""

import sqlite3
import pandas as pd
import os

BASE = os.path.join(os.path.dirname(__file__), "..")
DATA_DIR = os.path.join(BASE, "data")
DB_PATH = os.path.join(DATA_DIR, "vouchers.db")

if os.path.exists(DB_PATH):
    os.remove(DB_PATH)

conn = sqlite3.connect(DB_PATH)

customers = pd.read_csv(os.path.join(DATA_DIR, "customers.csv"))
vouchers = pd.read_csv(os.path.join(DATA_DIR, "vouchers.csv"))

customers.to_sql("customers", conn, index=False, if_exists="replace")
vouchers.to_sql("vouchers", conn, index=False, if_exists="replace")

cur = conn.cursor()
cur.execute("CREATE INDEX idx_vouchers_customer ON vouchers(customer_id)")
cur.execute("CREATE INDEX idx_vouchers_segment ON vouchers(segment_at_issue)")
cur.execute("CREATE INDEX idx_vouchers_province ON vouchers(province)")
conn.commit()

print(f"Da tao {DB_PATH}")
for t in ["customers", "vouchers"]:
    n = cur.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
    print(f"  table {t:10s}: {n:,} rows")

conn.close()
