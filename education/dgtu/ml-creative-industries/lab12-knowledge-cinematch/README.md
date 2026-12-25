# Лабораторная работа № 12. Интеграция знаний и human-in-the-loop

CineMatch · МИК21

Python 3.10+, стандартная библиотека. Из каталога работы:

```bash
python -m unittest -v
python examples.py
python server.py --source /path/to/ml-latest-small --rights ../lab11-module-cinematch/rights.json
```

Реестр допуска заполняется по инструкции ЛР 11. API локальный, порт 8765. Примеры запросов и правила приведены в [протоколе](feedback_protocol.md), [слое знаний](knowledge_layer.md), [сценариях](correction_and_escalation.md) и [политике проверки](review_policy.md). Тесты используют синтетические записи. Локальные unit-тесты workflow: 3/3 PASS. Дополнительно выполнен synthetic Alpha HTTP walkthrough: 9 запросов, 3 записи SQLite; подробности в ../lab13-alpha-cinematch/results/verification.md. Полная загрузка реального MovieLens source+rights registry не проверена.
