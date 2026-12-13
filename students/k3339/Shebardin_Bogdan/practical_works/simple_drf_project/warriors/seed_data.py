"""Idempotent sample data for exploring the DRF practice."""

from django.db import transaction

from .models import Profession, Skill, SkillOfWarrior, Warrior


@transaction.atomic
def load_demo_data():
    # Сохраняем существующие записи и связи, переименовывая персонажей в игровые ники.
    nickname_updates = {
        "Элара Серебряный Лист": "Nightshade",
        "Бром Каменный Молот": "Stoneforge",
        "Зара Пепельный Клык": "Ashfang",
        "Каэль Огненная Искра": "Emberstrike",
        "Мира Лунная Тень": "Moonwhisper",
    }
    for old_name, nickname in nickname_updates.items():
        Warrior.objects.filter(name=old_name).update(name=nickname)

    # Убираем устаревшие примеры, которые выглядели как роли сотрудников.
    Warrior.objects.filter(
        name__in=[
            "Алиса Миронова",
            "Илья Смирнов",
            "Мария Соколова",
            "Дмитрий Орлов",
            "Елена Волкова",
        ]
    ).delete()
    Profession.objects.filter(
        title__in=["Разработчик", "Аналитик", "Тимлид"]
    ).delete()
    Skill.objects.filter(
        title__in=[
            "Python",
            "Django REST Framework",
            "PostgreSQL",
            "Git",
            "Анализ данных",
            "Командная работа",
        ]
    ).delete()

    professions = {
        title: Profession.objects.update_or_create(
            title=title, defaults={"description": description}
        )[0]
        for title, description in [
            ("Паладин", "Защитник отряда, владеющий щитом и светлой магией."),
            ("Боевой маг", "Сражается заклинаниями стихий и древними рунами."),
            ("Следопыт", "Выслеживает противников и поражает цель издалека."),
            ("Алхимик", "Готовит зелья лечения, усиления и боевые эликсиры."),
        ]
    }
    skills = {
        title: Skill.objects.update_or_create(title=title)[0]
        for title in [
            "Меч и щит",
            "Магия огня",
            "Стрельба из лука",
            "Скрытность",
            "Алхимия зелий",
            "Лечение союзников",
            "Боевые руны",
            "Выживание в дикой местности",
        ]
    }

    warrior_rows = [
        (
            "Nightshade",
            "elf",
            7,
            "Следопыт",
            {"Стрельба из лука": 5, "Скрытность": 4, "Выживание в дикой местности": 3},
        ),
        (
            "Stoneforge",
            "dwarf",
            12,
            "Паладин",
            {"Меч и щит": 5, "Лечение союзников": 3, "Боевые руны": 2},
        ),
        (
            "Ashfang",
            "orc",
            9,
            "Алхимик",
            {"Алхимия зелий": 5, "Меч и щит": 2, "Выживание в дикой местности": 3},
        ),
        (
            "Emberstrike",
            "human",
            15,
            "Боевой маг",
            {
                "Магия огня": 5,
                "Боевые руны": 5,
                "Лечение союзников": 2,
            },
        ),
        (
            "Moonwhisper",
            "elf",
            4,
            "Следопыт",
            {"Скрытность": 2, "Стрельба из лука": 2},
        ),
    ]

    for name, race, level, profession_title, warrior_skills in warrior_rows:
        warrior, _ = Warrior.objects.update_or_create(
            name=name,
            defaults={
                "race": race,
                "level": level,
                "profession": professions[profession_title],
            },
        )
        for skill_title, skill_level in warrior_skills.items():
            SkillOfWarrior.objects.update_or_create(
                warrior=warrior,
                skill=skills[skill_title],
                defaults={"level": skill_level},
            )

    return {
        "professions": len(professions),
        "skills": len(skills),
        "warriors": len(warrior_rows),
        "skill_assignments": sum(len(row[4]) for row in warrior_rows),
    }
