# Фактический протокол Alpha

Дата: 2026-12-25. Python 3.13.5. Локальный HTTP-сервис на 127.0.0.1, синтетический набор synthetic-alpha-v1 (5 фильмов, 6 train-оценок). Это smoke/integration test, не оценка качества MovieLens и не пользовательское исследование.

## Результат

| Проверка | HTTP | Фактический результат |
|---|---:|---|
| GET /health normal | 200 | ready |
| POST /recommend user=1, genre=комедия | 200 | ok; movie IDs 2, 3 |
| POST /feedback select movie=2 | 200 | recorded; event 1 |
| POST /recommend genre="" | 400 | invalid_genre |
| POST /recommend genre=unknown | 200 | no_matches |
| POST /feedback escalate movie=3 | 200 | pending_review; event 2 |
| GET /health fallback | 200 | ready, mode=fallback |
| POST /recommend user=1, genre=комедия (fallback) | 200 | fallback; IDs 2, 5 |
| POST /feedback select movie=2 (fallback) | 200 | recorded; event 3 |

SQLite journal: 3 события. Эскалированный фильм 3 отсутствует в fallback-выдаче. Фильм 5 (Drama) появляется, поскольку fallback намеренно снимает жанровое ограничение; это поведение явно маркируется статусом fallback и причиной genre_component_disabled. Права, история и карантин сохраняются.

## Команды и результаты тестов

- `python -m unittest discover -s lab11-module-cinematch -v`: 2/2 PASS.
- `python -m unittest discover -s lab12-knowledge-cinematch -v`: 3/3 PASS.
- `python -m unittest discover -s lab07-cinematch/tests -v`: 5/5 PASS.
- `python -m py_compile ...`: PASS для baseline, module, workflow, alpha, record_demo.
- `python lab13-alpha-cinematch/record_demo.py`: PASS; 9 HTTP-запросов, 3 записи SQLite.

Тесты ЛР 11/12 запускались на точных исходниках этих модулей из GitHub main, собранных в изолированном локальном checkout; для baseline использован совместимый API-адаптер между локальным пакетом ЛР 7 и интерфейсом модуля. Поэтому эти результаты подтверждают модульную логику и synthetic Alpha, но не полный запуск с реальным MovieLens ZIP/rights.json.

Пользовательские сессии ЛР 15 не проводились. Этот протокол не является пользовательским исследованием.
