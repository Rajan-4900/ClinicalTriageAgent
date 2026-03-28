import sqlite3

try:
    conn = sqlite3.connect("triage.db", timeout=10)
    conn.execute("ALTER TABLE triage_records ADD COLUMN name VARCHAR DEFAULT 'Unknown'")
    conn.commit()
    print("Successfully added 'name' column to SQLite triage_records table without deleting data!")
except sqlite3.OperationalError as e:
    if "duplicate column name" in str(e).lower():
        print("Column 'name' already exists!")
    else:
        print(f"Error: {e}")
finally:
    conn.close()
