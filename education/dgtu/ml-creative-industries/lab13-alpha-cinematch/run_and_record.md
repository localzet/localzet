# Запуск

```bash
python record_demo.py
python alpha.py --port 8765
```

Скрипт записи создаёт чистую временную SQLite, запускает два локальных HTTP-сервера последовательно на свободных портах, проверяет ответы и сохраняет results/walkthrough.json, .txt и .cast. CAST — воспроизводимая визуализация фактического протокола с интервалом 2 секунды, не запись экрана в реальном времени.

Ручной запрос:

```bash
curl -H 'Content-Type: application/json' -d '{"user_id":1,"genre":"комедия"}' http://127.0.0.1:8765/recommend
```

Резерв: `python alpha.py --port 8766 --simulate-failure`. Для MovieLens передать --source и --rights по инструкции ЛР 11.
