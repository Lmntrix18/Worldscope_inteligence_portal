
import os

import psycopg
from dotenv import load_dotenv


# Load environment variables from the project root's .env file.
load_dotenv()

# Read the database connection string.
DATABASE_URL = os.getenv("DATABASE_URL")


def get_connection():
    """Create and return a PostgreSQL database connection."""

    if not DATABASE_URL:
        raise RuntimeError("DATABASE_URL is not configured")

    return psycopg.connect(DATABASE_URL)
