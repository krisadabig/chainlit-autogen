import sqlite3
import os

DB_PATH = "chainlit.db"

def migrate_db():
    if not os.path.exists(DB_PATH):
        print(f"Database {DB_PATH} not found.")
        return

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    print("Checking for missing columns...")
    
    # Check if steps table has defaultOpen
    cursor.execute("PRAGMA table_info(steps)")
    columns = [info[1] for info in cursor.fetchall()]
    
    if "defaultOpen" not in columns:
        print("Adding 'defaultOpen' column to 'steps' table...")
        try:
            cursor.execute("ALTER TABLE steps ADD COLUMN defaultOpen BOOLEAN")
            print("'defaultOpen' column added.")
        except Exception as e:
            print(f"Error adding column: {e}")
    else:
        print("'defaultOpen' column already exists.")

    conn.commit()
    conn.close()
    print("Migration completed.")

if __name__ == "__main__":
    migrate_db()
