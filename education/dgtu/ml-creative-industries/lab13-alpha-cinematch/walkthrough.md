# Сценарий

1. GET /health: ready.
2. POST /recommend: user_id=1, genre=комедия. Ожидается ok, фильмы 2 и 3, источник и допуск.
3. POST /feedback: movie_id=2, action=select, actor=viewer_demo. Ожидается recorded.
4. Пустой жанр: HTTP 400. Неизвестный жанр: no_matches.
5. Эскалация фильма 3: pending_review.
6. Перезапуск с --simulate-failure и той же SQLite: fallback, фильм 3 остаётся исключённым, выбор фильма 2 доступен.

Это проверка технического сценария, не исследование пользователей.
