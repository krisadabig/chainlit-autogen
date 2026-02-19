import sqlite3
import os

DB_PATH = "chainlit.db"

def migrate_db_loose_constraints():
    if not os.path.exists(DB_PATH):
        print(f"Database {DB_PATH} not found.")
        return

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    print("Checking 'threads' table 'createdAt' column...")

    # SQLite doesn't support ALTER COLUMN directly. 
    # We have to recreate the table without the NOT NULL constraint on createdAt.
    # 1. Rename existing table
    # 2. Create new table with nullable createdAt
    # 3. Copy data
    # 4. Drop old table

    print("Migrating 'threads' table to allow NULL in 'createdAt'...")
    try:
        # 1. Rename
        cursor.execute("ALTER TABLE threads RENAME TO threads_old")

        # 2. Create new table (same structure but createdAt is nullable)
        # Original schema:
        # CREATE TABLE IF NOT EXISTS threads (
        #     "id" TEXT PRIMARY KEY,
        #     "createdAt" TEXT NOT NULL,  <-- Changing this
        #     "name" TEXT,
        #     "userId" TEXT,
        #     "userIdentifier" TEXT,
        #     "tags" TEXT,
        #     "metadata" TEXT
        # );
        
        cursor.execute("""
        CREATE TABLE threads (
            "id" TEXT PRIMARY KEY,
            "createdAt" TEXT,
            "name" TEXT,
            "userId" TEXT,
            "userIdentifier" TEXT,
            "tags" TEXT,
            "metadata" TEXT
        );
        """)

        # 3. Copy data
        cursor.execute("INSERT INTO threads SELECT * FROM threads_old")

        # 4. Drop old table
        cursor.execute("DROP TABLE threads_old")
        
        print("Migration completed: 'threads.createdAt' is now nullable.")

    except Exception as e:
        print(f"Error during migration: {e}")
        # Rollback attempt (basic)
        try:
            conn.rollback()
            print("Rolled back changes (if any).")
        except:
            pass
    finally:
        conn.commit()
        conn.close()

if __name__ == "__main__":
    migrate_db_loose_constraints()
