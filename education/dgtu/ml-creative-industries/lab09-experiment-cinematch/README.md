# Лабораторная работа № 9. Эксперимент с улучшением

CineMatch · МИК21

## Цель

Проверить влияние персонального жанрового ранжирования на качество рекомендаций фильмов.

## Запуск

Python 3.10+, стандартная библиотека. Из каталога работы:

```bash
python experiment.py
```

Для локального MovieLens Latest Small: `python experiment.py --source /path/to/ml-latest-small`. Используется загрузчик ЛР 7 с проверкой Git blob SHA. Повторный запуск записывает `results/replication.json`, включая версию Python и SHA-256 IDF. Исходные результаты не перезаписываются. Возможны различия порядка при практически равных cosine scores из-за арифметики разных сред.

## Результаты validation

| Метрика | Popularity | TF-IDF + cosine |
|---|---:|---:|
| NDCG@10 | 0,087855 | 0,012440 |
| HitRate@10 | 0,360206 | 0,090909 |

Гипотеза отклонена. Сохраняется popularity baseline. Test не использовался.

## Материалы

- [План](experiment_plan.md)
- [Журнал](experiment_log.md)
- [Сравнение](comparison.md)
- [Решение](decision.md)
- [Результаты](results/summary.json)

Контрольная повторная агрегация 610 сохранённых пользовательских записей из `results/validation.json` совпала с `summary.json` для Popularity и TF-IDF по NDCG@10, HitRate@10, числу промахов и выдач без наблюдаемых совпадений, во всех четырёх сегментах. См. [машиночитаемый протокол](results/reaggregation_check.json). Это не повторное обучение/переранжирование и не Python-репликация `experiment.py`.
