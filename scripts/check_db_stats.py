import sqlite3
import os

db_path = "chainlit.db"

if not os.path.exists(db_path):
    print(f"Database {db_path} does not exist.")
else:
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    tables = ["users", "threads", "steps", "elements", "feedbacks"]
    print(f"--- Database Stats ({db_path}) ---")
    for table in tables:
        try:
            cursor.execute(f"SELECT COUNT(*) FROM {table}")
            count = cursor.fetchone()[0]
            print(f"{table}: {count}")
        except sqlite3.OperationalError as e:
            print(f"{table}: ERROR ({e})")
            
    conn.close()
