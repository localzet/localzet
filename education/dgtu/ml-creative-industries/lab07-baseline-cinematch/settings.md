# Зафиксированные настройки

| Параметр | Значение |
|---|---|
| Версия модели | cinematch-popularity-v1.0.0 |
| Источник | MovieLens Latest Small, hash-проверка SHA-1 Git blob как в ЛР 6 |
| Split | per-user timestamp groups, 60/20/20 |
| Train / validation / test | 62070 / 19067 / 19699 |
| Разметка | rating <3 →0; 3≤rating<4 →1; rating≥4 →2 |
| Score фильма | число положительных train-оценок |
| Tie-break | movieId по возрастанию |
| Уже оценённые фильмы | исключаются по train-истории пользователя |
| k | 10 |
| NDCG@10 | exponential gain 2^grade−1, log2 discount |
| HitRate@10 | хотя бы один grade 2 в Top-10 на validation |
| Неоценённые фильмы | unjudged, в offline NDCG без наблюдаемого gain |
| Случайность | отсутствует; seed не используется |
| Окружение | Python 3.10+; стандартная библиотека |
| Test | не используется для настройки или замера |
