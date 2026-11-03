import sqlite3

con = sqlite3.connect("C:/mtrx-studio/db/studio.db")
cur = con.cursor()

print("=== TABLES AND SCHEMAS ===")
for row in cur.execute("SELECT type, name, sql FROM sqlite_master WHERE sql IS NOT NULL ORDER BY type, name;").fetchall():
    print(f"\n--- {row[0].upper()}: {row[1]} ---")
    print(row[2])

print("\n=== FOREIGN KEYS IN COMPOSITE TABLES ===")
for tbl in ["scenes", "scene_character_layers", "plot_threads", "continuity_ledger", "character_relationships", "character_expressions"]:
    print(f"\nForeign keys for {tbl}:")
    for fk in cur.execute(f"PRAGMA foreign_key_list({tbl});").fetchall():
        print(f"  {fk}")

print("\n=== TRIGGERS ===")
for trg in cur.execute("SELECT name, sql FROM sqlite_master WHERE type='trigger';").fetchall():
    print(f"\nTrigger {trg[0]}:\n{trg[1]}")
