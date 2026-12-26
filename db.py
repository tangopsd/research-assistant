import os
import sqlite3

DB_FILE = "research.db"

def connect():
    db = sqlite3.connect(DB_FILE)
    db.execute("PRAGMA foreign_keys = ON")
    return db

def init_db():
    if not os.path.exists(DB_FILE):
        db = connect()
        with open("schema.sql") as f:
            db.executescript(f.read())
        db.close()