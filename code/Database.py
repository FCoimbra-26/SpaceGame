import sqlite3
import os

class Database:
    def __init__(self, dbfile="space_defender.db"):
        self.dbfile = dbfile
        self._init_db()

    def _init_db(self):
        create_table = """
        CREATE TABLE IF NOT EXISTS scores (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            score INTEGER
        );
        """
        with sqlite3.connect(self.dbfile) as conn:
            conn.execute(create_table)

    def save_score(self, name, score):
        with sqlite3.connect(self.dbfile) as conn:
            conn.execute("INSERT INTO scores (name, score) VALUES (?, ?)", (name, score))

    def get_highscores(self, limit=5):
        with sqlite3.connect(self.dbfile) as conn:
            cur = conn.execute("SELECT name, score FROM scores ORDER BY score DESC LIMIT ?", (limit,))
            return cur.fetchall()