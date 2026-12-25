# Сложные случаи

| Вход | Ожидаемое поведение |
|---|---|
| user_id=1 | ok, исключение просмотренного |
| user_id=99 | cold_start |
| {} | invalid_fields |
| строка, включая неизвестный язык | user_id_must_be_integer |
| true | user_id_must_be_integer |
| 2147483648 | user_id_out_of_range |
| [] | object_required |
| пустой допуск | no_matches |

Фактические ответы записывает examples.py. Текстовые синонимы неприменимы к числовому контракту. HTTP-ограничение тела и malformed JSON реализованы, но отдельные HTTP-тесты пока не выполнены.
