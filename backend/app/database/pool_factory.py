
import os

from dotenv import load_dotenv
from psycopg_pool import ConnectionPool


class PoolFactory:

    @staticmethod
    def create_pool(min_size: int = 1, max_size: int = 5):
        
        load_dotenv()

        database_url = os.getenv("DATABASE_URL")

        if not database_url:
            raise RuntimeError("DATABASE_URL is not configured")

        # Create the pool without opening it yet.
        return ConnectionPool(
            conninfo=database_url,
            min_size=min_size,
            max_size=max_size,
            open=False
        )
