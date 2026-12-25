# Дополнение к аудиту ЛР 8–16

Дата ревизии: 2026-12-25.

## Фактически выполнено в локальном изолированном зеркале

| Компонент | Команда / метод | Результат |
|---|---|---|
| ЛР 7 baseline | `python -m unittest discover -v` | 9/9 PASS |
| ЛР 11 module | `python -m unittest discover -s lab11-module-cinematch -p 'test_*.py' -v` | 2/2 PASS |
| ЛР 12 workflow | `python -m unittest discover -s lab12-knowledge-cinematch -p 'test_*.py' -v` | 3/3 PASS |
| ЛР 13 Alpha | `python -m unittest discover -s lab13-alpha-cinematch -p 'test_*.py' -v` | 4/4 PASS |
| Python syntax | `py_compile` для модулей и тестов ЛР 7, 11–13 | PASS |
| Alpha HTTP | `python lab13-alpha-cinematch/record_demo.py` | 10/10 HTTP assertions PASS |
| SQLite | SELECT из временной feedback DB | 3 события |

Локальное зеркало построено из исходников GitHub main. Git blob SHA проверены для baseline.py, module.py, workflow.py, alpha.py, record_demo.py и test_alpha.py. В тестовой копии для Lab 7 использован текущий baseline.py; synthetic Alpha path использует demo_model и не вызывает MovieLens загрузчик. Поэтому read_data(source)+rights registry в этой проверке не исполнялся. Это локальный запуск тестов и HTTP на синтетических данных, не новый GitHub Actions/CI прогон.

## Исправления достоверности и поведения

- Удалены ранее опубликованные walkthrough-файлы, которые были ожидаемыми ответами, а не результатами запуска.
- Исправлен fallback Alpha: жанровый запрос при отказе жанрового компонента теперь получает HTTP 503 и пустую выдачу. Нельзя молча игнорировать ограничение пользователя.
- Health endpoint явно сообщает degraded.
- Добавлены 4 регрессионных теста Alpha, включая проверку валидации user_id при fallback.
- Исправлен устаревший root test_baseline.py, который импортировал отсутствующие в актуальном baseline API-функции.
- В baseline.evaluate обработаны пустые знаменатели: метрики возвращают null вместо ZeroDivisionError.
- Сохранённые 610 validation-записей ЛР 9 повторно агрегированы; четыре сегмента и обе метрики совпали с summary.json. Это проверка сохранённых агрегатов, не повтор E01.

## Дополнительное измерение ЛР 10

Выполнен one-core synthetic microbenchmark in-memory Ranker: 10 000 фильмов, 610 пользователей, 97 600 оценок, 1 000 измеряемых запросов. p95=1,237 мс, p99=1,390 мс, peak RSS=123 084 KiB, построение модели=49,988 мс. Это не end-to-end Alpha и не измерение на целевой машине; см. `lab10-architecture-cinematch/benchmark_results.md`.

## Открытые проверки

1. ЛР 8: запуск analyze.py на исходном validation CSV; независимая агрегация уже совпала с summary.json.
2. ЛР 9: повторный запуск experiment.py на исходном MovieLens Latest Small; архив данных в рабочей среде отсутствует.
3. ЛР 10: synthetic in-memory benchmark выполнен; end-to-end p95/RSS полной Alpha на целевой машине и воспроизведение ресурсных отказов не выполнены.
4. ЛР 11–13: реальный MovieLens data-load path и rights registry не проверены; Alpha HTTP проверена только на синтетике.
5. ЛР 15: 0 реальных пользовательских сессий; провести 4 сессии по протоколу, не подменять симуляцией.
6. ЛР 16: итоговая защита должна явно отделять подтверждённые результаты от ограничений и личного вклада.

## Итог

Подтверждены 18 unit tests, py_compile, 10 HTTP assertions Alpha на синтетике и арифметическая согласованность сохранённых validation-агрегатов. Не подтверждены реальный MovieLens data-load path, повтор E01, end-to-end ресурсные измерения на целевой машине и пользовательское исследование. Полную готовность и оценку 100/100 гарантировать нельзя.
