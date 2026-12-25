# Контракт

POST /recommend, JSON-объект ровно с user_id: целое число от 1 до 2147483647 (bool исключён). Тело до 4096 байт. k=10 в config.json. HTTP 200: ok, cold_start, no_matches. HTTP 400: object_required, invalid_fields, user_id_must_be_integer, user_id_out_of_range, invalid_length, invalid_json. Неизвестный POST-путь: 404.

Ответ содержит status, error (null при успехе), model, model_version, data_version, results, human_decision_required. Карточка: movie_id, title, genres, score, source, rights_status. Score — количество положительных train-оценок, не вероятность. Порядок: score по убыванию, movie_id по возрастанию. Исключаются просмотренные в train и не допущенные реестром фильмы. Неизвестный пользователь получает общую популярность. Пустая выдача не ошибка. При ошибке данных или реестра сервер не запускается. Резервный снимок из ADR пока не реализован. Prompt template неприменим. Реестр допуска подтверждается оператором, а не моделью.
