import os

from psycopg2 import pool

_pool = None


def init_pool():
    """Create the shared connection pool once per process."""
    global _pool
    if _pool is None:
        _pool = pool.ThreadedConnectionPool(
            minconn=1,
            maxconn=int(os.environ.get("DB_POOL_SIZE", "5")),
            dsn=os.environ["DATABASE_URL"],
        )
    return _pool


def get_connection():
    return init_pool().getconn()


def release_connection(conn):
    if conn is not None:
        init_pool().putconn(conn)
