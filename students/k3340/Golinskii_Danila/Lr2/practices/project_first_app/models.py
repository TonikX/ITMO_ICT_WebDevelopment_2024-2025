from django.conf import settings
from django.contrib.auth.models import AbstractUser
from django.core.exceptions import ValidationError
from django.db import models, transaction
from django.urls import reverse
from django.utils import timezone


class CarOwner(AbstractUser):
    first_name = models.CharField("Имя", max_length=30)
    last_name = models.CharField("Фамилия", max_length=30)
    birth_date = models.DateField("Дата рождения", blank=True, null=True)
    passport_number = models.CharField("Номер паспорта", max_length=20, blank=True)
    address = models.CharField("Домашний адрес", max_length=180, blank=True)
    nationality = models.CharField("Национальность", max_length=50, blank=True)
    is_dealership_owner = models.BooleanField("Владелец автосалона", default=False)

    class Meta:
        verbose_name = "Владелец"
        verbose_name_plural = "Владельцы"
        ordering = ["last_name", "first_name", "pk"]
        constraints = [
            models.UniqueConstraint(
                fields=["is_dealership_owner"], condition=models.Q(is_dealership_owner=True),
                name="single_dealership_owner",
            ),
        ]

    def clean(self):
        super().clean()
        if self.birth_date and self.birth_date > timezone.localdate():
            raise ValidationError({"birth_date": "Дата рождения не может быть в будущем."})
        if self.is_dealership_owner and CarOwner.objects.filter(is_dealership_owner=True).exclude(pk=self.pk).exists():
            raise ValidationError("Владелец автосалона уже указан. Сначала снимите отметку у прежнего владельца.")

    def __str__(self):
        name = self.get_full_name() or self.username
        return f"{name} (сотрудник)" if self.is_staff else name

    def get_absolute_url(self):
        return reverse("owner_detail", args=[self.pk])


class Car(models.Model):
    plate = models.CharField("Госномер", max_length=15, unique=True)
    brand = models.CharField("Марка", max_length=20)
    model = models.CharField("Модель", max_length=20)
    color = models.CharField("Цвет", max_length=30, blank=True, null=True)
    owners = models.ManyToManyField(
        settings.AUTH_USER_MODEL,
        through="Ownership",
        related_name="cars",
        verbose_name="Владельцы",
    )

    class Meta:
        verbose_name = "Автомобиль"
        verbose_name_plural = "Автомобили"
        ordering = ["brand", "model", "plate"]

    def __str__(self):
        return f"{self.brand} {self.model} · {self.plate}"

    def get_absolute_url(self):
        return reverse("car_detail", args=[self.pk])


class Ownership(models.Model):
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
        related_name="ownerships", verbose_name="Владелец",
    )
    car = models.ForeignKey(
        Car, on_delete=models.CASCADE, related_name="ownerships", verbose_name="Автомобиль",
    )
    start_date = models.DateTimeField("Начало владения")
    end_date = models.DateTimeField("Окончание владения", blank=True, null=True)

    class Meta:
        verbose_name = "Период владения"
        verbose_name_plural = "Периоды владения"
        ordering = ["-start_date"]
        constraints = [
            models.CheckConstraint(
                check=models.Q(end_date__isnull=True) | models.Q(end_date__gt=models.F("start_date")),
                name="ownership_end_after_start",
            ),
        ]

    def clean(self):
        if not self.car_id or not self.start_date:
            return
        if self.end_date and self.end_date <= self.start_date:
            raise ValidationError({"end_date": "Окончание должно быть позже начала."})

        # Периоды [начало, конец) могут соприкасаться, но не перекрываться.
        other = Ownership.objects.filter(car_id=self.car_id).exclude(pk=self.pk)
        if self.end_date:
            other = other.filter(start_date__lt=self.end_date)
        if other.filter(models.Q(end_date__isnull=True) | models.Q(end_date__gt=self.start_date)).exists():
            raise ValidationError("В этот период у автомобиля уже есть владелец.")

    @transaction.atomic
    def save(self, *args, **kwargs):
        # Последовательная проверка двух одновременных записей об одной машине.
        Car.objects.select_for_update().get(pk=self.car_id)
        self.full_clean()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.owner} · {self.car}"


class DrivingLicense(models.Model):
    CATEGORIES = [(category, category) for category in ("A", "B", "C", "D", "BE", "CE", "DE", "M")]
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
        related_name="licenses", verbose_name="Владелец",
    )
    number = models.CharField("Номер удостоверения", max_length=10, unique=True)
    category = models.CharField("Категория", max_length=10, choices=CATEGORIES)
    issued_at = models.DateTimeField("Дата и время выдачи")

    class Meta:
        verbose_name = "Водительское удостоверение"
        verbose_name_plural = "Водительские удостоверения"
        ordering = ["-issued_at"]

    def __str__(self):
        return f"{self.number} · {self.category}"
