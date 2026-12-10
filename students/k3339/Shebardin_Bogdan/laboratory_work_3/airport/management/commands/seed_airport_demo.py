from django.core.management.base import BaseCommand

from airport.seed_data import load_demo_data


class Command(BaseCommand):
    help = "Создаёт или обновляет демонстрационные данные аэропорта."

    def handle(self, *args, **options):
        counts = load_demo_data()
        summary = ", ".join(f"{name}: {count}" for name, count in counts.items())
        self.stdout.write(self.style.SUCCESS(f"Демо-данные аэропорта загружены ({summary})."))
