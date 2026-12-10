import os

import psycopg
from psycopg.rows import dict_row


def get_connection():
    """Open a database connection using environment variables."""
    return psycopg.connect(
        host=os.getenv("DB_HOST", "localhost"),
        port=os.getenv("DB_PORT", "5432"),
        dbname=os.getenv("DB_NAME", "postgres"),
        user=os.getenv("DB_USER", "postgres"),
        password=os.environ["DB_PASSWORD"],  # required, never hard-coded
        row_factory=dict_row,                # rows come back as dicts
        connect_timeout=3,                   # fail fast if the DB is down
    )


def get_db():
    """FastAPI dependency: one connection per request, always closed."""
    conn = get_connection()
    try:
        yield conn
    finally:
        conn.close()