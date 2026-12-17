# Сервис поиска владельцев потерянных животных

Индивидуальный сквозной проект РТУ МИРЭА. Тема №459, ЭФБО-09-24.
Жители публикуют объявления о пропавших и найденных животных и оставляют отклики.

## Запуск в Windows

Из корня проекта в PowerShell

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
.\.venv\Scripts\python manage.py migrate
.\.venv\Scripts\python -m db.import_json
.\.venv\Scripts\python manage.py import_legacy
.\.venv\Scripts\python manage.py runserver
```

Сайт откроется по адресу [http://127.0.0.1:8000/](http://127.0.0.1:8000/). В демонстрационном
наборе 9 животных, 9 объявлений, 3 автора и 2 отклика. У импортированных аккаунтов
пароли отключены. Зарегистрируйте новую учётную запись в интерфейсе, чтобы опробовать
публикацию, редактирование и отклики. Команда `manage.py createsuperuser` создаёт
отдельный аккаунт для просмотра `/admin/`.

`manage.py setup_moderators --username ИМЯ` назначает выбранному пользователю роль,
дающую право закрывать любые объявления. Редактирование остаётся за автором.
Обычный пользователь может закрыть собственное объявление. Закрытое объявление
остаётся в каталоге и перестаёт принимать новые отклики.

По умолчанию тестовые письма для восстановления пароля отображаются в терминале
с runserver. Чтобы писать их в локальный каталог `sent_emails`, перед запуском
задайте `$env:PETFINDER_EMAIL_FILE = "1"`. Изображения хранятся отдельно в `media`.
Обе папки исключены из Git.

## История практических работ

| Тег | Этап |
| --- | --- |
| PR05 | Проект и приложения Django, HTTP, маршруты и JSON |
| PR06 | Шаблоны, контекст, именованные URL и статика |
| PR07 | Реляционная схема, импорт JSON, sqlite3 и SQL |
| PR09 | Модели, миграции, импорт исходных связей и операции ORM |
| PR10 | Администрирование, фильтры, статистика, оптимизация запросов |
| PR11 | GET/POST-формы, валидация, фотографии |
| PR13 | Представления на классах и примеси |
| PR14 | Регистрация, профиль, пароли, права и отклики |
| PR15 | Изолированные тесты pytest и pytest-django |

В поставке код финального этапа и Git bundle со всеми тегами. Чтобы просмотреть
историю отдельно, выполните `git clone petfinder.bundle petfinder-history` рядом с
файлом bundle, затем `git -C petfinder-history tag` и `git -C petfinder-history show PR09`.
Консольная часть ПР1–3 лежит рядом в пакете, с собственной историей по тегам.

## Проверки

```powershell
.\.venv\Scripts\python -m pip install -r requirements-dev.txt
.\.venv\Scripts\python manage.py check
.\.venv\Scripts\python manage.py makemigrations --check --dry-run
.\.venv\Scripts\python -m pytest -v
.\.venv\Scripts\python -m flake8 .
.\.venv\Scripts\python manage.py count_listing_queries
```

`pytest-django` создаёт изолированную тестовую базу. Фикстура `imported_sample`
записывает временный SQLite-файл и импортирует демонстрационные записи.
Для локальной SQL-панели Debug Toolbar после установки dev-зависимостей установите
`$env:PETFINDER_TOOLBAR = "1"` и заново запустите сервер. Панель включается только
при `DEBUG` и локальном адресе клиента.
