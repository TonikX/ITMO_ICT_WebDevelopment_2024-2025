import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):
    initial = True
    dependencies = []
    operations = [
        migrations.CreateModel(
            name="Driver",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("full_name", models.CharField(max_length=160, verbose_name="ФИО водителя")),
                ("passport_number", models.CharField(max_length=20, unique=True, verbose_name="Номер паспорта")),
                ("date_of_birth", models.DateField(verbose_name="Дата рождения")),
                ("phone", models.CharField(blank=True, max_length=30, verbose_name="Телефон")),
            ],
            options={"verbose_name": "водитель", "verbose_name_plural": "водители"},
        ),
        migrations.CreateModel(
            name="Car",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("make", models.CharField(max_length=60, verbose_name="Марка")),
                ("model", models.CharField(max_length=60, verbose_name="Модель")),
                ("color", models.CharField(max_length=40, verbose_name="Цвет")),
                ("registration_number", models.CharField(max_length=16, unique=True, verbose_name="Госномер")),
            ],
            options={"verbose_name": "автомобиль", "verbose_name_plural": "автомобили"},
        ),
        migrations.CreateModel(
            name="DrivingLicense",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("number", models.CharField(max_length=24, unique=True, verbose_name="Номер удостоверения")),
                ("issued_at", models.DateField(verbose_name="Дата выдачи")),
                ("expires_at", models.DateField(verbose_name="Действительно до")),
                ("categories", models.CharField(default="B", max_length=30, verbose_name="Категории")),
                ("driver", models.OneToOneField(on_delete=django.db.models.deletion.CASCADE, related_name="license", to="garage.driver", verbose_name="Водитель")),
            ],
            options={"verbose_name": "водительское удостоверение", "verbose_name_plural": "водительские удостоверения"},
        ),
        migrations.CreateModel(
            name="Ownership",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("started_at", models.DateField(verbose_name="Дата начала владения")),
                ("ended_at", models.DateField(blank=True, null=True, verbose_name="Дата окончания владения")),
                ("contract_number", models.CharField(blank=True, max_length=30, verbose_name="Номер договора")),
                ("car", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="ownerships", to="garage.car", verbose_name="Автомобиль")),
                ("driver", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="ownerships", to="garage.driver", verbose_name="Владелец")),
            ],
            options={
                "ordering": ["-started_at"],
                "verbose_name": "владение автомобилем",
                "verbose_name_plural": "владения автомобилями",
                "constraints": [models.UniqueConstraint(fields=("driver", "car", "started_at"), name="unique_car_ownership_period")],
            },
        ),
        migrations.AddField(
            model_name="car",
            name="owners",
            field=models.ManyToManyField(through="garage.Ownership", related_name="cars", to="garage.driver", verbose_name="Владельцы"),
        ),
    ]
