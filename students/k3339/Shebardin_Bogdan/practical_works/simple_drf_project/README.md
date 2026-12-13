# Практическая работа 3.2 — Django REST Framework

Приложение `warriors` реализует игровой справочник воинов: расы, уровни, профессии, навыки и уровень владения навыком. API поддерживает вложенное чтение и CRUD воинов; отдельный APIView управляет навыками.

## Запуск

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_warriors_demo
python manage.py runserver
```

Список и CRUD воинов: `/api/warriors/`; навыки: `/api/skills/`; административная панель: `/admin/`.
