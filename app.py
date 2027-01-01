"""이름과 오늘의 기분 날씨를 받아 SQLite에 기록하는 Flask 앱."""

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
    """컬럼 이름으로 값을 꺼낼 수 있는 DB 연결을 연다."""
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """기록을 담을 logs 테이블이 없으면 만든다."""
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
    """기분 날씨를 고르는 첫 화면을 보여 준다."""
    return render_template('index.html', moods=MOODS)


@app.route('/log', methods=['POST'])
def log():
    """폼으로 받은 이름과 기분을 저장하고 완료 화면을 보여 준다.

    이름이나 기분이 비어 있으면 저장하지 않고 첫 화면으로 돌려보낸다.
    """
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
