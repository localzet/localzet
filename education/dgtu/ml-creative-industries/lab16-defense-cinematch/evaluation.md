# Оценка итоговой Alpha

## Offline-качество

Источники: [baseline](../lab07-baseline-cinematch/results/metrics.json), [E01](../lab09-experiment-cinematch/results/summary.json), [контроль агрегатов](../lab09-experiment-cinematch/results/reaggregation_check.json).

NDCG@10: 0,087855 против 0,012440; HitRate@10: 0,360206 против 0,090909. Знаменатели baseline — 604 и 583 пользователя соответственно. Низкое покрытие наблюдаемыми оценками ограничивает интерпретацию. Test отложен.

## Функциональность

[Протокол Alpha](../lab13-alpha-cinematch/results/verification.md) содержит ранее зафиксированные результаты проверок. Для независимого подтверждения текущей ревизии выполнить `python run.py verify`; команда завершится ненулевым кодом при ошибке. Запись создаётся самим демонстратором после assertions.

## Производительность

[Микробенчмарк](../lab10-architecture-cinematch/benchmark_results.md) относится к in-memory Ranker на синтетических данных, не к полной Alpha. Целевые p95 200 мс и RSS 512 MiB являются проектными ориентирами, не гарантией.

## Пользовательская оценка

[Протокол и предварительная инспекция](../lab15-user-research-cinematch/): 0/4 сессий. Частота ошибок, время выполнения и полезность не измерены.
