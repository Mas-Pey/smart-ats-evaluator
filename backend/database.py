import os
import asyncpg

from contextlib import asynccontextmanager
from dotenv import load_dotenv

load_dotenv()
DB_URL = os.environ.get("DB_URL")

if not DB_URL: 
    raise ValueError("Database URL Not Found")

@asynccontextmanager
async def get_db_conn():
    conn = None
    try:
        conn = await asyncpg.connect(DB_URL, ssl="require")
        yield conn
    except Exception as e:
        print(f"Error in database connection: {e}")
        raise e
    finally:
        if conn:
            await conn.close()