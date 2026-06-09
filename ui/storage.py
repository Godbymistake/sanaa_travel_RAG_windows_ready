import sqlite3
import os
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(__file__), 'history.db')


def init_db():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute('''
        CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            session_id TEXT,
            role TEXT,
            content TEXT,
            created_at TEXT
        )
    ''')
    conn.commit()
    conn.close()


def save_message(session_id, role, content):
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute('INSERT INTO messages (session_id, role, content, created_at) VALUES (?,?,?,?)',
                (session_id, role, content, datetime.utcnow().isoformat()))
    conn.commit()
    conn.close()


def get_messages(session_id, limit=200):
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute('SELECT role, content, created_at FROM messages WHERE session_id=? ORDER BY id DESC LIMIT ?', (session_id, limit))
    rows = cur.fetchall()
    conn.close()
    return [{'role': r[0], 'content': r[1], 'created_at': r[2]} for r in reversed(rows)]


def clear_history(session_id):
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute('DELETE FROM messages WHERE session_id=?', (session_id,))
    conn.commit()
    conn.close()
