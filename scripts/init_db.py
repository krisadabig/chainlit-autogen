import asyncio
from chainlit.data.sql_alchemy import SQLAlchemyDataLayer

async def init():
    print("Initializing SQLAlchemyDataLayer...")
    try:
        cl_data = SQLAlchemyDataLayer(conninfo="sqlite+aiosqlite:///chainlit.db?check_same_thread=False")
        # In newer Chainlit, just instantiating might be enough, or we might need to access a property to trigger connection
        print("Data Layer instantiated.")
        # Attempt to create tables if they don't exist is usually internal, let's see if we can trigger it
        # by checking if we gave a valid user
        print(f"Connection info: {cl_data.conninfo}")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    asyncio.run(init())
