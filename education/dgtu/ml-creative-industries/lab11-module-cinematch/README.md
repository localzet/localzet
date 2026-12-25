# Лабораторная работа № 11. Минимальный ML-модуль

CineMatch · МИК21

Цель — реализовать локальный сервис рекомендаций с проверяемым контрактом. Модель обучается подсчётом положительных train-оценок MovieLens. Генерация текста не используется.

## Запуск

Python 3.10+, стандартная библиотека. Из каталога ЛР 11:

```bash
python -m unittest -v
python examples.py
cp rights.example.json rights.json
```

После проверки условий GroupLens заполнить rights.json: approved=true и список разрешённых movieId. Пустой список запрещает выдачу всех объектов. Затем:

```bash
python server.py --source /path/to/ml-latest-small --rights rights.json
curl -H 'Content-Type: application/json' -d '{"user_id":1}' http://127.0.0.1:8765/recommend
```

Источник — локальная папка или ZIP MovieLens с фиксированными SHA из ЛР 7. Сервер слушает localhost. Ctrl+C для остановки. Тестовые данные синтетические; не заменяют оценку качества MovieLens. [Контракт](contract.md), [сложные случаи](cases.md). Тесты находятся в test_module.py; их фактический запуск в аудиторской сессии не подтверждён. Полный запуск с реальным MovieLens source и rights.json не проверен.
