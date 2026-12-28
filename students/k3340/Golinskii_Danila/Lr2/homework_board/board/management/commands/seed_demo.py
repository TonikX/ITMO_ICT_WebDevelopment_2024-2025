import os
from datetime import timedelta

from django.contrib.auth.models import Group, Permission
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils import timezone

from board.models import Assignment, SchoolClass, Subject, Submission, User


# Предмет, заголовок, срок в днях от запуска, условие, пример ответа.
TASKS = [
    (
        "Математика", "Квадратные уравнения", 0,
        "Решите уравнения x² − 7x + 12 = 0 и 2x² − 3x − 2 = 0. "
        "Запишите дискриминант, найдите корни и проверьте их подстановкой.",
        "Для первого уравнения D = 1, корни 3 и 4. Для второго D = 25, корни 2 и −0,5.",
    ),
    (
        "Литература", "Образ Печорина в романе", 1,
        "Прочитайте главу «Бэла» из романа М. Ю. Лермонтова «Герой нашего времени». "
        "Как поступки Печорина раскрывают его характер? Приведите два примера.",
        "Печорин добивается расположения Бэлы, но быстро утрачивает интерес. "
        "Его стремление к новизне причиняет боль окружающим.",
    ),
    (
        "Физика", "Второй закон Ньютона", 2,
        "На тележку массой 2 кг действует горизонтальная сила 10 Н. Сила трения равна 2 Н. "
        "Найдите равнодействующую и ускорение тележки. Объясните направление ускорения.",
        "Равнодействующая равна 10 − 2 = 8 Н. Ускорение 8 / 2 = 4 м/с² направлено по силе тяги.",
    ),
    (
        "Английский язык", "Present Perfect и Past Simple", 3,
        "Составьте два предложения о путешествии. В первом расскажите об опыте, "
        "во втором укажите конкретное время поездки. Объясните выбор времён.",
        "I have been to Kazan. I visited it last summer. "
        "В первом предложении важен опыт, во втором указано время.",
    ),
    (
        "История", "Реформы Александра II", 4,
        "Сравните крестьянскую реформу 1861 года и земскую реформу 1864 года. "
        "Укажите цель и одно последствие каждой реформы.",
        "В 1861 году крестьяне получили личную свободу. В 1864 году появились "
        "выборные органы местного самоуправления, которые занимались школами и больницами.",
    ),
    (
        "Информатика", "Циклы и условия в Python", 5,
        "Напишите программу, которая выводит все числа от 1 до 50, кратные 3 и 5 одновременно. "
        "Вставьте код и результат выполнения в ответ.",
        "for n in range(1, 51):\n    if n % 3 == 0 and n % 5 == 0:\n        print(n)\n\nРезультат: 15, 30, 45.",
    ),
    (
        "География", "Климатические пояса России", 6,
        "Сравните зимние температуры в Мурманске и Якутске. Объясните влияние океана и рельефа.",
        "Атлантика смягчает зиму в Мурманске. В глубине материка зимы холоднее.",
    ),
    (
        "Биология", "Строение клетки", 7,
        "Назовите три отличия растительной клетки от животной. Укажите функцию каждого элемента.",
        "Клеточная стенка поддерживает форму, хлоропласты обеспечивают фотосинтез, "
        "крупная вакуоль поддерживает тургор.",
    ),
    (
        "Математика", "Арифметическая прогрессия", -1,
        "Первый член прогрессии равен 4, разность равна 3. Найдите десятый член и сумму первых десяти.",
        "Десятый член равен 4 + 9 × 3 = 31. Сумма равна (4 + 31) × 10 / 2 = 175.",
    ),
    (
        "Физика", "Скорость и ускорение", -2,
        "Велосипедист увеличил скорость с 2 до 8 м/с за три секунды. Найдите среднее ускорение.",
        "Среднее ускорение равно (8 − 2) / 3 = 2 м/с².",
    ),
    (
        "Литература", "Лирика А. С. Пушкина", -3,
        "Прочитайте стихотворение «Зимнее утро». Как меняется настроение от строфы к строфе?",
        "Радость от солнечного утра сменяется воспоминаниями о вчерашней вьюге, "
        "а затем возвращается желание отправиться на прогулку.",
    ),
]


class Command(BaseCommand):
    help = "Добавить демонстрационные классы, задания и ответы, сохранив существующие записи."

    @transaction.atomic
    def handle(self, *args, **options):
        password = os.environ.get("DEMO_PASSWORD")
        if not password:
            raise CommandError("Сначала задайте DEMO_PASSWORD в локальном .env.")

        def account(username, first, last, school_class=None, *, staff=False, admin=False):
            user, created = User.objects.get_or_create(
                username=username, defaults={
                    "first_name": first, "last_name": last, "school_class": school_class,
                    "is_staff": staff, "is_superuser": admin,
                },
            )
            if created:
                user.set_password(password)
                user.save(update_fields=["password"])
            elif (user.is_staff, user.is_superuser, user.school_class) != (staff, admin, school_class):
                raise CommandError(f"У логина {username} уже другой класс или роль. Проверьте данные.")
            return user

        class_a, _ = SchoolClass.objects.get_or_create(name="9А")
        class_b, _ = SchoolClass.objects.get_or_create(name="9Б")
        account("admin", "Администратор", "Школы", staff=True, admin=True)
        teacher = account("teacher", "Мария", "Волкова", staff=True)
        group, _ = Group.objects.get_or_create(name="Учителя")
        group.permissions.add(*Permission.objects.filter(
            content_type__app_label="board",
            codename__in=["view_assignment", "add_assignment", "change_assignment",
                          "view_submission", "change_submission"],
        ))
        teacher.groups.add(group)

        student = account("student", "Алексей", "Смирнов", class_a)
        account("student2", "Никита", "Морозов", class_a)
        vera = account("student3", "Вера", "Орлова", class_a)
        max_ = account("student4", "Максим", "Кузнецов", class_a)
        elena = account("student5", "Елена", "Попова", class_a)
        katerina = account("student6", "Екатерина", "Соколова", class_b)
        account("student7", "Денис", "Петров", class_b)

        now = timezone.localtime()
        today = now.replace(hour=23, minute=59, second=0, microsecond=0)
        tasks = []
        for index, (subject_name, title, offset, text, _) in enumerate(TASKS):
            subject, _ = Subject.objects.get_or_create(name=subject_name)
            task, _ = Assignment.objects.get_or_create(
                title=title, subject=subject, teacher=teacher, school_class=class_a,
                defaults={
                    "text": text, "issued_at": today - timedelta(days=8),
                    "due_at": today + timedelta(days=offset),
                    "penalties": "За каждый день опоздания снимается один балл."
                    if index % 3 != 1 else "Без штрафов за опоздание.",
                },
            )
            tasks.append(task)
            if index < 3:
                Assignment.objects.get_or_create(
                    title=title, subject=subject, teacher=teacher, school_class=class_b,
                    defaults={
                        "text": text, "issued_at": today - timedelta(days=2),
                        "due_at": today + timedelta(days=index + 8),
                    },
                )

        # Номер задания отсчитывается от нуля. None означает ответ на проверке.
        results = {
            student: {1: None, 2: 5, 5: 4, 7: None, 9: 5, 10: 4},
            vera: {0: None, 1: 5, 2: 4, 4: 5, 5: None, 7: 5, 8: 4, 10: 5},
            max_: {0: 4, 1: 3, 2: 5, 5: 4, 6: None, 8: 5, 9: 4},
            elena: {0: 5, 1: None, 2: 5, 3: 4, 5: None, 8: 4, 9: 5},
        }
        for pupil, marks in results.items():
            for number, grade in marks.items():
                task = tasks[number]
                submitted = min(now - timedelta(hours=2), task.due_at - timedelta(hours=5))
                if pupil == student and number == 10:
                    submitted = task.due_at + timedelta(hours=3)
                Submission.objects.get_or_create(
                    assignment=task, student=pupil,
                    defaults={"text": TASKS[number][4], "grade": grade, "submitted_at": submitted},
                )
        Submission.objects.get_or_create(
            assignment=Assignment.objects.get(school_class=class_b, title=TASKS[0][1], teacher=teacher),
            student=katerina,
            defaults={"text": TASKS[0][4], "grade": 5, "submitted_at": now - timedelta(hours=1)},
        )
        self.stdout.write(self.style.SUCCESS("Данные доски готовы. Логины: admin, teacher, student."))
