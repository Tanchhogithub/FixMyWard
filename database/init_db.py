import sqlite3

conn = sqlite3.connect("database/fixmyward.db")

cursor = conn.cursor()

# ---------- Users Table ----------
cursor.execute("""
CREATE TABLE IF NOT EXISTS users (

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    full_name TEXT NOT NULL,

    email TEXT UNIQUE NOT NULL,

    password TEXT NOT NULL,

    role TEXT DEFAULT 'citizen'

)
""")

# ---------- Issues Table ----------
cursor.execute("""
CREATE TABLE IF NOT EXISTS issues (

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    user_id INTEGER NOT NULL,

    category TEXT NOT NULL,

    title TEXT NOT NULL,

    description TEXT NOT NULL,

    image TEXT,

    latitude REAL,

    longitude REAL,

    status TEXT DEFAULT 'Pending',

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY(user_id) REFERENCES users(id)

)
""")

conn.commit()

conn.close()

print("Database created successfully!")