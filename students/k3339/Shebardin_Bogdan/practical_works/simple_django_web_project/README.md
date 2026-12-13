# Практическая работа 3.1 — Django ORM

Приложение `garage` моделирует автопарк: водителей, удостоверения, автомобили и владение автомобилями. В `garage/queries.py` собраны ORM-запросы практики.

## Запуск

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_garage_demo
python manage.py runserver
```

API доступно с `/api/garage/`; административная панель — `/admin/`.
