## Добавлено
- `flaskr/schedule.py` — Blueprint `schedule`, функции `parse_datetime`,
  `is_published`, маршруты `/schedule/my`, `/schedule/<id>/edit`.
- `flaskr/templates/schedule/my.html`, `flaskr/templates/schedule/edit.html`.
- Колонка `publish_at` в таблице `post` (`flaskr/schema.sql`).
- Документация репозитория: `README.md`, `TASK.md`, `BASELINE.md`,
  `TESTING.md`, `docs/CHANGES.md`, `test-data/README.md`.

## Изменено
- `flaskr/blog.py`: сохранение `publish_at` в `create()`/`update()`;
  фильтрация `index()`; проверка доступа в `get_post()`; импорт хелперов.
- `flaskr/__init__.py`: регистрация Blueprint `schedule`.
- `flaskr/templates/blog/create.html`, `update.html`: поле даты/времени.
- `flaskr/templates/base.html`: ссылка «Запланированные».

## Исправлено
- `is_published()` в `schedule.py` расширена: корректно обрабатывает `None`,
  строку UTC и `sqlite3.Row`; сравнение времени приведено к UTC.
- Уточнён контракт вызова `is_published()` в `blog.py` (передаётся строка
  `post["publish_at"]`).

## Соответствие требованиям
- Отложенная публикация реализована без фонового процесса.
- Автор видит и меняет расписание; посторонние не видят запланированные статьи.
- Базовые функции Flaskr сохранены.
