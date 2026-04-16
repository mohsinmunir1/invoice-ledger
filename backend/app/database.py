from collections.abc import Generator

import duckdb

from .config import Settings


def get_connection(settings: Settings) -> Generator[duckdb.DuckDBPyConnection, None, None]:
    conn = duckdb.connect(str(settings.db_path), read_only=True)
    try:
        yield conn
    finally:
        conn.close()
