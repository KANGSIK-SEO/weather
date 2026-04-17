# 🌤️ 마음날씨 (Mind Weather)

한·일 독거노인 정서 모니터링 O2O 복지 연계 플랫폼

## 화면 구성

- `/` — 노인 화면: 이름 선택 후 날씨 아이콘으로 오늘 기분 기록
- `/admin` — 관리자 대시보드: 전체 현황, 🔴 위험 신호 확인

## 위험 신호 기준

- 비/번개(😞) 3일 연속 기록
- 2일 이상 미접속

## 로컬 실행

```bash
pip install -r requirements.txt
python app.py
```

## 배포 (Railway / Render)

`Procfile` 포함 — `gunicorn app:app` 으로 바로 배포 가능.  
DB 경로는 환경변수 `DB_PATH` 로 지정 가능 (기본: 로컬 `data.db`).
