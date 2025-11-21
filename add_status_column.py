import sqlite3

conn = sqlite3.connect("lostfound.db")
cur = conn.cursor()

try:
    cur.execute("ALTER TABLE items ADD COLUMN status TEXT DEFAULT 'pending'")
    print("Status column added!")
except:
    print("Status column already exists.")

conn.commit()
conn.close()
