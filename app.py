from flask import Flask, render_template, request, redirect, url_for
import sqlite3
from datetime import datetime, date
import os

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'maumnal-ssi-2024')

DB_PATH = os.environ.get('DB_PATH', os.path.join(os.path.dirname(__file__), 'data.db'))

MOODS = {
    1: ('☀️', '맑음',    '#FFD600'),
    2: ('⛅', '구름조금', '#87CEEB'),
    3: ('☁️', '흐림',    '#90A4AE'),
    4: ('🌧️', '비',      '#5C8FBF'),
    5: ('⛈️', '번개',    '#455A64'),
}


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db()
    conn.executescript('''
        CREATE TABLE IF NOT EXISTS users (
            id         INTEGER PRIMARY KEY AUTOINCREMENT,
            name       TEXT NOT NULL UNIQUE,
            created_at TEXT DEFAULT (datetime('now','localtime'))
        );
        CREATE TABLE IF NOT EXISTS mood_logs (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id     INTEGER NOT NULL,
            mood        INTEGER NOT NULL CHECK(mood BETWEEN 1 AND 5),
            logged_date TEXT NOT NULL,
            logged_at   TEXT DEFAULT (datetime('now','localtime')),
            FOREIGN KEY (user_id) REFERENCES users(id),
            UNIQUE(user_id, logged_date)
        );
    ''')
    conn.commit()
    conn.close()


def is_red_flag(user_id):
    conn = get_db()
    logs = conn.execute(
        'SELECT mood, logged_date FROM mood_logs WHERE user_id=? ORDER BY logged_date DESC LIMIT 7',
        (user_id,)
    ).fetchall()
    conn.close()

    if not logs:
        return True

    last_date = datetime.strptime(logs[0]['logged_date'], '%Y-%m-%d').date()
    if (date.today() - last_date).days >= 2:
        return True

    consecutive = 0
    for log in logs:
        if log['mood'] >= 4:
            consecutive += 1
        else:
            break
    return consecutive >= 3


@app.route('/')
def index():
    conn = get_db()
    users = conn.execute('SELECT * FROM users ORDER BY name').fetchall()
    conn.close()
    return render_template('index.html', users=users, moods=MOODS, today=date.today().isoformat())


@app.route('/register', methods=['POST'])
def register():
    name = request.form.get('name', '').strip()
    if name:
        conn = get_db()
        try:
            conn.execute('INSERT INTO users (name) VALUES (?)', (name,))
            conn.commit()
        except sqlite3.IntegrityError:
            pass
        conn.close()
    return redirect(url_for('index'))


@app.route('/log', methods=['POST'])
def log_mood():
    user_id = request.form.get('user_id')
    mood = request.form.get('mood')
    if not user_id or not mood:
        return redirect(url_for('index'))

    conn = get_db()
    conn.execute(
        'INSERT OR REPLACE INTO mood_logs (user_id, mood, logged_date) VALUES (?,?,?)',
        (user_id, int(mood), date.today().isoformat())
    )
    conn.commit()
    conn.close()
    return redirect(url_for('done', user_id=user_id, mood=mood))


@app.route('/done')
def done():
    user_id = request.args.get('user_id')
    mood = int(request.args.get('mood', 1))
    conn = get_db()
    user = conn.execute('SELECT * FROM users WHERE id=?', (user_id,)).fetchone()
    conn.close()
    return render_template('done.html', user=user, mood=MOODS[mood])


@app.route('/admin')
def admin():
    conn = get_db()
    users = conn.execute('SELECT * FROM users ORDER BY name').fetchall()

    rows = []
    for u in users:
        logs = conn.execute(
            'SELECT mood, logged_date FROM mood_logs WHERE user_id=? ORDER BY logged_date DESC LIMIT 14',
            (u['id'],)
        ).fetchall()

        last_log = logs[0] if logs else None
        days_since = None
        if last_log:
            last_date = datetime.strptime(last_log['logged_date'], '%Y-%m-%d').date()
            days_since = (date.today() - last_date).days

        rows.append({
            'id': u['id'],
            'name': u['name'],
            'logs': list(logs),
            'red_flag': is_red_flag(u['id']),
            'days_since': days_since,
        })

    conn.close()
    rows.sort(key=lambda x: (not x['red_flag'], x['name']))
    return render_template('admin.html', users=rows, moods=MOODS, today=date.today().isoformat())


init_db()

if __name__ == '__main__':
    app.run(debug=True, port=5000)
