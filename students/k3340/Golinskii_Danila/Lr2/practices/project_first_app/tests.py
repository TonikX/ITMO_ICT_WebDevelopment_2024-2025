from datetime import timedelta
from io import StringIO
from unittest.mock import patch

from django.contrib.admin.models import LogEntry
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.core.management import call_command
from django.test import Client, TestCase
from django.urls import reverse
from django.utils import timezone

from .models import Car, DrivingLicense, Ownership

User = get_user_model()


class OwnershipTests(TestCase):
    def setUp(self):
        self.first = User.objects.create_user("first")
        self.second = User.objects.create_user("second")
        self.car = Car.objects.create(brand="Honda", model="Fit", plate="Т101ЕЕ78")
        self.start = timezone.now()
        self.end = self.start + timedelta(days=5)
        self.period = Ownership.objects.create(
            owner=self.first, car=self.car, start_date=self.start, end_date=self.end,
        )

    def test_invalid_period(self):
        for end in (self.start, self.start - timedelta(days=1)):
            self.period.end_date = end
            with self.assertRaises(ValidationError):
                self.period.full_clean()

    def test_overlapping_period_is_rejected(self):
        with self.assertRaisesMessage(ValidationError, "у автомобиля уже есть владелец"):
            Ownership.objects.create(
                owner=self.second, car=self.car, start_date=self.start + timedelta(days=1),
            )
        with self.assertRaises(ValidationError):
            Ownership.objects.create(
                owner=self.second, car=self.car, start_date=self.start - timedelta(days=1),
                end_date=self.end + timedelta(days=1),
            )

    def test_boundary_and_open_end(self):
        Ownership.objects.create(owner=self.second, car=self.car, start_date=self.end)
        self.assertCountEqual(self.car.owners.all(), [self.first, self.second])
        with self.assertRaises(ValidationError):
            Ownership.objects.create(
                owner=self.first, car=self.car, start_date=self.end + timedelta(days=100),
            )
        self.period.full_clean()


class ClientPagesTests(TestCase):
    def setUp(self):
        self.owner_data = {
            "username": "demo_person",
            "first_name": "Иван",
            "last_name": "Соколов",
            "birth_date": "1994-01-12",
            "passport_number": "TEST-9900",
            "nationality": "Россия",
            "address": "Учебный проспект",
            "password1": "Test-owner!239",
            "password2": "Test-owner!239",
        }
        self.car_data = {"brand": "Toyota", "model": "Camry", "plate": "а123вс78", "color": "Синий"}

    def test_owner_form_card_and_privacy(self):
        payload = {**self.owner_data, "is_staff": "1", "is_superuser": "1"}
        response = self.client.post(reverse("owner_create"), payload)
        owner = User.objects.get(username="demo_person")
        self.assertRedirects(response, owner.get_absolute_url())
        self.assertFalse(owner.is_staff or owner.is_superuser)
        self.assertTrue(owner.check_password(payload["password1"]))
        self.assertContains(self.client.get("/", {"q": "Соколов"}), "Иван Соколов")
        self.assertNotContains(self.client.get("/", {"q": "Петров"}), "Иван Соколов")
        card = self.client.get(owner.get_absolute_url())
        self.assertTemplateUsed(card, "owner.html")
        self.assertNotContains(card, "TEST-9900")
        self.assertEqual(self.client.get("/owner/10000001/").status_code, 404)
        response = self.client.post(reverse("login"), {
            "username": owner.username, "password": payload["password1"],
        })
        self.assertRedirects(response, "/")
        card = self.client.get(owner.get_absolute_url())
        self.assertContains(card, "Учебный проспект")
        self.assertContains(card, "TEST-9900")
        self.assertRedirects(self.client.post(reverse("logout")), "/")
        self.assertNotContains(self.client.get(owner.get_absolute_url()), "Учебный проспект")

    def test_owner_form_invalid(self):
        data = {**self.owner_data, "birth_date": "2999-01-01", "password2": "wrong"}
        form = self.client.post(reverse("owner_create"), data).context["form"]
        self.assertIn("birth_date", form.errors)
        self.assertIn("password2", form.errors)
        self.assertFalse(User.objects.filter(username="demo_person").exists())

    def test_car_crud_and_duplicate(self):
        response = self.client.post(reverse("car_create"), self.car_data)
        car = Car.objects.get()
        self.assertRedirects(response, car.get_absolute_url())
        self.assertEqual(car.plate, "А123ВС78")
        self.assertContains(self.client.get(reverse("car_list"), {"q": "Camry"}), car.plate)
        duplicate = self.client.post(reverse("car_create"), self.car_data)
        self.assertIn("plate", duplicate.context["form"].errors)
        edit = reverse("car_update", args=[car.pk])
        response = self.client.post(edit, {**self.car_data, "color": "Красный"})
        self.assertRedirects(response, car.get_absolute_url())
        self.assertContains(self.client.get(car.get_absolute_url()), "Красный")
        delete = reverse("car_delete", args=[car.pk])
        self.assertContains(self.client.get(delete), "Удалить автомобиль?")
        self.assertEqual(self.client.delete(delete).status_code, 405)
        self.assertTrue(Car.objects.filter(pk=car.pk).exists())
        self.assertRedirects(self.client.post(delete), reverse("car_list"))
        self.assertFalse(Car.objects.exists())

    def test_forms_require_csrf(self):
        client = Client(enforce_csrf_checks=True)
        self.assertEqual(client.post(reverse("car_create"), self.car_data).status_code, 403)
        self.assertEqual(client.post(reverse("owner_create"), self.owner_data).status_code, 403)


class DemoTests(TestCase):
    @patch.dict("os.environ", {"DEMO_PASSWORD": "Demo-Pass!248"})
    def test_repeated_seed_uses_admin_and_public_forms(self):
        for _ in range(2):
            call_command("seed_demo", stdout=StringIO())
        self.assertEqual(User.objects.filter(is_staff=False).count(), 6)
        self.assertEqual(Car.objects.count(), 7)
        self.assertEqual(DrivingLicense.objects.count(), 4)
        self.assertEqual(Ownership.objects.count(), 6)
        for username in ["danila", "orlova"]:
            self.assertEqual(User.objects.get(username=username).cars.count(), 3)
        self.assertEqual(LogEntry.objects.filter(content_type__model="carowner").count(), 3)
        self.assertEqual(LogEntry.objects.filter(content_type__model="car").count(), 4)
        self.assertContains(self.client.get("/"), "Автомобильный реестр")
        self.assertContains(self.client.get("/cars/"), "А101АА78")
        owner = User.objects.get(is_dealership_owner=True)
        self.assertEqual(owner.username, "danila")
        self.assertEqual(owner.get_full_name(), "Данила Голинский")
        self.assertFalse(owner.is_staff)
        self.assertContains(self.client.get("/"), "Владелец автосалона")
        self.assertContains(self.client.get(owner.get_absolute_url()), "А101АА78")
        self.assertNotContains(self.client.get("/", {"status": "free"}), "Данила Голинский")
        self.assertNotContains(self.client.get("/cars/", {"status": "free"}), "А101АА78")
