import sqlite3

DB_NAME = 'internships.db'

def create_table():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS internships (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            company TEXT,
            position TEXT,
            link TEXT
        )
    ''')
    conn.commit()
    conn.close()

def insert_internships(data):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.executemany('''
        INSERT INTO internships (company, position, link)
        VALUES (?, ?, ?)
    ''', data)
    conn.commit()
    conn.close()

def get_all_internships():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute('SELECT * FROM internships')
    rows = c.fetchall()
    conn.close()
    return rows
