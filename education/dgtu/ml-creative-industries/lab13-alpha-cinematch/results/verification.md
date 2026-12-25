# Проверка Alpha: статус и воспроизводимый сценарий

Дата ревизии: 2026-12-25.

## Статус исполнения

Фактический HTTP-прогон в текущей рабочей сессии не выполнен. Ранее опубликованные файлы `walkthrough.json`, `walkthrough.txt` и `walkthrough.cast` были подготовлены по ожидаемому поведению кода, а не получены запуском процесса; они удалены, чтобы не представлять расчётные ответы как наблюдения.

Скрипт `record_demo.py` предназначен для реального прогона. Он создаёт временную SQLite, запускает `alpha.py` в normal и fallback режимах, проверяет ответы HTTP и сохраняет фактические `walkthrough.json`, `walkthrough.txt`, `walkthrough.cast` только после успешных assertions.

## Сценарии, которые проверяет скрипт

| Режим | Запрос | Ожидаемая проверка |
|---|---|---|
| normal | GET /health | ready |
| normal | POST /recommend user=1, genre=комедия | HTTP 200, рекомендации 2 и 3 |
| normal | POST /feedback select movie=2 | recorded |
| normal | POST /recommend genre="" | HTTP 400 invalid_genre |
| normal | POST /recommend genre=unknown | no_matches |
| normal | POST /feedback escalate movie=3 | pending_review |
| fallback | GET /health | ready, mode=fallback |
| fallback | POST /recommend user=1, genre=комедия | fallback; проверка карантина и снятия genre filter |
| fallback | POST /feedback select movie=2 | recorded |

Это ожидаемые assertions скрипта, не заявленные результаты исполнения. При запуске скрипт завершится ошибкой, если ответы не совпадут.

## Запуск

Из корня репозитория:

```bash
python education/dgtu/ml-creative-industries/lab13-alpha-cinematch/record_demo.py
```

После успешного запуска проверить три созданных файла в `lab13-alpha-cinematch/results/`. Набор синтетический: он не заменяет проверку загрузки MovieLens и правового реестра.

## Ограничения

Реальная загрузка MovieLens source + rights registry не проверена. Пользовательские сессии ЛР 15 не проводились. Этот сценарий не является пользовательским исследованием.
