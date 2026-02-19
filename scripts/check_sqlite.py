import sqlite3
import os
import json

DB_PATH = "chainlit.db"

def check_sqlite():
    if not os.path.exists(DB_PATH):
        print(f"Database {DB_PATH} not found.")
        return

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    print("\n--- Users ---")
    cursor.execute("SELECT id, identifier, createdAt FROM users")
    users = cursor.fetchall()
    for u in users:
        print(u)

    print("\n--- Threads ---")
    cursor.execute("SELECT id, name, userId, userIdentifier, createdAt FROM threads")
    threads = cursor.fetchall()
    for t in threads:
        print(t)

    if threads:
        print("\n--- Steps (First 5) ---")
        cursor.execute("SELECT id, name, type, threadId, input, output FROM steps LIMIT 5")
        steps = cursor.fetchall()
        for s in steps:
            print(s)
            
        print(f"\nTotal Steps: {cursor.execute('SELECT COUNT(*) FROM steps').fetchone()[0]}")

        print("\n--- Elements ---")
        cursor.execute("SELECT id, threadId, type, url, objectKey, name FROM elements")
        elements = cursor.fetchall()
        for e in elements:
            print(e)
    else:
        print("\nNo threads found.")

    conn.close()

if __name__ == "__main__":
    check_sqlite()
