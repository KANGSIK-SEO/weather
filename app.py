import os
import sqlite3
from datetime import date

from flask import Flask, redirect, render_template, request, url_for

app = Flask(__name__)
DB = os.environ.get(
    'DB_PATH', os.path.join(os.path.dirname(__file__), 'data.db')
)

MOODS = {
    1: ('☀️', '맑음'),
    2: ('⛅', '구름조금'),
    3: ('☁️', '흐림'),
    4: ('🌧️', '비'),
    5: ('⛈️', '번개'),
}


def get_db():
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            mood INTEGER NOT NULL,
            logged_date TEXT NOT NULL,
            logged_at TEXT DEFAULT (datetime('now','localtime'))
        )
    """)
    conn.commit()
    conn.close()


@app.route('/')
def index():
    return render_template('index.html', moods=MOODS)


@app.route('/log', methods=['POST'])
def log():
    name = request.form.get('name', '').strip()
    mood = request.form.get('mood', '').strip()
    if not name or not mood:
        return redirect(url_for('index'))
    conn = get_db()
    conn.execute(
        'INSERT INTO logs (name, mood, logged_date) VALUES (?,?,?)',
        (name, int(mood), date.today().isoformat()),
    )
    conn.commit()
    conn.close()
    return render_template('done.html', name=name, mood=MOODS[int(mood)])


init_db()

if __name__ == '__main__':
    app.run(debug=True, port=5000)
