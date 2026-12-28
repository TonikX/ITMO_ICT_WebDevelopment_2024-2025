"""Заполнение учебного реестра через формы админки и клиентского сайта."""
import os

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.test import Client
from django.urls import reverse

from project_first_app.models import Car, DrivingLicense, Ownership

PEOPLE = [
    ("danila", "Данила", "Голинский", "1992-03-21"),
    ("orlova", "Анна", "Орлова", "1996-07-14"),
    ("belov", "Михаил", "Белов", "1987-10-28"),
    ("smirnova", "Елена", "Смирнова", "1982-05-03"),
    ("krylov", "Илья", "Крылов", "1990-12-19"),
    ("sokolova", "Мария", "Соколова", "2001-08-16"),
]
VEHICLES = [
    ("А101АА78", "Audi", "A5", "Синий"),
    ("Р202РР78", "Volvo", "V60", "Серебристый"),
    ("Т303ТТ78", "Toyota", "Corolla", "Белый"),
    ("К404КК78", "Kia", "Rio", "Зелёный"),
    ("В505ВВ78", "BMW", "320i", "Графитовый"),
    ("Н606НН78", "Honda", "Civic", "Красный"),
    ("С707СС78", "Skoda", "Octavia", "Чёрный"),
]


def post_form(client, view, fields):
    """Проверяем, что форма открылась, приняла данные и перенаправила на новую страницу."""
    url = reverse(view)
    if client.get(url).status_code != 200:
        raise CommandError(f"Форма {url} недоступна.")
    token = client.cookies["registry_csrftoken"].value
    response = client.post(url, {**fields, "csrfmiddlewaretoken": token})
    if response.status_code != 302:
        context = getattr(response, "context_data", {}) or {}
        admin_form = context.get("adminform")
        form = admin_form.form if admin_form else context.get("form")
        errors = form.errors.as_text() if form is not None else response.status_code
        raise CommandError(f"Форма {url} отклонила данные. {errors}")


class Command(BaseCommand):
    help = "Создать вымышленные данные практик с помощью форм Django."

    @transaction.atomic
    def handle(self, *args, **options):
        password = os.getenv("DEMO_PASSWORD")
        if not password:
            raise CommandError("Задайте DEMO_PASSWORD в .env")
        User = get_user_model()
        if not User.objects.filter(username="admin").exists():
            # Оставляем первый номер для адреса /owner/1/ из методички.
            admin_id = 1000000 if not User.objects.exists() else None
            User.objects.create_superuser(
                pk=admin_id, username="admin", password=password, first_name="Данила",
                last_name="Голинский",
            )
        admin = Client(HTTP_HOST="localhost", enforce_csrf_checks=True)
        post_form(admin, "admin:login", {
            "username": "admin", "password": password, "next": "/admin/",
        })
        site = Client(HTTP_HOST="localhost", enforce_csrf_checks=True)
        owners, cars = [], []

        # Сначала три владельца и четыре машины через админку. Затем по три через сайт.
        for start, stop, car_stop, client in [(0, 3, 4, admin), (3, 6, 7, site)]:
            for index in range(start, stop):
                username, first, last, birth_date = PEOPLE[index]
                if not User.objects.filter(username=username).exists():
                    post_form(client, "admin:project_first_app_carowner_add" if client is admin else "owner_create", {
                        "username": username, "first_name": first, "last_name": last,
                        "birth_date": birth_date, "passport_number": f"TEST-{index+1:04}",
                        "address": f"г. Примерск, ул. Учебная, д. {index+1}",
                        "nationality": "Россия", "password1": password, "password2": password,
                    })
                owners.append(User.objects.get(username=username))

            for plate, brand, model, color in VEHICLES[len(cars):car_stop]:
                if not Car.objects.filter(plate=plate).exists():
                    post_form(client, "admin:project_first_app_car_add" if client is admin else "car_create", {
                        "plate": plate, "brand": brand, "model": model, "color": color,
                    })
                cars.append(Car.objects.get(plate=plate))

        if not User.objects.filter(is_dealership_owner=True).exists():
            owners[0].is_dealership_owner = True
            owners[0].save(update_fields=["is_dealership_owner"])

        for index, owner in enumerate(owners[:4]):
            number = f"DEMO{index+1:06}"
            if not DrivingLicense.objects.filter(number=number).exists():
                post_form(admin, "admin:project_first_app_drivinglicense_add", {
                    "owner": owner.pk, "number": number, "category": ["B", "B", "C", "A"][index],
                    "issued_at_0": "2021-06-10", "issued_at_1": "12:00:00",
                })

        # Автомобили с индексами 1 и 2 переходят от первого владельца ко второму.
        for owner_index, car_index, start, end in [
            (0, 0, "2023-02-01", ""),
            (0, 1, "2021-01-01", "2022-05-13"),
            (0, 2, "2020-03-04", "2023-09-10"),
            (1, 1, "2022-05-14", ""),
            (1, 2, "2023-09-11", ""),
            (1, 3, "2024-06-20", ""),
        ]:
            owner, car = owners[owner_index], cars[car_index]
            if not Ownership.objects.filter(owner=owner, car=car).exists():
                post_form(admin, "admin:project_first_app_ownership_add", {
                    "owner": owner.pk, "car": car.pk, "start_date_0": start,
                    "start_date_1": "10:00:00", "end_date_0": end, "end_date_1": "10:00:00" if end else "",
                })
        self.stdout.write(self.style.SUCCESS("Учебные данные готовы. Владелец — danila, администратор — admin."))
