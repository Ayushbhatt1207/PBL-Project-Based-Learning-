# database.py
# Sets up campus.db and gives simple read/write functions for the rest
# of the project. Nothing fancy, just sqlite3 from the standard library.

import sqlite3
import os

DB_FILE = os.path.join(os.path.dirname(__file__), "campus.db")


def connect():
    return sqlite3.connect(DB_FILE)


def create_tables():
    conn = connect()
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS locations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE NOT NULL,
            x_coordinate INTEGER NOT NULL,
            y_coordinate INTEGER NOT NULL
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS paths (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            source TEXT NOT NULL,
            destination TEXT NOT NULL,
            distance INTEGER NOT NULL,
            FOREIGN KEY (source) REFERENCES locations(name),
            FOREIGN KEY (destination) REFERENCES locations(name)
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS route_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            source TEXT NOT NULL,
            destination TEXT NOT NULL,
            distance INTEGER NOT NULL,
            route TEXT NOT NULL,
            timestamp TEXT NOT NULL
        )
    """)

    conn.commit()
    conn.close()


def add_default_data():
    # only fills the tables the first time, won't touch existing rows
    conn = connect()
    cur = conn.cursor()

    cur.execute("SELECT COUNT(*) FROM locations")
    if cur.fetchone()[0] == 0:
        locs = [
            ("Main Gate", 100, 350),
            ("Admin Block", 100, 150),
            ("Parking", 100, 250),
            ("Library", 250, 150),
            ("Canteen", 250, 300),
            ("Computer Lab", 400, 150),
            ("Auditorium", 400, 300),
            ("Sports Ground", 550, 250),
        ]
        cur.executemany(
            "INSERT INTO locations (name, x_coordinate, y_coordinate) VALUES (?, ?, ?)",
            locs
        )

    cur.execute("SELECT COUNT(*) FROM paths")
    if cur.fetchone()[0] == 0:
        # these distances are just rough numbers based on the canvas layout,
        # not measured from the real campus
        paths = [
            ("Main Gate", "Admin Block", 100),
            ("Main Gate", "Canteen", 200),
            ("Main Gate", "Parking", 80),
            ("Admin Block", "Library", 120),
            ("Canteen", "Library", 150),
            ("Canteen", "Auditorium", 180),
            ("Canteen", "Parking", 130),
            ("Library", "Computer Lab", 100),
            ("Auditorium", "Computer Lab", 160),
            ("Auditorium", "Sports Ground", 140),
            ("Computer Lab", "Sports Ground", 200),
        ]
        cur.executemany(
            "INSERT INTO paths (source, destination, distance) VALUES (?, ?, ?)",
            paths
        )

    conn.commit()
    conn.close()


def get_locations():
    conn = connect()
    cur = conn.cursor()
    cur.execute("SELECT name, x_coordinate, y_coordinate FROM locations")
    rows = cur.fetchall()
    conn.close()
    return rows


def get_paths():
    conn = connect()
    cur = conn.cursor()
    cur.execute("SELECT source, destination, distance FROM paths")
    rows = cur.fetchall()
    conn.close()
    return rows


def add_history(src, dest, dist, route, time):
    conn = connect()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO route_history (source, destination, distance, route, timestamp) "
        "VALUES (?, ?, ?, ?, ?)",
        (src, dest, dist, route, time)
    )
    conn.commit()
    conn.close()


def get_history(limit=10):
    conn = connect()
    cur = conn.cursor()
    cur.execute(
        "SELECT source, destination, distance, route, timestamp "
        "FROM route_history ORDER BY id DESC LIMIT ?",
        (limit,)
    )
    rows = cur.fetchall()
    conn.close()
    return rows


def setup_db():
    # main.py just calls this once at startup, doesn't need to know
    # whether tables already existed or not
    try:
        create_tables()
        add_default_data()
    except sqlite3.Error as e:
        print("Database setup failed:", e)
        raise
