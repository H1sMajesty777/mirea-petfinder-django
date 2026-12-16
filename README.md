# Сервис поиска владельцев потерянных животных

Сквозной проект по дисциплине «Технологии разработки приложений на базе фреймворков».
Тема №459, ЭФБО-09-24. Данные в примере демонстрационные.

## Локальный запуск

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
.\.venv\Scripts\python manage.py check
.\.venv\Scripts\python manage.py runserver
```

Откройте http://127.0.0.1:8000/. ПР5 использует JSON, приложения
`pages` и `listings` и функциональные представления Django.

## Этап ПР7

Перед запуском на этапе ПР7 выполните: py -3.12 -m db.import_json.
Запросы находятся в sql/queries.sql. Импорт повторяемый.

## Этап ПР9

Выполните py -3.12 manage.py migrate, py -3.12 -m db.import_json и py -3.12 manage.py import_legacy.
Команда переносит исходную структуру и проверяет конфликты вместо перезаписи отличающихся данных.
