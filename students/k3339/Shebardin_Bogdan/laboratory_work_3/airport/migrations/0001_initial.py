import django.core.validators
import django.db.models.deletion
from django.db import migrations, models
import django.utils.timezone


class Migration(migrations.Migration):
    initial = True
    dependencies = []
    operations = [
        migrations.CreateModel(
            name="Organization",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("name", models.CharField(max_length=160, unique=True, verbose_name="Название организации")),
                ("organization_type", models.CharField(choices=[("airport_owner", "Компания-владелец аэропорта"), ("airline", "Авиакомпания")], max_length=20, verbose_name="Тип организации")),
            ],
            options={"ordering": ["name"], "verbose_name": "организация", "verbose_name_plural": "организации"},
        ),
        migrations.CreateModel(
            name="AircraftBrand",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("name", models.CharField(max_length=80, unique=True, verbose_name="Марка")),
                ("characteristics", models.TextField(verbose_name="Характеристика марки")),
            ],
            options={"ordering": ["name"], "verbose_name": "марка самолёта", "verbose_name_plural": "марки самолётов"},
        ),
        migrations.CreateModel(
            name="Route",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("origin", models.CharField(max_length=120, verbose_name="Пункт вылета")),
                ("destination", models.CharField(max_length=120, verbose_name="Пункт назначения")),
                ("distance_km", models.PositiveIntegerField(validators=[django.core.validators.MinValueValidator(1)], verbose_name="Расстояние, км")),
            ],
            options={
                "ordering": ["origin", "destination"],
                "verbose_name": "маршрут",
                "verbose_name_plural": "маршруты",
                "constraints": [models.UniqueConstraint(fields=("origin", "destination"), name="unique_route_pair")],
            },
        ),
        migrations.CreateModel(
            name="AircraftType",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("model_name", models.CharField(max_length=80, verbose_name="Модель")),
                ("seat_count", models.PositiveIntegerField(validators=[django.core.validators.MinValueValidator(1)], verbose_name="Количество мест")),
                ("speed_kmh", models.PositiveIntegerField(validators=[django.core.validators.MinValueValidator(1)], verbose_name="Скорость, км/ч")),
                ("range_km", models.PositiveIntegerField(validators=[django.core.validators.MinValueValidator(1)], verbose_name="Дальность полёта, км")),
                ("brand", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="aircraft_types", to="airport.aircraftbrand", verbose_name="Марка")),
            ],
            options={
                "ordering": ["brand__name", "model_name"],
                "verbose_name": "тип самолёта",
                "verbose_name_plural": "типы самолётов",
                "constraints": [models.UniqueConstraint(fields=("brand", "model_name"), name="unique_aircraft_brand_model")],
            },
        ),
        migrations.CreateModel(
            name="Employee",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("full_name", models.CharField(max_length=160, verbose_name="ФИО")),
                ("age", models.PositiveSmallIntegerField(validators=[django.core.validators.MinValueValidator(16)], verbose_name="Возраст")),
                ("education", models.CharField(max_length=100, verbose_name="Образование")),
                ("experience_years", models.DecimalField(decimal_places=2, max_digits=5, validators=[django.core.validators.MinValueValidator(0)], verbose_name="Стаж, лет")),
                ("passport_number", models.CharField(max_length=32, unique=True, verbose_name="Паспортные данные")),
                ("hired_at", models.DateField(default=django.utils.timezone.localdate, verbose_name="Дата приёма")),
                ("fired_at", models.DateField(blank=True, null=True, verbose_name="Дата увольнения")),
                ("organization", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="employees", to="airport.organization", verbose_name="Работодатель")),
            ],
            options={"ordering": ["full_name"], "verbose_name": "работник", "verbose_name_plural": "работники"},
        ),
        migrations.CreateModel(
            name="Aircraft",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("tail_number", models.CharField(max_length=20, unique=True, verbose_name="Номер самолёта")),
                ("status", models.CharField(choices=[("in_service", "В эксплуатации"), ("maintenance", "В ремонте"), ("retired", "Списан")], default="in_service", max_length=20, verbose_name="Статус борта")),
                ("aircraft_type", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="aircraft", to="airport.aircrafttype", verbose_name="Тип самолёта")),
                ("carrier", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="aircraft", to="airport.organization", verbose_name="Авиаперевозчик")),
            ],
            options={"ordering": ["tail_number"], "verbose_name": "борт", "verbose_name_plural": "борта"},
        ),
        migrations.CreateModel(
            name="RouteAircraftType",
            fields=[
                ("pk", models.CompositePrimaryKey("route_id", "aircraft_type_id", blank=True, editable=False, primary_key=True, serialize=False)),
                ("is_active", models.BooleanField(default=True, verbose_name="Допуск типа к маршруту")),
                ("note", models.TextField(blank=True, verbose_name="Примечание")),
                ("aircraft_type", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="route_links", to="airport.aircrafttype", verbose_name="Тип самолёта")),
                ("route", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="aircraft_type_links", to="airport.route", verbose_name="Маршрут")),
            ],
            options={"ordering": ["route_id", "aircraft_type_id"], "verbose_name": "допустимый тип на маршруте", "verbose_name_plural": "допустимые типы на маршрутах"},
        ),
        migrations.AddField(
            model_name="aircrafttype",
            name="routes",
            field=models.ManyToManyField(through="airport.RouteAircraftType", related_name="aircraft_types", to="airport.route", verbose_name="Допустимые маршруты"),
        ),
        migrations.CreateModel(
            name="Flight",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("flight_number", models.CharField(max_length=20, verbose_name="Номер рейса")),
                ("departure_at", models.DateTimeField(verbose_name="Вылет")),
                ("arrival_at", models.DateTimeField(verbose_name="Прилёт")),
                ("sold_tickets", models.PositiveIntegerField(default=0, verbose_name="Продано билетов")),
                ("aircraft", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="flights", to="airport.aircraft", verbose_name="Борт")),
                ("route", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="flights", to="airport.route", verbose_name="Маршрут")),
            ],
            options={
                "ordering": ["departure_at", "flight_number"],
                "verbose_name": "рейс",
                "verbose_name_plural": "рейсы",
                "constraints": [models.UniqueConstraint(fields=("flight_number", "departure_at"), name="unique_flight_departure")],
            },
        ),
        migrations.CreateModel(
            name="FlightCrewAssignment",
            fields=[
                ("pk", models.CompositePrimaryKey("flight_id", "employee_id", blank=True, editable=False, primary_key=True, serialize=False)),
                ("role", models.CharField(choices=[("captain", "Командир корабля"), ("first_officer", "Второй пилот"), ("navigator", "Штурман"), ("attendant", "Бортпроводник")], max_length=20, verbose_name="Роль в экипаже")),
                ("is_cleared", models.BooleanField(default=False, verbose_name="Есть допуск к рейсу")),
                ("clearance_note", models.TextField(blank=True, verbose_name="Примечание к допуску")),
                ("employee", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="crew_assignments", to="airport.employee", verbose_name="Работник")),
                ("flight", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="crew_assignments", to="airport.flight", verbose_name="Рейс")),
            ],
            options={"ordering": ["flight_id", "role", "employee_id"], "verbose_name": "назначение члена экипажа", "verbose_name_plural": "назначения членов экипажа"},
        ),
        migrations.CreateModel(
            name="FlightStop",
            fields=[
                ("pk", models.CompositePrimaryKey("flight_id", "sequence_no", blank=True, editable=False, primary_key=True, serialize=False)),
                ("sequence_no", models.PositiveSmallIntegerField(validators=[django.core.validators.MinValueValidator(1)], verbose_name="Порядок остановки")),
                ("airport", models.CharField(max_length=120, verbose_name="Пункт транзитной посадки")),
                ("arrival_at", models.DateTimeField(verbose_name="Прибытие")),
                ("departure_at", models.DateTimeField(verbose_name="Вылет")),
                ("flight", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="stops", to="airport.flight", verbose_name="Рейс")),
            ],
            options={"ordering": ["flight_id", "sequence_no"], "verbose_name": "транзитная посадка", "verbose_name_plural": "транзитные посадки"},
        ),
    ]
