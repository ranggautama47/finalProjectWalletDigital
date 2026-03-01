# init_db.py

import os
import sqlite3


def init_db():
    os.makedirs("instance", exist_ok=True)

    conn = sqlite3.connect("instance/fino.db")

    with open("fino.sql", "r", encoding="utf-8") as f:
        conn.executescript(f.read())

    conn.commit()
    conn.close()

    print("Database created successfully!")


if __name__ == "__main__":
    init_db()