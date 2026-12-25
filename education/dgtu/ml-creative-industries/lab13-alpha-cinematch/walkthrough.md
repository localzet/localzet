# Сценарий

1. GET /health: ready в normal mode.
2. POST /recommend: user_id=1, genre=комедия. Ожидается ok, фильмы 2 и 3.
3. POST /feedback: movie_id=2, action=select, actor=viewer_demo. Ожидается recorded.
4. Пустой жанр: HTTP 400. Неизвестный жанр: no_matches.
5. Эскалация фильма 3: pending_review.
6. Перезапуск с --simulate-failure и той же SQLite: GET /health сообщает degraded.
7. Повторный запрос с genre=комедия завершается HTTP 503 degraded_unavailable и пустым results: жанровое ограничение не может быть проверено, поэтому система не выдаёт фильм другого жанра.
8. Запрос без genre может использовать резервный popularity ranker; просмотренное, недопущенное и помещённое в карантин остаётся исключённым.

Это технический сценарий на синтетическом каталоге, не исследование пользователей. Фактическое исполнение не подтверждено до создания протокола record_demo.py.
