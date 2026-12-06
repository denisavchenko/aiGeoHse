import sqlite3
from pathlib import Path

db_Path = Path(__file__).parent.parent / "!database" / "aigeohse.sqlite"


def connect():
    connection = sqlite3.connect(db_Path)
    connection.row_factory = sqlite3.Row
    return connection
