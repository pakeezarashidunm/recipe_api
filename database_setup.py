import sqlite3

conn = sqlite3.connect("recipes.db")
cursor = conn.cursor()

# IF NOT EXISTS means we can run this multiple times without breaking anything
cursor.execute("""
    CREATE TABLE IF NOT EXISTS recipes (
        id          INTEGER PRIMARY KEY AUTOINCREMENT,
        cuisine     TEXT,
        title       TEXT,
        rating      REAL,
        prep_time   INTEGER,
        cook_time   INTEGER,
        total_time  INTEGER,
        description TEXT,
        nutrients   TEXT,  -- storing this as a JSON string since sqlite doesn't support dicts
        serves      TEXT,
        calories    REAL   -- extracted separately from nutrients for easier filtering
    )
""")

conn.commit()
print("Table created!")
conn.close()