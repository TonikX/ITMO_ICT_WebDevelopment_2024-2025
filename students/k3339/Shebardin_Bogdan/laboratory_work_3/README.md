# Лабораторная работа 3 — «Аэропорт»

Самостоятельный Django REST Framework проект с PostgreSQL. В приложении `airport` реализованы сущности аэропорта, связи и аналитические запросы.

## Запуск

1. Создать виртуальное окружение и установить `requirements.txt`.
2. Скопировать `.env.example` в `.env`.
3. Запустить PostgreSQL: `docker compose up -d`.
4. Выполнить `python manage.py migrate` и `python manage.py seed_airport_demo`.
5. Запустить сервер: `python manage.py runserver`.

ER и IDEF1X схемы, описание API и структура модели находятся в `docs/`.
