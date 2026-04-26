import sqlite3

def init():
    conn = sqlite3.connect('scheme_system.db')
    with open('scheme.sql') as f:
        conn.executescript(f.read())
    conn.close()
    print("Database Initialized.")

if __name__ == "__main__":
    init()