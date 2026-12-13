# 🌤️ Mind Weather

A Korea-Japan O2O welfare-linkage platform for monitoring the emotional well-being of elderly people living alone.

## Screen Composition

- `/` — Elderly user screen: select a name, then record today's mood with a weather icon
- `/admin` — Admin dashboard: overall status, check 🔴 risk signals

## Risk Signal Criteria

- Rain/lightning (😞) recorded 3 days in a row
- No access for 2 or more days

## Running Locally

```bash
pip install -r requirements.txt
python app.py
```

## Deployment (Railway / Render)

Includes a `Procfile` — can be deployed directly with `gunicorn app:app`.
The DB path can be set via the `DB_PATH` environment variable (default: local `data.db`).
