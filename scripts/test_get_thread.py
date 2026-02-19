import asyncio
import sys
import os

# Ensure project root is in path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from chainlit.data.sql_alchemy import SQLAlchemyDataLayer

# Mock storage client
class MockStorage:
    async def upload_file(self, *args, **kwargs): return {"object_key": "mock", "url": "mock"}
    async def delete_file(self, *args, **kwargs): return True
    async def get_read_url(self, *args, **kwargs): return "mock_url"

async def test_get_thread():
    conninfo = "sqlite+aiosqlite:///chainlit.db?check_same_thread=False"
    storage = MockStorage()
    db = SQLAlchemyDataLayer(conninfo=conninfo, storage_provider=storage, show_logger=True)
    
    # Use the thread ID found in check_sqlite.py output
    thread_id = "71ded8de-4c93-407d-be0e-c5038d7934f7"
    
    print(f"Fetching thread {thread_id}...")
    try:
        thread = await db.get_thread(thread_id)
        if thread:
            print(f"Thread found: {thread['id']}")
            print(f"Steps count: {len(thread['steps'])}")
            for step in thread['steps']:
                print(f"Step: {step['id']} - {step['type']} - {step.get('name')}")
        else:
            print("Thread not found.")
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        await db.engine.dispose()

if __name__ == "__main__":
    asyncio.run(test_get_thread())
