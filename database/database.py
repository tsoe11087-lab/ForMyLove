
# For My Love ❤️
# Lesson 02 - Database System

import sqlite3
from pathlib import Path
from datetime import datetime

# Database file location
DB_PATH = Path(__file__).resolve().parent.parent / "ForMyLove.db"


def connect_db():
    return sqlite3.connect(DB_PATH)


def create_tables():
    with connect_db() as db:

        # Memories Table
        db.execute("""
            CREATE TABLE IF NOT EXISTS memories (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                memory_date TEXT NOT NULL,
                description TEXT,
                created_at TEXT NOT NULL
            )
        """)

        # Special Days Table
        db.execute("""
            CREATE TABLE IF NOT EXISTS special_days (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                event_date TEXT NOT NULL,
                event_type TEXT NOT NULL
            )
        """)

    print("Database created successfully! ❤️")


def add_memory(title, date, description):
    with connect_db() as db:
        db.execute("""
            INSERT INTO memories
            (title, memory_date, description, created_at)
            VALUES (?, ?, ?, ?)
        """, (
            title,
            date,
            description,
            datetime.now().isoformat()
        ))

    print("Memory saved successfully! ❤️")


def show_memories():
    with connect_db() as db:
        rows = db.execute("""
            SELECT id, title, memory_date, description
            FROM memories
            ORDER BY memory_date DESC
        """).fetchall()

    for row in rows:
        print(row)


def search_memories(keyword):
    with connect_db() as db:
        rows = db.execute("""
            SELECT id, title, memory_date, description
            FROM memories
            WHERE title LIKE ? OR description LIKE ?
        """, (f"%{keyword}%", f"%{keyword}%")).fetchall()

    return rows


def add_special_day(title, date, event_type):
    with connect_db() as db:
        db.execute("""
            INSERT INTO special_days
            (title, event_date, event_type)
            VALUES (?, ?, ?)
        """, (title, date, event_type))

    print("Special day saved! ❤️")


if __name__ == "__main__":
    create_tables()

def add_memory_with_photo(title, date, description, image_path):
    with connect_db() as db:
        db.execute("""
            INSERT INTO memories
            (title, memory_date, description, created_at, image_path)
            VALUES (?, ?, ?, ?, ?)
        """, (
            title,
            date,
            description,
            datetime.now().isoformat(),
            image_path
        ))

    print("Memory with photo saved! ❤️")
def get_all_memories():
    with connect_db() as db:
        rows = db.execute("""
            SELECT id, title, memory_date,
                   description, image_path
            FROM memories
            ORDER BY memory_date DESC
        """).fetchall()

    return rows
def get_all_special_days():
    with connect_db() as db:
        rows = db.execute("""
            SELECT id, title, event_date, event_type
            FROM special_days
            ORDER BY event_date ASC
        """).fetchall()

    return rows


# Update Special Day
def update_special_day(day_id, title, event_date, event_type):
    with connect_db() as db:
        db.execute("""
            UPDATE special_days
            SET title = ?, event_date = ?, event_type = ?
            WHERE id = ?
        """, (title, event_date, event_type, day_id))


# Delete Special Day
def delete_special_day(day_id):
    with connect_db() as db:
        db.execute("""
            DELETE FROM special_days
            WHERE id = ?
        """, (day_id,))
