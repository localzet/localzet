# Дополнение к аудиту ЛР 8–16

Дата повторного прогона: 2026-12-25.

## Фактически исполнено

| Компонент | Команда | Результат |
|---|---|---|
| ЛР 7 baseline tests | python -m unittest discover -s education/dgtu/ml-creative-industries/lab07-baseline-cinematch/tests -v | 5/5 PASS |
| ЛР 11 module tests | python -m unittest discover -s lab11-module-cinematch -v | 2/2 PASS |
| ЛР 12 workflow tests | python -m unittest discover -s lab12-knowledge-cinematch -v | 3/3 PASS |
| Python syntax | py_compile baseline/module/workflow/alpha/record_demo | PASS |
| ЛР 13 Alpha | python lab13-alpha-cinematch/record_demo.py | PASS; 9 HTTP requests |
| SQLite feedback | SELECT * FROM feedback | 3 rows |
| ЛР 16 PPTX | python-pptx + LibreOffice PDF export | 8 slides, 8 PDF pages, visual contact sheet reviewed |

ЛР 11/12 тесты запущены на коде модулей, прочитанном из GitHub main и собранном в изолированном локальном каталоге. Для baseline использован совместимый API-адаптер: локальный Lab 7 snapshot экспортирует load_source, тогда как текущий Lab 11 ожидает read_data. Это отличие интеграционного интерфейса было обнаружено и учтено в test harness; в актуальном GitHub baseline интерфейс read_data присутствует.

## Alpha HTTP сценарий

- normal: health 200; recommendation 200 (IDs 2,3); select 200; blank genre 400; unknown genre no_matches; escalation 200.
- fallback: health 200; recommendation 200 (IDs 2,5); select 200.
- Эскалированный фильм 3 исключён из fallback. Фильм 5 попадает в выдачу, поскольку fallback снимает жанровый фильтр; статус и причина явно возвращаются.
- Использован только синтетический каталог из 5 фильмов и 6 оценок. Это техническая интеграционная проверка, не оценка качества на MovieLens.

Реальные MovieLens source+rights registry в alpha не загружались; полный data-load path остаётся непроверенным.

## Не закрытые требования

1. ЛР 8–9: агрегаты сохранённого validation.json повторно пересчитаны и совпали с summary.json до машинной точности; повторное исполнение analyze.py/experiment.py на исходном MovieLens и Python-репликация E01 не подтверждены.
2. ЛР 10: измерения задержки/RSS и воспроизведение отказов ресурсов не выполнены.
3. ЛР 13: подтверждён только синтетический сквозной сценарий; не production/real-data deployment.
4. ЛР 15: 0 реальных пользовательских сессий. Симулированные заметки из демонстрационного материала не выдаются за исследование.
5. ЛР 16: карта вклада должна отражать фактические личные изменения. Помощь ChatGPT отделена от личного вклада; чужие или автоматически подготовленные изменения нельзя приписывать студенту.

## Итог

В предыдущем протоколе заявлены 10 unit tests, py_compile, 9 HTTP-запросов Alpha на синтетике и техническая/визуальная проверка презентации; этот аудит не повторяет локальный запуск этих команд. Дополнительно выполнена независимая агрегация сохранённого validation.json, совпавшая с опубликованными метриками. ЛР 15 не завершена без реальных участников. Полную готовность всех ЛР и оценку 100/100 гарантировать нельзя.