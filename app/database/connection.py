import sqlite3
import os
from app.config.settings import DATABASE_URL

DATABASE_PATH = DATABASE_URL or "/data/app.db"

def get_connection():
    # Ensure directory exists for the database file
    db_dir = os.path.dirname(DATABASE_PATH)
    if db_dir and not os.path.exists(db_dir):
        os.makedirs(db_dir, exist_ok=True)
        
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    return conn