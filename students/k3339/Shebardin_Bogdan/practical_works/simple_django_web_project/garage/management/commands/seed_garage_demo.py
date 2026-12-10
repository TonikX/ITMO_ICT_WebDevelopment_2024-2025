from django.core.management.base import BaseCommand

from garage.seed_data import load


class Command(BaseCommand):
    help = "Заполняет автопарк демонстрационными данными практики 3.1."

    def handle(self, *args, **options):
        drivers, cars, ownerships = load()
        self.stdout.write(
            self.style.SUCCESS(
                f"Данные загружены: водителей {drivers}, автомобилей {cars}, владений {ownerships}."
            )
        )
