"""Domain models for the productivity manager.

Simple dataclasses so they serialize easily to JSON.
"""

from __future__ import annotations

import sqlite3
import uuid


def dict_factory(cursor,row):
    d = {}
    for idx, col in enumerate(cursor.description):
        d[col[0]] = row[idx]
    return d

class DatabaseManager:

    def __init__(self, db_filename,sql_file):
        self.db = db_filename
        self.sqlFile = sql_file
        self.conn = self.get_connection()

    def get_connection(self):
        try:
            conn = sqlite3.connect(self.db)
            conn.row_factory = dict_factory
            conn.execute("PRAGMA foreign_keys = ON")

            with open(self.sqlFile,'r', encoding="utf-8") as f:
                sql_script = f.read()

            conn.executescript(sql_script)
            return conn
        
        except (sqlite3.Error, OSError):
              if 'conn' in locals():
                  conn.close()
              raise

    def close_db(self):
        if self.conn:
            self.conn.close()

