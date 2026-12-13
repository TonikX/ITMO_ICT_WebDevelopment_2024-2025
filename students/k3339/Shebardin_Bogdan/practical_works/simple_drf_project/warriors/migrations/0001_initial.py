import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):
    initial = True
    dependencies = []
    operations = [
        migrations.CreateModel(
            name="Profession",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("title", models.CharField(max_length=120, unique=True, verbose_name="Название профессии")),
                ("description", models.TextField(blank=True, verbose_name="Описание")),
            ],
            options={"verbose_name": "профессия", "verbose_name_plural": "профессии"},
        ),
        migrations.CreateModel(
            name="Skill",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("title", models.CharField(max_length=120, unique=True, verbose_name="Название умения")),
            ],
            options={"verbose_name": "навык", "verbose_name_plural": "навыки"},
        ),
        migrations.CreateModel(
            name="Warrior",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("name", models.CharField(max_length=120, verbose_name="Имя")),
                ("race", models.CharField(choices=[("student", "Студент"), ("developer", "Разработчик"), ("teamlead", "Тимлид")], max_length=20, verbose_name="Раса")),
                ("level", models.PositiveIntegerField(default=0, verbose_name="Уровень")),
                ("profession", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name="warriors", to="warriors.profession", verbose_name="Профессия")),
            ],
            options={"verbose_name": "воин", "verbose_name_plural": "воины"},
        ),
        migrations.CreateModel(
            name="SkillOfWarrior",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("level", models.PositiveSmallIntegerField(default=1, verbose_name="Уровень владения навыком")),
                ("skill", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="warrior_skills", to="warriors.skill")),
                ("warrior", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="warrior_skills", to="warriors.warrior")),
            ],
            options={"constraints": [models.UniqueConstraint(fields=("skill", "warrior"), name="unique_skill_per_warrior")]},
        ),
        migrations.AddField(
            model_name="warrior",
            name="skills",
            field=models.ManyToManyField(related_name="warriors", through="warriors.SkillOfWarrior", to="warriors.skill", verbose_name="Умения"),
        ),
    ]
