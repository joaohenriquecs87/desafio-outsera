import sqlite3
from sqlite3 import Connection

sqlite_file_name = ":memory:"
sqlite_url = f"sqlite:///{sqlite_file_name}"

CREATE_TABLE_PRODUCERS = """
    CREATE TABLE IF NOT EXISTS producers (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name VARCHAR(100) NOT NULL,
        CONSTRAINT uc_producer_name UNIQUE (name)
    )
"""
CREATE_TABLE_NOMINATIONS = """
    CREATE TABLE IF NOT EXISTS nominations (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        year INTEGER,
        title VARCHAR(255) NOT NULL,
        studios VARCHAR(255) NOT NULL,
        is_winner BOOLEAN NOT NULL DEFAULT 0,
        CONSTRAINT uc_title_year UNIQUE (title, year)
    )
"""
CREATE_TABLE_NOMINATION_PRODUCERS = """
    CREATE TABLE IF NOT EXISTS nomination_producers (
        producer_id INTEGER NOT NULL,
        nomination_id INTEGER NOT NULL,
        CONSTRAINT fk_producer FOREIGN KEY(producer_id) REFERENCES producers(id),
        CONSTRAINT fk_nomination FOREIGN KEY(nomination_id) REFERENCES nominations(id)
    )   
"""

def get_connection():
    return sqlite3.connect(sqlite_file_name, check_same_thread=False)

def create_db_and_tables(conn: Connection):
    cursor = conn.cursor()

    cursor.execute(CREATE_TABLE_PRODUCERS)
    cursor.execute(CREATE_TABLE_NOMINATIONS)
    cursor.execute(CREATE_TABLE_NOMINATION_PRODUCERS)

    conn.commit()