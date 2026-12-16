"""SQLite3 persistence for tasks and goals.

DataManager is the single source of truth. It calls the models.py
to call insert/update/delete repo calls for both tasks and goals. 
This also includes the calls to show completed tasks and goals

"""

import sqlite3
from pathlib import Path
from typing import List, Optional

DATA_DIR = Path(__file__).parent /"data"
DB_FILE = DATA_DIR / "productivity.db"
SQL_FILE = DATA_DIR / "schemas.sql"



class DBManager:

    def __init__(self):
        pass