from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator
from django.db import models
from django.utils import timezone


class Organization(models.Model):
    class Kind(models.TextChoices):
        AIRPORT_OWNER = "airport_owner", "Компания-владелец аэропорта"
        AIRLINE = "airline", "Авиакомпания"

    name = models.CharField("Название организации", max_length=160, unique=True)
    organization_type = models.CharField(
        "Тип организации", max_length=20, choices=Kind.choices
    )

    class Meta:
        ordering = ["name"]
        verbose_name = "организация"
        verbose_name_plural = "организации"

    def __str__(self):
        return self.name


class AircraftBrand(models.Model):
    name = models.CharField("Марка", max_length=80, unique=True)
    characteristics = models.TextField("Характеристика марки")

    class Meta:
        ordering = ["name"]
        verbose_name = "марка самолёта"
        verbose_name_plural = "марки самолётов"

    def __str__(self):
        return self.name


class AircraftType(models.Model):
    brand = models.ForeignKey(
        AircraftBrand, on_delete=models.PROTECT, related_name="aircraft_types",
        verbose_name="Марка",
    )
    model_name = models.CharField("Модель", max_length=80)
    seat_count = models.PositiveIntegerField(
        "Количество мест", validators=[MinValueValidator(1)]
    )
    speed_kmh = models.PositiveIntegerField(
        "Скорость, км/ч", validators=[MinValueValidator(1)]
    )
    range_km = models.PositiveIntegerField(
        "Дальность полёта, км", validators=[MinValueValidator(1)]
    )
    routes = models.ManyToManyField(
        "Route", through="RouteAircraftType", related_name="aircraft_types",
        verbose_name="Допустимые маршруты",
    )

    class Meta:
        ordering = ["brand__name", "model_name"]
        constraints = [
            models.UniqueConstraint(
                fields=["brand", "model_name"], name="unique_aircraft_brand_model"
            )
        ]
        verbose_name = "тип самолёта"
        verbose_name_plural = "типы самолётов"

    def __str__(self):
        return f"{self.brand.name} {self.model_name}"


class Route(models.Model):
    origin = models.CharField("Пункт вылета", max_length=120)
    destination = models.CharField("Пункт назначения", max_length=120)
    distance_km = models.PositiveIntegerField(
        "Расстояние, км", validators=[MinValueValidator(1)]
    )

    class Meta:
        ordering = ["origin", "destination"]
        constraints = [
            models.UniqueConstraint(
                fields=["origin", "destination"], name="unique_route_pair"
            )
        ]
        verbose_name = "маршрут"
        verbose_name_plural = "маршруты"

    def __str__(self):
        return f"{self.origin} → {self.destination}"


class RouteAircraftType(models.Model):
    pk = models.CompositePrimaryKey("route_id", "aircraft_type_id")
    route = models.ForeignKey(
        Route, on_delete=models.CASCADE, related_name="aircraft_type_links",
        verbose_name="Маршрут",
    )
    aircraft_type = models.ForeignKey(
        AircraftType, on_delete=models.CASCADE, related_name="route_links",
        verbose_name="Тип самолёта",
    )
    is_active = models.BooleanField("Допуск типа к маршруту", default=True)
    note = models.TextField("Примечание", blank=True)

    class Meta:
        ordering = ["route_id", "aircraft_type_id"]
        verbose_name = "допустимый тип на маршруте"
        verbose_name_plural = "допустимые типы на маршрутах"

    def __str__(self):
        return f"{self.route}: {self.aircraft_type}"


class Aircraft(models.Model):
    class Status(models.TextChoices):
        IN_SERVICE = "in_service", "В эксплуатации"
        MAINTENANCE = "maintenance", "В ремонте"
        RETIRED = "retired", "Списан"

    tail_number = models.CharField("Номер самолёта", max_length=20, unique=True)
    aircraft_type = models.ForeignKey(
        AircraftType, on_delete=models.PROTECT, related_name="aircraft",
        verbose_name="Тип самолёта",
    )
    carrier = models.ForeignKey(
        Organization, on_delete=models.PROTECT, related_name="aircraft",
        verbose_name="Авиаперевозчик",
    )
    status = models.CharField(
        "Статус борта", max_length=20, choices=Status.choices,
        default=Status.IN_SERVICE,
    )

    class Meta:
        ordering = ["tail_number"]
        verbose_name = "борт"
        verbose_name_plural = "борта"

    def __str__(self):
        return f"{self.tail_number} — {self.aircraft_type}"


class Employee(models.Model):
    organization = models.ForeignKey(
        Organization, on_delete=models.PROTECT, related_name="employees",
        verbose_name="Работодатель",
    )
    full_name = models.CharField("ФИО", max_length=160)
    age = models.PositiveSmallIntegerField(
        "Возраст", validators=[MinValueValidator(16)]
    )
    education = models.CharField("Образование", max_length=100)
    experience_years = models.DecimalField(
        "Стаж, лет", max_digits=5, decimal_places=2,
        validators=[MinValueValidator(0)],
    )
    passport_number = models.CharField("Паспортные данные", max_length=32, unique=True)
    hired_at = models.DateField("Дата приёма", default=timezone.localdate)
    fired_at = models.DateField("Дата увольнения", null=True, blank=True)

    class Meta:
        ordering = ["full_name"]
        verbose_name = "работник"
        verbose_name_plural = "работники"

    @property
    def is_active(self):
        return self.fired_at is None

    def clean(self):
        super().clean()
        if self.fired_at and self.fired_at < self.hired_at:
            raise ValidationError({"fired_at": "Дата увольнения не может быть раньше даты приёма."})

    def __str__(self):
        return self.full_name


class Flight(models.Model):
    flight_number = models.CharField("Номер рейса", max_length=20)
    route = models.ForeignKey(
        Route, on_delete=models.PROTECT, related_name="flights",
        verbose_name="Маршрут",
    )
    aircraft = models.ForeignKey(
        Aircraft, on_delete=models.PROTECT, related_name="flights",
        verbose_name="Борт",
    )
    departure_at = models.DateTimeField("Вылет")
    arrival_at = models.DateTimeField("Прилёт")
    sold_tickets = models.PositiveIntegerField("Продано билетов", default=0)

    class Meta:
        ordering = ["departure_at", "flight_number"]
        constraints = [
            models.UniqueConstraint(
                fields=["flight_number", "departure_at"],
                name="unique_flight_departure",
            )
        ]
        verbose_name = "рейс"
        verbose_name_plural = "рейсы"

    @property
    def seat_count(self):
        return self.aircraft.aircraft_type.seat_count

    @property
    def available_seats(self):
        return self.seat_count - self.sold_tickets

    @property
    def fill_percent(self):
        return round(self.sold_tickets * 100 / self.seat_count, 2)

    def clean(self):
        super().clean()
        errors = {}
        if self.departure_at and self.arrival_at and self.arrival_at <= self.departure_at:
            errors["arrival_at"] = "Прилёт должен быть позже вылета."
        if self.aircraft_id and self.sold_tickets is not None:
            capacity = self.aircraft.aircraft_type.seat_count
            if self.sold_tickets > capacity:
                errors["sold_tickets"] = f"Продано больше билетов, чем мест ({capacity})."
        if self.route_id and self.aircraft_id:
            compatible = RouteAircraftType.objects.filter(
                route_id=self.route_id,
                aircraft_type_id=self.aircraft.aircraft_type_id,
                is_active=True,
            ).exists()
            if not compatible:
                errors["aircraft"] = "Тип борта не допущен к этому маршруту."
        if errors:
            raise ValidationError(errors)

    def __str__(self):
        return f"{self.flight_number} — {self.route}"


class FlightStop(models.Model):
    pk = models.CompositePrimaryKey("flight_id", "sequence_no")
    flight = models.ForeignKey(
        Flight, on_delete=models.CASCADE, related_name="stops",
        verbose_name="Рейс",
    )
    sequence_no = models.PositiveSmallIntegerField(
        "Порядок остановки", validators=[MinValueValidator(1)]
    )
    airport = models.CharField("Пункт транзитной посадки", max_length=120)
    arrival_at = models.DateTimeField("Прибытие")
    departure_at = models.DateTimeField("Вылет")

    class Meta:
        ordering = ["flight_id", "sequence_no"]
        verbose_name = "транзитная посадка"
        verbose_name_plural = "транзитные посадки"

    def clean(self):
        super().clean()
        if self.arrival_at and self.departure_at and self.departure_at <= self.arrival_at:
            raise ValidationError({"departure_at": "Вылет должен быть позже прибытия."})

    def __str__(self):
        return f"{self.flight} · {self.sequence_no}. {self.airport}"


class FlightCrewAssignment(models.Model):
    class Role(models.TextChoices):
        CAPTAIN = "captain", "Командир корабля"
        FIRST_OFFICER = "first_officer", "Второй пилот"
        NAVIGATOR = "navigator", "Штурман"
        ATTENDANT = "attendant", "Бортпроводник"

    pk = models.CompositePrimaryKey("flight_id", "employee_id")
    flight = models.ForeignKey(
        Flight, on_delete=models.CASCADE, related_name="crew_assignments",
        verbose_name="Рейс",
    )
    employee = models.ForeignKey(
        Employee, on_delete=models.PROTECT, related_name="crew_assignments",
        verbose_name="Работник",
    )
    role = models.CharField("Роль в экипаже", max_length=20, choices=Role.choices)
    is_cleared = models.BooleanField("Есть допуск к рейсу", default=False)
    clearance_note = models.TextField("Примечание к допуску", blank=True)

    class Meta:
        ordering = ["flight_id", "role", "employee_id"]
        verbose_name = "назначение члена экипажа"
        verbose_name_plural = "назначения членов экипажа"

    def clean(self):
        super().clean()
        if self.employee_id and self.employee.fired_at is not None:
            raise ValidationError({"employee": "Уволенного работника нельзя назначить в экипаж."})

    def __str__(self):
        return f"{self.flight} · {self.employee} ({self.get_role_display()})"
