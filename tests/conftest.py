import sqlite3

import pytest

from sct.data.db import init_database


@pytest.fixture
def db():
    connection = sqlite3.connect(":memory:")
    try:
        connection.row_factory = sqlite3.Row
        init_database(connection)
        yield connection
    finally:
        connection.close()
