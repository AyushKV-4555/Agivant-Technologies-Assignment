import sqlite3
import os

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DB_PATH = os.path.join(BASE_DIR, "iasw.db")

conn = sqlite3.connect(DB_PATH, check_same_thread=False)
cursor = conn.cursor()  # Used to run SQL queries (like INSERT, SELECT)

# ---------- CREATE TABLE ----------
cursor.execute("""
CREATE TABLE IF NOT EXISTS requests (
    request_id TEXT PRIMARY KEY,
    customer_id TEXT,
    old_name TEXT,
    new_name TEXT,
    extracted_old_name TEXT,
    extracted_new_name TEXT,
    filenet_ref_id TEXT,
    created_at TEXT
)
""")

conn.commit()  # Saves changes permanently


# ---------- SAVE ----------
def save_main(record, state):

    cursor.execute("""
    INSERT INTO requests VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        record["request_id"],
        record["customer_id"],
        record["old_name"],
        record["new_name"],
        state.get("extracted_old_name"),
        state.get("extracted_new_name"),
        f"DOC_{record['request_id'][:6]}",
        record["created_at"]
    ))

    conn.commit()


# ---------- FETCH ----------
def get_all():
    cursor.execute("SELECT * FROM requests")
    return cursor.fetchall()