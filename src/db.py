
from contextlib import contextmanager

import psycopg
from psycopg.rows import dict_row


# Database configuration
DB_NAME = "system_db"
USER = "app_user"
PASSWORD = "password"

DB_CONFIG = {
    "dbname": DB_NAME,
    "user": USER,
    "password": PASSWORD,
    "host": "localhost",
    "port": 5432,
}


# Manages the database connection and ensures it is closed after use
@contextmanager
def get_connection():
    connection = psycopg.connect(
        **DB_CONFIG,
        row_factory=dict_row,
    )

    try:
        yield connection
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()

