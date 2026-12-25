# Поток и контракт

```mermaid
flowchart TD
 A[Запрос] --> B[Валидация и словарь]
 B --> C[Ранжирование]
 C --> D[Допуск, история, жанр, карантин]
 D --> E[Карточки с источником]
 E --> F[Решение пользователя]
 F --> G[SQLite журнал]
 G --> H[Проверка ответственным]
 H --> I[Новая версия данных и повторная оценка]
 G -->|Эскалация| D
```

POST /recommend: user_id (целое положительное число по контракту ЛР 11), необязательный genre (строка до 80 символов). POST /feedback: movie_id (целое), action (select/reject/correct/escalate), actor=viewer_demo, proposed_genre (только для correct, из таксономии). HTTP 200: recorded или pending_review; HTTP 400: ошибка валидации. Неизвестный путь 404. Тело до 4096 байт. model_updated=false. Пример:

```bash
curl -H 'Content-Type: application/json' -d '{"user_id":1,"genre":"комедия"}' http://127.0.0.1:8765/recommend
curl -H 'Content-Type: application/json' -d '{"movie_id":1,"action":"escalate","actor":"viewer_demo"}' http://127.0.0.1:8765/feedback
```

Выбор и отказ журналируются как решение по карточке; коррекция создаёт очередь, эскалация исключает карточку из следующих выдач. Роль строковая, не аутентификация.
