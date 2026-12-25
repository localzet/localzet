# Запуск и запись Alpha

```bash
python record_demo.py
python alpha.py --port 8765
```

Скрипт записи создаёт чистую временную SQLite, запускает два локальных HTTP-сервера последовательно на свободных портах, проверяет ответы и сохраняет results/walkthrough.json, .txt и .cast только после успешных assertions. CAST — воспроизводимая визуализация фактического протокола с интервалом 2 секунды, не запись экрана в реальном времени.

Ручной запрос:

```bash
curl -H 'Content-Type: application/json' -d '{"user_id":1,"genre":"комедия"}' http://127.0.0.1:8765/recommend
```

Резерв: `python alpha.py --port 8766 --simulate-failure`. При переданном genre резервный режим возвращает HTTP 503, не снимая пользовательское ограничение. Для MovieLens передать --source и --rights по инструкции ЛР 11.

## Фактическая проверка

25.12.2026 `record_demo.py` выполнен в изолированном локальном зеркале исходников, сверенном по Git blob SHA для Alpha, Workflow и Ranker. Пройдены 10 HTTP assertions в normal/fallback режимах и проверены 3 события SQLite. Синтетический каталог: 5 фильмов, 6 оценок. Это не проверка реального MovieLens data-load path. Подробности и ограничения — в [verification.md](results/verification.md).
