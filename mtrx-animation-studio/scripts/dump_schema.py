import sqlite3

conn = sqlite3.connect("mtrx-animation-studio/backend/studio.db")
cursor = conn.cursor()
cursor.execute("SELECT sql FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' AND name NOT LIKE 'alembic_%' ORDER BY name;")
tables = cursor.fetchall()
for t in tables:
    if t[0]:
        print(t[0])
        print(";\n")
